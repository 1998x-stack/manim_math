"""Views boundary for the math video library."""
from __future__ import annotations
import csv
import io
import json
from .storage import variant_dir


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
