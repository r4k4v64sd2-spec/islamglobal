"""Check actual shareable and offline media kit navigation, not publication."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import zipfile
root=Path(__file__).resolve().parents[1]
holding=root/'deploy/holding-20261230'
class Markup(HTMLParser):
    def __init__(self):
        super().__init__();self.langs=[];self.links=[];self.scripts=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='article':self.langs.append((a.get('lang'),a.get('dir')))
        if tag in ('a','link') and a.get('href'):self.links.append(a['href'])
        if tag=='script':self.scripts+=1
def audit(s):
    m=Markup();m.feed(s);assert m.langs==[('tr','ltr'),('en','ltr'),('ar','rtl'),('es','ltr')]
    assert not m.scripts and 'noindex,follow' in s and 'full service is in preparation' in s and '181' in s
    assert all(not urlsplit(x).netloc for x in m.links)
    return m
for base in (holding,root/'site'):
    m=audit((base/'media-kit.html').read_text())
    for link in m.links:
        path=urlsplit(link).path.lstrip('/')
        if not path:continue
        p=base/path
        assert p.is_file() or p.with_suffix('.html').is_file(),str(p)
with zipfile.ZipFile(holding/'app/islamglobal-hazirlik.zip') as z:
    assert not z.testzip()
    assert len(z.namelist())==14 and "project-identity.json" in z.namelist()
    assert 'href="./media-kit.html"' in z.read('index.html').decode()
    m=audit(z.read('media-kit.html').decode())
    for link in m.links:
        path=urlsplit(link).path
        assert not path.startswith('/') and (not path or path.removeprefix('./') in z.namelist()),link
    print('4 multilingual outreach notices; live-candidate links and offline bundle verified; publication not claimed.')
