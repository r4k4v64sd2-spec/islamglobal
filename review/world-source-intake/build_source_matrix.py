"""Sparse worldwide source candidate register, not a publication approval or full translation count."""
import collections,hashlib,html,json,re,sys
from pathlib import Path
root=Path(sys.argv[1]);ref=Path(sys.argv[2]);proof=json.loads(Path(sys.argv[3]).read_text())
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def source(p):return load(ref/p)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
world=source('site/locales/world-catalog.json')
scope=source('site/locales/world-language-scope.json')
langs={r[0]:r for r in world['rows']}; by_short={r[4]:r[0] for r in world['rows'] if r[4]}
initial=set(scope['initial_delivery_wave']['ids'])
assert len(langs)==len(world['rows']) and len(initial)==181
modes=['quran_meal','hadith','book_item','meal_audio','general_islamic_catalog','arabic_original_access','quran_tafsir']
data=collections.defaultdict(lambda:collections.defaultdict(list))
unresolved=[];seen=set()
def add(iso,mode,provider,key,status,url,details=None):
 if iso not in langs or langs[iso][3]=='special':
  unresolved.append({'provider':provider,'key':key,'mode':mode,'reason':'unmapped_or_special_identity','source':url});return
 if mode not in modes or not isinstance(url,str) or not url.startswith('https://'):raise ValueError('invalid evidence')
 k=iso,mode,provider,key
 if k in seen:return
 seen.add(k)
 data[iso][mode].append({'provider':provider,'key':key,'status':status,'source':url,'details':details or {},
    'mapping_scope':langs[iso][3], 'native_review':'pending','scholarly_review':'pending',
    'item_rights':'unverified_or_conditional','publication':'blocked'})
def iso_for(code):
 if not isinstance(code,str):return None
 if code in langs and langs[code][3]!='special':return code
 return by_short.get(code)
q=load(root/'quranenc.json')['translations']
assert len({r['key'] for r in q})==len(q)
private_q={x['key']:x for x in proof['quran_text']}
for x in q:
 code=x['language_iso_code'];iso=iso_for(code)
 if x['key']=='kurdish_bamoki':iso='ckb' # prior publisher-specific Sorani identification, not Kurdish macro parity.
 if x['key']=='tagalog_rwwad':iso='tgl' # explicit provider "Tagalog", never count Filipino as a second language.
 status='private_structure_verified' if x['key'] in private_q else 'publisher_catalogue_edition'
 add(iso,'quran_meal','QuranEnc',x['key'],status,'https://quranenc.com/api/v1/translations/list/?localization=en',
 {'provider_code':code,'title':x['title'],'version':x['version'],'scope_note':'Script/subtype and edition review still required; macro not individual coverage',
  'file_sha256':private_q.get(x['key'],{}).get('sqlite',{}).get('sha256')})
for x in source('portfolio/islamglobal-quran-download-supplements.json')['editions']:
 add(x['iso6393'],'quran_meal','historical_publisher_catalogue',x['catalog'],'previous_catalogue_HEAD_only',x['catalog'],{'title':x['title']})
for file in ['review/quran-northern-europe-editions-20270101.json','review/quran-new-gap-research-20270101.json']:
 for x in source(file)['rows']:
  if x.get('sources'):add(x['iso6393'],'quran_meal','publisher_research',x['sources'][0],'discovery_lead_not_complete',x['sources'][0],{'publisher_status':x['status']})
add('ara','arabic_original_access','Quran.com','original_portal','source_portal_only','https://quran.com/')
h=load(root/'hadeethenc.json')
prior_h=source('review/hadeethenc-intake/manifest.json')
hmap={r['provider_code']:r['iso_id'] for r in prior_h['language_catalog']['entries']}
assert set(hmap)=={r['code'] for r in h}
private_h={x['provider_code']:x for x in proof['hadith']}
for r in h:
 code=r['code'];iso=hmap[code];x=private_h.get(code)
 add(iso,'hadith','HadeethEnc',code,x['state'] if x else 'publisher_language_catalogue','https://hadeethenc.com/en/browse/download/'+code+'/csv',
 {'provider_code':code,'private_new_file_rows':x.get('rows') if x else None,'version':x.get('version') if x else None,
  'file_sha256':x.get('file',{}).get('sha256') if x else None,'scope_note':'Selected authenticated hadith explanations, not all hadith collections'})
a=load(root/'mp3quran.json');assert a['meta']['count']==len(a['data'])
for x in a['data']:
 iso=iso_for(x['language'])
 full=x['coverage']['complete'] is True and x['coverage']['surahs']==list(range(1,115))
 add(iso,'meal_audio','MP3Quran',x['code'],'publisher_listed_114_surahs' if full else 'partial_listing',
     'https://api.mp3quran.net'+x['links']['self'],{'listed_surahs':len(x['coverage']['surahs']),'provider_code':x['language'],'title':x['name']})
am=source('review/quranenc-audio-manifest-verification-20261230.json')
for x in am['manifests']:
 add('tgl' if x['key']=='tagalog_rwwad' else x['iso'],'meal_audio','QuranEnc',x['key'],'previous_manifest_coordinates_verified_not_audio' if x['manifest_verified'] else 'provider_manifest_unverified',x['source'],{'listed_count':x['listed_count'],'manifest_sha256':x['sha256']})
ad=source('portfolio/islamglobal-quran-audio-directory.json')
for r in ad['rows']:
 for x in r['sources']:
  if x['provider'] in ['MP3Quran','QuranEnc']:continue
  mode='arabic_original_access' if x['kind']=='arabic_recitation' else 'meal_audio'
  add(r['iso6393'],mode,x['provider'],x['edition'],'previous_'+x['coverage'],x['url'],{'title':x['title']})
