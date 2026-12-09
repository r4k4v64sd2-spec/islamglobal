from html.parser import HTMLParser
from pathlib import Path
import json
import re

site=Path(__file__).resolve().parents[1]/'site'
class Page(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.ids=[]; self.links=[]; self.forms=[]; self.inputs=[]; self.feed(text)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a: self.ids.append(a['id'])
        if tag=='a': self.links.append(a.get('href',''))
        if tag=='form': self.forms.append(a)
        if tag=='input': self.inputs.append(a)

home=(site/'index.html').read_text(encoding='utf-8')
academy=(site/'akademi.html').read_text(encoding='utf-8')
js=(site/'academy.js').read_text(encoding='utf-8')
css=(site/'academy.css').read_text(encoding='utf-8')
h=Page(home); a=Page(academy)
for p in (h,a):
    assert len(set(p.ids))==len(p.ids), 'duplicate IDs'
    for link in p.links:
        if link.startswith('#'): assert link[1:] in p.ids, link
assert any(f.get('action')=='/akademi' and f.get('method')=='get' for f in h.forms)
assert any(i.get('name')=='q' and i.get('id')=='home-search' for i in h.inputs)
assert 'URLSearchParams(location.search)' in js and 'ig-no-results' in js
assert len(re.findall(r'<a lang="[^"]+"',home))==33
assert len(re.findall(r'class="ig-entry"',home))==22
data=json.loads((site/'curriculum.json').read_text(encoding='utf-8'))
assert len(re.findall(r'<details class="area" id="a\d+">',academy))==len(data['areas'])
assert len(re.findall(r'<li>\d+\.\d+ · .*?</li>',academy))==sum(len(x['topics']) for x in data['areas'])
assert len(re.findall(r'id="ig-group-\d+"',academy))==8
assert 'بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ' in home
assert 'noindex,follow' in home and 'noindex,follow' in academy
assert '.ig-home .hero' in css and '.ig-academy .toolbar' in css
print('Flagship design structure passed; browser layout and interactions require separate testing.')

# Reading navigation must preserve source entries and plan days.
for name, count in [('kuran.html',114),('marifetullah.html',30),('365-okuma.html',365)]:
    body=(site/name).read_text(encoding='utf-8'); p=Page(body)
    assert len(p.ids)==len(set(p.ids)), name
    assert len(re.findall(r'<article class="card[^"]*"',body))==count, name
    assert len(re.findall(r'<a lang="[^"]+"',body))==33, name
    assert 'id="theme"' in body and 'aria-current="page"' in body
plan=(site/'365-okuma.html').read_text(encoding='utf-8')
assert list(map(int,re.findall(r'data-day="(\d+)"',plan)))==list(range(1,366))
assert 'id="reading-meter"' in plan and 'id="reading-next"' in plan
assert 'id="filter-status"' in (site/'kuran.html').read_text(encoding='utf-8')
assert 'id="edition"' in (site/'dinle.html').read_text(encoding='utf-8')
print('Reading interface structure passed; no playback or browser certification.')

# Persistent navigation and topic-level search — no new religious content.
for page in ('index.html','akademi.html','kuran.html','dinle.html','marifetullah.html','365-okuma.html'):
    body=(site/page).read_text(encoding='utf-8'); parsed=Page(body)
    assert len(parsed.ids)==len(set(parsed.ids)), page
    assert len(re.findall(r'<a lang="[^"]+"',body))==33, page
    nav=re.search(r'<nav class="ig-mobile-nav"[^>]*>(.*?)</nav>',body)
    assert nav and len(re.findall(r'<a href=',nav.group(1)))==5,page
    assert 'viewport-fit=cover' in body,page
assert 'ig-clear-search' in academy and 'ig-clear-search' in js
assert 'el.hidden=!match' in js and 'topics+=count' in js
assert 'safe-area-inset-bottom' in css and 'safe-area-inset-bottom' in (site/'study.css').read_text(encoding='utf-8')
print('Persistent mobile navigation and topic filtering structural checks passed.')

# Homepage v4 keeps functional search, essential routes and the separate stylesheet.
assert 'class="ig-home ig-v4"' in home
assert 'href="/home-v4.css"' in home
assert len(re.findall(r'class="v4-card"',home))==6
assert 'id="theme"' in h.ids or 'theme' in h.ids
assert 'tabindex="-1"' in home
assert 'Dil · 33' in home
assert all(route in h.links for route in ['/kuran','/dinle','/akademi','/marifetullah','/library','/365-okuma','/kaynaklar','/discover'])
assert (site/'home-v4.css').is_file()
print('Homepage v4 structure passed; visual and browser gates remain separate.')

# All primary learning pages use local locale navigation, not the old deployment.
locale_codes={v['code'] for v in json.loads((site/'locales/navigation.json').read_text(encoding='utf-8'))['locales']}
for page in ('index.html','akademi.html','kuran.html','dinle.html','marifetullah.html','365-okuma.html'):
    body=(site/page).read_text(encoding='utf-8')
    local=set(re.findall(r'href="/locale\?lang=([^"]+)"',body))
    direct={'tr','en','es','ar'} if page=='kuran.html' else {'tr','en'}
    assert local==locale_codes-direct, page
    assert 'https://islamglobal.pages.dev/lang/' not in body,page
assert 'https://islamglobal.pages.dev/lang/' not in js
print('Local language routes passed; full content translations remain unverified.')

for page in ('languages.html','library.html','vesvese.html'):
    body=(site/page).read_text(encoding='utf-8')
    assert not re.search(r'href="https://islamglobal\.pages\.dev/lang/',body),page
    assert set(re.findall(r'href="/locale\?lang=([^"]+)"',body))<=locale_codes,page
print('Legacy language menu routes passed.')

# Four Quran index interfaces have dedicated routes, not generic locale entries.
# Verify every selector target, not just the presence of 33 links.
class QuranPage(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.languages=[]; self.root={}; self.main={}; self.feed(text)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='html': self.root=a
        if tag=='main': self.main=a
        if tag=='a' and 'lang' in a: self.languages.append(a)
routes={'tr':'/kuran','en':'/kuran-en','es':'/kuran-es','ar':'/kuran-ar'}
expected={code:routes.get(code,'/locale?lang='+code) for code in locale_codes}
source=json.loads((site/'kuran.json').read_text(encoding='utf-8'))
for code,route in routes.items():
    body=(site/(route[1:]+'.html')).read_text(encoding='utf-8')
    parsed=QuranPage(body)
    assert parsed.root.get('lang')==code, code
    assert parsed.root.get('dir','ltr')==('rtl' if code=='ar' else 'ltr'), code
    assert len(parsed.languages)==33 and {a['lang']:a.get('href') for a in parsed.languages}==expected, code
    assert [a['lang'] for a in parsed.languages if a.get('aria-current')=='page']==[code], code
    assert parsed.main.get('id')=='main' and parsed.main.get('tabindex')=='-1', code
    assert 'href="'+route+'#main"' in body and 'noindex,follow' in body, code
    rows=re.findall(r'<article class="card" data-filter=""><span class="num">(\d{3}) · (\d+) [^<]+</span><h3(?: lang="tr" dir="ltr")?>([^<]+)</h3><a href="(https://quran\.com/\d+)">[^<]+</a></article>',body)
    assert [(int(n),int(v),name,url) for n,v,name,url in rows]==[(s['number'],s['verses'],s['name'],s['url']) for s in source], code
    assert len(rows)==114 and sum(int(v) for n,v,name,url in rows)==6236, code
print('Four index interface routes: selector, source data, direction, skip target and noindex passed; content review and live checks separate.')

# Existing reference guides must remain directly discoverable, separately from UI previews.
from collections import Counter
reference_page = (site/'languages.html').read_text(encoding='utf-8')
reference_links = re.findall(r'<a href="/lang/([^"]+)" lang="([^"]+)"([^>]*)>', reference_page)
assert Counter(code for code, _, _ in reference_links) == Counter(locale_codes-{'tr','en'})
assert all(code == lang for code, lang, _ in reference_links)
assert all('dir="rtl"' in attrs for code, _, attrs in reference_links if code in {'ar','fa','ur'})
assert 'id="reference-guides"' in reference_page and 'noindex,follow' in reference_page
assert set(re.findall(r'href="/locale\\?lang=([^"]+)"', reference_page)) == locale_codes-{'tr','en'}
print('31 direct reference guide links and separate navigation previews passed; deployed guide parity is a separate gate.')
