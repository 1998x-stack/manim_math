"""Application service: load authority once, then compose independent gates."""
from dataclasses import dataclass
from pathlib import Path
from .storage import load_topics
from .registries import load_scenes, load_artifacts, validate_registries
from .topics import validate
from .publications import validate_publications, load_publications
from .compatibility import validate_compatibility
from .gallery import validate_catalog_output


@dataclass
class Repository:
    root: Path
    topics: list
    scenes: list
    artifacts: list

    @classmethod
    def open(cls, root):
        root = root.resolve()
        return cls(root, load_topics(root), load_scenes(root), load_artifacts(root))

    def check(self, check_views=True, publications=True, check_gallery=True):
        errors = validate(self.root, self.topics, check_views=check_views)
        if errors:
            return errors
        errors.extend(validate_registries(self.root, self.topics, self.scenes, self.artifacts))
        errors.extend(validate_compatibility(self.root, self.topics))
        if publications:
            errors.extend(validate_publications(self.root, self.topics))
        if check_gallery and not errors:
            errors.extend(validate_catalog_output(self.root, self.topics))
        return errors

    def require_valid(self, **kwargs):
        errors = self.check(**kwargs)
        if errors:
            raise ValueError('\n'.join(errors))

    def topic(self, topic_id):
        matches = [topic for topic in self.topics if topic['id'] == topic_id]
        if len(matches) != 1:
            raise ValueError(f'unknown or duplicated topic ID: {topic_id}')
        return matches[0]

    def summary(self):
        publications = load_publications(self.root)
        published = [p for _, p in publications if p['status'] == 'published']
        return {'topics': len(self.topics), 'scenes': len(self.scenes), 'artifacts': len(self.artifacts),
                'legacy_gallery_entries': sum(len(t['legacy_ids']) for t in self.topics),
                'publication_variants': len(publications), 'published_variants': len(published),
                'published_topics': len({p['topic_id'] for p in published}),
                'note': 'Legacy assets and candidate scenes are not verified publications.'}
