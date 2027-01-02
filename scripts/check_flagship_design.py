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
assert any(i.get('id')=='home-search' and 'disabled' in i and i.get('autocomplete')=='off' for i in h.inputs)
assert 'ig-find' in js and 'event.preventDefault()' in js
assert 'URLSearchParams(location.search)' in js and 'ig-no-results' in js
assert len(re.findall(r'<a lang="[^"]+"',home))==33
assert len(re.findall(r'class="ig-entry"',home))==23
assert home.count('href="/daily-spiritual.html"') == 1
data=json.loads((site/'curriculum.json').read_text(encoding='utf-8'))
assert len(re.findall(r'<details class="area" id="a\d+">',academy))==len(data['areas'])
assert len(re.findall(r'<li(?: data-scope-withheld="true" hidden)?>\d+\.\d+ · .*?</li>',academy))==sum(len(x['topics']) for x in data['areas'])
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

primary_nav=re.search(r'<nav class="wrap v4-navigation"[^>]*>(.*?)</nav>',home)
assert primary_nav and re.findall(r'href="([^"]+)"',primary_nav.group(1))==['/','/kuran','/akademi','/library','/kaynaklar','/videolar','/muzik.html','/istatistik','/iletisim']
primary_css=(site/'home-v4.css').read_text(encoding='utf-8')
assert '.ig-v4 .v4-navigation{display:grid;grid-template-columns:repeat(5,minmax(0,1fr))' in primary_css
assert '.ig-v4 .v4-navigation{grid-template-columns:repeat(3,minmax(0,1fr))' in primary_css
assert '<a href="/muzik.html">Music (TR)</a>' in (site/'en.html').read_text(encoding='utf-8')

assert len(re.findall(r'class="v4-card"',home))==6
assert 'id="theme"' in h.ids or 'theme' in h.ids
assert 'tabindex="-1"' in home
assert 'Dünya dilleri / World languages' in home and '181 dil kimliği ilk dalgadır' in home
assert 'class="ig-world-direct" href="/world-languages"' in home
assert 'id="home-shahada-title"' in home and 'id="home-voice-text"' in home and 'id="home-voice-text-en"' in home
assert 'Eşhedü en lâ ilâhe illallah ve eşhedü enne Muhammeden abdühû ve resûlüh.' in home and 'Kur’ân âyeti değildir' in home
assert 'src="/home-accessibility.js" defer' in home
voice=(site/'home-accessibility.js').read_text(encoding='utf-8')
assert 'v.localService === true' in voice and "start.addEventListener('click'" in voice
assert not re.search(r'\b(fetch|XMLHttpRequest|WebSocket|SpeechRecognition|getUserMedia|sendBeacon)\b',voice)
assert 'home-voice-stop' in home and 'id="home-voice-status" role="status"' in home
assert all('id="home-access-'+v+'"' in home for v in ('large','contrast','motion','remember','reset','options'))
assert 'id="home-simple-nav"' in home and 'Bu cihazda hatırla' in home
assert 'islamglobal.home.accessibility.v1' in voice and 'localStorage' in voice
assert 'href="/world-languages"' in home
contact=(site/'iletisim.html').read_text(encoding='utf-8')
c=Page(contact)
assert all(label not in home and label in contact for label in ('KÂNİ MERT HÜRSEV', 'RABBİM İLMİMİ ARTIR', 'TAHA:20:114'))
assert '/iletisim' in h.links and '/' in c.links
assert len(c.ids)==len(set(c.ids)) and all(link[1:] in c.ids for link in c.links if link.startswith('#'))
assert not c.forms and 'mesaj göndermez' in contact and 'noindex,follow' in contact
assert '<html lang="tr" dir="ltr">' in contact and '<script' not in contact
assert 'https://quran.com/20/114' in c.links
assert 'id="home-dua"' not in home
stats_page=(site/'istatistik.html').read_text(encoding='utf-8')
assert 'Veri henüz doğrulanmadı.' in stats_page and 'Bilinmeyen değerler sıfır değildir.' in stats_page
assert '181 hedef dil kimliği' in stats_page and '167 mevcut CLDR ISO kimliği ve 14 ek planlanan kimlik' in stats_page
assert 'Mevcut dil girişleri' in stats_page and 'href="/world-languages"' in stats_page
assert 'noindex,follow' in stats_page
assert all(route in h.links for route in ['/kuran','/dinle','/akademi','/marifetullah','/library','/365-okuma','/kaynaklar','/discover'])
assert (site/'home-v4.css').is_file()
print('Homepage v4 structure passed; visual and browser gates remain separate.')

