"""Transactional replacement of explicitly owned generated directories."""
import hashlib
import os
from pathlib import Path
import shutil
import tempfile
import uuid
from .storage import encoded, file_hash, read_json, safe_path

MARKER = '.manim-generated.json'
OWNER = 'manim-math-library-v2'


def manifest(outputs):
    return {'owner': OWNER, 'files': {name: file_hash(value) if isinstance(value, Path) else hashlib.sha256(value).hexdigest()
                                     for name, value in sorted(outputs.items())}}


def check_generated(target, outputs):
    expected = manifest(outputs)
    marker = target / MARKER
    if not marker.is_file() or read_json(marker) != expected:
        return [f'generated manifest drift: {target}']
    actual = {p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file() and p != marker}
    if actual != set(outputs):
        return [f'generated file set drift: {target}']
    for name, digest in expected['files'].items():
        if file_hash(safe_path(target, name)) != digest:
            return [f'generated content drift: {target / name}']
    return []


def replace_generated(target, outputs, adopt_existing=False):
    target = Path(target)
    if target.is_symlink():
        raise ValueError('generated destination cannot be a symlink')
    for name in outputs:
        safe_path(target, name)
    if MARKER in outputs:
        raise ValueError('reserved generated manifest path')
    expected = manifest(outputs)
    if target.exists():
        actual = {p.relative_to(target).as_posix() for p in target.rglob('*') if p.is_file() or p.is_symlink()}
        marker = target / MARKER
        if marker.is_file():
            previous = read_json(marker)
            if previous.get('owner') != OWNER:
                raise ValueError('generated directory belongs to another owner')
            owned = set(previous['files']) | {MARKER}
            if actual - owned:
                raise ValueError('refusing to remove unowned files: ' + ', '.join(sorted(actual - owned)))
        elif not adopt_existing or actual != set(outputs) or any(
                not isinstance(value, bytes) or (target / name).read_bytes() != value for name, value in outputs.items()):
            raise ValueError('refusing to replace an unowned directory')
        if any(p.is_symlink() for p in target.rglob('*')):
            raise ValueError('generated tree contains a symlink')
    target.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=f'.{target.name}.build-', dir=target.parent))
    backup = target.with_name(f'.{target.name}.backup-{uuid.uuid4().hex}')
    moved_old = False
    try:
        for name, payload in outputs.items():
            destination = safe_path(stage, name)
            destination.parent.mkdir(parents=True, exist_ok=True)
            if isinstance(payload, Path):
                shutil.copyfile(payload, destination)
            else:
                destination.write_bytes(payload)
        if any(file_hash(stage / name) != digest for name, digest in expected['files'].items()):
            raise ValueError('generated input changed during staging; previous output retained')
        (stage / MARKER).write_bytes(encoded(expected))
        if target.exists():
            os.replace(target, backup)
            moved_old = True
        try:
            os.replace(stage, target)
        except BaseException:
            if moved_old:
                os.replace(backup, target)
            raise
        if moved_old:
            shutil.rmtree(backup)
    finally:
        if stage.exists():
            shutil.rmtree(stage)
