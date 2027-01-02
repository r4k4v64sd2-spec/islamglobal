import json,pathlib,re
p=pathlib.Path(__file__).resolve().parent;m=json.loads((p/'catalog.json').read_text())
targets=set(json.loads((p.parent/'ummet-db'/'language-ids.json').read_text()));assert len(targets)==181
h=json.loads((p.parent/'hadeethenc-intake'/'manifest.json').read_text());hadith={e['iso_id'] for e in h['language_catalog']['entries'] if e['target']}
entries=m['entries'];assert len(entries)==len({e['provider_code'] for e in entries})==m['provider_catalog_count']
assert re.fullmatch('[0-9a-f]{64}',m['html_sha256'])
for e in entries:
 c=e['provider_code'];assert re.fullmatch('[a-z]{2,3}',c)
 assert e['catalog_url']==f'https://islamhouse.com/{c}/main/' and e['provider_titles']>=0
 assert e['target']==(e['iso_id'] in targets)
 assert e['item_level_rights']=='unverified' and e['publishable'] is False
 if c in ['bal','ilp']:assert e['iso_id'] is None
matched={e['iso_id'] for e in entries if e['target']}
assert len(matched)==m['matched_target_identities']
assert set(m['not_in_hadeethenc_target_catalog'])==matched-hadith
assert set(m['target_without_exact_provider_code'])==targets-matched
assert m['independently_approved_items']==0 and m['publishable'] is False
print('IslamHouse catalogue metadata consistent:',len(entries),'provider codes,',len(matched),'exact target IDs; no item approval')
