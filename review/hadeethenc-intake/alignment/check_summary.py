import json,pathlib,re
p=pathlib.Path(__file__).resolve().parent
m=json.loads((p/'summary.json').read_text());source=json.loads((p.parent/'manifest.json').read_text())
ed={e['provider_code']:e for e in source['editions']}
assert m['arabic_sha256']==ed['ar']['sha256'] and m['arabic_records']==ed['ar']['rows']
assert m['arabic_version']==ed['ar']['version'] and m['independently_approved']==0 and m['publishable'] is False
assert set(m['fields_compared'])=={'title','hadith_text','explanation','benefits','grade','takhrij'}
assert re.fullmatch('[0-9a-f]{64}',m['evidence_sha256'])
assert set(r['provider_code'] for r in m['reports'])==set(ed)-{'ar'}
for r in m['reports']:
 e=ed[r['provider_code']]
 assert (r['version'],r['sha256'],r['intake_status'],r['translation_records'])==(e['version'],e['sha256'],e['intake_status'],e['rows'])
 assert r['publishable'] is False
 assert len(r['missing_arabic_ids'])+r['all_six_fields_exact_records']+r['different_records']==r['translation_records']
 assert 0<=r['format_only_different_records']<=r['different_records']
 aligned=r['translation_records']-len(r['missing_arabic_ids'])
 for k,v in r['field_counts'].items():
  assert k in m['fields_compared'] and set(v)<={'exact','unicode_nfc_only','whitespace_only','text_difference'}
  assert sum(v.values())==aligned and v.get('exact',0)>=r['all_six_fields_exact_records']
print('Arabic alignment manifest consistent; not scholarly approval.')
