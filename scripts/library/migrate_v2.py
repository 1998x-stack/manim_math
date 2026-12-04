"""Explicit one-time v1 -> v2 normalization. No source or media is moved.

IDs allocated here are persisted; future moves must retain them. The journal lists
all old/new JSONL digests and the exact baseline needed for rollback.
"""
from collections import defaultdict
import copy
import json
from pathlib import Path

from .discovery import scene_candidates
from .storage import atomic_write, encoded, file_hash, load_topics, read_json


def prepare(root):
    topics = load_topics(root)
    if any(topic['schema_version'] != 1 for topic in topics):
        raise ValueError('migration requires a complete v1 registry; refusing mixed/repeated migration')
    files = read_json(root / 'data/migrations/legacy-files.json')['files']
    blobs = {item['path']: item['git_blob'] for item in files}
    associations = defaultdict(set)
    for topic in topics:
        for scene in topic['scene_candidates']:
            associations[(scene['source'], scene['class'])].add(topic['id'])
    candidates = scene_candidates(root, [item['path'] for item in files if item['role'] == 'scene-source'])
    for scene in candidates:
        associations[(scene['source'], scene['class'])]
    scenes = []
    for number, ((source, class_name), topic_ids) in enumerate(sorted(associations.items()), 1):
        scenes.append({'schema_version': 1, 'id': f'SCN-{number:06}', 'source': source,
                       'class': class_name, 'git_blob': blobs[source],
                       'association_status': 'candidate', 'topic_ids': sorted(topic_ids)})
    artifacts = []
    path_topics = defaultdict(set)
    for topic in topics:
        for artifact in topic['artifacts']:
            path_topics[artifact['path']].add(topic['id'])
    kinds = {'.mp4': 'video', '.mp3': 'audio', '.pdf': 'document'}
    for number, item in enumerate(sorted((f for f in files if f['role'] == 'legacy-media'), key=lambda f: f['path']), 1):
        artifacts.append({'schema_version': 1, 'id': f'ART-{number:06}', 'path': item['path'],
                          'kind': kinds.get(Path(item['path']).suffix.lower(), 'image'),
                          'git_blob': item['git_blob'], 'rights_status': 'unknown',
                          'association_status': 'legacy-unverified', 'topic_ids': sorted(path_topics[item['path']])})
    scene_ids = defaultdict(list)
    artifact_ids = defaultdict(list)
    for scene in scenes:
        for topic_id in scene['topic_ids']:
            scene_ids[topic_id].append(scene['id'])
    for artifact in artifacts:
        for topic_id in artifact['topic_ids']:
            artifact_ids[topic_id].append(artifact['id'])
    outputs = {}
    shards = defaultdict(list)
    for original in topics:
        topic = copy.deepcopy(original)
        topic['schema_version'] = 2
        del topic['scene_candidates'], topic['artifacts']
        topic['scene_ids'] = scene_ids[topic['id']]
        topic['artifact_ids'] = artifact_ids[topic['id']]
        shards[f"data/topics/{topic['stage']}/{topic['track']}.jsonl"].append(topic)
    shards['data/scenes/legacy.jsonl'] = scenes
    shards['data/artifacts/legacy.jsonl'] = artifacts
    for name, rows in shards.items():
        outputs[name] = ''.join(json.dumps(t, ensure_ascii=False, sort_keys=True, separators=(',', ':')) + '\n'
                                for t in sorted(rows, key=lambda t: t['id'])).encode()
    outputs['data/legacy/gallery.json'] = (root / 'assets/catalog.json').read_bytes()
    return outputs, {'topics': len(topics), 'scenes': len(scenes), 'artifacts': len(artifacts)}


def migrate(root, write=False):
    import hashlib
    outputs, counts = prepare(root)
    journal = {'schema_version': 1, 'baseline': 'db84bfa', 'operation': 'normalize-v2',
               'counts': counts, 'source_media_moved': False, 'files': []}
    for name, content in sorted(outputs.items()):
        path = root / name
        journal['files'].append({'from': name if path.exists() else None, 'to': name,
                                 'before_sha256': file_hash(path) if path.exists() else None,
                                 'after_sha256': hashlib.sha256(content).hexdigest()})
    if write:
        # Prepare all payloads before touching any authority. The committed journal
        # describes recovery from the previous Git commit if a disk write fails.
        for name, content in outputs.items():
            atomic_write(root / name, content)
        atomic_write(root / 'data/migrations/normalize-v2.json', encoded(journal))
    return journal
