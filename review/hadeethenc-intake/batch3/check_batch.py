import json,pathlib,re
p=pathlib.Path(__file__).resolve().parent
m=json.loads((p/'manifest.json').read_text());prev=json.loads((p.parent/'manifest.json').read_text())
old={e['provider_code'] for e in prev['editions']};mapping={e['provider_code']:e['iso_id'] for e in prev['language_catalog']['entries'] if e['target']}
ar=next(e for e in prev['editions'] if e['provider_code']=='ar')
assert m['arabic_sha256']==ar['sha256'] and m['arabic_version']==ar['version']
assert m['previous_edition_count']==len(old) and m['publishable'] is False
entries=m['entries'];assert len(entries)==len({e['provider_code'] for e in entries})
for e in entries:
 c=e['provider_code'];assert c in mapping and c not in old and mapping[c]==e['iso_id']
 assert e['independent_review']=='pending' and e['publishable'] is False
 if e.get('version_status')=='current_at_capture':
  assert e['state']=='captured' and e['http']==e['version_http']=='200'
  assert re.fullmatch(r'v\d+\.\d+\.\d+',e['version'])
  assert re.fullmatch(r'[0-9a-f]{64}',e['sha256']) and re.fullmatch(r'[0-9a-f]{64}',e['version_check_sha256'])
  assert e['source_url']==f'https://hadeethenc.com/en/browse/download/{c}/csv'
  assert e['version_url']==f"https://hadeethenc.com/en/check/{c}/{e['version']}"
  assert e['rows']==e['records']>0
  assert e['intake_status']==('quarantined_missing_explanation' if e['missing_explanations'] else 'structure_verified_review_only')
  assert sum(e['arabic_alignment'].values())==e['rows']
s=m['summary'];assert s['attempted']==len(entries)
assert s['captured']==sum(e['state']=='captured' for e in entries)
assert s['validated']==sum(e.get('version_status')=='current_at_capture' for e in entries)
assert s['structure_verified']==sum(e.get('intake_status')=='structure_verified_review_only' for e in entries)
assert s['quarantined']==sum(e.get('intake_status','').startswith('quarantined') for e in entries)
assert s['validated_language_records']==sum(e.get('rows',0) for e in entries if e.get('version_status')=='current_at_capture')
assert s['missing_explanations']==sum(e.get('missing_explanations',0) for e in entries)
assert s['arabic_differences']==sum(e.get('arabic_alignment',{}).get('different',0) for e in entries)
assert s['arabic_missing_ids']==sum(e.get('arabic_alignment',{}).get('missing',0) for e in entries)
assert s['independently_approved']==0
print('Batch provenance and counts consistent; not scholarly approval.',s)
