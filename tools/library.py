#!/usr/bin/env python3
"""Validate data, rebuild views, or scaffold one selected video. No rendering."""
import argparse
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.library.model import encoded,load_topics,validate,validate_publications,validate_compatibility,variant_dir,views,safe_path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=ROOT)
    sub=parser.add_subparsers(dest='command',required=True)
    sub.add_parser('check'); sub.add_parser('views')
    scaffold=sub.add_parser('scaffold');scaffold.add_argument('topic_id')
    scaffold.add_argument('--language',choices=['zh-CN','en'],default='zh-CN')
    scaffold.add_argument('--platform',choices=['douyin','xiaohongshu','wechat'],default='douyin')
    scaffold.add_argument('--write',action='store_true')
    args=parser.parse_args();root=args.root.resolve();topics=load_topics(root)
    errors=validate(root,topics,check_views=False)
    if errors:raise ValueError("\n".join(errors))
    if args.command=='views':
        errors=validate(root,topics,check_views=False)
        if errors:raise ValueError('\n'.join(errors))
        for name,raw in views(topics).items():
            target=root/'data/views'/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(raw)
        print('Derived views written; run check to detect obsolete views.')
    elif args.command=='check':
        errors=validate(root,topics)+validate_publications(root,topics)+validate_compatibility(root,topics)
        if errors:raise ValueError('\n'.join(errors))
        print(f'{len(topics)} topics: data, DAG, views and publication checks passed; no mathematical or render certification.')
    else:
        matches=[t for t in topics if t['id']==args.topic_id]
        if len(matches)!=1:raise ValueError('unknown or duplicated topic ID')
        relative=variant_dir(matches[0],args.language,args.platform);print(relative.as_posix())
        if args.write:
            target=safe_path(root,relative.as_posix())
            if target.exists():raise ValueError('destination exists; refusing to overwrite')
            target.mkdir(parents=True)
            pub={'schema_version':1,'topic_id':args.topic_id,'language':args.language,'platform':args.platform,'status':'draft','scenes':[], 'artifacts':[],'checks':dict.fromkeys(['math','render','visual','media'],'not_run'),'review_evidence':None,'published_at':None}
            (target/'publication.json').write_bytes(encoded(pub))
            (target/'review.md').write_text('# 审核记录\n\n数学、低清渲染、关键帧和媒体检查均未执行。逐项记录实际命令、结果与证据后再修改状态。\n')
if __name__=='__main__':
    try:main()
    except (ValueError,OSError) as exc:print(exc,file=sys.stderr);raise SystemExit(1)
