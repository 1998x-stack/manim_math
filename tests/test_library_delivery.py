"""Authority-to-delivery regressions; no historical media or Scene is executed."""
import copy
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.library.compatibility import validate_compatibility
from scripts.library.gallery import catalog_bytes, iter_gallery
from scripts.library.generated import replace_generated, check_generated
from scripts.library.publications import validate_publications, probe_video
from scripts.library.registries import validate_registries
from scripts.library.repository import Repository
from scripts.library.scaffold import scaffold
from scripts.library.site import build_site, site_outputs, validate_links
from scripts.library.storage import encoded, file_hash, load_records, safe_path
from scripts.library.topics import validate


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        for name in ['data', 'schemas', 'site']:
            shutil.copytree(ROOT / name, self.root / name)
        (self.root / 'assets').mkdir()
        for name in ['catalog.json', 'index.html']:
            shutil.copyfile(ROOT / 'assets' / name, self.root / 'assets' / name)
        self.repo = Repository.open(self.root)

    def publication(self):
        topic = self.repo.topics[0]
        folder = self.root / scaffold(self.root, topic, write=True)
        (folder / 'scene.py').write_text('class Lesson(Scene):\n    pass\n')
        (folder / 'final.mp4').write_bytes(b'media packaging fixture')
        (folder / 'review.md').write_text('Fixture review evidence, not an actual teaching-video review.')
        source = (folder / 'scene.py').relative_to(self.root).as_posix()
        final = (folder / 'final.mp4').relative_to(self.root).as_posix()
        review = (folder / 'review.md').relative_to(self.root).as_posix()
        pub = json.loads((folder / 'publication.json').read_text())
        inputs = {source: file_hash(folder / 'scene.py'), final: file_hash(folder / 'final.mp4')}
        pub.update(status='published', scenes=[{'source': source, 'class': 'Lesson'}],
                   artifacts=[{'role': 'final', 'path': final, 'sha256': inputs[final]}],
                   checks=dict.fromkeys(['math', 'render', 'visual', 'media'], 'pass'),
                   rights={'status': 'owner', 'source': 'test fixture'}, review_evidence=review,
                   published_at='2026-12-04T12:00:00Z', evidence={gate: {'path': review,
                       'sha256': file_hash(folder / 'review.md'), 'inputs': inputs, 'method': 'fixture assertion'}
                       for gate in ['math', 'render', 'visual', 'media']})
        (folder / 'publication.json').write_bytes(encoded(pub))
        return folder, pub

    def test_full_authority_and_frozen_gallery_are_identical(self):
        self.assertEqual([], self.repo.check())
        self.assertEqual((ROOT / 'assets/catalog.json').read_bytes(), catalog_bytes(self.root, self.repo.topics))
        self.assertEqual(534, len(list(iter_gallery(json.loads(catalog_bytes(self.root, self.repo.topics))))))

    def test_missing_and_nonreciprocal_registry_associations(self):
        topic = next(t for t in self.repo.topics if t['scene_ids'])
        scenes = copy.deepcopy(self.repo.scenes)
        next(s for s in scenes if s['id'] == topic['scene_ids'][0])['topic_ids'] = []
        self.assertTrue(any('nonreciprocal scene' in e for e in validate_registries(self.root, self.repo.topics, scenes, self.repo.artifacts)))
        topic['artifact_ids'].append('ART-MISSING')
        self.assertTrue(any('unknown artifact' in e for e in validate_registries(self.root, self.repo.topics, self.repo.scenes, self.repo.artifacts)))

    def test_duplicate_registry_identity_is_rejected(self):
        scene = copy.deepcopy(self.repo.scenes[0]); scene['id'] = 'SCN-ANOTHER'
        self.assertTrue(any('duplicate scene identity' in e for e in validate_registries(self.root, self.repo.topics, self.repo.scenes + [scene], self.repo.artifacts)))

    def test_long_acyclic_dependency_graph_does_not_recurse(self):
        prototype = copy.deepcopy(self.repo.topics[0]); prototype['legacy_ids'] = []
        rows = []
        for i in range(1200):
            row = copy.deepcopy(prototype);row['id'] = f'TOPIC-{i}'
            row['prerequisite_ids'] = [f'TOPIC-{i-1}'] if i else []
            row['successor_ids'] = [f'TOPIC-{i+1}'] if i < 1199 else []
            rows.append(row)
        self.assertEqual([], validate(self.root, rows, check_views=False))

    def test_duplicate_json_keys_cannot_hide_records(self):
        folder = self.root / 'duplicate';folder.mkdir()
        (folder / 'x.jsonl').write_text('{"id":"A","id":"B"}\n')
        with self.assertRaisesRegex(ValueError, 'duplicate JSON key'):
            load_records(folder)

    def test_generated_replacement_removes_only_owned_obsolete_files(self):
        target = self.root / 'generated'
        replace_generated(target, {'old.csv': b'old'})
        replace_generated(target, {'new.csv': b'new'})
        self.assertFalse((target / 'old.csv').exists())
        self.assertEqual([], check_generated(target, {'new.csv': b'new'}))
        (target / 'user.txt').write_text('keep')
        with self.assertRaisesRegex(ValueError, 'unowned files'):
            replace_generated(target, {'other.csv': b'new'})
        self.assertTrue((target / 'user.txt').is_file())
        self.assertTrue((target / 'new.csv').is_file())

    def test_generated_failure_rolls_back_previous_output(self):
        target = self.root / 'generated';replace_generated(target, {'file.txt': b'original'})
        import os
        original_replace = os.replace
        def fail_stage(source, destination):
            if '.build-' in str(source):
                raise OSError('injected failed install')
            return original_replace(source, destination)
        with patch('scripts.library.generated.os.replace', side_effect=fail_stage):
            with self.assertRaises(OSError):replace_generated(target, {'file.txt': b'changed'})
        self.assertEqual(b'original', (target / 'file.txt').read_bytes())

    def test_unicode_scene_uses_legacy_render_entrypoint(self):
        from tools.build_video import validate_scene
        source = self.root / 'unicode_scene.py'
        source.write_text('class 中文场景:\n    pass\n')
        validate_scene(source, '中文场景')

    def test_repeated_v2_migration_is_rejected(self):
        from scripts.library.migrate_v2 import migrate
        with self.assertRaisesRegex(ValueError, 'refusing mixed/repeated'):
            migrate(self.root, write=True)

    def test_draft_scaffold_has_no_invented_scene_or_video(self):
        relative = scaffold(self.root, self.repo.topics[0], write=True)
        folder = self.root / relative
        self.assertEqual({'publication.json', 'input.json', 'math-spec.json', 'storyboard.md', 'review.md'}, {p.name for p in folder.iterdir()})
        self.assertEqual([], validate_publications(self.root, self.repo.topics))

    def test_bound_evidence_becomes_stale_after_source_change(self):
        folder, pub = self.publication()
        with patch('scripts.library.publications.probe_video', return_value={}):
            self.assertEqual([], validate_publications(self.root, self.repo.topics))
            (folder / 'scene.py').write_text('class Lesson(Scene):\n    pass # modified\n')
            self.assertTrue(any('stale or incomplete evidence' in e for e in validate_publications(self.root, self.repo.topics)))

    def test_pass_without_evidence_and_unknown_rights_are_rejected(self):
        folder, pub = self.publication()
        pub['evidence'] = {}; (folder / 'publication.json').write_bytes(encoded(pub))
        self.assertTrue(any('bound evidence' in e for e in validate_publications(self.root, self.repo.topics)))
        pub['rights']['status'] = 'unknown';(folder / 'publication.json').write_bytes(encoded(pub))
        self.assertTrue(any('declared rights' in e for e in validate_publications(self.root, self.repo.topics)))

    def test_published_fixture_is_packaged_without_changing_legacy_rows(self):
        folder, pub = self.publication()
        with patch('scripts.library.publications.probe_video', return_value={}):
            result = build_site(self.repo, self.root / '_site')
        self.assertEqual(1, result['published_variants'])
        self.assertEqual((folder / 'final.mp4').read_bytes(), (self.root / '_site' / pub['artifacts'][0]['path']).read_bytes())
        old = {r['id']: r for r in iter_gallery(json.loads((ROOT / 'assets/catalog.json').read_bytes()))}
        new = {r['id']: r for r in iter_gallery(json.loads((self.root / '_site/catalog.json').read_bytes()))}
        self.assertEqual(old, {key: new[key] for key in old})
        self.assertEqual(535, len(new))

    def test_static_build_links_and_counts_are_complete(self):
        first = site_outputs(self.repo);second = site_outputs(self.repo)
        self.assertEqual(first, second)
        self.assertEqual([], validate_links(first))
        self.assertEqual(len(self.repo.topics), sum(name.startswith('topics/') for name in first))
        self.assertEqual(0, json.loads(first['library/summary.json'])['published_variants'])
        result = build_site(self.repo, self.root / '_site')
        self.assertEqual(len(self.repo.topics) + 7, result['files'])

    def test_build_refuses_source_directory_and_unowned_output(self):
        with self.assertRaises(ValueError):build_site(self.repo, self.root / 'data')
        out = self.root / '_site';out.mkdir();(out / 'user.txt').write_text('keep')
        with self.assertRaisesRegex(ValueError, 'unowned directory'):build_site(self.repo, out)
        self.assertEqual('keep', (out / 'user.txt').read_text())

    def test_untrusted_description_is_escaped(self):
        self.repo.topics[0]['description'] = '<script>alert("oops")</script>'
        outputs = site_outputs(self.repo)
        page = outputs[f'topics/{self.repo.topics[0]["id"]}/index.html'].decode()
        self.assertNotIn('<script>alert', page)
        self.assertIn('&lt;script&gt;', page)

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'optional media tools unavailable')
    def test_real_ffprobe_rejects_fake_media_and_accepts_vertical_fixture(self):
        fake = self.root / 'fake.mp4';fake.write_bytes(b'not a video')
        with self.assertRaises(ValueError):probe_video(fake)
        sample = self.root / 'sample.mp4'
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=c=black:s=18x32:d=0.2', '-c:v', 'mpeg4', str(sample)], check=True)
        self.assertEqual(18, probe_video(sample)['streams'][0]['width'])

if __name__ == '__main__':unittest.main()
