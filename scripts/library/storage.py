"""Storage boundary for the math video library."""
from __future__ import annotations
import json
from pathlib import Path, PurePosixPath


def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()


def safe_path(root, value):
    if not isinstance(value, str) or not value or '\x00' in value:
        raise ValueError(f'unsafe repository path: {value!r}')
    p = PurePosixPath(value)
    if not value or p.is_absolute() or '..' in p.parts or '\\' in value or ':' in value or p.as_posix() != value or value == '.':
        raise ValueError(f'unsafe repository path: {value}')
    result = root.joinpath(*p.parts)
    if not result.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'path escapes root: {value}')
    return result


def load_topics(root):
    records = load_records(root / 'data/topics')
    if not records:
        raise ValueError('canonical topic registry is empty')
    return records


def variant_dir(topic, language='zh-CN', platform='douyin'):
    if language not in {'zh-CN','en'} or platform not in {'douyin','xiaohongshu','wechat'}:
        raise ValueError('unsupported language/platform')
    return Path('videos') / topic['stage'] / topic['track'] / topic['id'] / language / platform


def file_hash(path):
    import hashlib
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_write(path, content):
    """Replace one file only after its complete UTF-8/byte payload has been written."""
    import os
    import tempfile
    path.parent.mkdir(parents=True, exist_ok=True)
    name = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
            name = stream.name
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(name, path)
    finally:
        if name is not None:
            Path(name).unlink(missing_ok=True)


def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key}')
        result[key] = value
    return result


def read_json(path):
    try:
        return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=_unique_pairs)
    except (ValueError, UnicodeError) as exc:
        raise ValueError(f'{path}: {exc}') from exc


def load_records(directory):
    if not directory.is_dir():
        raise ValueError(f'missing record directory: {directory}')
    records = []
    for path in sorted(directory.rglob('*.jsonl')):
        for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
            if line.strip():
                try:
                    record = json.loads(line, object_pairs_hook=_unique_pairs)
                    if not isinstance(record, dict):
                        raise ValueError('record must be an object')
                    records.append(record)
                except ValueError as exc:
                    raise ValueError(f'{path}:{number}: {exc}') from exc
    return records


def schema_errors(root, name, record):
    path = root / 'schemas' / f'{name}.schema.json'
    validator = _validator(str(path), path.stat().st_mtime_ns)
    return [f"/{'/'.join(map(str, error.absolute_path))}: {error.message}"
            for error in sorted(validator.iter_errors(record), key=lambda e: str(list(e.absolute_path)))]


from functools import lru_cache

@lru_cache(maxsize=32)
def _validator(path, modified_ns):
    from jsonschema import Draft202012Validator, FormatChecker
    schema = read_json(Path(path))
    Draft202012Validator.check_schema(schema)
    return Draft202012Validator(schema, format_checker=FormatChecker())
