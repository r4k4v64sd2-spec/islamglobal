import unittest,hashlib
from align import compare,classification,rows,FIELDS
class Test(unittest.TestCase):
    def setUp(self):
        self.a={'1':{k:'أ ب' for k in FIELDS}}
        self.b={'1':{k+'_ar':'أ ب' for k in FIELDS}}
    def test_exact(self):
        r=compare(self.a,self.b);self.assertEqual(r['all_six_fields_exact_records'],1);self.assertFalse(r['publishable'])
    def test_different(self):
        self.b['1']['hadith_text_ar']='أ';r=compare(self.a,self.b);self.assertEqual(r['different_records'],1);self.assertEqual(r['findings'][0]['fields']['hadith_text']['type'],'text_difference')
    def test_missing(self):
        r=compare({},self.b);self.assertEqual(r['missing_arabic_ids'],['1']);self.assertEqual(r['all_six_fields_exact_records'],0)
    def test_grade(self):
        self.b['1']['grade_ar']='ب';r=compare(self.a,self.b);self.assertIn('grade',r['findings'][0]['fields'])
    def test_reference(self):
        self.b['1']['takhrij_ar']='ب';r=compare(self.a,self.b);self.assertIn('takhrij',r['findings'][0]['fields'])
    def test_whitespace(self):
        self.b['1']['title_ar']='أ  ب';r=compare(self.a,self.b);self.assertEqual(r['format_only_different_records'],1);self.assertEqual(r['different_records'],1)
    def test_unicode(self):self.assertEqual(classification('é','e\u0301'),'unicode_nfc_only')
    def test_real_diff(self):self.assertEqual(classification('أ','ا'),'text_difference')
    def test_no_text_output(self):
        self.b['1']['title_ar']='secret';r=compare(self.a,self.b);self.assertNotIn('secret',str(r))
    def test_hash(self):self.assertRaises(ValueError,rows,b'raw',{'sha256':'0'*64,'rows':1})
    def test_duplicate(self):
        b=b'notice\nid,title\n1,x\n1,y\n';self.assertRaises(ValueError,rows,b,{'sha256':hashlib.sha256(b).hexdigest(),'rows':2})
    def test_count(self):
        b=b'notice\nid,title\n1,x\n';self.assertRaises(ValueError,rows,b,{'sha256':hashlib.sha256(b).hexdigest(),'rows':2})
if __name__=='__main__':unittest.main()
