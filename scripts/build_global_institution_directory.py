"""Country/area equality; only inspected, subject-relevant source references."""
from pathlib import Path
from urllib.parse import urlsplit
import argparse, html, json
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
ALLOWED={'government_religious_affairs','government_mandate','religious_institution','religious_association','fatwa_institution','statutory_religious_council','religious_education','religious_resources','government_council','religious_services_directory','government_prayer_portal','prayer_timetable','prayer_calendar'}
def build():
    d=read('portfolio/islamglobal-world-institution-audit.json');labels=read('portfolio/islamglobal-country-area-labels.json')['labels'];rows=d['rows']
    assert len(rows)==len({r['code'] for r in rows})==250 and set(labels)=={r['code'] for r in rows}
    assert all(r['code_type']=='iso3166_1_alpha2' for r in rows if r['code']!='XK')
    e=lambda s:html.escape(str(s),quote=True)
    blocks=[];regions=sources=0
    for r in sorted(rows,key=lambda x:labels[x['code']].casefold()):
        eligible=[]
        if r['status']=='initial_reference':
            for s in r['sources']:
                if s['verification']!='source_inspected' or s['kind'] not in ALLOWED:continue
                u=urlsplit(s['url']);assert u.scheme=='https' and u.netloc and not u.username and not u.password
                assert s['institutional_endorsement']=='not_obtained' and s['scholarly_approval']=='not_obtained'
                eligible.append(s)
        if eligible:regions+=1;sources+=len(eligible)
        items=''.join(f'<li><a rel="noopener noreferrer" href="{e(s["url"])}">{e(s["name"])}</a> <small>{e(s["review_date"])} · kaynak incelendi; yetki ve onay ayrı</small></li>' for s in eligible)
        body=('<ul>'+items+'</ul>') if eligible else '<p>Bu ölçütlerde henüz doğrulanmış konuya uygun doğrudan kaynak yok. Araştırma kaydı kurum yok anlamına gelmez.</p>'
        blocks.append(f'<details class="language" id="region-{e(r["code"])}" data-ready="{str(bool(eligible)).lower()}" data-search="{e(labels[r["code"]]+" "+r["code"]+" "+" ".join(s["name"] for s in eligible))}"><summary><span><strong>{e(labels[r["code"]])}</strong><small>{e(r["code"])}</small></span><span class="badge">{"Kaynak seçeneği" if eligible else "Araştırma açık"}</span></summary><div class="body">{body}</div></details>')
    content=f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><title>Dünya kurumları ve ülke kaynakları · ISLAMGLOBAL</title><link rel="stylesheet" href="/quran-download.css"><script src="/quran-download.js" defer></script></head><body><a class="skip" href="#main">İçeriğe geç</a><header><nav aria-label="Ana menü"><a href="/">ISLAMGLOBAL</a><a href="/iletisim">İletişim</a><a href="/destek.html">Açık işler</a></nav></header><main id="main" tabindex="-1"><section class="hero"><p class="eyebrow">KÜRESEL KURUM ARAŞTIRMASI</p><h1>Dünya kurumları ve ülke kaynakları</h1><p class="lead">249 ISO ülke/bölge kimliği ve ayrı 1 operasyonel kod. Hiçbir ülkeye ayrıcalık, kurumun evrensel dinî yetkisi veya egemenlik iddiası yoktur.</p><div class="stats"><div><strong>250</strong><span>Ülke/bölge araştırma hedefi</span></div><div><strong>{regions}</strong><span>Bu ölçütte kaynak seçeneği</span></div><div><strong>{sources}</strong><span>İncelenmiş konuya özgü bağlantı</span></div><div><strong>{250-regions}</strong><span>Bu ölçütte araştırma açık</span></div></div><p class="note">Yalnız ilgili birincil kaynaklar ve incelenmiş kayıtlar gösterilir. Bölgesel ofisler, genel coğrafi/hukuki bağlam ve incelenmemiş adaylar genel rehberde yer almaz. Kaynak veya kurum adı ortaklık, izin, ilmî onay ya da dünyadaki bütün yetkili kurumların listesi değildir. Ülkeye özgü ibadet hizmetleri ve mevzuat yalnız ilgili ülke için incelenebilir.</p></section><section class="panel"><h2>Ülke / bölge seç</h2><div class="filters"><label for="qdc-search">Ülke adı (İngilizce), ISO kodu veya kurum ara</label><input id="qdc-search" type="search" autocomplete="off"><label for="qdc-status">Durum</label><select id="qdc-status"><option value="all">Tümü</option><option value="true">Kaynak seçeneği</option><option value="false">Araştırma açık</option></select><button id="qdc-reset" type="button">Temizle</button></div><p id="qdc-count" role="status" data-unit="bölge">250 / 250 bölge</p><p id="qdc-empty" hidden>Sonuç yok.</p><div class="directory">{"".join(blocks)}</div></section></main><footer>ISLAMGLOBAL · İnceleme sürümü</footer></body></html>\n'''
    return content,regions,sources
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--check',action='store_true');a=p.parse_args();s,r,n=build();target=ROOT/'site/dunya-kurumlari.html'
    if a.check:assert target.read_text(encoding='utf-8')==s
    else:target.write_text(s,encoding='utf-8')
    print(f'250 country/area records; {r} with eligible discovered references, {n} links; no partnership claim.')
