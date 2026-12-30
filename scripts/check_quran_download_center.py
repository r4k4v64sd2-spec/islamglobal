import json,re, pathlib, sys
from html.parser import HTMLParser
from urllib.parse import urlsplit
from build_quran_download_center import targets, safe, safe_supplement, verified_pdf
root=pathlib.Path(__file__).resolve().parents[1]
d=json.loads((root/'portfolio/islamglobal-quran-download-catalog.json').read_text())
assert d['target_identities']==181 and len(d['targets'])==181
assert {x['iso6393'] for x in d['targets']}==set(targets)
assert d['matched_translation_identities']==sum(bool(x['editions']) for x in d['targets'])
assert d['matched_editions']==sum(len(x['editions']) for x in d['targets'])
assert d['publisher_catalog_editions']==d['matched_editions']+len(d['unmatched_publisher_editions'])
assert d['target_with_publisher_option']==d['matched_translation_identities']+d['arabic_publisher_portal']+d['supplemental_target_identities']
sup=[e for t in d['targets'] for e in t['supplemental_editions']]
assert len(sup)==d['supplemental_editions']
assert len({e['iso6393'] for e in sup})==len(sup)
assert all(safe_supplement(e) and verified_pdf(e) and e['rights']=='link_only; redistribution unverified' for e in sup)
for bad in ('https://idmsa.org.evil.invalid/downloads/a.pdf','http://idmsa.org/downloads/a.pdf','https://idmsa.org/downloads/a.pdf?x=y'):
 assert not safe_supplement({**sup[0],'pdf':bad})
mon=next(e for e in sup if e['iso6393']=='mon')
for bad in (mon['pdf']+'&extra=x',mon['pdf'].replace('4167_1.pdf','other.pdf'),mon['pdf'].replace('https://','http://')):
 assert not safe_supplement({**mon,'pdf':bad})
assert not verified_pdf({**mon,'file_get_status':206})
assert d['supplemental_target_identities']==sum(bool(t['supplemental_editions']) for t in d['targets'])
assert all(not t['editions'] for t in d['targets'] if t['supplemental_editions'])
by_iso={t['iso6393']:t for t in d['targets']}
assert [e['key'] for e in by_iso['ckb']['editions']]==['kurdish_bamoki']
assert by_iso['kur']['editions']==[] and len(by_iso['kur']['supplemental_editions'])==1
assert 'Kurmanji (kmr)' in by_iso['kur']['supplemental_editions'][0]['edition_note']
assert len({e['key'] for t in d['targets'] for e in t['editions']})==d['matched_editions']
assert all(verified_pdf(e) and e['full_text_review']=='pending' for e in sup)
head=json.loads((root/'portfolio/islamglobal-quran-download-head-evidence.json').read_text())['results']
assert len(head)==len({e['key'] for e in head})==d['matched_editions']
assert all(e['status']==200 and int(e['content_length'])>0 for e in head)
assert d['target_missing']+d['target_with_publisher_option']==181
assert d['local_approved_downloads']==d['local_files']==0 and d['independent_review']=='pending'
assert [x['iso6393'] for x in d['targets'] if x['arabic_portal']]==['ara']
urls={u for r in d['targets'] for e in r['editions'] for u in e['formats'].values()}
assert all(safe(u) for u in urls)
assert not any(x['editions'] for x in d['targets'] if x['iso6393']=='ful')
assert any(e['language_code']=='tl' for x in d['targets'] if x['iso6393']=='fil' for e in x['editions'])
class P(HTMLParser):
 def __init__(self): super().__init__(); self.cards={}; self.links=set()
 def handle_starttag(self,t,attrs):
  a=dict(attrs)
  if t=='details' and a.get('class')=='language':
   assert a['data-iso'] not in self.cards;self.cards[a['data-iso']]=a['data-ready']
  if t=='a': self.links.add(a['href'])
  if t in ('script','link'):assert (a.get('src') or a.get('href')).startswith('/')
p=P();p.feed((root/'site/quran-download.html').read_text())
assert p.cards=={x['iso6393']:str(bool(x['editions'] or x['supplemental_editions'] or x['arabic_portal'])).lower() for x in d['targets']}
assert urls <= p.links
assert all(e['pdf'] in p.links and e['catalog'] in p.links for e in sup)
assert all(not u.startswith('https://quranenc.com/downloads/') or u in urls for u in p.links)
for f in ('index.html','kuran.html','offline-library.html'): assert 'href="/quran-download.html"' in (root/'site'/f).read_text()
print(f'Quran download directory: {len(p.cards)} unique language identities, {len(urls)} publisher-listed format URLs, {d["target_missing"]} pending, no local approval claim.')
