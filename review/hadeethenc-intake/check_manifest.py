import json,pathlib,re
p=pathlib.Path(__file__).resolve().parent
m=json.loads((p/'manifest.json').read_text())
targets=set(json.loads((p.parent/'ummet-db'/'language-ids.json').read_text()))
assert len(targets)==181
c=m['language_catalog'];entries=c['entries'];assert len(entries)==len({x['provider_code'] for x in entries})==c['provider_count']==72
assert all(x['target']==(x['iso_id'] in targets) for x in entries)
assert len({x['iso_id'] for x in entries if x['target']})==c['target_matches']==64
mapping={x['provider_code']:x['iso_id'] for x in entries}
assert mapping['tl']=='tgl' and mapping['prs']=='prs' and mapping['kmr']=='kmr'
assert m['independently_approved_files']==m['published_files']==0
assert len(m['editions'])==2 and sum(x['rows'] for x in m['editions'])==4478
for e in m['editions']:
 assert e['publishable'] is False and e['independent_review']=='pending'
 assert re.fullmatch(r'[0-9a-f]{64}',e['sha256']) and re.fullmatch(r'[0-9a-f]{64}',e['version_check_sha256'])
 assert e['source_url']==f"https://hadeethenc.com/en/browse/download/{e['provider_code']}/csv"
 assert e['version_status']=='current_at_capture'
assert m['categories_tr']['count']==433 and m['categories_tr']['roots']==7
print('HadeethEnc provenance manifest: 72 source codes / 64 exact targets; 2 private editions, 0 approved or published.')
