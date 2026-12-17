import json
from html.parser import HTMLParser
from pathlib import Path
p=Path(__file__).resolve().parent
class Audit(HTMLParser):
    def __init__(self):
        super().__init__(); self.ids=set(); self.refs=[]; self.external=[]; self.buttons=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        assert not any(k.startswith('on') for k in a), 'Inline event handler'
        assert tag not in ('iframe','base','form'), 'Unsafe or unnecessary form/frame/base'
        if 'id' in a:
            assert a['id'] not in self.ids, 'Duplicate ID'; self.ids.add(a['id'])
        if tag=='a' and a.get('href','').startswith('#'): self.refs.append(a['href'][1:])
        if tag in ('script','link') and ('src' in a or 'href' in a):
            ref=a.get('src',a.get('href'))
            if tag=='link' and a.get('rel')=='canonical': assert ref=='https://neuropediaglobal.onrender.com/'
            else: assert ref in ('app.js','style.css'), 'External dependency'
        if tag=='button' and 'disabled' in a:self.buttons+=1
html=(p/'public/index.html').read_text()
a=Audit();a.feed(html)
assert set(a.refs)<=a.ids, 'Broken internal anchor'
assert a.buttons==2, 'Unconfigured login must fail closed'
assert 'noindex,nofollow' in html
assert 'Content-Security-Policy' in html
assert 'form-action' in html
assert all(v not in html for v in ('2.5PB','Your Brain Age Is','Love frequency','84-90%','High-dose SSRIs'))
d=json.loads((p/'content-catalog.json').read_text())
assert len(d['regions'])==9 and len(d['chemistry'])==20 and len(d['conditions'])==22 and len(d['books'])==12
assert d['locales']==['en','tr']
assert len({x[0] for x in d['conditions']})==22
assert d['review']=='editorial_draft_not_clinician_reviewed'
js=(p/'public/app.js').read_text()
assert all(v not in js for v in ('localStorage','sessionStorage','indexedDB','innerHTML','eval(','fetch('))
import re
assert set(re.findall(r"\$\('([^']+)'\)",js))<=a.ids, 'JS references missing HTML element'
print('PASS: static structure, catalog counts, internal anchors, security and privacy gates; browser interaction testing is separate.')

assert len(d['condition_guides'])==22 and len(d['academy_modules'])==12
assert sum(x['topic_specific'] for x in d['condition_guides'])==22
assert 'id="share-copy"' in html and 'id="academy"' in html
assert 'navigator.share' in js

assert 'name="referrer" content="no-referrer"' in html
assert 'id="privacy"' in html
assert all(x['clinical_review']=='pending' for x in d['condition_guides'])
assert all(x['url'].startswith('https://') for x in d['condition_guides'])

# Language and medical release gates: target is NOT launched content.
gate=json.loads((p/'locale-release-gate.json').read_text(encoding='utf-8'))
assert gate['project']=='neuropediaglobal'
assert gate['target_locale_count']==181
assert gate['available_content_locales']==d['locales']==['en','tr']
assert gate['available_content_review']==d['review']=='editorial_draft_not_clinician_reviewed'
assert gate['public_medical_approval'] is False
assert gate['untranslated_locales_publicly_enabled'] is False
assert gate['medical_advice_or_diagnosis_enabled'] is False
assert gate['oauth_enabled'] is False
assert set(gate['locale_release_gate'])=={
    'verified_translations','medical_review','article_source_review',
    'licensing','accessibility_and_rtl','privacy_and_security',
    'browser_and_device_tests','rollback_readiness'
}
assert all(v=='required' for v in gate['locale_release_gate'].values())
print('PASS: 181-locale TARGET is declared; only 2 editorial-only preview locales exist and unsafe release gates fail closed.')
