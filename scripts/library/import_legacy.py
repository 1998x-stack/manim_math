#!/usr/bin/env python3
"""One-time, explicit import from a fixed math-notes Git revision and legacy gallery.

Reads Git blobs, not live editorial files. Does not move or read media bytes.
Re-running requires an empty destination so edited authority cannot be overwritten.
"""
import argparse
from collections import Counter,defaultdict
import hashlib
import json
import subprocess
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT))
from scripts.library.model import encoded,scene_candidates,variant_dir

def git(root,*args):return subprocess.check_output(['git','-C',str(root),*args])
def gallery_rows(value):
    for level in value['levels']:
        for grade in level.get('grades',[]):
            for term in grade.get('semesters',[]):
                for chapter in term.get('chapters',[]):
                    yield from chapter.get('topics',[])

def role(path):
    p=Path(path);top=p.parts[0];suffix=p.suffix.lower()
    if suffix in {'.mp4','.mp3','.pdf','.png','.jpg','.jpeg','.gif'}:return 'legacy-media'
    if top in {'小学','初中','高中','external'}:
        if suffix=='.py':return 'lesson-test' if p.name.startswith(('test_','verify_')) else 'scene-source'
        return 'lesson-input'
    if top=='data':return 'canonical-data'
    if top=='schemas':return 'data-contract'
    if top in {'tools','scripts','tests','.github'}:return 'engineering'
    if top in {'skills','.codex','.claude','.opencode','.pi'}:return 'agent-workflow'
    if top=='docs':return 'documentation'
    if top=='assets':return 'legacy-gallery'
    if top=='catalog':return 'legacy-model'
    if top=='files':return 'legacy-input'
    return 'repository-entry'

def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--notes-root',type=Path,required=True);parser.add_argument('--notes-ref',required=True);parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args();root=args.root.resolve();notes=args.notes_root.resolve()
    if list((root/'data/topics').rglob('*.jsonl')):raise ValueError('canonical topics exist; refusing reimport')
    commit=git(root,'rev-parse','HEAD').decode().strip();notes_commit=git(notes,'rev-parse',args.notes_ref+'^{commit}').decode().strip()
    entries=[]
    for raw in git(root,'ls-tree','-rz','HEAD').split(b'\0'):
        if not raw:continue
        meta,p=raw.split(b'\t');mode,kind,oid=meta.decode().split();path=p.decode()
        entries.append({'path':path,'git_blob':oid,'mode':mode,'role':role(path)})
    paths=[e['path'] for e in entries];gallery_raw=(root/'assets/catalog.json').read_bytes();old=list(gallery_rows(json.loads(gallery_raw)))
    source_paths=git(notes,'ls-tree','-r','--name-only',notes_commit,'data/topics').decode().splitlines()
    topics=[];by_dir=defaultdict(list)
    for source_path in source_paths:
        if not source_path.endswith('.jsonl'):continue
        raw=git(notes,'show',notes_commit+':'+source_path);digest=hashlib.sha256(raw).hexdigest()
        for row,line in enumerate(raw.decode().splitlines(),1):
            source=json.loads(line)
            if source['source'].get('repo')!='1998x-stack/manim_math':continue
            directory=source['source'].get('topic_directory')
            legacy_paths=[directory] if directory else []
            track=f"g{source['grade']:02}" if source['grade'] else ('a-level' if 'a-level' in source_path else source['kind'])
            topic={'schema_version':1,'id':source['id'],'title':source['title'],'stage':source['stage'],'track':track,'domain':source['domain'],'classification_status':'proposed','description':source['description'],'curriculum':{k:source[k] for k in ['grade','grade_label','term','term_label','chapter','unit','kind']},'source':{'repository':'1998x-stack/math-notes','commit':notes_commit,'path':source_path,'row':row,'sha256':digest,'upstream':source['source']},'legacy_ids':[],'legacy_paths':legacy_paths,'scene_candidates':[],'artifacts':[],'prerequisite_ids':[],'successor_ids':[],'math_review_status':'not_reviewed'}
            topics.append(topic)
            if directory:by_dir[directory].append(topic)
    for item in old:
        directory=str(Path(item['pyFile']).parent) if item['pyFile'] else ''
        matches=by_dir[directory]
        if len(matches)==1:topic=matches[0]
        else:
            topic={'schema_version':1,'id':'LEGACY-'+item['id'],'title':item['name'],'stage':'cross-level','track':'legacy','domain':'exploration','classification_status':'proposed','description':None,'curriculum':{'mapping_status':'needs_review'},'source':{'repository':'1998x-stack/manim_math','commit':commit,'path':'assets/catalog.json','sha256':hashlib.sha256(gallery_raw).hexdigest()},'legacy_ids':[],'legacy_paths':[],'scene_candidates':[],'artifacts':[],'prerequisite_ids':[],'successor_ids':[],'math_review_status':'not_reviewed'}
            topics.append(topic)
        topic['legacy_ids'].append(item['id'])
        topic['legacy_paths']=sorted(set(topic['legacy_paths']+[p for p in [item['pyFile'],item['videoFile']] if p]))
        if item['videoFile']:topic['artifacts'].append({'path':item['videoFile'],'role':'legacy-gallery-selection','association_status':'legacy-unverified'})
    for topic in topics:
        dirs=[p for p in topic['legacy_paths'] if Path(p).suffix=='']
        candidates=sorted({p for p in paths if p.endswith('.py') and (p in topic['legacy_paths'] or str(Path(p).parent) in dirs)})
        topic['scene_candidates']=scene_candidates(root,candidates)
    buckets=defaultdict(list)
    for topic in topics:buckets[f"{topic['stage']}/{topic['track']}.jsonl"].append(topic)
    for name,records in buckets.items():
        target=root/'data/topics'/name;target.parent.mkdir(parents=True,exist_ok=True)
        target.write_text(''.join(json.dumps(t,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n' for t in sorted(records,key=lambda t:t['id'])))
    taxonomy=json.loads(git(notes,'show',notes_commit+':data/taxonomy.json'))
    (root/'data/taxonomy.json').write_bytes(encoded({'schema_version':1,'stages':taxonomy['stages'],'domains':taxonomy['domains']}))
    (root/'data/migrations/legacy-files.json').write_bytes(encoded({'schema_version':1,'commit':commit,'files':entries}))
    crosswalk=[{'topic_id':t['id'],'legacy_ids':t['legacy_ids'],'legacy_paths':t['legacy_paths'],'new_production_directory':variant_dir(t).as_posix(),'existing_files_moved':False} for t in sorted(topics,key=lambda t:t['id'])]
    (root/'data/migrations/legacy-topics.json').write_bytes(encoded({'schema_version':1,'gallery_sha256':hashlib.sha256(gallery_raw).hexdigest(),'records':crosswalk}))
    (root/'data/import-report.json').write_bytes(encoded({'schema_version':1,'manim_commit':commit,'notes_commit':notes_commit,'topic_count':len(topics),'legacy_gallery_count':len(old),'shared_note_ids':sum(not t['id'].startswith('LEGACY-') for t in topics),'fallback_ids':sum(t['id'].startswith('LEGACY-') for t in topics),'stages':dict(Counter(t['stage'] for t in topics)),'file_roles':dict(Counter(e['role'] for e in entries)),'policy':'Fixed math-notes snapshot, only records originating in manim_math; descriptions retain note editorial provenance. Dependencies unimported; empty means unknown. Media not read, moved, rendered or verified.'}))
    print(f'Imported {len(topics)} topics and {len(entries)} tracked file classifications; gallery unchanged.')
if __name__=='__main__':main()
