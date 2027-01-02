from pathlib import Path
import json, re, copy
root=Path(__file__).resolve().parents[2]
base=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text())
rights=read(base/'rights-review.json');images=read(base/'wdl17619-intake.json');proof=read(base/'wdl17619-facsimile-proof.json');delivery=read(root/'review/book-format-delivery-20270101.json');matrix=read(root/'review/book-181-language-format-matrix.json')
sha=lambda x:isinstance(x,str) and bool(re.fullmatch('[a-f0-9]{64}',x))
def validate(r,imgs,p):
 assert r['catalogue_id']=='catalogue-056' and r['language']=='ara' and r['complete_work'] is False
 assert r['scholarly_approval'] is False and r['public_release'] is False and r['archive_private'] is True
 assert set(r['formats'])=={'digital_read','download','print','audio'}
 assert all(x['release'].startswith('blocked_') for x in r['formats'].values())
 assert r['formats']['audio']['rights']=='not_established' and r['formats']['audio']['technical']=='not_available'
 assert r['provider_canvases']==p['original_canvases']==len(imgs)==30
 assert [x['page'] for x in imgs]==list(range(1,31)) and len({x['sha256'] for x in imgs})==30
 assert all(sha(x['sha256']) and x['bytes']>0 and x['width']>0 and x['height']>0 and x['source'].startswith('https://tile.loc.gov/image-services/iiif/') for x in imgs)
 assert sum(x['bytes'] for x in imgs)==91560294
 assert sha(r['archive_sha256']) and r['archive_bytes']==186495879 and sha(p['pdf_sha256'])
 assert p['pdf_bytes']==114474536 and p['original_jpeg_exact']==30 and p['min_effective_ppi_at_fit']>=300
 assert p['text_searchable'] is False and p['audio_available'] is False and p['physical_print_verified'] is False and p['technical_only'] is True
 assert len(p['pages'])==30
 for i,x in enumerate(p['pages']):
  assert x['canvas']==imgs[i]['page'] and x['source_jpeg_sha256']==imgs[i]['sha256'] and x['embedded_jpeg_exact'] is True and x['effective_ppi_at_fit']>=300
  assert x['page_cm'] in ([20,27],[40,27])
 d=next(x for x in delivery['records'] if x['id']==r['catalogue_id']); m=next(x for x in matrix['record_candidates'] if x['id']==r['catalogue_id'])
 assert d['rights']=='pending' and d['scholarly_review']=='pending' and all(x['status']=='pending' for x in d['formats'].values()) and m['default_language_state']=='open'
validate(rights,images,proof)
for mutate in [lambda r,i,p:r.update(public_release=True),lambda r,i,p:r.update(complete_work=True),lambda r,i,p:r['formats']['audio'].update(rights='approved'),lambda r,i,p:i.pop(),lambda r,i,p:i[0].update(sha256=i[1]['sha256']),lambda r,i,p:p.update(min_effective_ppi_at_fit=299),lambda r,i,p:p.update(text_searchable=True),lambda r,i,p:p['pages'][0].update(embedded_jpeg_exact=False)]:
 z=copy.deepcopy((rights,images,proof));mutate(*z)
 try:validate(*z)
 except AssertionError:pass
 else:raise AssertionError('false claim accepted')
print('WDL 17619: 30 private source canvases, 430.29 PPI fitted PDF, 8 fail-closed checks. Public release, scholarly review, rights and 4-mode acceptance remain open.')
