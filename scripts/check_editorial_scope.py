"""Fail closed when a public unit changes without a recorded relevance decision.
This is an editorial inventory, NOT automatic scholarly approval.
"""
from pathlib import Path
from hashlib import sha256
from urllib.parse import urlsplit
import json,re
ROOT=Path(__file__).resolve().parents[1]
REG=ROOT/'portfolio/islamglobal-editorial-scope.json'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def h(data):return sha256(data).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def lesson_digest(lesson, body, sources):
    return h(canon({'id':lesson['id'],'title':lesson['title'],'question':lesson['question'],'url':lesson['url'],'body':body,'sources':[sources[i] for i in lesson['refs']]}))
def asset_inventory():
    return {str(p.relative_to(ROOT)):h(p.read_bytes()) for base in ('site','deploy/holding-20261230') for p in sorted((ROOT/base).rglob('*')) if p.is_file()}
def validate(reg,cat,body,assets,withdrawn):
    assert reg['schema']==1 and reg['policy']=='only_direct_islamic_relevance_or_necessary_support'
    assert reg['approval']=='editorial_scope_only_not_scholarly_or_rights_approval'
    lesson_rows={x['id']:x for x in reg['lessons']};asset_rows={x['path']:x for x in reg['assets']}
    assert len(lesson_rows)==len(reg['lessons'])==len(cat['lessons'])
    assert len(asset_rows)==len(reg['assets'])==len(assets)
    assert set(asset_rows)==set(assets) and set(body)==set(lesson_rows)
    assert not set(withdrawn)&set(lesson_rows)
    rationale=reg['rationales']
    used=set()
    for l in cat['lessons']:
        r=lesson_rows[l['id']]
        assert r['category'] in ('core_islamic','applied_islamic','necessary_context') and r['rationale'] in rationale
        assert r['approval']=='pending_independent_review'
        assert r['digest']==lesson_digest(l,body[l['id']],cat['sources']),l['id']
        assert l['refs']
        used.update(l['refs'])
    assert used==set(range(len(cat['sources']))), 'unused source'
    for path,digest in assets.items():
        r=asset_rows[path]
        assert r['purpose'] in ('islamic_learning','support_or_tools','reference_and_governance','presentation_assets','public_preparation')
        assert r['review']=='scope_recorded_not_content_approval' and len(r['reason'].strip())>=20
        assert r['sha256']==digest,path
    assert all(len(v.strip())>=25 for v in rationale.values())
    return len(lesson_rows),len(asset_rows)
def main():
    reg=read(REG);cat=read(ROOT/'site/ders-katalogu.json');body=read(ROOT/'site/ders-metinleri.json')
    withdrawn=read(ROOT/'review/islamglobal-editorial-withdrawals.json')['records'];ids={r['id'] for r in withdrawn}
    assert len(ids)==len(withdrawn) and all(r['action']=='excluded_from_public_lessons' for r in withdrawn)
    found={r['id'] for r in cat['lessons']};assert not ids&found
    for r in withdrawn:
        assert re.fullmatch('[0-9a-f]{64}',r['old_body_sha256'])
        page,slug=r['public_route'].lstrip('/').split('#',1)
        text=(ROOT/'site'/page).read_text()
        m=re.search(r'<article id="'+re.escape(slug)+r'"[^>]*>(.*?)</article>',text,re.S)
        assert m and 'Kapsam incelemesi' in m[1] and 'https://' not in m[1] and 'ig-trace' not in m[1]
    # Derived compact cards must not reproduce withdrawn lesson bodies.
    watch=(ROOT/'site/kisa.html').read_text()
    watch_links=re.findall(r'<details class="mini-card">.*?<a href="([^"]+)"',watch,re.S)
    retained=[l['url'] for l in cat['lessons'] if re.fullmatch(r'IG-(?:2[789]|3[0-9]|4[01234])-T\d+',l['id'])]
    assert len(watch_links)==len(set(watch_links))==168
    assert watch_links==retained
    assert not set(watch_links)&{r['public_route'] for r in withdrawn}
    academy=(ROOT/'site/akademi.html').read_text()
    assert not re.search(r'data-term="[^"]*(?:ŞÖNİM|\b112\b|\b911\b|\b183\b)[^"]*"',academy)
    assets=asset_inventory()
    n,m=validate(reg,cat,body,assets,ids)
    # Fail on unreviewed new asset, replacement, changed lesson, approval claim.
    from copy import deepcopy
    for bad in ('asset','extra','body','approval','unknown_rationale'):
        a=assets.copy();b=body.copy();r=deepcopy(reg)
        if bad=='asset':a[next(iter(a))]='0'*64
        elif bad=='extra':a['site/unknown.html']='0'*64
        elif bad=='body':b[next(iter(b))]+=' unreviewed'
        elif bad=='approval':r['lessons'][0]['approval']='approved'
        else:r['lessons'][0]['rationale']='unknown'
        try:validate(r,cat,b,a,ids)
        except AssertionError:pass
        else:raise AssertionError('accepted '+bad)
    print(f'{n} content records, {m} public artifacts, {len(ids)} withdrawn topics, 5 negative checks; scholarly/rights decisions still pending.')
if __name__=='__main__':main()
