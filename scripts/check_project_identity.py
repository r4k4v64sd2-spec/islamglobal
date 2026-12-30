from pathlib import Path
from html.parser import HTMLParser
import json,re,zipfile
root=Path(__file__).resolve().parents[1]
s=root/'site';h=root/'deploy/holding-20261230'
identity=json.loads((s/'project-identity.json').read_text())
assert (s/'project-identity.json').read_bytes()==(h/'project-identity.json').read_bytes()
assert identity['projectName']=='ISLAMGLOBAL' and identity['canonicalPublicProject']=='https://islamglobal.pages.dev/'
assert identity['officialRepository']=='https://github.com/r4k4v64sd2-spec/islamglobal'
assert identity['independentProject'] is True and identity['publicReleaseState']=='preparation_only'
assert all(identity[k] is False for k in ['fullReleaseApproved','affiliationClaimed','trademarkRegistrationClaimed','patentClaimed'])
assert identity['plannedDistinctLanguages']==181
assert 'href="https://islamglobal.pages.dev/"' in (h/'index.html').read_text()
for p in (s/'index.html',s/'en.html',s/'heritage.html',s/'library.html',s/'research.html',s/'protection.html',s/'vesvese.html',h/'index.html'):
    text=p.read_text()
    assert 'href="/project-identity.json"' in text,p
    assert not any(re.search(r'Kâni Mert|KÂNİ MERT|İSLAMBOL',x) for x in re.findall(r'<footer[\s\S]*?</footer>',text)),p
with zipfile.ZipFile(h/'app/islamglobal-hazirlik.zip') as z:
    assert z.read('project-identity.json')==(h/'project-identity.json').read_bytes()
    assert 'href="./project-identity.json"' in z.read('index.html').decode()
print('Canonical project identity, 8 footer links, independence/no trademark-patent claims and offline identity: PASS.')