# All primary learning pages use local locale navigation, not the old deployment.
locale_codes={v['code'] for v in json.loads((site/'locales/navigation.json').read_text(encoding='utf-8'))['locales']}
for page in ('index.html','akademi.html','kuran.html','dinle.html','marifetullah.html','365-okuma.html'):
    body=(site/page).read_text(encoding='utf-8')
    local=set(re.findall(r'href="/locale\?lang=([^"]+)"',body))
    direct=locale_codes if page in ('kuran.html','365-okuma.html') else {'tr','en'}
    assert local==locale_codes-direct, page
    assert 'https://islamglobal.pages.dev/lang/' not in body,page
assert 'https://islamglobal.pages.dev/lang/' not in js
print('Local language routes passed; full content translations remain unverified.')

for page in ('languages.html','library.html','vesvese.html'):
    body=(site/page).read_text(encoding='utf-8')
    assert not re.search(r'href="https://islamglobal\.pages\.dev/lang/',body),page
    assert set(re.findall(r'href="/locale\?lang=([^"]+)"',body))<=locale_codes,page
print('Legacy language menu routes passed.')

# Thirty-three Quran index interfaces have dedicated routes, not generic locale entries.
# Verify every selector target, not just the presence of 33 links.
class QuranPage(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.languages=[]; self.root={}; self.main={}; self.feed(text)
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if tag=='html': self.root=a
        if tag=='main': self.main=a
        if tag=='a' and 'lang' in a: self.languages.append(a)
routes={'tr':'/kuran','en':'/kuran-en','es':'/kuran-es','ar':'/kuran-ar','fr':'/kuran-fr','de':'/kuran-de','pt':'/kuran-pt','ru':'/kuran-ru','zh-Hans':'/kuran-zh-Hans','zh-Hant':'/kuran-zh-Hant','hi':'/kuran-hi','bn':'/kuran-bn','ur':'/kuran-ur','id':'/kuran-id','ms':'/kuran-ms','fil':'/kuran-fil','ja':'/kuran-ja','ko':'/kuran-ko','it':'/kuran-it','nl':'/kuran-nl','pl':'/kuran-pl','fa':'/kuran-fa','sw':'/kuran-sw','vi':'/kuran-vi','th':'/kuran-th','ta':'/kuran-ta','te':'/kuran-te','pa':'/kuran-pa','ha':'/kuran-ha','am':'/kuran-am','so':'/kuran-so','uz':'/kuran-uz','uk':'/kuran-uk'}
assert set(routes)==locale_codes, 'every registered locale needs a dedicated index'
expected=dict(routes)
source=json.loads((site/'kuran.json').read_text(encoding='utf-8'))
for code,route in routes.items():
    body=(site/(route[1:]+'.html')).read_text(encoding='utf-8')
    parsed=QuranPage(body)
    assert parsed.root.get('lang')==code, code
    assert parsed.root.get('dir','ltr')==('rtl' if code in ('ar','ur','fa') else 'ltr'), code
    assert len(parsed.languages)==33 and {a['lang']:a.get('href') for a in parsed.languages}==expected, code
    assert [a['lang'] for a in parsed.languages if a.get('aria-current')=='page']==[code], code
    assert parsed.main.get('id')=='main' and parsed.main.get('tabindex')=='-1', code
    assert 'href="'+route+'#main"' in body and 'noindex,follow' in body, code
    rows=re.findall(r'<article class="card" data-filter=""><span class="num">(\d{3}) · (\d+) [^<]+</span><h2(?: lang="tr" dir="ltr")?>([^<]+)</h2><a href="(https://quran\.com/\d+)">[^<]+</a></article>',body)
    assert [(int(n),int(v),name,url) for n,v,name,url in rows]==[(s['number'],s['verses'],s['name'],s['url']) for s in source], code
    assert len(rows)==114 and sum(int(v) for n,v,name,url in rows)==6236, code
print('Thirty-three index interface routes: selector, source data, direction, skip target and noindex passed; content review and live checks separate.')


# Supporting page heading hierarchy — preserve accessible document structure.
class HeadingPage(HTMLParser):
    def __init__(self, text):
        super().__init__(); self.in_main = False; self.headings = []; self.feed(text)
    def handle_starttag(self, tag, attrs):
        if tag == 'main': self.in_main = True
        if self.in_main and tag in ('h1','h2','h3','h4','h5','h6'):
            self.headings.append(int(tag[1]))
    def handle_endtag(self, tag):
        if tag == 'main': self.in_main = False

for page in ('gelistirme.html','istatistik.html','kaynaklar.html','privacy.html','videolar.html','iletisim.html'):
    body = (site/page).read_text(encoding='utf-8')
    levels = HeadingPage(body).headings
    assert levels and levels[0] == 1 and levels.count(1) == 1, page
    assert all(b <= a + 1 for a,b in zip(levels, levels[1:])), page
    assert 'content="noindex,follow"' in body, page
print('Supporting page heading hierarchy: six pages passed; noindex preserved.')

# One H1, no upward level skipping across the complete static HTML inventory.
class GlobalHeadingPage(HeadingPage):
    def handle_starttag(self, tag, attrs):
        if tag in ('h1','h2','h3','h4','h5','h6'):
            self.headings.append(int(tag[1]))
all_heading_pages = sorted(site.rglob('*.html'))
for p in all_heading_pages:
    levels = GlobalHeadingPage(p.read_text(encoding='utf-8')).headings
    assert levels and levels[0] == 1 and levels.count(1) == 1, str(p)
    assert all(b <= a + 1 for a,b in zip(levels, levels[1:])), str(p)
print(f'Global static heading hierarchy: {len(all_heading_pages)} HTML pages passed.')

# English academy is an inventory translation, not an approved lesson translation.
english=(site/'akademi-en.html').read_text(encoding='utf-8')
assert 'lang="en" dir="ltr"' in english and 'noindex,follow' in english
assert 'not completed lessons or scholarly approval' in english
assert re.findall(r'<details class="area" id="(a\d+)">',english)==re.findall(r'<details class="area" id="(a\d+)">',academy)
assert re.findall(r'<li(?: data-scope-withheld="true" hidden)?>(\d+\.\d+) · ',english)==re.findall(r'<li(?: data-scope-withheld="true" hidden)?>(\d+\.\d+) · ',academy)
assert len(re.findall(r'<li(?: data-scope-withheld="true" hidden)?>\d+\.\d+ · ',english))==418
assert len(re.findall(r'<a lang="[^"]+"',english))==33
assert len(Page(english).ids)==len(set(Page(english).ids))
assert '33.6 · Inheritance' in english and '28.6 · Distinguishing waswas and OCD' in english
assert 'href="/akademi-en"' in academy
print('English academy: 44 area IDs, 418 topic IDs and noindex retained; translation awaits review.')

# Localized reading plans preserve every verse link and day.
original_plan=(site/'365-okuma.html').read_text(encoding='utf-8')
assert {a['lang']:a['href'] for a in QuranPage(original_plan).languages}=={c:('/365-okuma' if c=='tr' else '/365-okuma-'+c) for c in locale_codes}, 'Turkish plan menu'
for code in ('en','es','ar','fr','de','pt','ru','zh-Hans','zh-Hant','hi','bn','ur','id','ms','fil','ja','ko','it'):
    localized=(site/f'365-okuma-{code}.html').read_text(encoding='utf-8')
    assert f'lang="{code}" dir="'+('rtl' if code in ('ar','ur','fa') else 'ltr')+'"' in localized
    assert 'noindex,follow' in localized
    assert re.findall(r'data-day="(\d+)"',localized)==re.findall(r'data-day="(\d+)"',original_plan)
    assert re.findall(r'href="(https://quran\.com/[^"]+)"',localized)==re.findall(r'href="(https://quran\.com/[^"]+)"',original_plan)
    assert len(re.findall(r'<a lang="[^"]+"',localized))==33
    assert len(Page(localized).ids)==len(set(Page(localized).ids))
    selector=QuranPage(localized).languages
    plan_routes={c:('/365-okuma' if c=='tr' else '/365-okuma-'+c) for c in locale_codes}
    assert {a['lang']:a['href'] for a in selector}==plan_routes, code
    assert [a['lang'] for a in selector if a.get('aria-current')=='page']==[code], code
    assert 'href="/365-okuma-'+code+'"' in (site/f'kuran-{code}.html').read_text(encoding='utf-8'), code
print('Eighteen localized 365-day reading plans preserve source URLs, day IDs, navigation and noindex.')


# All additional reading interfaces must preserve the exact same canonical day and verse sequence.
extra=json.loads((site/'locales/reading-extra.json').read_text(encoding='utf-8'))
existing={'tr','en','es','ar','fr','de','pt','ru','zh-Hans','zh-Hant','hi','bn','ur','id','ms','fil','ja','ko','it'}
assert set(extra['locales'])==locale_codes-existing
assert len(extra['keys'])==13 and len(set(extra['keys']))==13
all_days=json.loads((site/'365-okuma.json').read_text(encoding='utf-8'))
assert [d['day'] for d in all_days]==list(range(1,366))
expected_verses=[(s['number'],n) for s in source for n in range(1,s['verses']+1)]
actual_verses=[]
for d in all_days:
    assert d['verses']==sum(p['to']-p['from']+1 for p in d['parts'])
    for p in d['parts']:
        actual_verses.extend((p['surah'],n) for n in range(p['from'],p['to']+1))
assert actual_verses==expected_verses and len(actual_verses)==6236
canonical_urls=[p['url'] for d in all_days for p in d['parts']]
for code,values in extra['locales'].items():
    assert len(values)==len(extra['keys']) and all(isinstance(v,str) and v.strip() for v in values)
    labels=dict(zip(extra['keys'],values))
    assert labels['progress'].count('{n}')==1 and labels['target'].count('{day}')==1
    body=(site/f'365-okuma-{code}.html').read_text(encoding='utf-8')
    parsed=QuranPage(body)
    assert parsed.root.get('lang')==code and parsed.root.get('dir')==('rtl' if code=='fa' else 'ltr')
    assert 'noindex,follow' in body and len(Page(body).ids)==len(set(Page(body).ids))
    assert list(map(int,re.findall(r'data-day="(\d+)"',body)))==list(range(1,366))
    assert re.findall(r'href="(https://quran\.com/[^"]+)"',body)==canonical_urls
    assert len(parsed.languages)==33
    assert {v['lang']:v['href'] for v in parsed.languages}=={c:('/365-okuma' if c=='tr' else '/365-okuma-'+c) for c in locale_codes}
    assert [v['lang'] for v in parsed.languages if v.get('aria-current')=='page']==[code]
    assert parsed.main.get('id')=='main' and parsed.main.get('tabindex')=='-1'
    assert all('id="'+i+'"' in body for i in ('progress','reading-meter','reading-next','reading-target-status','reset','theme'))
assert 'const planCodes=new Set(readRoutes.keys());' in (site/'locale.js').read_text(encoding='utf-8')
print('All 33 reading-plan routes now exist; 14 new interface drafts preserve 365 days, 6236 numbered verses and 472 source links. Linguistic review remains pending.')


# Review-only ILM/MAR console: no generated surrogate curriculum or approvals.
review_root=site.parent/'review'/'ilm-mar-console.html'
review_html=review_root.read_text(encoding='utf-8')
review_payload=re.search(r'<script type="application/json" id="inventory-data">([^<]+)</script>',review_html)
assert review_payload
review_data=json.loads(review_payload.group(1))
assert review_data['schema']=='ig-ilm-mar-review/2'
real_areas=json.loads((site/'curriculum.json').read_text(encoding='utf-8'))['areas']
expected_areas=[{'id':a['id'],'title':a['title'],'group':a['group'],'topics':[{'id':f"{a['id']}.{i}",'title':t} for i,t in enumerate(a['topics'],1)]} for a in real_areas]
assert review_data['areas']==expected_areas
real_topics=[t['id'] for a in expected_areas for t in a['topics']]
assert len(real_topics)==len(set(real_topics))==418
assert re.findall(r'data-topic="([^"]+)"',review_html)==real_topics
mar_html=(site/'marifetullah.html').read_text(encoding='utf-8')
real_cards=[]
for i,card in enumerate(re.findall(r'<article class="card">([\s\S]*?)</article>',mar_html),1):
    real_cards.append({'day':i,'title':re.search(r'<h2>(.*?)</h2>',card).group(1),'reference':re.search(r'<span class="num">(.*?)</span>',card).group(1),'url':re.search(r'href="([^"]+)"',card).group(1),'status':'review_pending'})
assert len(real_cards)==30 and review_data['cards']==real_cards
assert review_data['days']==[{'day':i,'card_day':i if i<=30 else None,'lesson_id':None,'status':'starter_review_pending' if i<=30 else 'unassigned'} for i in range(1,366)]
assert list(map(int,re.findall(r'data-day="(\d+)"',review_html)))==list(range(1,366))
proposals=review_data['candidates']
assert len(proposals)==len({p['id'] for p in proposals})==13
assert all(p['topic_id'] in real_topics and p['status']=='unverified_proposal' and p['expert_review'] is None and p['license_review'] is None and p['lesson_body'] is None for p in proposals)
assert 'noindex,nofollow' in review_html and not (site/'ilm-mar-console.html').exists()
assert not re.search(r'<script[^>]+src=|<link[^>]+href=|AudioContext|localStorage',review_html,re.I)
print('ILM/MAR review console: real 44/418 inventory, 30 original starters, 335 unassigned days, 13 unverified proposals, no approval claims.')

# Vesvese research guide: preserve original topics; sources and review boundaries.
vesvese=(site/'vesvese.html').read_text(encoding='utf-8')
assert 'noindex,nofollow' in vesvese
for marker in ('vesvese-kaynak','vesvese-genisletme','vesvese-yardim'):
    assert marker in Page(vesvese).ids
for link in ('https://quran.com/114','https://sunnah.com/bukhari:6664','https://iocdf.org/faith-ocd/living-with-ocd-religious-traditions/islam-and-ocd/','https://www.nice.org.uk/guidance/cg31/chapter/Recommendations','/akademi#a19','/akademi#a28','/world-languages'):
    assert link in Page(vesvese).links
assert len(re.findall(r'<li>',re.search(r'<h2>Alt başlıklar</h2><ul>(.*?)</ul>',vesvese).group(1)))==20
assert len(re.findall(r'<li>',re.search(r'<ul id="vesvese-extra-topics">(.*?)</ul>',vesvese).group(1)))==10
assert 'uzman onayı beklenir' in vesvese and 'kişiye özel fetva veya tanı testi sunmaz' in vesvese
assert not Page(vesvese).forms and '<script' not in vesvese
print('Vesvese review guide: 20 existing and 10 proposed topics, source links and no personal data form; no clinical or scholarly certification.')

# New original-language work and manuscript discovery references are not locally hosted texts.
lib=(site/'library.html').read_text(encoding='utf-8')
lib_list=re.search(r'<ul id="library-catalog">(.*?)</ul>',lib,re.S).group(1)
assert len(re.findall(r'<li(?:\s[^>]*)?>',lib_list))==71
assert lib_list.count('data-source-kind="institutional-reference"')==10
institution_links=re.findall(r'<li data-source-kind="institutional-reference"><a href="([^"]+)"',lib_list)
assert len(set(institution_links))==10
assert 'https://awqatsalah.diyanet.gov.tr/' in institution_links
assert 'Entegrasyon etkin değil.' in lib_list
assert lib_list.count('data-source-kind="manuscript"')==5
assert lib_list.count('data-source-kind="bibliography"')==11
assert lib_list.count('data-source-kind="corpus"')==1
assert 'noindex,follow' in lib and 'tam metin dosyaları yerelde bulunmaz' in lib
assert all(url in Page(lib).links for url in ["https://islamansiklopedisi.org.tr/mefatihul-gayb--razi","https://islamansiklopedisi.org.tr/el-muvafakat","https://islamansiklopedisi.org.tr/el-mufredat--ragib","https://islamansiklopedisi.org.tr/kitabut-tevhid--maturidi","https://islamansiklopedisi.org.tr/el-itkan","https://islamansiklopedisi.org.tr/el-ezkar","https://islamansiklopedisi.org.tr/minhacut-talibin","https://islamansiklopedisi.org.tr/el-minhac","https://islamansiklopedisi.org.tr/menazilus-sairin","https://islamansiklopedisi.org.tr/safii","https://islamansiklopedisi.org.tr/ibn-kayyim-el-cevziyye","https://www.loc.gov/item/2021667384/","https://www.loc.gov/item/2021667288/","https://www.loc.gov/item/2015377135/","https://www.loc.gov/item/2014371007/","https://www.loc.gov/item/2016496618/","https://openiti.org/projects/OpenITI%20Corpus.html"])
assert 'href="/library"' in (site/'alimler.html').read_text(encoding='utf-8')
print('Library: 44 existing records + 17 discovery references + 10 institutional links; no local text or redistribution certification.')

# Approved subtask map and noindex review navigation; not a completion claim.
exp=json.loads((site.parent/'portfolio/islamglobal-expansion-30.json').read_text(encoding='utf-8'))
queue=json.loads((site.parent/'portfolio/work-queue.json').read_text(encoding='utf-8'))
queue_ids={x['id'] for x in queue['epics']+queue['islam_areas']}
assert len(exp['areas'])==30 and [x['id'] for x in exp['areas']]==[f'IGX-{i:02d}' for i in range(1,31)]
assert len({x['title'] for x in exp['areas']})==30
exp_html=(site/'expansion.html').read_text(encoding='utf-8'); exp_page=Page(exp_html)
assert 'noindex,nofollow' in exp_html and not exp_page.forms and '<script' not in exp_html
assert '/expansion.html' in Page((site/'gelistirme.html').read_text(encoding='utf-8')).links
for row in exp['areas']:
    assert row['parent'] in queue_ids and all(a in queue_ids for a in row['area_tasks'])
    assert row['id'] in exp_page.ids and row['route'] in exp_page.links and row['acceptance']
    route,_,anchor=row['route'].partition('#'); path=site/route.lstrip('/'); path=path if path.suffix else path.with_suffix('.html')
    assert path.is_file(), route
    if anchor: assert anchor in Page(path.read_text(encoding='utf-8')).ids, row['route']
    assert row['status']=='source_navigation_prepared' and all(row[k] is None for k in ('implementation_verified','expert_review','license_review','production_verified'))
    assert row['sources'] and all(exp['sources'][key]['url'].startswith('https://') and exp['sources'][key]['url'] in exp_page.links and exp['sources'][key]['redistribution_rights'] is None for key in row['sources'])
assert len(queue['epics'])+len(queue['islam_areas'])+len(queue['vaulta_modules'])+len(queue['crypto_profiles'])==257
print('30 approved expansion subareas mapped; source navigation only, no implementation or publication claim.')

# Foundations: exact five/six structure, existing area mapping, source scope and no completion claim.
foundation=json.loads((site.parent/'portfolio/islamglobal-faith-foundations.json').read_text(encoding='utf-8'))
faith_rows=foundation['entries']
assert [sum(r['group']==g for r in faith_rows) for g in ('islam','iman')]==[5,6]
assert len({r['id'] for r in faith_rows})==11
faith_page_text=(site/'iman-islam.html').read_text(encoding='utf-8'); faith_page=Page(faith_page_text)
# Lesson text must be present in the HTML before scripts run. Index entries are not lessons.
lesson_sections = []
for doc,count in ((faith_page_text,11),(academy,44)):
    rows = doc.split('<div class="ig-lesson">')[1:]
    assert len(rows)==count
    for row in rows:
        body=row.split('</details>',1)[0]
        assert all(f'class="{key}"' in body for key in ('explain','example','citation','quiz','answer'))
        assert re.search(r'<p class="explain">[^<]{125,}</p>',body)
        assert re.search(r'<a rel="noopener noreferrer" href="https://(?:quran\.com|sunnah\.com)/',body)
        assert '<summary>Cevabı göster</summary><p>' in body
        lesson_sections.append(re.search(r'<h4>(.*?)</h4>',body)[1])
assert len(set(lesson_sections))==55
practice=(site/'taharet-namaz.html').read_text(encoding='utf-8')
study_page=Page(practice)
study_targets=re.findall(r'<article id="([^"]+)"',practice)
assert len(study_targets)==len(set(study_targets))==14
assert '<script' not in practice and not study_page.forms and 'noindex,nofollow' in practice
assert 'bağımsız ilmî inceleme bekliyor' in practice
assert len(study_page.ids)==len(set(study_page.ids))
assert all(url[1:] in study_page.ids for url in study_page.links if url.startswith('#'))
study_links=re.findall(r'<li>14\.(\d+) · <a class="sublesson" href="/taharet-namaz.html#([^"]+)">([^<]+)</a></li>',academy)
assert study_links==[(str(i+1),slug,data['areas'][13]['topics'][i]) for i,slug in enumerate(study_targets)]
for card in re.findall(r'<article .*?</article>',practice,re.S):
    assert '<ol>' in card and card.count('<li>')>=3 and '<summary>Cevabı göster</summary>' in card
    assert 'https://sunnah.com/' in card
print("14 individual Taharet ve namaz topics, practice steps, source links and self-checks passed.")

assert 'Ramazan’ın ilk günü açılış' not in home
# The owner's later decision supersedes the old fixed launch date.
assert 'Kesin yayın tarihi henüz ilan edilmedi.' in contact
assert 'Ramazan’ın ilk gününe kadar' not in contact
assert 'Bireyler, gönüllü yazılımcılar' in contact
assert 'yalnızca ülkelerin yetkili İslam' not in contact
assert '/akademi#a5' in h.links and '/iman-islam.html#sehadet' in h.links
print('55 distinct draft lessons and their source links are present. Independent review is still pending.')

assert 'noindex,nofollow' in faith_page_text and '<script' not in faith_page_text and not faith_page.forms
for row in faith_rows:
    assert row['anchor'] in faith_page.ids and '/iman-islam.html#'+row['anchor'] in h.links
    assert all(a in queue_ids for a in row['area_tasks']) and row['parent'] in queue_ids
    assert row['topics'] and all(src['url'] in faith_page.links for src in row['sources'])
    assert row['status']=='planned_review' and all(row[k] is None for k in ('expert_review','license_review','implementation_verified','production_verified'))
assert len(foundation['prophets']['named_traditional_list'])==25 and len(set(foundation['prophets']['named_traditional_list']))==25
assert foundation['prophets']['individual_biographies_verified'] is None and foundation['prophets']['unknown'] in faith_page.links
assert all(x['original_file_verified'] is None for x in foundation['books']['records'])
assert all(x['url'] in faith_page.links for x in foundation['books']['historical_references'])
assert '/iman-islam.html' in h.links and 'foundation-groups' in (site/'home-v4.css').read_text(encoding='utf-8')
print('Faith foundation: 11 planned learning paths, 25 named prophet files and book provenance requirements; no scholarly or full-content approval.')

# 2027 scope: refinements of existing queue; not extra completed jobs.
future=json.loads((site.parent/'portfolio/islamglobal-2027-features.json').read_text(encoding='utf-8'))
features=future['features']
assert len(future['centers'])==15 and len(features)==105
assert [r['id'] for r in features]==[f'IG27-{i:03d}' for i in range(1,106)]
assert len({r['title'] for r in features})==105
old={r['id']:r for r in exp['areas']}
road=(site/'roadmap-2027.html').read_text(encoding='utf-8')
rp=Page(road)
assert 'noindex,nofollow' in road and not rp.forms and '<script' not in road
assert '/roadmap-2027.html' in Page((site/'gelistirme.html').read_text(encoding='utf-8')).links
for r in features:
    assert r['id'] in rp.ids and r['parent']==old[r['expansion']]['parent'] and r['parent'] in queue_ids
    assert r['area_tasks']==old[r['expansion']]['area_tasks'] and r['acceptance']
    assert r['status']=='planned_review' and all(r[k] is None for k in ('implementation_verified','expert_review','license_review','production_verified'))
for center in future['centers']:
    assert sum(r['center']==center['id'] for r in features)==7
media=future['media_exception']
v=(site/'videolar.html').read_text(encoding='utf-8')
m=(site/'muzik.html').read_text(encoding='utf-8')
vp=Page(v); mp=Page(m)
assert media['parent']=='GW-011' and media['production_verified'] is None
assert {'https://www.youtube.com/channel/UCBswj54kWtaTec4j7rqL5BQ','https://www.youtube.com/channel/UCrVP5ajXdOU-NuQbBpKJDsA'}=={c['url'] for c in media['channels']}, 'historical evidence preserved'
assert media['current_routing']['music']['route']=='/muzik.html' and media['current_routing']['video']['route']=='/videolar'
assert {u for u in vp.links if u.startswith('http')}=={'https://www.youtube.com/@hayalhanem/videos?sort=p','https://www.youtube.com/channel/UCaDpCyQiDfjLJ5jTmzZz7ZA'}
assert {u for u in mp.links if u.startswith('http')}=={'https://www.youtube.com/channel/UCrVP5ajXdOU-NuQbBpKJDsA'}
assert 'elfabex' not in v.lower() and 'UCBswj54kWtaTec4j7rqL5BQ' not in m
for body in (v,m):
    assert 'noindex,follow' in body and not re.search(r'<(?:iframe|audio|video|embed|object)\b|\bautoplay\b|\bdownload(?:\s|=|>)',body,re.I)
assert '/muzik.html' in vp.links and '/videolar' in mp.links and '/dinle' in mp.links
assert '/muzik.html' in h.links and '/muzik.html' in Page((site/'en.html').read_text(encoding='utf-8')).links
assert 'risaleinurtv.com' not in (site/'en.html').read_text(encoding='utf-8')
assert 'hastalık tedavisi sağladığı iddia edilmemektedir' in m
print('2027: separate Hayalhanem video and Elfabex Sounds music routes; external only, no production claim.')

# The card retains the verse and two independent controls; no new logo is rendered.
assert '/dua-hands.svg' not in home and '/dua-hands.svg' not in contact
assert 'id="contact-dua-disclosure"><summary>Allah rızası için hayır duası 📿</summary>' in contact
assert 'id="contact-dua-like"' not in contact and 'dua-appreciation' not in contact and '<span>BEĞEN</span>' not in contact
assert 'id="contact-dua-privacy"' in contact and 'sunucuya gönderilmez' in contact
home_css=(site/'home-v4.css').read_text(encoding='utf-8')
assert all(c not in home_css.lower() for c in ('#634276','#ead6ff','#cbb6da','#6d397d','#50335e','#e9b8d8','#f4d9ee','#d5a7d7','#fdf1f8','#9b6bab','#f4e5f5','#482453','#603873','#9e326f'))
print('Logo-free green/white prayer card structure checked.')

# Shared matte/emerald visual tokens; static decoration without external assets.
for css_file in ('academy.css','study.css','style.css'):
    visual=(site/css_file).read_text(encoding='utf-8')
    assert '--ig-matte:#fafdfb' in visual and '--ig-forest:#103c2c' in visual
    assert 'repeating-radial-gradient' in visual and 'var(--ig-spiral)' in visual
for css_file in ('home-v4.css','world-languages.css'):
    assert 'var(--ig-spiral)' in (site/css_file).read_text(encoding='utf-8')
print('Matte/emerald visual tokens and static depth checked.')
# Home copy and the new green, matte white and rose palette are explicit design requirements.
for path in (site/'index.html',site/'en.html',site/'locale.html',site.parent/'deploy/holding-20261230/index.html',site.parent/'deploy/holding-20261230/app/index.html',site.parent/'deploy/holding-20261230/app/compact.html',site.parent/'deploy/holding-20261230/app/tv.html'):
    landing=path.read_text(encoding='utf-8')
    assert not re.search(r'ücretsiz|reklamsız|takipsiz|kaynak odaklı|ad-free|advertisement-free|مجاني',landing,re.I),path
    assert 'noindex,follow' in landing,path
assert 'ücretsiz' in (site.parent/'portfolio/ISLAMGLOBAL-MISSION.md').read_text(encoding='utf-8').lower()
pal=(site/'home-rose.css').read_text(encoding='utf-8')
assert '--home-forest:#123d2e' in pal and '--home-paper:#fffefd' in pal and '--home-rose:#e6b5c4' in pal
def luma(c):
    rgb=[int(c[i:i+2],16)/255 for i in (1,3,5)]
    return sum(w*(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v,w in zip(rgb,(.2126,.7152,.0722)))
for fg,bg in (('#123d2e','#fffefd'),('#196747','#fffefd'),('#8b435e','#f9edf1'),('#536a5a','#f8fbf8'),('#123d2e','#f5e0e8'),('#68354a','#f9edf1'),('#f7e8ee','#174b36'),('#f8cddd','#583545')):
    low,high=sorted((luma(fg),luma(bg)))
    assert (high+.05)/(low+.05)>=4.5,(fg,bg)
print('Seven landing surfaces: no principle slogans, noindex preserved, eight palette text contrasts pass 4.5:1.')


# Sources and practical exercises are part of the same review unit as the pages.
import subprocess
import sys
subprocess.run([sys.executable, str(site.parent/'scripts'/'build_lesson_catalog.py'), '--check'], check=True)
subprocess.run([sys.executable, str(site.parent/'scripts'/'check_lesson_archive.py')], check=True)

# The same HTML runs on review and production hosts. A preview must not
# execute production JS or fetch its icons, even with an empty cache.
from urllib.parse import urlsplit

class ResourceCheck(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.feed(path.read_text(encoding='utf-8'))
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'link' and a.get('rel') == 'canonical':
            return
        for key in (('href',) if tag == 'link' else ('src', 'poster')):
            value = a.get(key)
            if not value:
                continue
            value = value.strip().replace('\\', '/')
            if value.startswith('data:image/') and tag == 'img':
                continue
            url = urlsplit(value)
            assert not (url.scheme or url.netloc or value.startswith('//')), (self.path, value)
            base = site if value.startswith('/') else self.path.parent
            target = (base / url.path.lstrip('/')).resolve()
            assert site in target.parents and target.is_file(), (self.path, value)

pages = list(site.rglob('*.html'))
for path in pages:
    ResourceCheck(path)
print(f'Checked local src, poster and link resources on {len(pages)} HTML pages.')
