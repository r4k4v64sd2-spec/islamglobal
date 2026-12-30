"""Generate a review-only subordinate topic index, not religious lessons."""
from pathlib import Path
from urllib.parse import urlsplit
from collections import defaultdict
import argparse,html,json,re,unicodedata
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def norm(s):return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if not unicodedata.combining(c)).strip()
def validate(catalog, proposals):
    lessons=catalog['lessons']
    by={x['id']:x for x in lessons}
    assert len(by)==len(lessons)==473-len(read('review/islamglobal-editorial-withdrawals.json')['records'])
    assert all(x['refs'] and all(type(i)==int and 0<=i<len(catalog['sources']) for i in x['refs']) for x in lessons)
    rows=proposals['records'];src=proposals['sources']
    assert len(rows)==len({x['id'] for x in rows})==len({norm(x['title']) for x in rows})
    existing={norm(x['title']) for x in lessons}
    for i,r in enumerate(rows,1):
        assert r['id']==f'SUB-{i:04}' and r['parent'] in by and re.fullmatch(r'IG-\d{2}-T\d{3}',r['parent'])
        assert norm(r['title']) not in existing and r['status']=='proposed_review_pending' and r['content_file'] is None
        assert r['refs'] and set(r['refs'])<=set(src) and r['acceptance']
    for v in src.values():
        u=urlsplit(v['url']);assert u.scheme=='https' and u.netloc and not u.username and not u.password
    return by
def render(data,by):
    e=lambda x:html.escape(str(x),quote=True)
    parent_rows=defaultdict(list)
    for r in data['records']:parent_rows[r['parent']].append(r)
    sections=[]
    for parent,rows in sorted(parent_rows.items()):
        parent_title=by[parent]['title'];parent_url=by[parent]['url']
        items=[]
        for r in rows:
            refs=' · '.join('<a href="'+e(data['sources'][s]['url'])+'" rel="noopener noreferrer">'+e(data['sources'][s]['title'])+'</a>' for s in r['refs'])
            items.append(f'<li id="{e(r["id"])}"><strong>{e(r["title"])}</strong> <small>{e(r["id"])} · İnceleme bekliyor</small><p>{e(r["acceptance"])}</p><p>Başvuru: {refs}</p></li>')
        sections.append(f'<section class="panel"><h2><a href="{e(parent_url)}">{e(parent_title)}</a> <small>{e(parent)}</small></h2><ul>{"".join(items)}</ul></section>')
    return f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Alt konu araştırması · ISLAMGLOBAL</title><link rel="stylesheet" href="/quran-download.css"></head><body><a class="skip" href="#main">İçeriğe geç</a><header><nav aria-label="Ana menü"><a href="/">ISLAMGLOBAL</a><a href="/akademi">Akademi</a><a href="/tarihi-eserler.html">İslâm bilgi mirası</a><a href="/destek.html">Açık işler</a></nav></header><main id="main" tabindex="-1"><section class="hero"><p class="eyebrow">MÜFREDAT · KAPSAM ARAŞTIRMASI</p><h1>Alt başlıklar ve açık öğrenme alanları</h1><p class="lead">44 ilim dalı · 418 mevcut konu · {len(by)} kapsam içi ders taslağı. Bu sayfada {len(data['records'])} kaynaklı alt başlık önerisi, mevcut derslere bağlanmıştır.</p><p class="note">2.000 alt başlık hedefi henüz tamamlanmadı. Bir terimin mevcut metinde açıkça bulunmaması, konunun hiçbir yönünün ele alınmadığını kanıtlamaz. Buradaki başlıklar yeni ders metni, ilmî onay veya kişisel fetva değildir. Ana kayıtlar ve mevcut kaynak sayıları değişmez.</p></section>{"".join(sections)}<section class="panel"><h2>İnceleme ve katkı</h2><p>Konunun kapsamını, kaynak edisyonunu, görüş farklılıklarını ve ilgili öğrenme düzeyini ehil uzmanlar birlikte denetleyecek. <a href="/destek.html">Gönüllü katkı ve açık işler</a>.</p></section></main><footer>ISLAMGLOBAL · İnceleme sürümü</footer></body></html>\n'''
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    data=read('portfolio/islamglobal-subtopic-gap-review.json');cat=read('site/ders-katalogu.json');by=validate(cat,data)
    from copy import deepcopy
    for mut in ('parent','duplicate','approval','file','source'):
        bad=deepcopy(data)
        if mut=='parent':bad['records'][0]['parent']='IG-99-T999'
        elif mut=='duplicate':bad['records'][1]['title']=bad['records'][0]['title']
        elif mut=='approval':bad['records'][0]['status']='approved'
        elif mut=='file':bad['records'][0]['content_file']='fake.pdf'
        elif mut=='source':bad['records'][0]['refs']=['unknown']
        try:validate(cat,bad)
        except AssertionError:pass
        else:raise AssertionError('accepted '+mut)
    result=render(data,by);path=ROOT/'site/alt-konu-inceleme.html'
    if args.check:assert path.read_text(encoding='utf-8')==result
    else:path.write_text(result,encoding='utf-8')
    print(f"{len(data['records'])} proposed subtopics; {len(by)} existing lesson IDs; five reject tests; no new lessons or approvals")
if __name__=='__main__':main()
