import copy,tempfile,unittest
from pathlib import Path
from release_provenance import inventory,make_receipt,verify_tree,prove,verify_proof,read_json
REV='a'*64
class ProvenanceTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        for name,body in [('a','one'),('b','two'),('c','three')]: (self.root/name).write_text(body)
        rows=inventory(self.root);self.manifest={'receipt':make_receipt(rows,REV,'holding-preparation'),'files':rows}
        self.digest=self.manifest['receipt']['commitment_sha256']
    def tearDown(self):self.tmp.cleanup()
    def test_whole_tree(self):
        self.assertEqual(verify_tree(self.root,self.manifest,self.digest),3)
    def test_prove_every_leaf(self):
        for row in self.manifest['files']:
            self.assertEqual(verify_proof(prove(self.manifest,row['path']),self.root/row['path'],self.digest),row['path'])
    def test_tamper_bytes(self):
        proof=prove(self.manifest,'b');(self.root/'b').write_text('changed')
        with self.assertRaises(ValueError):verify_tree(self.root,self.manifest,self.digest)
        with self.assertRaises(ValueError):verify_proof(proof,self.root/'b',self.digest)
    def test_file_set_change(self):
        (self.root/'new').write_text('new')
        with self.assertRaises(ValueError):verify_tree(self.root,self.manifest,self.digest)
    def test_wrong_revision_or_scope(self):
        for rev,scope in [('b'*64,'holding-preparation'),(REV,'assembled-review')]:
            self.assertNotEqual(make_receipt(self.manifest['files'],rev,scope)['commitment_sha256'],self.digest)
    def test_tamper_receipt(self):
        p=prove(self.manifest,'c');p['receipt']['anchor_status']='ANCHORED'
        with self.assertRaises(ValueError):verify_proof(p,self.root/'c',self.digest)
    def test_wrong_digest(self):
        with self.assertRaises(ValueError):verify_proof(prove(self.manifest,'c'),self.root/'c','0'*64)
    def test_tamper_odd_sibling(self):
        p=prove(self.manifest,'c');p['siblings'][0]='0'*64
        with self.assertRaises(ValueError):verify_proof(p,self.root/'c',self.digest)
    def test_tamper_index_or_depth(self):
        for key,value in [('index',0),('siblings',[])]:
            p=prove(self.manifest,'b');p[key]=value
            with self.assertRaises(ValueError):verify_proof(p,self.root/'b',self.digest)
    def test_symlink(self):
        (self.root/'link').symlink_to(self.root/'a')
        with self.assertRaises(ValueError):inventory(self.root)
    def test_duplicates(self):
        with self.assertRaises(ValueError):make_receipt(self.manifest['files']+[self.manifest['files'][0]],REV,'holding-preparation')
    def test_duplicate_json_key(self):
        p=self.root/'bad.json';p.write_text('{"a":1,"a":2}')
        with self.assertRaises(ValueError):read_json(p)
if __name__=='__main__':unittest.main()
