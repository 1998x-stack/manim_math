"""Legacy gallery adapter: fixed historical rows plus explicit published variants.

No filesystem video guessing, source selection or path-derived legacy IDs.
"""
import copy
import json
from .publications import load_publications
from .storage import read_json


def iter_gallery(catalog):
    for level in catalog['levels']:
        for grade in level.get('grades', []):
            for term in grade.get('semesters', []):
                for chapter in term.get('chapters', []):
                    yield from chapter.get('topics', [])


def catalog_bytes(root, topics):
    baseline = root / 'data/legacy/gallery.json'
    catalog = read_json(baseline)
    published = [pub for _, pub in load_publications(root) if pub['status'] == 'published']
    if not published:
        return baseline.read_bytes()
    by_id = {topic['id']: topic for topic in topics}
    rows = []
    used = {row['id'] for row in iter_gallery(catalog)}
    for pub in sorted(published, key=lambda p: (p['topic_id'], p['language'], p['platform'])):
        topic = by_id[pub['topic_id']]
        key = f"PUB-{topic['id']}-{pub['language']}-{pub['platform']}"
        if key in used:
            raise ValueError('gallery ID collision: ' + key)
        used.add(key)
        final = next(a for a in pub['artifacts'] if a['role'] == 'final')
        rows.append({'id': key, 'number': '', 'name': f"{topic['title']} · {pub['language']} · {pub['platform']}",
                     'docstring': topic['description'] or '', 'pyFile': pub['scenes'][0]['source'],
                     'videoFile': final['path'], 'hasVideo': True, 'topicId': topic['id'],
                     'language': pub['language'], 'platform': pub['platform']})
    catalog = copy.deepcopy(catalog)
    catalog['levels'].append({'id': 'publications', 'name': '已审核作品', 'grades': [
        {'name': '按知识点与版本', 'semesters': [{'name': '', 'chapters': [
            {'name': '独立发布版本', 'chapterShort': '独立发布版本', 'topics': rows}]}]}]})
    per_level = {}
    for level in catalog['levels']:
        entries = list(iter_gallery({'levels': [level]}))
        per_level[level['id']] = {'total': len(entries), 'withVideo': sum(t['hasVideo'] for t in entries)}
    catalog['stats'] = {'totalTopics': sum(s['total'] for s in per_level.values()),
                        'totalWithVideo': sum(s['withVideo'] for s in per_level.values()), 'perLevel': per_level}
    return (json.dumps(catalog, ensure_ascii=False, indent=2) + '\n').encode()


def validate_catalog_output(root, topics):
    path = root / 'assets/catalog.json'
    if not path.is_file() or path.read_bytes() != catalog_bytes(root, topics):
        return ['derived gallery drift: run python tools/library.py catalog --write']
    return []
