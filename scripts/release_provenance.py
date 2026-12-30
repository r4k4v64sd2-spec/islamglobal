"""Offline SHA-256/Merkle release commitment; no blockchain submission or approval."""
import argparse, hashlib, json, re, stat
from pathlib import Path, PurePosixPath

SCHEMA = 'ISLAMGLOBAL-release-merkle-sha256-v1'
REV = re.compile(r'(?:[0-9a-f]{40}|[0-9a-f]{64})\Z')
HEX = re.compile(r'[0-9a-f]{64}\Z')
SCOPES = {'holding-preparation', 'assembled-review', 'work-archive-evidence'}
def check(ok, msg):
    if not ok: raise ValueError(msg)
def canonical(obj):
    # Schema-specific canonical JSON (UTF-8, sorted keys, compact separators, no floats).
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode('utf-8')
def sha(b): return hashlib.sha256(b).digest()
def leaf(row): return sha(b'\x00'+canonical(row))
def pair(a,b): return sha(b'\x01'+a+b)
def safe_path(s):
    check(isinstance(s,str) and s and not any(ord(x)<32 or ord(x)==127 or x in '\\:' for x in s), 'unsafe path')
    p=PurePosixPath(s)
    check(not p.is_absolute() and '..' not in p.parts and str(p)==s and s!='.', 'unsafe path')
    return s
def inventory(root):
    root=Path(root)
    check(root.is_dir() and not root.is_symlink(), 'invalid root')
    rows=[]
    for p in sorted(root.rglob('*')):
        check(not p.is_symlink(), 'symlink')
        mode=p.lstat().st_mode
        if stat.S_ISDIR(mode): continue
        check(stat.S_ISREG(mode), 'non-regular file')
        path=safe_path(p.relative_to(root).as_posix())
        h=hashlib.sha256(); size=0
        with p.open('rb') as f:
            for chunk in iter(lambda:f.read(65536),b''):
                h.update(chunk);size+=len(chunk)
        rows.append({'path':path,'bytes':size,'sha256':h.hexdigest()})
    return sorted(rows,key=lambda row:row['path'])
def validate_rows(rows):
    check(isinstance(rows,list) and rows, 'empty manifest')
    paths=[]
    for r in rows:
        check(isinstance(r,dict) and set(r)=={'path','bytes','sha256'}, 'invalid row')
        paths.append(safe_path(r['path']))
        check(type(r['bytes']) is int and r['bytes']>=0 and isinstance(r['sha256'],str) and HEX.fullmatch(r['sha256']), 'invalid size/hash')
    check(paths==sorted(set(paths)), 'duplicates or noncanonical paths')
def level_up(nodes): return [pair(nodes[i],nodes[min(i+1,len(nodes)-1)]) for i in range(0,len(nodes),2)]
def root_hash(rows):
    validate_rows(rows); nodes=list(map(leaf,rows))
    while len(nodes)>1:nodes=level_up(nodes)
    return nodes[0].hex()
def make_receipt(rows,revision,scope):
    check(isinstance(revision,str) and REV.fullmatch(revision), 'invalid revision')
    check(scope in SCOPES,'invalid scope')
    core={'schema':SCHEMA,'revision':revision,'scope':scope,'file_count':len(rows),
          'manifest_sha256':sha(canonical(rows)).hex(),'merkle_root':root_hash(rows)}
    return {'commitment':core,'commitment_sha256':sha(b'\x02'+canonical(core)).hex(),
            'anchor_status':'NOT_ANCHORED'}
def validate_receipt(receipt):
    check(isinstance(receipt,dict) and set(receipt)=={'commitment','commitment_sha256','anchor_status'}, 'invalid receipt')
    c=receipt['commitment'];check(isinstance(c,dict) and set(c)=={'schema','revision','scope','file_count','manifest_sha256','merkle_root'},'invalid core')
    check(c['schema']==SCHEMA and isinstance(c['revision'],str) and REV.fullmatch(c['revision']) and c['scope'] in SCOPES, 'invalid commitment metadata')
    check(type(c['file_count']) is int and c['file_count']>0,'invalid file count')
    check(all(isinstance(c[k],str) and HEX.fullmatch(c[k]) for k in ('manifest_sha256','merkle_root')), 'invalid hashes')
    check(receipt['anchor_status']=='NOT_ANCHORED','unsupported anchor claim')
    check(receipt['commitment_sha256']==sha(b'\x02'+canonical(c)).hex(),'commitment hash mismatch')
    return c
