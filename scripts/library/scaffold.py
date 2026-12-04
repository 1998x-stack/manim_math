"""Create exactly one authored draft without replacing existing user content."""
import os
from pathlib import Path
import shutil
import tempfile
from .storage import encoded, safe_path, variant_dir


def scaffold(root, topic, language='zh-CN', platform='douyin', write=False):
    relative = variant_dir(topic, language, platform)
    target = safe_path(root, relative.as_posix())
    if not write:
        return relative
    target.parent.mkdir(parents=True, exist_ok=True)
    lock = target.parent / f'.{target.name}.scaffold.lock'
    descriptor = None
    stage = None
    try:
        descriptor = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        if target.exists():
            raise ValueError('destination exists; refusing to overwrite')
        stage = Path(tempfile.mkdtemp(prefix=f'.{target.name}.draft-', dir=target.parent))
        pub = {'schema_version': 1, 'topic_id': topic['id'], 'language': language, 'platform': platform,
               'status': 'draft', 'scenes': [], 'artifacts': [],
               'checks': dict.fromkeys(['math', 'render', 'visual', 'media'], 'not_run'),
               'evidence': {}, 'rights': {'status': 'unknown', 'source': None},
               'review_evidence': None, 'published_at': None}
        files = {
            'publication.json': encoded(pub),
            'input.json': encoded({'topic_id': topic['id'], 'language': language, 'platform': platform,
                                   'source_snapshot': topic['source'], 'status': 'unreviewed-input'}),
            'math-spec.json': encoded({'topic_id': topic['id'], 'claim': '', 'domain': '', 'proof_status': 'needs_review',
                                      'givens': [], 'derivation': [], 'counterexamples': [], 'tests': [], 'evidence': []}),
            'storyboard.md': f'# {topic["title"]}\n\n待根据数学规格编写分镜；尚未创作 Scene 或视频。\n'.encode(),
            'review.md': '# 审核记录\n\n数学、低清渲染、关键帧和媒体检查均未执行。记录实际命令、方法与证据，并在清单中绑定当前输入哈希。\n'.encode(),
        }
        for name, content in files.items():
            (stage / name).write_bytes(content)
        os.rename(stage, target)
        stage = None
    except FileExistsError as exc:
        raise ValueError('another scaffold operation is active; refusing to overwrite') from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
            lock.unlink(missing_ok=True)
        if stage is not None:
            shutil.rmtree(stage)
    return relative
