"""Topic authority, taxonomy and dependency graph invariants."""
from __future__ import annotations
from collections import deque
from .storage import read_json, safe_path, schema_errors
from .views import views


def validate(root, topics, check_views=True):
    errors = []
    if not topics:
        return ['canonical topic registry is empty']
    taxonomy = read_json(root / 'data/taxonomy.json')
    by_id = {}
    legacy = set()
    structural_errors = False
    for topic in topics:
        problems = schema_errors(root, 'topic', topic)
        if problems:
            errors.extend(f"{topic.get('id', '<missing>') if isinstance(topic, dict) else '<invalid>'}: {p}" for p in problems)
            structural_errors = True
            continue
        key = topic['id']
        if key in by_id:
            errors.append(f'duplicate topic: {key}')
        by_id[key] = topic
        if topic['domain'] not in taxonomy['domains']:
            errors.append(f'{key}: unknown domain')
        for old in topic['legacy_ids']:
            if old in legacy:
                errors.append(f'duplicate legacy ID: {old}')
            legacy.add(old)
        for path in topic['legacy_paths']:
            try:
                safe_path(root, path)
            except ValueError as exc:
                errors.append(f'{key}: {exc}')
    if structural_errors:
        return errors
    for topic in topics:
        for relation, inverse in [('prerequisite_ids', 'successor_ids'), ('successor_ids', 'prerequisite_ids')]:
            for target in topic[relation]:
                if target not in by_id or target == topic['id']:
                    errors.append(f"{topic['id']}: invalid dependency {target}")
                elif topic['id'] not in by_id[target][inverse]:
                    errors.append(f"{topic['id']}: nonreciprocal dependency {target}")
    # Kahn traversal remains safe for long curricula; Python recursion depth is
    # unrelated to the mathematical validity of a dependency graph.
    indegree = {key: len([p for p in t['prerequisite_ids'] if p in by_id]) for key, t in by_id.items()}
    outgoing = {key: [] for key in by_id}
    for key, topic in by_id.items():
        for prerequisite in topic['prerequisite_ids']:
            if prerequisite in outgoing:
                outgoing[prerequisite].append(key)
    queue = deque(key for key, count in indegree.items() if count == 0)
    visited = 0
    while queue:
        key = queue.popleft()
        visited += 1
        for successor in outgoing[key]:
            indegree[successor] -= 1
            if indegree[successor] == 0:
                queue.append(successor)
    if visited != len(by_id):
        errors.append('dependency cycle: ' + ', '.join(sorted(k for k, v in indegree.items() if v)[:10]))
    if check_views:
        expected = views(topics)
        actual = {p.relative_to(root / 'data/views').as_posix() for p in (root / 'data/views').rglob('*.csv')}
        if actual != set(expected):
            errors.append('view file set drift')
        for name, raw in expected.items():
            path = root / 'data/views' / name
            if not path.is_file() or path.read_bytes() != raw:
                errors.append('view drift: ' + name)
    return errors