def verify_tree(root,manifest,expected):
    check(isinstance(expected,str) and HEX.fullmatch(expected), 'independently trusted commitment digest required')
    check(isinstance(manifest,dict) and set(manifest)=={'receipt','files'},'invalid manifest')
    receipt=manifest['receipt']; c=validate_receipt(receipt)
    check(receipt['commitment_sha256']==expected,'trusted commitment mismatch')
    rows=inventory(root)
    check(rows==manifest['files'],'file set or content mismatch')
    check(receipt==make_receipt(rows,c['revision'],c['scope']),'manifest commitment mismatch')
    return len(rows)
def prove(manifest,path):
    receipt=manifest['receipt'];c=validate_receipt(receipt); rows=manifest['files']
    check(receipt==make_receipt(rows,c['revision'],c['scope']),'manifest commitment mismatch')
    path=safe_path(path);matches=[i for i,r in enumerate(rows) if r['path']==path]
    check(len(matches)==1,'file not present')
    index=matches[0];i=index; nodes=list(map(leaf,rows)); siblings=[]
    while len(nodes)>1:
        sibling=min(i+1,len(nodes)-1) if i%2==0 else i-1
        siblings.append(nodes[sibling].hex()); nodes=level_up(nodes);i//=2
    return {'receipt':receipt,'row':rows[index],'index':index,'siblings':siblings}
def verify_proof(proof, file, expected):
    check(isinstance(expected,str) and HEX.fullmatch(expected),'trusted commitment digest required')
    check(isinstance(proof,dict) and set(proof)=={'receipt','row','index','siblings'},'invalid proof')
    receipt=proof['receipt']; c=validate_receipt(receipt)
    check(receipt['commitment_sha256']==expected,'trusted commitment mismatch')
    row=proof['row'];validate_rows([row])
    p=Path(file);check(p.is_file() and not p.is_symlink(),'invalid proof file')
    with p.open('rb') as f: h=hashlib.file_digest(f,'sha256').hexdigest()
    check(p.stat().st_size==row['bytes'] and h==row['sha256'],'file content mismatch')
    i=proof['index']; n=c['file_count'];check(type(i) is int and 0<=i<n,'invalid leaf index')
    nodes=proof['siblings'];check(isinstance(nodes,list),'invalid sibling path')
    current=leaf(row); depth=0
    for s in nodes:
        check(n>1 and isinstance(s,str) and HEX.fullmatch(s),'invalid sibling hash/depth')
        b=bytes.fromhex(s)
        if i%2==0 and i+1==n: check(b==current,'odd final leaf must duplicate itself')
        current=pair(b,current) if i%2 else pair(current,b)
        i//=2;n=(n+1)//2;depth+=1
    check(n==1 and i==0 and current.hex()==c['merkle_root'],'root mismatch')
    return row['path']
def read_json(path):
    def unique(pairs):
        d={}
        for k,v in pairs:
            check(k not in d,'duplicate JSON key');d[k]=v
        return d
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=unique)
def write_new(path,value):
    with Path(path).open('x',encoding='utf-8') as f: f.write(json.dumps(value,ensure_ascii=False,sort_keys=True,indent=2)+'\n')
def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='mode',required=True)
    a=sub.add_parser('record');a.add_argument('directory');a.add_argument('revision');a.add_argument('scope',choices=sorted(SCOPES));a.add_argument('manifest')
    a=sub.add_parser('verify');a.add_argument('directory');a.add_argument('manifest');a.add_argument('trusted_digest')
    a=sub.add_parser('prove');a.add_argument('manifest');a.add_argument('path');a.add_argument('proof')
    a=sub.add_parser('verify-proof');a.add_argument('proof');a.add_argument('file');a.add_argument('trusted_digest')
    a=p.parse_args()
    if a.mode=='record':
        check(not Path(a.manifest).resolve().is_relative_to(Path(a.directory).resolve()),'manifest must be outside subject')
        rows=inventory(a.directory);receipt=make_receipt(rows,a.revision,a.scope);write_new(a.manifest,{'receipt':receipt,'files':rows});print(json.dumps(receipt,indent=2))
    elif a.mode=='verify': print('Verified file count:',verify_tree(a.directory,read_json(a.manifest),a.trusted_digest))
    elif a.mode=='prove': write_new(a.proof,prove(read_json(a.manifest),a.path))
    else: print('Verified file:',verify_proof(read_json(a.proof),a.file,a.trusted_digest))
    print('LOCAL INTEGRITY ONLY; NOT A BLOCKCHAIN ANCHOR OR APPROVAL')
if __name__=='__main__': main()
