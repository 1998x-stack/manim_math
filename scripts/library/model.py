"""Compatibility facade. New code imports the focused domain modules directly."""
from .storage import encoded, safe_path, load_topics, variant_dir
from .discovery import scene_candidates
from .views import views
from .topics import validate
from .publications import validate_publications
from .compatibility import validate_compatibility
