"""Build source-linked 181-language audio directory, not independent audio certification."""
import json, pathlib, html, sys, hashlib, re
ROOT=pathlib.Path(__file__).resolve().parents[1]; site=ROOT/'site'
def read(p):return json.loads(pathlib.Path(p).read_text())
def esc(s):return html.escape(str(s),quote=True)
targets=read(ROOT/'portfolio/islamglobal-quran-download-catalog.json')['targets']
assert len(targets)==len({r['iso6393'] for r in targets})==181
bytag={t:r['iso6393'] for r in targets for t in r['tags']}
portal_editions=read(ROOT/'portfolio/islamglobal-quran-audio-portals.json')['editions']
managed_portal_ids={e['edition'] for e in portal_editions}
if sys.argv[1]=='--update-existing':
 old=read(ROOT/'portfolio/islamglobal-quran-audio-directory.json')
 assert {r['iso6393'] for r in old['rows']}=={r['iso6393'] for r in targets}
 rows={r['iso6393']:r for r in old['rows']}
 for r in rows.values():r['sources']=[e for e in r['sources'] if e['provider']!='EDC Quran Translations' and e['edition'] not in managed_portal_ids]
 manifests=old['audio_manifest_sources']
else:
 qenc={'eng':('english_rwwad','Rwwad Center'),'fra':('french_rashid','Rashid Ma’ash'),'por':('portuguese_nasr','Hemli Nasr'),'fas':('persian_ih','Rwwad Center'),'nld':('dutch_center','Rwwad Center'),'sin':('sinhalese_mahir','Rwwad Center'),'vie':('vietnamese_rwwad','Rwwad Center'),'som':('somali_yacob','Abdullah Hasan Yaqoub'),'fil':('tagalog_rwwad','Rwwad Center — Filipino (Tagalog)'),'aze':('azeri_musayev','Ali Khan Musayev'),'tam':('tamil_omar_brief','Omar Brief'),'zho':('chinese_suliman','Muhammad Suleiman'),'asm':('assamese_rafeeq','Rafiqul Islam Habibur-Rahman')}
 quran=read(site/'kuran.json');expected={f'{s["number"]:03d}{v:03d}.mp3' for s in quran for v in range(1,s['verses']+1)}
 assert len(expected)==6236
 manifests={}
 for key in ['chinese_suliman','assamese_rafeeq']:
  p=pathlib.Path(sys.argv[1])/f'{key}.json';j=read(p)
  assert j['translation']==key and j['total']==j['available']==6236 and len(j['files'])==6236 and set(j['files'])==expected
  manifests[key]={'source':f'https://d.quranenc.com/data/audio/{key}/files.json','generated':j['generated'],'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'expected_coordinates_exact':True}
 mp=read(pathlib.Path(sys.argv[1])/'mp3quran.json')['data']
 heads={r['code']:r for r in read(pathlib.Path(sys.argv[1])/'mp3quran-head.json')}
 rows={r['iso6393']:{'iso6393':r['iso6393'],'name':r['name'],'tags':r['tags'],'sources':[]} for r in targets}
 for iso,(key,translator) in qenc.items():
  rows[iso]['sources'].append({'provider':'QuranEnc','edition':key,'title':translator,'kind':'meal_audio','coverage':'publisher_listed_complete','listed_ayahs':6236,'url':f'https://d.quranenc.com/data/audio/{key}/index.html','manifest_evidence':manifests.get(key),'audio_rights':'provider_streaming_api_documented; local redistribution not independently verified'})
 for r in mp:
  k=bytag.get(r['language'])
  if not k:continue
  code=r['code'];assert re.fullmatch('[a-z0-9-]+',code)
  assert r['links']['self']=='/v4/spoken-translations/'+code
  covers=r['coverage']['surahs'];assert len(covers)==len(set(covers)) and all(1<=s<=114 for s in covers)
  full=r['coverage']['complete'] and set(covers)==set(range(1,115))
  kind='tafsir_audio' if code=='ky-mukhtasar' else 'meal_audio'
  h=heads.get(code,{});sample=h.get('url') if h.get('result')==0 and h.get('url','').startswith('https://cdn.mp3quran.net/translation/'+code+'/') and any('audio/' in x.lower() for x in h.get('headers',[])) else None
  rows[k]['sources'].append({'provider':'MP3Quran','edition':code,'title':r['name'],'kind':kind,'coverage':'publisher_listed_complete' if full else 'publisher_listed_partial','listed_surahs':len(covers),'url':'https://api.mp3quran.net'+r['links']['self'],'sample_url':sample,'sample_head':h,'audio_rights':'source_link_only; recording redistribution and embedded playback rights unverified'})
 rows['ara']['sources'].append({'provider':'Quran.com','edition':'arabic-recitation','title':'Arapça özgün tilavet · kâri seçimi','kind':'arabic_recitation','coverage':'publisher_portal','url':'https://quran.com/surahs','audio_rights':'source_link_only'})
 rows['tgk']['sources'].append({'provider':'Saudi Press Agency','edition':'2026-tajik-launch','title':'Tajik sesli meal kurumsal yayın duyurusu','kind':'meal_audio','coverage':'discovery_only','url':'https://www.spa.gov.sa/en/N2610618','audio_rights':'file and rights pending'})
 rows['tur']['sources'].append({'provider':'Diyanet','edition':'turkish-hatim','title':'Türkçe sesli hatim yayıncı portalı','kind':'meal_audio','coverage':'publisher_portal','url':'https://dijital.diyanet.gov.tr/Dinle/genel/?id=7509','audio_rights':'source_link_only'})
from urllib.parse import urlsplit
supplements=read(ROOT/'portfolio/islamglobal-quran-audio-supplements.json')['editions']
assert len({e['iso6393'] for e in supplements})==len(supplements)
for e in supplements:
 k=e['iso6393'];u=urlsplit(e['url'])
 assert k in rows and u.scheme=='https' and u.netloc=='www.qurantranslations.net' and not u.query and not u.fragment
 assert e['index_evidence']['surahs']==list(range(1,115)) and e['listed_surahs']==114
 assert e['kind']==('tafsir_audio' if k=='swa' else 'meal_audio')
 assert e['coverage']=='publisher_listed_complete' and e['audio_rights'].startswith('source_link_only;')
 rows[k]['sources'].append({x:v for x,v in e.items() if x!='iso6393'})
portals=portal_editions
assert len({e['iso6393'] for e in portals})==len(portals)
for e in portals:
 k=e['iso6393'];u=urlsplit(e['url'])
 allowed_exact={'https://play.google.com/store/apps/details?id=com.ibrahimadewole.audioquranyoruba','https://etilawa.com/en/translations/amharic/','https://tvislam.mw/tv-shows/quran-translation','https://dumrt.ru/netcat_files/561/749/Umma_2021_02___.pdf#page=2'}
 assert k in rows and u.scheme=='https' and not u.username and not u.password and ((u.netloc in ('leskoranen.no','alquran-wolof.org','qudusquran.com') and not u.query and not u.fragment) or e['url'] in allowed_exact)
 assert e['audio_rights'].startswith('source_link_only;')
 if e['coverage']=='publisher_listed_complete':
  ev=e['index_evidence'];assert k=='nor' and e['edition']=='nor-koranstiftelsen' and e['kind']=='meal_audio' and e['listed_surahs']==114
  assert ev['source']=='https://leskoranen.no/koran/public/podcast/feed.xml' and ev['surahs']==list(range(1,115)) and ev['items']==228 and ev['intros']==114 and ev['chapter_enclosure_count']==114 and ev['audio_bytes_verified'] is False
  assert ev['bytes']>0 and re.fullmatch('[a-f0-9]{64}',ev['sha256'])
 else:assert e['coverage'] in ('publisher_portal','discovery_only')
 rows[k]['sources'].append({x:v for x,v in e.items() if x!='iso6393'})
def full(r):return any(s['kind']=='meal_audio' and s['coverage']=='publisher_listed_complete' for s in r['sources'])
full_n=sum(full(r) for r in rows.values());has_n=sum(bool(r['sources']) for r in rows.values())
data={'date':'2026-12-30','target_languages':181,'publisher_listed_full_meal_languages':full_n,'target_with_any_source_or_lead':has_n,'no_source_or_lead':181-has_n,'arabic_portal_languages':1,'independently_approved_audio_languages':0,'quranenc_complete_listed_editions':13,'audio_manifest_sources':manifests,'mp3quran_catalog_source':'https://api.mp3quran.net/v4/spoken-translations?all=true&locale=en','rows':list(rows.values()),'scope':'Provider metadata, selected connection samples and EDC index entry verification only; no human listening, local audio distribution, or independent approval.'}
(ROOT/'portfolio/islamglobal-quran-audio-directory.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
cards=[]
for r in sorted(rows.values(),key=lambda x:(not full(x),not x['sources'],x['name'].casefold())):
 body=[]
 for s in r['sources']:
  cv={'publisher_listed_complete':'Yayıncı tam kapsama listeliyor','publisher_listed_partial':'Kısmi kayıt','publisher_portal':'Yayıncı portalı','discovery_only':'Araştırma / duyuru'}[s['coverage']]
  label={'meal_audio':'Sesli meal','tafsir_audio':'Sesli tefsir (meal yerine geçmez)','arabic_recitation':'Arapça asıl tilavet'}[s['kind']]
  extra=f' · {s["listed_ayahs"]} ayet dosyası listeli' if 'listed_ayahs' in s else f' · {s["listed_surahs"]} sûre listeli' if 'listed_surahs' in s else ''
  link=f'<a class="file" href="{esc(s["url"])}" rel="noopener noreferrer">Yayıncı {"veri kaydı" if s["provider"]=="MP3Quran" else "sayfası"}</a>'
  if s.get('sample_url'):link+=f' <a class="file" href="{esc(s["sample_url"])}" rel="noopener noreferrer">Örnek sesi aç</a>'
  note=esc(s.get('note',''))
  body.append(f'<div class="edition"><p><strong>{esc(s["provider"])} · {esc(s["title"])}</strong></p><p class="small">{esc(label)} · {esc(cv)}{esc(extra)}. {note} Bağımsız dinleme ve yeniden dağıtım onayı ayrı.</p><div class="files">{link}</div></div>')
 if not body:body=['<p>Bu hedef dil için kaynak henüz doğrulanmadı. Başka dildeki ses bu dilin yerine sayılmaz.</p>']
 search=r['name']+' '+r['iso6393']+' '+' '.join(r['tags'])+(' Türkçe Turkish' if r['iso6393']=='tur' else '')
 cards.append(f'<details class="language" data-ready="{str(bool(r["sources"])).lower()}" data-iso="{esc(r["iso6393"])}" data-search="{esc(search)}"><summary><span><strong lang="en">{esc(r["name"])}</strong><small>{esc(r["iso6393"])} · {esc(", ".join(r["tags"]))}</small></span><span class="badge">{"Tam liste var" if full(r) else "Kaynak / aday" if r["sources"] else "Kaynak bekleniyor"}</span></summary><div class="body">{"".join(body)}</div></details>')
page=f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>181 dil Kur’an dinleme hedefi · ISLAMGLOBAL</title><link rel="stylesheet" href="/quran-download.css"><script src="/quran-download.js" defer></script></head><body><a class="skip" href="#main">İçeriğe geç</a><header><nav aria-label="Ana menü"><a href="/">ISLAMGLOBAL</a><a href="/dinle">Sesli meal oynatıcısı</a><a href="/quran-download.html">Kur’an indir</a></nav></header><main id="main" tabindex="-1"><section class="hero"><p class="eyebrow">KUR’AN-I KERÎM · DİNLE</p><h1>181 dilde dinleme hedefi</h1><p class="lead">Arapça özgün tilavet ve diğer dillerde sesli meal ayrı içeriklerdir. Her hedef dil için özgün yayıncı kaydı, eser, kapsam, izin ve ehil dinleyici incelemesi gerekir.</p><div class="stats"><div><strong>181</strong><span>Hedef dil</span></div><div><strong>{full_n}</strong><span>Yayıncı tam sesli meal listesi</span></div><div><strong>{has_n}</strong><span>Kaynak veya aday</span></div><div><strong>0</strong><span>Bağımsız tam ses onayı</span></div></div><p class="note">30 Aralık 2026 · QuranEnc 13 tam liste ve MP3Quran resmî kapsam kayıtları ve EDC Quran Translations 114 sûre kaynak listeleri; Norveççe yayıncı RSS kaydında 114 sûre ve 114 ayrı giriş kaydı. 114 sûre listesi gerçek dosyaların tamamının dinlendiğini, doğrulandığını veya yeniden dağıtım iznini göstermez. {181-has_n} dilde bu katalogda kaynak veya aday henüz yok. Başka dil, sesli tefsir ve kısmi kayıt tam meal sayılmaz. Yerel ses arşivi sunulmuyor.</p><p><a class="file" href="/dinle">Mevcut QuranEnc oynatıcısı</a> <a href="https://quranenc.com/en/home/api" rel="noopener noreferrer">QuranEnc kaynak</a> · <a href="https://docs.mp3quran.net/quickstart" rel="noopener noreferrer">MP3Quran kaynak</a></p></section><section class="panel"><h2>Dil arşivleri</h2><div class="filters"><label for="qdc-search">Dil / ISO kodu ara</label><input type="search" id="qdc-search" autocomplete="off"><label for="qdc-status">Durum</label><select id="qdc-status"><option value="all">Tüm diller</option><option value="true">Kaynak veya aday var</option><option value="false">Kaynak bekleniyor</option></select><button id="qdc-reset" type="button">Temizle</button></div><p id="qdc-count" role="status">181 / 181 dil</p><p id="qdc-empty" hidden>Sonuç yok.</p><div class="directory">{"".join(cards)}</div></section></main><footer>ISLAMGLOBAL · Ücretsiz · Reklamsız · Takipsiz · İnceleme sürümü</footer></body></html>'''
(site/'quran-audio-languages.html').write_text(page+'\n')
print('181 unique target languages; complete-listed meal',full_n,'any source or candidate',has_n,'missing',181-has_n)
