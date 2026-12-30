"""Separate institutional references from downloaded and approved editions."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse,html,json,re
ROOT=Path(__file__).resolve().parents[1]
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def safe(u):
    v=urlsplit(u);return v.scheme=='https' and v.netloc and not v.username and not v.password
def validate(data,base,history):
    rows=data['records']; proof=data['verified_publisher_file']
    old={r['source_url'] for r in base['catalogue']}|{r['catalogue'] for r in history['records']}
    assert len(rows)==len({r['id'] for r in rows})==len({r['catalogue'] for r in rows})
    assert all(r['catalogue'] not in old and safe(r['catalogue']) and safe(r['access_source']) and r['local_file'] is None and r['redistribution']=='not_verified' and r['scholarly_review']=='pending' for r in rows)
    assert proof['catalogue'] not in old and all(safe(proof[x]) for x in ('catalogue','publisher_pdf','rights_source'))
    assert proof['local_file'] is None and proof['scholarly_review']=='pending' and proof['status']=='publisher_bytes_verified_private_review_only'
    assert re.fullmatch('[0-9a-f]{64}',proof['publisher_pdf_sha256']) and proof['publisher_pdf_pages']>0 and proof['publisher_pdf_bytes']>0
    # Any future local book is a new separately approved manifest item, not a portal.
    assert all(r['local_file'] is None for r in base['catalogue']+history['records'])
def render(d,base,h):
    e=lambda x:html.escape(str(x),quote=True)
    cards=[]
    for r in d['records']:
        cards.append(f'<article class="panel" id="{e(r["id"])}"><p class="eyebrow">{e(r["category"])}</p><h2>{e(r["title"])}</h2><p>{e(r["note"])}</p><p class="note">Dış kaynak · Yerel kopya yok · Yeniden kullanım izni doğrulanmadı</p><p><a href="{e(r["catalogue"])}" rel="noopener noreferrer">Kurumun kaynağını aç</a> · <a href="{e(r["access_source"])}" rel="noopener noreferrer">Erişim / hak araştırması</a></p></article>')
    r=d['verified_publisher_file']
    evidence=f'<section class="panel" id="{e(r["id"])}"><p class="eyebrow">DOSYA BÜTÜNLÜĞÜ DENETLENDİ · KAYNAK NÜSHA</p><h2>{e(r["title"])}</h2><p>{e(r["author"])} · {e(r["edition"])} · {e(r["category"])}</p><p>{r["publisher_pdf_pages"]} tarama sayfası · {r["publisher_pdf_bytes"]:,} bayt · {e(r["credit"])}</p><p class="note">{e(r["review_note"])}</p><p><a href="{e(r["publisher_pdf"])}" rel="noopener noreferrer">Yayıncının özgün PDF dosyası (harici)</a> · <a href="{e(r["catalogue"])}" rel="noopener noreferrer">Katalog künyesi</a> · <a href="{e(r["rights_source"])}" rel="noopener noreferrer">Koleksiyon hak bildirimi</a></p><details><summary>Dosya SHA-256</summary><code style="overflow-wrap:anywhere">{e(r["publisher_pdf_sha256"])}</code></details></section>'
    return f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Ansiklopediler ve araştırma arşivleri · ISLAMGLOBAL</title><link rel="stylesheet" href="/quran-download.css"></head><body><a class="skip" href="#main">İçeriğe geç</a><header><nav aria-label="Ana menü"><a href="/">ISLAMGLOBAL</a><a href="/library">Kütüphane</a><a href="/tarihi-eserler.html">Tarihî eserler</a><a href="/destek.html">Açık işler</a></nav></header><main id="main" tabindex="-1"><section class="hero"><p class="eyebrow">İSLÂM BİLGİ MİRASI</p><h1>Ansiklopediler ve araştırma arşivleri</h1><p class="lead">Kurumların kaynaklarını konu ve erişim türüne göre bul. Kütüphane, bibliyografya, ansiklopedi, yazma arşivi ve tam metin aynı şey değildir.</p><div class="stats"><div><strong>{len(base["catalogue"])+len(h["records"])}</strong><span>Mevcut eser / kaynak künyesi</span></div><div><strong>{len(d["records"])}</strong><span>Yeni kurumsal kaynak</span></div><div><strong>1</strong><span>Yayıncı PDF baytları denetlendi</span></div><div><strong>0</strong><span>Yerel onaylı özgün eser</span></div></div><p class="note">Hiçbir kurumun desteği, yeniden yayın izni veya ilmî tasdiki varsayılmaz. Bağlantılar kaynakların kendi sitelerine gider; abonelik gerekebilir. 181 dildeki içerik kapsamı henüz doğrulanmamıştır.</p></section>{evidence}{"".join(cards)}<section class="panel"><h2>Arşiv kapsamını genişlet</h2><p><a href="/tarihi-eserler.html">Mevcut kaynak rafları</a> · <a href="/alt-konu-inceleme.html">Alt başlık ve konu araştırması</a> · <a href="/destek.html">Eksik eser ve çeviri katkısı</a></p></section></main><footer>ISLAMGLOBAL · İnceleme sürümü</footer></body></html>\n'''
def main():
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');args=p.parse_args()
    d=load('portfolio/islamglobal-reference-portals.json');b=load('portfolio/islamglobal-offline-library-audit.json');h=load('portfolio/islamglobal-historical-manuscripts.json');validate(d,b,h)
    from copy import deepcopy
    for kind in ('duplicate','approval','local','hash','nonhttps'):
        x=deepcopy(d)
        if kind=='duplicate':x['records'].append(x['records'][0])
        elif kind=='approval':x['records'][0]['redistribution']='approved'
        elif kind=='local':x['verified_publisher_file']['local_file']='unexpected.pdf'
        elif kind=='hash':x['verified_publisher_file']['publisher_pdf_sha256']='not-a-hash'
        elif kind=='nonhttps':x['records'][0]['catalogue']='http://example.org/'
        try:validate(x,b,h)
        except AssertionError:pass
        else:raise AssertionError('accepted '+kind)
    result=render(d,b,h);target=ROOT/'site/ansiklopedi-kaynaklari.html'
    if args.check:assert target.read_text(encoding='utf-8')==result
    else:target.write_text(result,encoding='utf-8')
    print(f"{len(d['records'])} external portals + one inspected publisher PDF; 5 invalid state tests; 0 locally approved source files")
if __name__=='__main__':main()
