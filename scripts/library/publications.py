"""Publication gates bind evidence to current sources and final media bytes."""
from __future__ import annotations
import json
import shutil
import subprocess
from .storage import file_hash, read_json, safe_path, schema_errors, variant_dir
from .discovery import scene_candidates

GATES = ('math', 'render', 'visual', 'media')


def load_publications(root):
    return [(path, read_json(path)) for path in sorted((root / 'videos').rglob('publication.json'))]


def probe_video(path):
    command = shutil.which('ffprobe')
    if command is None:
        raise ValueError('ffprobe required to validate a published final video')
    try:
        result = subprocess.run([command, '-v', 'error', '-show_streams', '-show_format', '-of', 'json', str(path)],
                                capture_output=True, text=True, timeout=30, check=True)
        probe = json.loads(result.stdout)
        videos = [stream for stream in probe.get('streams', []) if stream.get('codec_type') == 'video']
        if len(videos) != 1:
            raise ValueError('final artifact requires exactly one video stream')
        video = videos[0]
        if video.get('width', 0) <= 0 or video.get('width', 0) * 16 != video.get('height', 0) * 9:
            raise ValueError('published video must have a 9:16 frame')
        if float(probe.get('format', {}).get('duration', 0)) <= 0:
            raise ValueError('published video has no positive duration')
        return probe
    except (subprocess.SubprocessError, json.JSONDecodeError, TypeError) as exc:
        raise ValueError(f'final media probe failed: {path.name}') from exc


def _inside(root, folder, name):
    path = safe_path(root, name)
    if not path.resolve().is_relative_to(folder.resolve()):
        raise ValueError('artifact or evidence outside publication directory')
    return path


def _validate_one(root, topics, path, pub):
    problems = schema_errors(root, 'publication', pub)
    if problems:
        raise ValueError('; '.join(problems))
    if pub['topic_id'] not in topics:
        raise ValueError('unknown topic ID: ' + pub['topic_id'])
    expected = root / variant_dir(topics[pub['topic_id']], pub['language'], pub['platform']) / 'publication.json'
    if path != expected:
        raise ValueError('publication directory mismatch')
    inputs = {}
    for scene in pub['scenes']:
        source = safe_path(root, scene['source'])
        if not source.is_file():
            raise ValueError('missing scene source')
        if scene['class'] not in [s['class'] for s in scene_candidates(root, [scene['source']])]:
            raise ValueError('Scene class not discovered')
        inputs[scene['source']] = file_hash(source)
    names = set()
    for artifact in pub['artifacts']:
        if artifact['path'] in names:
            raise ValueError('duplicate artifact path')
        names.add(artifact['path'])
        media = _inside(root, path.parent, artifact['path'])
        if not media.is_file():
            raise ValueError('missing artifact: ' + artifact['path'])
        if file_hash(media) != artifact['sha256']:
            raise ValueError('artifact hash mismatch')
        if artifact['role'] == 'final':
            inputs[artifact['path']] = artifact['sha256']
    if pub['status'] == 'published':
        finals = [a for a in pub['artifacts'] if a['role'] == 'final']
        if not pub['scenes'] or len(finals) != 1:
            raise ValueError('published video requires scene and exactly one final artifact')
        if any(pub['checks'][gate] != 'pass' for gate in GATES):
            raise ValueError('published checks must pass')
        if not pub['review_evidence']:
            raise ValueError('missing review evidence')
        review = _inside(root, path.parent, pub['review_evidence'])
        if not review.is_file() or not review.read_text(encoding='utf-8').strip():
            raise ValueError('missing review evidence')
        if not pub['published_at']:
            raise ValueError('missing publication date')
        rights = pub.get('rights', {'status': 'unknown'})
        if rights['status'] == 'unknown' or not rights.get('source'):
            raise ValueError('published media requires declared rights and source')
    for gate in GATES:
        if pub['checks'][gate] != 'pass':
            continue
        record = pub.get('evidence', {}).get(gate)
        if record is None:
            raise ValueError('pass requires bound evidence: ' + gate)
        evidence = _inside(root, path.parent, record['path'])
        if not evidence.is_file() or evidence.stat().st_size == 0 or file_hash(evidence) != record['sha256']:
            raise ValueError('evidence missing or hash mismatch: ' + gate)
        if not inputs or any(record['inputs'].get(name) != digest for name, digest in inputs.items()):
            raise ValueError('stale or incomplete evidence inputs: ' + gate)
        for name, digest in record['inputs'].items():
            candidate = safe_path(root, name)
            if not candidate.is_file() or file_hash(candidate) != digest:
                raise ValueError('evidence input hash mismatch: ' + name)
    if pub['status'] == 'published':
        probe_video(safe_path(root, finals[0]['path']))


def validate_publications(root, topics):
    by_id = {topic['id']: topic for topic in topics}
    errors = []
    for path in sorted((root / 'videos').rglob('publication.json')):
        try:
            _validate_one(root, by_id, path, read_json(path))
        except (ValueError, OSError) as exc:
            errors.append(f'{path.relative_to(root)}: {exc}')
    return errors
