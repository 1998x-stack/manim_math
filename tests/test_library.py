"""Regression coverage for authority, legacy contracts and false publication claims."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from scripts.library.model import encoded,load_topics,validate,validate_compatibility,validate_publications,variant_dir,views,safe_path

class LibraryTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.addCleanup(self.temp.cleanup);self.root=Path(self.temp.name)
        shutil.copytree(ROOT/'schemas',self.root/'schemas')
        (self.root/'data/topics').mkdir(parents=True)
        (self.root/'data/views').mkdir()
        (self.root/'data/scenes').mkdir()
        (self.root/'data/artifacts').mkdir()
        (self.root/'data/taxonomy.json').write_bytes((ROOT/'data/taxonomy.json').read_bytes())
        self.topic=copy.deepcopy(load_topics(ROOT)[0]);self.topic['legacy_ids']=[];self.topic['legacy_paths']=[]
        self.topic['prerequisite_ids']=[];self.topic['successor_ids']=[]
    def test_real_library_and_frozen_legacy_contract(self):
        topics=load_topics(ROOT)
        self.assertEqual([],validate(ROOT,topics)+validate_compatibility(ROOT,topics)+validate_publications(ROOT,topics))
        report=json.loads((ROOT/'data/import-report.json').read_text())
        self.assertEqual(report['topic_count'],len(topics))
        self.assertEqual(report['legacy_gallery_count'],sum(len(t['legacy_ids']) for t in topics))
    def test_malformed_record_reports_validation_error(self):
        self.assertTrue(validate(self.root,[{}],False))
        self.assertTrue(validate(self.root,[[]],False))
    def test_duplicate_ids_and_dangling_edges_rejected(self):
        rows=[self.topic,copy.deepcopy(self.topic)];rows[0]['prerequisite_ids']=['MISSING']
        errors=validate(self.root,rows,False)
        self.assertTrue(any('duplicate topic' in e for e in errors));self.assertTrue(any('invalid dependency' in e for e in errors))
    def test_reciprocal_cycle_is_rejected(self):
        a=copy.deepcopy(self.topic);b=copy.deepcopy(a);b['id']='SECOND'
        a['prerequisite_ids']=a['successor_ids']=['SECOND'];b['prerequisite_ids']=b['successor_ids']=[a['id']]
        self.assertTrue(any('cycle' in e for e in validate(self.root,[a,b],False)))
    def test_paths_and_symlink_escape_rejected(self):
        for name in ['/tmp/x','../x','x/../../a','x\\a']:
            with self.assertRaises(ValueError):safe_path(self.root,name)
        (self.root/'escape').symlink_to(self.root.parent,target_is_directory=True)
        with self.assertRaises(ValueError):safe_path(self.root,'escape/out')
    def test_views_are_deterministic_and_drift_detected(self):
        rows=[self.topic]
        for name,raw in views(rows).items():
            path=self.root/'data/views'/name;path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(raw)
        self.assertEqual([],validate(self.root,rows))
        next((self.root/'data/views').rglob('*.csv')).write_text('edited')
        self.assertTrue(any('view drift' in e for e in validate(self.root,rows)))
    def scaffold(self):
        (self.root/'data/topics/test.jsonl').write_text(json.dumps(self.topic)+'\n')
        command=[sys.executable,str(ROOT/'tools/library.py'),'--root',str(self.root),'scaffold',self.topic['id'],'--write']
        subprocess.run(command,check=True,capture_output=True)
        return command,self.root/variant_dir(self.topic)/'publication.json'
    def test_scaffold_rejects_symlink_escape(self):
        (self.root/"videos").symlink_to(self.root.parent,target_is_directory=True)
        with self.assertRaises(subprocess.CalledProcessError):self.scaffold()
    def test_scaffold_does_not_overwrite_and_draft_is_not_published(self):
        command,path=self.scaffold();before=path.read_bytes()
        self.assertNotEqual(0,subprocess.run(command,capture_output=True).returncode)
        self.assertEqual(before,path.read_bytes());self.assertEqual([],validate_publications(self.root,[self.topic]))
        pub=json.loads(before);pub['status']='published';path.write_bytes(encoded(pub))
        self.assertTrue(validate_publications(self.root,[self.topic]))
    def test_published_requires_hash_and_review_evidence(self):
        _,path=self.scaffold();pub=json.loads(path.read_text());folder=path.parent
        source=folder/'scene.py';source.write_text('class Lesson(Scene):\n    pass\n')
        video=folder/'final.mp4';video.write_bytes(b'test fixture, not a rendered video')
        pub.update(status='published',scenes=[{'source':source.relative_to(self.root).as_posix(),'class':'Lesson'}],artifacts=[{'role':'final','path':video.relative_to(self.root).as_posix(),'sha256':'0'*64}],checks=dict.fromkeys(['math','render','visual','media'],'pass'),published_at='2026-12-04T00:00:00Z')
        path.write_bytes(encoded(pub));self.assertTrue(any('hash mismatch' in e for e in validate_publications(self.root,[self.topic])))
        pub['artifacts'][0]['sha256']=hashlib.sha256(video.read_bytes()).hexdigest();path.write_bytes(encoded(pub))
        self.assertTrue(any('review evidence' in e for e in validate_publications(self.root,[self.topic])))
    def test_import_refuses_existing_canonical_records(self):
        command=[sys.executable,str(ROOT/'scripts/library/import_legacy.py'),'--root',str(ROOT),'--notes-root',str(ROOT),'--notes-ref','HEAD']
        result=subprocess.run(command,capture_output=True,text=True)
        self.assertNotEqual(0,result.returncode);self.assertIn('refusing reimport',result.stderr)
if __name__=='__main__':unittest.main()