# IslamHouse titles span mixed content formats. A language catalogue is never a book edition.
ih=source('review/islamhouse-intake/catalog.json');prev={x['provider_code']:x for x in ih['entries']}
raw=(root/'islamhouse.html').read_text()
pat=re.compile(r'<span class="subject_lang" data-lang-code="([^"]+)"\s*data-original-name="([^"]*)">\s*.*?</span>\s*<span class="subject_lang_sm">\s*Titles\s*:\s*([0-9]+)',re.S)
irows=pat.findall(raw);assert len({r[0] for r in irows})==len(irows)==135
for code,name,v in irows:
 old=prev.get(code);iso=old['iso_id'] if old and old['provider_label']==html.unescape(name) else None
 add(iso,'general_islamic_catalog','IslamHouse',code,'publisher_mixed_content_catalogue','https://islamhouse.com/'+code+'/main/',{'publisher_titles_mixed_formats':int(v),'provider_code':code,'label':html.unescape(name),'mapping_note':old.get('mapping_note') if old else 'new label, pending'})
for x in source('review/islamhouse-intake/items.json')['items']:
 if x['kind']=='books':
  add(x['iso_id'],'book_item','IslamHouse',x['item_id'],'previous_item_metadata_only',x['item_url'],{'title':x['title'],'attachment_pdf_listed':x['attachment_pdf_listed']})
for x in proof['book']:
 add(x['iso6393'],'book_item','IslamHouse',x['item_id'],x['state'],x['catalog_url'],{'title':x['title'],'pdf_head_bytes':x['pdf_head_bytes'],'pdf_source':x['pdf_source']})
qa=load(root/'quran-ai-edition-catalog.json')
# Connected-provider discovery metadata is kept in private evidence; aggregate counts only in report.
qa_summary={'all_editions':qa['count'],'by_type':dict(collections.Counter(x['type'] for x in qa['editions'])),
            'translation_language_codes':sorted({x['lang'] for x in qa['editions'] if x['type']=='translation'}),
            'scope':'connected source discovery only; rights and individual language mapping not inferred'}
# Only aggregate per-language connected catalog metadata, no full texts or raw edition listings.
for (kind,code),n in collections.Counter((x['type'],x['lang']) for x in qa['editions']).items():
    mode={'translation':'quran_meal','tafsir':'quran_tafsir','quran':'arabic_original_access'}[kind]
    add(iso_for(code),mode,'Quran.ai','connected_catalogue_'+kind+'_'+code,
        'connected_catalogue_metadata_only','https://quran.ai/',{'edition_count':n,'provider_language_code':code,'redistribution':'not established'})
rows=[]
for iso,modal in sorted(data.items()):
 record=langs[iso]
 priority='source_intake_already_captured' if any(v['status']=='private_structure_verified' for vs in modal.values() for v in vs) else 'provider_candidate_or_lead'
 if any(v['status']=='quarantined' for vs in modal.values() for v in vs):priority='review_quarantine_first'
 rows.append({'iso6393':iso,'name':record[1],'type':record[2],'scope':record[3],'initial_wave':iso in initial,
              'next_action':priority,'source_options':dict(sorted(modal.items())),'public_release':False})
individuals={r[0] for r in world['rows'] if r[3]=='individual'}
mode_summary={}
for mode in modes:
 ids={r['iso6393'] for r in rows if mode in r['source_options']}
 mode_summary[mode]={'individual_candidate_ids':len(ids&individuals),'macro_candidate_groups':len(ids-individuals),
   'initial_ids':len(ids&initial),'outside_initial_individual_ids':len((ids&individuals)-initial),
   'individual_without_candidate_in_these_sources':len(individuals-ids),'approved':0}
source_files=['quranenc.json','hadeethenc.json','mp3quran.json','islamhouse.html']
summary={'catalog_individual_languages':len(individuals),'mapped_individuals_with_any_candidate':len({r['iso6393'] for r in rows}&individuals),
 'outside_initial_individuals_with_any_candidate':len(({r['iso6393'] for r in rows}&individuals)-initial),
 'source_catalog_counts':{'quranenc_editions':len(q),'quranenc_provider_language_codes':len({x['language_iso_code'] for x in q}),'hadeethenc_provider_codes':len(h),'mp3quran_spoken_editions':len(a['data']),'islamhouse_provider_catalogues':len(irows)},
 'new_quran_private_files':len(proof['quran_text']),'new_hadith_private_files':len(proof['hadith']),
 'new_hadith_rows':sum(x['rows'] for x in proof['hadith']),'new_hadith_structure_pass':sum(x['state']=='private_structure_verified' for x in proof['hadith']),
 'new_hadith_quarantined':sum(x['state']=='quarantined' for x in proof['hadith']),'new_book_item_metadata':len(proof['book']),'approved_languages':0}
out={'schema':1,'scope':'Open-ended source discovery; missing means no candidate in queried sources, not evidence that none exists worldwide.',
 'date':'2027-01-02','source_capture_sha256':{f:sha(root/f) for f in source_files},'world_catalog_sha256':sha(ref/'site/locales/world-catalog.json'),
 'summary':summary,'per_mode':mode_summary,'quran_ai_discovery':qa_summary,'unmapped_provider_codes':unresolved,
 'default_for_unlisted_individuals':'research_pending_no_candidate_in_these_sources',
 'prioritization':'quarantine review, then retrieved source verification, then item-specific publisher/rights requests, then discovery for all remaining identities; no language is excluded',
 'language_candidates':rows,'public_release':False}
print(json.dumps(out,ensure_ascii=False,indent=2))
