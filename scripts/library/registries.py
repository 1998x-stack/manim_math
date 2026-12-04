"""Independent Scene and Artifact identities with reciprocal topic references."""
import keyword
from .storage import load_records, safe_path, schema_errors


def load_scenes(root):
    return load_records(root / 'data/scenes')


def load_artifacts(root):
    return load_records(root / 'data/artifacts')


def validate_registries(root, topics, scenes, artifacts):
    errors = []
    by_topic = {topic['id']: topic for topic in topics}
    for kind, records, field, path_key, unique_fields in [
        ('scene', scenes, 'scene_ids', 'source', ('source', 'class')),
        ('artifact', artifacts, 'artifact_ids', 'path', ('path',)),
    ]:
        by_id = {}
        identities = set()
        for record in records:
            problems = schema_errors(root, kind, record)
            if problems:
                errors.extend(f'{kind}: {problem}' for problem in problems)
                continue
            if kind == 'scene' and (not record['class'].isidentifier() or keyword.iskeyword(record['class'])):
                errors.append('invalid Python Scene class: ' + record['class'])
            key = record['id']
            if key in by_id:
                errors.append(f'duplicate {kind} ID: {key}')
            by_id[key] = record
            identity = tuple(record[name] for name in unique_fields)
            if identity in identities:
                errors.append(f'duplicate {kind} identity: {identity}')
            identities.add(identity)
            try:
                safe_path(root, record[path_key])
            except ValueError as exc:
                errors.append(f'{key}: {exc}')
            for topic_id in record['topic_ids']:
                if topic_id not in by_topic:
                    errors.append(f'{key}: unknown topic {topic_id}')
                elif key not in by_topic[topic_id][field]:
                    errors.append(f'{key}: nonreciprocal topic association {topic_id}')
        for topic in topics:
            for key in topic[field]:
                if key not in by_id:
                    errors.append(f"{topic['id']}: unknown {kind} {key}")
                elif topic['id'] not in by_id[key]['topic_ids']:
                    errors.append(f"{topic['id']}: nonreciprocal {kind} association {key}")
    return errors
