"""Offline HadeethEnc review-only CSV intake; never modifies originals or promotes a release."""
import csv, hashlib, io, re, json, pathlib, sys, html
from urllib.parse import urlsplit
csv.field_size_limit(2_000_000)
HEADER=['id','title_ar','title','hadith_text_ar','hadith_text','explanation_ar','explanation','benefits_ar','benefits','grade_ar','takhrij_ar','grade','takhrij','lang','link']
AR_HEADER=['id','title','hadith_text','explanation','word_meanings','benefits','grade','takhrij','link']
def sha(b): return hashlib.sha256(b).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
def inspect(raw, info, update):
    lang=info['provider_code']; version=info['version']; expected=info['rows']
    require(re.fullmatch(r'[a-z]{2,3}',lang) is not None,'language code')
    header=AR_HEADER if lang=='ar' else HEADER
    require(re.fullmatch(r'v\d+\.\d+\.\d+',version) is not None,'version format')
    require(sha(raw)==info['sha256'],'unexpected original bytes')
    require(sha(update)==info['version_check_sha256'],'unexpected update evidence')
    p=re.search(r'<p class="status-card__text">([^<]*)</p>',update.decode('utf-8'))
    require(p and html.unescape(p.group(1))==f"The verion '{version[1:]}' of the translation '{lang}' is up to date ✓",'version not confirmed')
    rows=csv.reader(io.StringIO(raw.decode('utf-8-sig'),newline=''),strict=True)
    source=next(rows)
    require(len(source)==len(header) and all(not x for x in source[1:]),'source notice layout')
    notice=source[0].splitlines()
    require(f'# Source: https://hadeethenc.com/{lang}' in notice,'source notice missing')
    require(f'# Check for updates: https://hadeethenc.com/en/check/{lang}/{version}' in notice,'version notice missing')
    require(any(s.startswith('# Last update: ') and s.endswith(f' ({version})') for s in notice),'edition version missing')
    require('# PLEASE DON\'T REMOVE THIS IMPORTANT INFORMATION!' in notice,'source attribution warning missing')
    require(next(rows)==header,'unexpected CSV schema')
    ids=set(); empty_benefits=0; missing_explanations=0; missing_word_meanings=0
    for row in rows:
        require(len(row)==len(header),'invalid column count')
        d=dict(zip(header,row));i=d['id']
        require(re.fullmatch(r'[1-9][0-9]*',i) and i not in ids,'invalid/duplicate ID')
        if lang!='ar': require(d['lang']==lang,'wrong language')
        require(d['link']==f'https://hadeethenc.com/{lang}/browse/hadith/{i}','invalid source URL')
        require(all(d[k].strip() for k in header if k not in ('benefits','word_meanings','explanation')),'empty required field')
        missing_explanations+=not d['explanation'].strip()
        if lang=='ar': missing_word_meanings+=not d['word_meanings'].strip()
        require(not any('\x00' in x for x in row),'embedded NUL')
        ids.add(i);empty_benefits+=not d['benefits'].strip()
    require(len(ids)==expected,'row count mismatch')
    return {'records':len(ids),'empty_benefits':empty_benefits,'missing_explanations':missing_explanations,'missing_word_meanings':missing_word_meanings,'publishable':False,'intake_status':'quarantined_missing_explanation' if missing_explanations else 'structure_verified_review_only'},ids
def validate(raw, info, update):
    result,_=inspect(raw,info,update)
    require(result['missing_explanations']==0,'empty required field: explanation')
    return {'records':result['records'],'empty_translated_benefits':result['empty_benefits'],'publishable':False}
if __name__=='__main__':
    root=pathlib.Path(sys.argv[1]); manifest=json.loads(pathlib.Path(sys.argv[2]).read_text())
    for item in manifest['editions']:
        result,_=inspect((root/item['file']).read_bytes(),item,(root/item['version_check_file']).read_bytes())
        require(result['intake_status']==item.get('intake_status','structure_verified_review_only'),'unexpected intake status')
        require(result['missing_explanations']==item.get('missing_explanations',0),'unexpected explanation omissions')
        print(item['provider_code'],result)
