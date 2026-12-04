"""Discovery boundary for the math video library."""
from __future__ import annotations
import ast
from .storage import safe_path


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
