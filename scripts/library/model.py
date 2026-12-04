"""Canonical topic records, derived views, and evidence-based video publications."""
from __future__ import annotations
import ast
import csv
import hashlib
import io
import json
from pathlib import Path, PurePosixPath

STAGES = {'primary', 'junior', 'senior', 'cross-level'}

def encoded(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + '\n').encode()

def safe_path(root, value):
    p = PurePosixPath(value)
    if not value or p.is_absolute() or '..' in p.parts or '\\' in value:
        raise ValueError(f'unsafe repository path: {value}')
    result = root.joinpath(*p.parts)
    if not result.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'path escapes root: {value}')
    return result

def load_topics(root):
    topics = []
    for path in sorted((root / 'data/topics').rglob('*.jsonl')):
        for number, line in enumerate(path.read_text().splitlines(), 1):
            if line.strip():
                try: topics.append(json.loads(line))
                except ValueError as exc: raise ValueError(f'{path}:{number}: {exc}') from exc
    return topics

def variant_dir(topic, language='zh-CN', platform='douyin'):
    if language not in {'zh-CN','en'} or platform not in {'douyin','xiaohongshu','wechat'}:
        raise ValueError('unsupported language/platform')
    return Path('videos') / topic['stage'] / topic['track'] / topic['id'] / language / platform

def scene_candidates(root, paths):
    result=[]
    for source in paths:
        path=safe_path(root, source)
        if path.suffix != '.py' or path.name.startswith(('test_', 'verify_', '__')) or not path.is_file(): continue
        try: tree=ast.parse(path.read_text(encoding='utf-8'))
        except (SyntaxError, UnicodeError): continue
        classes=[n for n in tree.body if isinstance(n,ast.ClassDef)]
        known={'Scene','MovingCameraScene','ThreeDScene','ZoomedScene','VectorScene','LinearTransformationScene'}
        changed=True
        while changed:
            changed=False
            for node in classes:
                bases=[b.id if isinstance(b,ast.Name) else b.attr if isinstance(b,ast.Attribute) else '' for b in node.bases]
                if any(b in known for b in bases) and node.name not in known:
                    known.add(node.name); changed=True
        result.extend({'source':source,'class':n.name,'association_status':'candidate'} for n in classes if n.name in known)
    return result

def views(topics):
    result={}
    groups={}
    for t in sorted(topics,key=lambda t:t['id']):
        groups.setdefault(f"by-grade/{t['stage']}-{t['track']}.csv",[]).append(t)
        groups.setdefault(f"by-domain/{t['domain']}.csv",[]).append(t)
    for name, rows in groups.items():
        out=io.StringIO(newline=''); writer=csv.writer(out,lineterminator="\n")
        writer.writerow(['id','title','stage','track','domain','legacy_ids','video_directory'])
        for t in rows: writer.writerow([t['id'],t['title'],t['stage'],t['track'],t['domain'],json.dumps(t['legacy_ids']),variant_dir(t).as_posix()])
        result[name]=out.getvalue().encode('utf-8-sig')
    return result

def validate(root, topics, check_views=True):
    from jsonschema import Draft202012Validator
    errors=[]; invalid_structure=False; ids=set(); legacy=set(); taxonomy=json.loads((root/'data/taxonomy.json').read_text())
    validator=Draft202012Validator(json.loads((root/'schemas/topic.schema.json').read_text()))
    for t in topics:
        if not isinstance(t,dict):
            errors.append('topic must be an object');invalid_structure=True;continue
        label=t.get('id','<missing>')
        shape_errors=list(validator.iter_errors(t))
        if shape_errors:
            errors.extend(f'{label}: {e.message}' for e in shape_errors)
            invalid_structure=True;continue
        if label in ids: errors.append(f'duplicate topic: {label}')
        ids.add(label)
        if t.get('domain') not in taxonomy['domains']: errors.append(f'{label}: unknown domain')
        for item in t.get('legacy_ids',[]):
            if item in legacy: errors.append(f'duplicate legacy ID: {item}')
            legacy.add(item)
        for name in t.get('legacy_paths',[]):
            try: safe_path(root,name)
            except ValueError as exc: errors.append(str(exc))
    if invalid_structure:return errors
    by_id={t['id']:t for t in topics}
    for t in topics:
        for relation,inverse in [('prerequisite_ids','successor_ids'),('successor_ids','prerequisite_ids')]:
            for target in t[relation]:
                if target not in by_id or target==t['id']: errors.append(f"{t['id']}: invalid dependency {target}")
                elif t['id'] not in by_id[target][inverse]: errors.append(f"{t['id']}: nonreciprocal dependency {target}")
    active=set(); done=set()
    def visit(key):
        if key in active: raise ValueError('dependency cycle: '+key)
        if key in done:return
        active.add(key)
        for dep in by_id[key]['prerequisite_ids']:
            if dep in by_id:visit(dep)
        active.remove(key);done.add(key)
    try:
        for key in by_id:visit(key)
    except ValueError as exc: errors.append(str(exc))
    if check_views:
        expected=views(topics)
        actual={p.relative_to(root/'data/views').as_posix() for p in (root/'data/views').rglob('*.csv')}
        if actual!=set(expected):errors.append('view file set drift')
        for name,raw in expected.items():
            p=root/'data/views'/name
            if not p.is_file() or p.read_bytes()!=raw:errors.append('view drift: '+name)
    return errors

