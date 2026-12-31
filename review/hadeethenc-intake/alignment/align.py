"""Review-only cross-edition Arabic alignment; never alters or approves source content."""
import csv, hashlib, io, json, pathlib, sys, unicodedata
from collections import Counter
FIELDS=('title','hadith_text','explanation','benefits','grade','takhrij')
def sha(b):return hashlib.sha256(b).hexdigest()
def rows(raw, edition):
    if sha(raw)!=edition['sha256']:raise ValueError('original bytes mismatch')
    reader=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    next(reader);head=next(reader)
    if len(head)!=len(set(head)):raise ValueError('duplicate header')
    d={}
    for line in reader:
        if len(line)!=len(head):raise ValueError('row shape')
        r=dict(zip(head,line));i=r['id']
        if not i.isascii() or not i.isdecimal() or int(i)<1 or i in d:raise ValueError('invalid ID')
        d[i]=r
    if len(d)!=edition['rows']:raise ValueError('count mismatch')
    return d
def classification(x,y):
    if x==y:return 'exact'
    if unicodedata.normalize('NFC',x)==unicodedata.normalize('NFC',y):return 'unicode_nfc_only'
    if ' '.join(x.split())==' '.join(y.split()):return 'whitespace_only'
    return 'text_difference'
def compare(base,translation):
    missing=[];findings=[];counts={k:Counter() for k in FIELDS}; exact=0; normalized_only=0
    for i,r in translation.items():
        if i not in base:missing.append(i);continue
        diff={}
        for k in FIELDS:
            a=base[i][k];b=r[k+'_ar'];kind=classification(a,b);counts[k][kind]+=1
            if kind!='exact':diff[k]={'type':kind,'arabic_sha256':sha(a.encode('utf-8')),'translation_arabic_sha256':sha(b.encode('utf-8'))}
        if diff:
            findings.append({'provider_id':i,'fields':diff,'status':'independent_review_required'})
            normalized_only+=all(v['type']!='text_difference' for v in diff.values())
        else:exact+=1
    return {'translation_records':len(translation),'all_six_fields_exact_records':exact,'different_records':len(findings),'format_only_different_records':normalized_only,'missing_arabic_ids':missing,'field_counts':{k:dict(v) for k,v in counts.items()},'findings':findings,'publishable':False}
def run(manifest,source_dirs):
    ed=manifest['editions'];arabic=next(e for e in ed if e['provider_code']=='ar')
    def read(e):
        paths=[p/e['file'] for p in source_dirs if (p/e['file']).is_file()]
        if len(paths)!=1:raise ValueError('missing or ambiguous file '+e['file'])
        return rows(paths[0].read_bytes(),e)
    base=read(arabic);reports=[]
    for e in ed:
        if e is arabic:continue
        report=compare(base,read(e));report.update({'provider_code':e['provider_code'],'version':e['version'],'sha256':e['sha256'],'intake_status':e['intake_status']});reports.append(report)
    return {'arabic_version':arabic['version'],'arabic_sha256':arabic['sha256'],'arabic_records':len(base),'fields_compared':list(FIELDS),'reports':reports,'independently_approved':0,'publishable':False}
if __name__=='__main__':
    m=json.loads(pathlib.Path(sys.argv[1]).read_text())
    result=run(m,[pathlib.Path(x) for x in sys.argv[3:]])
    pathlib.Path(sys.argv[2]).write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
