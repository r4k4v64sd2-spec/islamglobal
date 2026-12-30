import json,pathlib
from html.parser import HTMLParser
root=pathlib.Path(__file__).resolve().parents[1]
d=json.loads((root/'portfolio/islamglobal-quran-audio-directory.json').read_text())
targets=json.loads((root/'portfolio/islamglobal-quran-download-catalog.json').read_text())['targets']
assert len(d['rows'])==181 and {r['iso6393'] for r in d['rows']}=={r['iso6393'] for r in targets}
full=lambda r:any(s['kind']=='meal_audio' and s['coverage']=='publisher_listed_complete' for s in r['sources'])
assert sum(map(full,d['rows']))==d['publisher_listed_full_meal_languages']
assert sum(bool(r['sources']) for r in d['rows'])==d['target_with_any_source_or_lead']
assert d['target_with_any_source_or_lead']+d['no_source_or_lead']==181
assert d['independently_approved_audio_languages']==0
assert len(d['audio_manifest_sources'])==2 and all(x['expected_coordinates_exact'] for x in d['audio_manifest_sources'].values())
sources=[s for r in d['rows'] for s in r['sources']]
assert sum(s['provider']=='QuranEnc' for s in sources)==13
assert sum(s['provider']=='MP3Quran' for s in sources)==22
sup=[s for s in sources if s['provider']=='EDC Quran Translations']
assert len(sup)==8 and all(s['index_evidence']['surahs']==list(range(1,115)) and s['audio_rights'].startswith('source_link_only;') for s in sup)
assert next(s for s in sup if s['edition']=='edc-swa')['kind']=='tafsir_audio'
portal_config=json.loads((root/'portfolio/islamglobal-quran-audio-portals.json').read_text())['editions']
portals=[s for s in sources if s['edition'] in {e['edition'] for e in portal_config}]
assert len(portals)==len(portal_config) and all(s['coverage'] in ('publisher_portal','discovery_only','publisher_listed_complete') for s in portals)
nor=next(s for s in portals if s['edition']=='nor-koranstiftelsen');assert nor['coverage']=='publisher_listed_complete' and nor['index_evidence']['surahs']==list(range(1,115)) and nor['index_evidence']['chapter_enclosure_count']==114 and nor['index_evidence']['audio_bytes_verified'] is False
assert all(s['coverage']!='publisher_listed_complete' for s in portals if s['edition']!='nor-koranstiftelsen')
assert all(s['audio_rights'].startswith('source_link_only;') for s in portals)

assert all(s['kind']!='meal_audio' for s in sources if s['edition']=='ky-mukhtasar')
assert all(s['coverage']!='publisher_listed_complete' for s in sources if s['edition'] in ('el-abdullah-basfar','hu-ali-hudhaifi','pt-ali-hudhaifi'))
class P(HTMLParser):
 def __init__(self):super().__init__();self.ids=set();self.links=set()
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='details':
   assert a['data-iso'] not in self.ids;self.ids.add(a['data-iso'])
  if tag=='a':self.links.add(a['href'])
  if tag in ('script','link'):assert (a.get('src') or a.get('href')).startswith('/')
  assert tag not in ('audio','iframe','video')
p=P();p.feed((root/'site/quran-audio-languages.html').read_text())
assert len(p.ids)==181 and all(s['url'] in p.links for s in sources)
assert all(s.get('sample_url') in p.links for s in sources if s.get('sample_url'))
html=(root/'site/dinle.html').read_text();assert 'href="/quran-audio-languages.html"' in html
assert all(f'value="{k}"' in html for k in ('chinese_suliman','assamese_rafeeq'))
print('181 audio language records; 13 QuranEnc and 22 MP3Quran entries; partial/tafsir and approval guards passed.')
