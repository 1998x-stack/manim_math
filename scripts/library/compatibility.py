"""Compatibility boundary for the math video library."""
from __future__ import annotations
import hashlib
import json
from .storage import variant_dir


def validate_compatibility(root, topics):
    """Freeze legacy IDs and paths independently of filesystem checkout completeness."""
    errors=[]
    snapshot=json.loads((root/'data/migrations/legacy-topics.json').read_text())
    if hashlib.sha256((root/'data/legacy/gallery.json').read_bytes()).hexdigest()!=snapshot['gallery_sha256']:
        errors.append('canonical legacy gallery drift: review migration snapshot before updating')
    current={t['id']:t for t in topics}
    for old in snapshot['records']:
        topic=current.get(old['topic_id'])
        if topic is None: errors.append('removed stable topic: '+old['topic_id']);continue
        if not set(old['legacy_ids']).issubset(topic['legacy_ids']):errors.append('legacy ID mapping lost: '+old['topic_id'])
        if not set(old['legacy_paths']).issubset(topic['legacy_paths']):errors.append('legacy path mapping lost: '+old['topic_id'])
        if variant_dir(topic).as_posix()!=old['new_production_directory']:errors.append('production path drift: '+old['topic_id'])
    return errors
