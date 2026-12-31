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
ed=m['editions']; assert len(ed)==len({x['provider_code'] for x in ed})
for e in ed:
 code=e['provider_code']
 assert mapping[code]==e['iso_id'] and e['iso_id'] in targets
 assert e['publishable'] is False and e['independent_review']=='pending'
 assert re.fullmatch(r'[0-9a-f]{64}',e['sha256']) and re.fullmatch(r'[0-9a-f]{64}',e['version_check_sha256'])
 assert e['source_url']==f'https://hadeethenc.com/en/browse/download/{code}/csv'
 assert e['version_url']==f"https://hadeethenc.com/en/check/{code}/{e['version']}"
 assert e['version_status']=='current_at_capture'
 assert e['schema']==('arabic-original-v1' if code=='ar' else 'translation-v1')
 assert e['rows']>0 and 0<=e['missing_explanations']<=e['rows']
 assert e['intake_status']==('quarantined_missing_explanation' if e['missing_explanations'] else 'structure_verified_review_only')
s=m['edition_summary']; good=[e for e in ed if e['intake_status']=='structure_verified_review_only']
assert s['archive_editions']==len(ed) and s['archive_language_records']==sum(e['rows'] for e in ed)
assert s['structure_verified_editions']==len(good) and s['structure_verified_language_records']==sum(e['rows'] for e in good)
assert s['quarantined_editions']==len(ed)-len(good) and s['quarantined_missing_explanations']==sum(e['missing_explanations'] for e in ed)
assert 0<s['distinct_provider_ids_structure_verified_editions']<=s['distinct_provider_ids_all_editions']<=s['archive_language_records']
assert m['categories_tr']['count']==433 and m['categories_tr']['roots']==7
print('HadeethEnc provenance manifest:',s)