def validate_publications(root, topics):
    from jsonschema import Draft202012Validator, FormatChecker
    validator=Draft202012Validator(json.loads((root/'schemas/publication.schema.json').read_text()),format_checker=FormatChecker())
    by_id={t['id']:t for t in topics};errors=[]
    for path in sorted((root/'videos').rglob('publication.json')):
        try:
            pub=json.loads(path.read_text()); problems=list(validator.iter_errors(pub))
            if problems: raise ValueError('; '.join(e.message for e in problems))
            t=by_id[pub['topic_id']]
            expected=root/variant_dir(t,pub['language'],pub['platform'])/'publication.json'
            if path!=expected: raise ValueError('publication directory mismatch')
            for scene in pub['scenes']:
                if not safe_path(root,scene['source']).is_file():raise ValueError('missing scene source')
                candidates=scene_candidates(root,[scene['source']])
                if scene['class'] not in [s['class'] for s in candidates]:raise ValueError('Scene class not discovered')
            for artifact in pub['artifacts']:
                if not safe_path(root,artifact['path']).resolve().is_relative_to(path.parent.resolve()):raise ValueError('artifact outside publication directory')
                media=safe_path(root,artifact['path'])
                if not media.is_file():raise ValueError('missing artifact: '+artifact['path'])
                digest=hashlib.sha256()
                with media.open('rb') as stream:
                    for chunk in iter(lambda:stream.read(1024*1024),b''):digest.update(chunk)
                if digest.hexdigest()!=artifact['sha256']:raise ValueError('artifact hash mismatch')
            if pub['status']=='published':
                if not pub['scenes'] or not any(a['role']=='final' for a in pub['artifacts']):raise ValueError('published video requires scene and final artifact')
                if any(pub['checks'][k]!='pass' for k in ('math','render','visual','media')):raise ValueError('published checks must pass')
                if not pub['review_evidence']:raise ValueError('missing review evidence')
                evidence=safe_path(root,pub['review_evidence'])
                if not evidence.is_file() or not evidence.read_text().strip():raise ValueError('missing review evidence')
                if not pub['published_at']:raise ValueError('missing publication date')
        except (KeyError,ValueError,OSError) as exc:errors.append(f'{path.relative_to(root)}: {exc}')
    return errors

def validate_compatibility(root, topics):
    """Freeze legacy IDs and paths independently of filesystem checkout completeness."""
    errors=[]
    snapshot=json.loads((root/'data/migrations/legacy-topics.json').read_text())
    if hashlib.sha256((root/'assets/catalog.json').read_bytes()).hexdigest()!=snapshot['gallery_sha256']:
        errors.append('legacy gallery drift: review migration snapshot before updating')
    current={t['id']:t for t in topics}
    for old in snapshot['records']:
        topic=current.get(old['topic_id'])
        if topic is None: errors.append('removed stable topic: '+old['topic_id']);continue
        if not set(old['legacy_ids']).issubset(topic['legacy_ids']):errors.append('legacy ID mapping lost: '+old['topic_id'])
        if not set(old['legacy_paths']).issubset(topic['legacy_paths']):errors.append('legacy path mapping lost: '+old['topic_id'])
        if variant_dir(topic).as_posix()!=old['new_production_directory']:errors.append('production path drift: '+old['topic_id'])
    return errors
