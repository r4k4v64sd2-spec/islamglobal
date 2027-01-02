import hashlib, importlib.util, pathlib, stat, tempfile, unittest, warnings, zipfile
p=pathlib.Path(__file__).with_name('verify-native-review-artifact.py')
s=importlib.util.spec_from_file_location('verify',p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def sha(x):return hashlib.sha256(x).hexdigest()
class TestVerifier(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.file=pathlib.Path(self.tmp.name)/'review.zip'
    def tearDown(self): self.tmp.cleanup()
    def make(self,platform='android',payload=b'test synthetic package',manifest=None,extras=(),prefix=''):
        name=m.PAYLOADS[platform]
        with zipfile.ZipFile(self.file,'w') as z:
            z.writestr(prefix+name,payload)
            if manifest is not False: z.writestr(prefix+'SHA256SUMS',manifest if manifest is not None else sha(payload)+'  '+name+'\n')
            for k,v in extras:
                with warnings.catch_warnings():
                    warnings.simplefilter('ignore',UserWarning);z.writestr(k,v)
        return sha(self.file.read_bytes())
    def test_each_platform_and_review_only(self):
        for p in m.PAYLOADS:
            with self.subTest(p=p):
                out=m.verify(self.file,self.make(p),p)
                self.assertFalse(out['release_authorized']);self.assertEqual(out['physical'],'not_tested')
    def test_prefix_and_bom(self):
        d=self.make(manifest='\ufeff'+sha(b'test synthetic package')+'  ./'+m.PAYLOADS['android']+'\r\n',prefix='build/')
        self.assertEqual(m.verify(self.file,'sha256:'+d,'android')['payload'],'build/'+m.PAYLOADS['android'])
    def test_wrong_external_digest(self):
        self.make()
        with self.assertRaisesRegex(ValueError,'outer artifact'):m.verify(self.file,'0'*64,'android')
    def test_wrong_inner_digest(self):
        d=self.make(manifest='0'*64+'  '+m.PAYLOADS['android']+'\n')
        with self.assertRaisesRegex(ValueError,'inner payload'):m.verify(self.file,d,'android')
    def test_wrong_platform(self):
        d=self.make()
        with self.assertRaises(ValueError):m.verify(self.file,d,'ios')
    def test_manifest_missing(self):
        d=self.make(manifest=False)
        with self.assertRaises(ValueError):m.verify(self.file,d,'android')
    def test_manifest_extra_line(self):
        d=self.make(manifest=sha(b'test synthetic package')+'  '+m.PAYLOADS['android']+'\n'+'0'*64+'  other\n')
        with self.assertRaises(ValueError):m.verify(self.file,d,'android')
    def test_path_traversal(self):
        for p in ['../evil','/absolute','nested/../../ev','C:/evil','a\\evil','./evil','a//b']:
            with self.subTest(p=p):
                d=self.make(extras=[(p,b'evil')])
                with self.assertRaises(ValueError):m.verify(self.file,d,'android')
    def test_duplicate(self):
        for p in [m.PAYLOADS['android'],m.PAYLOADS['android'].upper(),'sub/'+m.PAYLOADS['android']]:
            d=self.make(extras=[(p,b'duplicate')])
            with self.assertRaises(ValueError):m.verify(self.file,d,'android')
    def test_symlink(self):
        z=zipfile.ZipInfo('link');z.create_system=3;z.external_attr=(stat.S_IFLNK|0o777)<<16
        d=self.make(extras=[(z,b'../../evil')])
        with self.assertRaises(ValueError):m.verify(self.file,d,'android')
    def test_no_external_digest(self):
        self.make()
        with self.assertRaises(ValueError):m.verify(self.file,'','android')
    def test_nested_payload_is_opaque(self):
        d=self.make('ios',payload=b'arbitrary synthetic bytes')
        self.assertEqual(m.verify(self.file,d,'ios')['payload_bytes'],25)
    def test_nul_filename_truncation(self):
        self.make(extras=[('safeXignored',b'x')])
        self.file.write_bytes(self.file.read_bytes().replace(b'safeXignored',b'safe\0ignored'))
        with self.assertRaisesRegex(ValueError,'ambiguous original'):m.verify(self.file,sha(self.file.read_bytes()),'android')
    def test_file_directory_collision(self):
        for items in [[('folder',b'x'),('folder/inner',b'y')],[('FOLDER/inner',b'x'),('folder',b'y')]]:
            d=self.make(extras=items)
            with self.assertRaisesRegex(ValueError,'file-directory'):m.verify(self.file,d,'android')
    def test_manifest_ambiguity_casefold(self):
        d=self.make(extras=[('other/sha256sums',b'fake')])
        with self.assertRaisesRegex(ValueError,'exactly one'):m.verify(self.file,d,'android')
    def test_payload_ambiguity_casefold(self):
        d=self.make(extras=[('other/'+m.PAYLOADS['android'].upper(),b'fake')])
        with self.assertRaisesRegex(ValueError,'duplicate payload'):m.verify(self.file,d,'android')
    def test_non_zip_prefix(self):
        self.make()
        self.file.write_bytes(b'MZFAKE'+self.file.read_bytes())
        with self.assertRaisesRegex(ValueError,'plain ZIP'):m.verify(self.file,sha(self.file.read_bytes()),'android')
    def test_windows_aliases(self):
        for p in ['note.txt.','note.txt ', ' AUX.txt','NUL.data','COM1.exe','LPT9', 'x?y.txt']:
            d=self.make(extras=[(p,b'x')])
            with self.assertRaisesRegex(ValueError,'nonportable'):m.verify(self.file,d,'android')
    def test_unicode_canonical_duplicate(self):
        d=self.make(extras=[('é.txt',b'x'),('e\u0301.txt',b'y')])
        with self.assertRaisesRegex(ValueError,'duplicate'):m.verify(self.file,d,'android')
    def test_regular_directory_mode_mismatch(self):
        z=zipfile.ZipInfo('folder/');z.create_system=3;z.external_attr=(stat.S_IFREG|0o644)<<16
        d=self.make(extras=[(z,b'')])
        with self.assertRaisesRegex(ValueError,'directory mode'):m.verify(self.file,d,'android')
if __name__=='__main__':unittest.main()
