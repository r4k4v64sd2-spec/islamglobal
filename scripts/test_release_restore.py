import hashlib, io, tarfile, tempfile, unittest, zipfile
from pathlib import Path
from verify_release_restore import verify
R='a'*40
def make(path,kind='ok'):
    mem=io.BytesIO()
    with tarfile.open(fileobj=mem,mode='w:gz') as t:
        for name,body in [('index.html',b'index'),('style.css',b'body{}')]:
            m=tarfile.TarInfo(name);m.size=len(body);t.addfile(m,io.BytesIO(body))
        if kind in ('traversal','duplicate','symlink'):
            m=tarfile.TarInfo({'traversal':'../bad','duplicate':'index.html','symlink':'symlink'}[kind])
            if kind=='symlink':m.type=tarfile.SYMTYPE;m.linkname='index.html';t.addfile(m)
            else:m.size=1;t.addfile(m,io.BytesIO(b'x'))
    tar=mem.getvalue()
    with zipfile.ZipFile(path,'w') as z:
        z.writestr('revision.txt',R+'\n')
        z.writestr('SHA256SUMS',hashlib.sha256(tar).hexdigest()+'  islamglobal-site.tar.gz\n')
        z.writestr('files.txt','index.html\nstyle.css\n'+('bad.txt\n' if kind=='manifest' else ''))
        z.writestr('islamglobal-site.tar.gz',tar)
    return hashlib.sha256(path.read_bytes()).hexdigest()
class Restore(unittest.TestCase):
 def test_valid_and_negative(self):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)/'artifact.zip';d=make(p)
        a=verify(p,R,d);self.assertEqual(a['restored_files'],2);self.assertTrue(a['fault_injection_restored']);self.assertFalse(a['production_changed'])
        for rev,digest in [('b'*40,d),(R,'0'*64)]:
            with self.assertRaises(ValueError):verify(p,rev,digest)
        for kind in ('traversal','duplicate','symlink','manifest'):
            with self.subTest(kind=kind):
                with self.assertRaises(ValueError):verify(p,R,make(p,kind))
if __name__=='__main__':unittest.main()
