import pathlib,json,csv,sys,hashlib,collections,re,html
here=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'batch2'));sys.path.insert(0,str(here.parent/'batch2'/'alignment'))
from validate import inspect,sha
from align import rows,compare
prev=json.loads((here.parent/'batch2'/'manifest.json').read_text())
prior_batch=json.loads((here.parent/'batch3'/'manifest.json').read_text())
known={x['provider_code'] for x in prev['editions']}|{x['provider_code'] for x in prior_batch['entries']}
mapping={x['provider_code']:x['iso_id'] for x in prev['language_catalog']['entries'] if x['target']}
ar=next(x for x in prev['editions'] if x['provider_code']=='ar')
base=rows((here.parent/'batch2'/ar['file']).read_bytes(),ar)
entries=[]; details={}
for f in sorted(here.glob('*-capture.json')):
 c=json.loads(f.read_text());code=c['provider_code'];e=dict(c,iso_id=mapping[code],independent_review='pending',publishable=False)
 assert code not in known
 rawpath=here/f'{code}-provider-download.bin';updatepath=here/f'{code}-update.raw'
 if c['state']!='captured':
  entries.append(e);continue
 try:
  raw=rawpath.read_bytes();update=updatepath.read_bytes()
  e.update(sha256=sha(raw),version_check_sha256=sha(update),source_url=f'https://hadeethenc.com/en/browse/download/{code}/csv',version_url=f'https://hadeethenc.com/en/check/{code}/{e["version"]}',file=rawpath.name,version_check_file=updatepath.name)
  status=re.search(r'<p class="status-card__text">([^<]*)</p>',update.decode('utf-8'))
  e['version_page_confirmed']=bool(status and html.unescape(status.group(1))==f"The verion '{e['version'][1:]}' of the translation '{code}' is up to date ✓")
  with rawpath.open(encoding='utf-8-sig',newline='') as s:
   reader=csv.reader(s,strict=True);next(reader);next(reader)
   try:count=sum(1 for _ in reader)
   except csv.Error:
    e['csv_failure_line']=reader.line_num;raise
  e['rows']=count
  v,ids=inspect(raw,e,update);e.update(v,version_status='current_at_capture')
  report=compare(base,rows(raw,e));details[code]=report
  e.update(arabic_alignment={'exact':report['all_six_fields_exact_records'],'different':report['different_records'],'missing':len(report['missing_arabic_ids'])})
 except Exception as err:
  e['intake_status']='quarantined_validation_failed';e['validation_error']=str(err)[:200]
 entries.append(e)
 print(code,e.get('rows'),e.get('intake_status'),e.get('arabic_alignment'),flush=True)
out={'date':'2027-01-01','arabic_sha256':ar['sha256'],'arabic_version':ar['version'],'previous_edition_count':len(known),'entries':entries,'publishable':False}
out['summary']={'attempted':len(entries),'captured':sum(e['state']=='captured' for e in entries),'validated':sum(e.get('version_status')=='current_at_capture' for e in entries),'structure_verified':sum(e.get('intake_status')=='structure_verified_review_only' for e in entries),'quarantined':sum(e.get('intake_status','').startswith('quarantined') for e in entries),'validated_language_records':sum(e.get('rows',0) for e in entries if e.get('version_status')=='current_at_capture'),'missing_explanations':sum(e.get('missing_explanations',0) for e in entries),'arabic_differences':sum(e.get('arabic_alignment',{}).get('different',0) for e in entries),'arabic_missing_ids':sum(e.get('arabic_alignment',{}).get('missing',0) for e in entries),'independently_approved':0}
(here/'evidence.json').write_text(json.dumps(details,ensure_ascii=False,indent=2)+'\n')
(here/'manifest.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n')
print(out['summary'])
