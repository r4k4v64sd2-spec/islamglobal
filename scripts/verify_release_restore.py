"""Verify an exact CI artifact and rehearse a disposable local restore.
Never deploys, contacts a provider, or touches the user's live data.
Usage: python scripts/verify_release_restore.py ZIP EXPECTED_REVISION EXPECTED_SHA256
"""
import hashlib, io, json, re, sys, tarfile, tempfile, zipfile
from pathlib import Path, PurePosixPath

MAX_MEMBER=64*1024*1024
MAX_TOTAL=512*1024*1024
EXPECTED={'revision.txt','SHA256SUMS','files.txt','islamglobal-site.tar.gz'}
def require(condition,message):
    if not condition:
        raise ValueError(message)
def sha(data):
    return hashlib.sha256(data).hexdigest()
def normalize(name):
    p=PurePosixPath(name)
    require(not p.is_absolute() and '..' not in p.parts and '\\' not in name and ':' not in name,'unsafe path')
    return str(p)
def verify(archive,revision,digest):
    require(re.fullmatch(r'[a-f0-9]{40}|[a-f0-9]{64}',revision) is not None,'invalid expected revision')
    require(re.fullmatch(r'[a-f0-9]{64}',digest) is not None,'invalid expected digest')
    archive=Path(archive)
    require(archive.stat().st_size<=MAX_TOTAL,'archive too large')
    require(sha(archive.read_bytes())==digest,'outer SHA mismatch')
    with zipfile.ZipFile(archive) as z:
        require(len(z.infolist())==len(EXPECTED) and set(z.namelist())==EXPECTED,'unexpected ZIP members')
        require(all(i.file_size<=MAX_TOTAL for i in z.infolist()),'oversized ZIP member')
        require(sum(i.file_size for i in z.infolist())<=MAX_TOTAL,'oversized ZIP')
        require(z.testzip() is None,'bad CRC')
        require(z.read('revision.txt').decode().strip()==revision,'revision mismatch')
        raw=z.read('islamglobal-site.tar.gz')
        require(z.read('SHA256SUMS').decode().split()==[sha(raw),'islamglobal-site.tar.gz'],'inner SHA mismatch')
        listing=z.read('files.txt').decode().splitlines()
        expected={normalize(x) for x in listing}
        require(len(expected)==len(listing),'duplicate manifest entry')
    with tempfile.TemporaryDirectory(prefix='ig-restore-') as root:
        dest=Path(root)/'restored';dest.mkdir()
        seen=set(); contents={}; total=0
        with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
            for m in t:
                name=normalize(m.name)
                require(name not in seen,'duplicate tar member')
                seen.add(name)
                require(m.isdir() or m.isfile(),'unsupported tar member')
                target=dest.joinpath(*PurePosixPath(name).parts)
                if m.isdir():
                    target.mkdir(parents=True,exist_ok=True)
                else:
                    require(0<=m.size<=MAX_MEMBER,'oversized member')
                    total+=m.size
                    require(total<=MAX_TOTAL,'oversized tar contents')
                    target.parent.mkdir(parents=True,exist_ok=True)
                    with t.extractfile(m) as f:b=f.read()
                    require(len(b)==m.size,'incomplete member')
                    target.write_bytes(b);contents[name]=sha(b)
        require(seen==expected,'file manifest differs')
        def inventory():
            return {str(p.relative_to(dest)):sha(p.read_bytes()) for p in dest.rglob('*') if p.is_file()}
        require(inventory()==contents,'restored bytes differ')
        require('index.html' in contents,'missing index')
        index=dest/'index.html'; original=contents['index.html']; index.write_bytes(b'LOCAL_REHEARSAL_FAULT')
        require(sha(index.read_bytes())!=original,'fault injection not different')
        with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
            m=next(x for x in t if normalize(x.name)=='index.html')
            with t.extractfile(m) as f:index.write_bytes(f.read())
        require(inventory()==contents,'fault restore mismatch')
        return {'revision':revision,'outer_sha256':digest,'inner_sha256':sha(raw),'tar_members':len(seen),'restored_files':len(contents),'fault_injection_restored':True,'production_changed':False}
if __name__=='__main__':
    if len(sys.argv)!=4:
        raise SystemExit(__doc__)
    try:print(json.dumps(verify(*sys.argv[1:]),indent=2))
    except (ValueError,OSError,zipfile.BadZipFile,tarfile.TarError) as e:
        raise SystemExit('FAILED: '+str(e))
