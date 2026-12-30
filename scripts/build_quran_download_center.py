"""Build metadata-only publisher directory. No translation text is copied."""
import json, html, re, datetime, pathlib, sys
from urllib.parse import urlsplit
ROOT=pathlib.Path(__file__).resolve().parents[1]
site=ROOT/'site'
def read(p):return json.loads(p.read_text())
def esc(s):return html.escape(str(s),quote=True)
base=read(site/'locales/current-languages.json')['rows']
extra=read(site/'locales/language-goal-extension.json')['rows']
targets={}
for r in base+extra:
    k=r['iso6393']; tag=r.get('tag',r.get('proposedTag'))
    targets.setdefault(k,{'name':r['name'],'tags':[]})['tags'].append(tag)
    if k=='zho':targets[k]['name']='Chinese'
assert len(targets)==181
tags={t:k for k,r in targets.items() for t in r['tags']}
# Filipino is explicitly labelled Filipino (Tagalog) by this publisher.
# Fula source uses generic ff, not verified for the target Adlam script.
# QuranEnc's generic ku Bamoki edition is explicitly Sorani in the King Fahd/IslamHouse catalogue.
# The separate kur macro row is a Kurmanji source option, not whole-macrolanguage parity.
formats={'PDF':'pdf_url','PDF (yalnız meal)':'pdf_pure_url','PDF (telefon)':'pdf_mobile_url','EPUB':'epub_url','CSV':'csv_url','XML':'xml_url','Excel':'excel_url','SQLite ZIP':'database_url'}
def safe(url):
    u=urlsplit(url)
    return u.scheme=='https' and u.netloc=='quranenc.com' and u.path.startswith('/downloads/') and not u.query and not u.fragment
def safe_supplement(e):
    p=urlsplit(e['pdf']); c=urlsplit(e['catalog'])
    if e.get('iso6393')=='mon' and e['pdf']=='https://dijital.diyanet.gov.tr/File/Download?id=4167&path=4167_1.pdf' and e['catalog']=='https://dijital.diyanet.gov.tr/Kitaplik/kuran-kitapligi/kuran-i-kerim-mogolca-meali?id=4167':return True
    if not all(u.scheme=='https' and not u.username and not u.password and not u.query and not u.fragment for u in (p,c)):return False
    if not p.path.lower().endswith('.pdf'):return False
    if p.netloc=='d1.islamhouse.com':
        return p.path.startswith('/data/') and c.netloc in ('islamhouse.com','stage.islamhouse.com') and bool(re.fullmatch(r'/[a-z]{2}/books/[0-9]+/?',c.path))
    if p.netloc in ('idmsa.org','www.idmsa.org'):
        return p.path.startswith('/downloads/') and c.netloc in ('idmsa.org','www.idmsa.org') and c.path.startswith('/publications/')
    if p.netloc=='www.grandmufti.bg':
        return p.path.startswith('/images/news/') and c.geturl()==p.geturl()
    if p.netloc=='bibliotekamuzulmanska.pl':
        return p.path.startswith('/wp-content/uploads/') and c.netloc==p.netloc and c.path=='/koran-pl-arab-2021/'
    if p.netloc=='koran.sk':
        return p.path.startswith('/wp-content/uploads/') and c.netloc==p.netloc and c.path=='/'
    if p.netloc in ('cpsglobal.org','www.cpsglobal.org'):
        return p.path.startswith('/sites/default/files/') and c.netloc in ('cpsglobal.org','www.cpsglobal.org') and (c.path=='/quran-list-view' or c.path in ('/content/czech','/content/danish','/content/hebrew'))
    return False
def verified_pdf(e):
    if e.get("file_head_status")==200:
        return e.get("file_head_content_type")=="application/pdf" and e.get("file_head_bytes",0)>0
    return (e.get("iso6393")=="mon" and e.get("file_head_status")==405 and e.get("file_get_status")==200
            and e.get("file_get_content_type")=="application/pdf" and e.get("file_get_bytes",0)>0 and safe_supplement(e))
def build(raw):
    out={k:[] for k in targets};unmatched=[]
    for x in raw['translations']:
        code=x['language_iso_code']; k=tags.get(code)
        if code=='tl' and 'Filipino' in x['title'] and 'Tagalog' in x['title']:k='fil'
        if code=='ku' and x['key']=='kurdish_bamoki':k='ckb'
        fs={label:x[field] for label,field in formats.items() if x.get(field)}
        assert all(safe(u) for u in fs.values()),x['key']
        row={'key':x['key'],'language_code':code,'title':x['title'],'version':x['version'],'updated_utc':datetime.datetime.fromtimestamp(x['last_update'],datetime.timezone.utc).date().isoformat(),'formats':fs}
        if k:out[k].append(row)
        else:unmatched.append(row)
    return out,unmatched
def main():
    snapshot=read(pathlib.Path(sys.argv[1]))
    out,unmatched=build(snapshot)
    supplements=read(ROOT/'portfolio/islamglobal-quran-download-supplements.json')['editions']
    sup={k:[] for k in targets}
    for e in supplements:
        assert e['iso6393'] in targets and not out[e['iso6393']]
        assert safe_supplement(e)
        assert verified_pdf(e) and e['full_text_review']=='pending' and e['rights']=='link_only; redistribution unverified'
        sup[e['iso6393']].append(e)
    n=sum(bool(v) for v in out.values()); editions=sum(map(len,out.values()))
    sn=sum(bool(v) for v in sup.values())
    arabic=1 if 'ara' in targets and not out['ara'] else 0
    total=n+arabic+sn
    assert total<=181
    data={'snapshot_date':'2026-12-30','source':'https://quranenc.com/api/v1/translations/list/?localization=en','terms':'https://quranenc.com/en/home/about/conditions','target_identities':181,'publisher_catalog_editions':len(snapshot['translations']),'publisher_catalog_language_codes':len({x['language_iso_code'] for x in snapshot['translations']}),'matched_translation_identities':n,'matched_editions':editions,'supplemental_target_identities':sn,'supplemental_editions':len(supplements),'arabic_publisher_portal':arabic,'target_with_publisher_option':total,'target_missing':181-total,'local_approved_downloads':0,'local_files':0,'independent_review':'pending','matching_note':'Exact target tags plus explicitly publisher-labelled Filipino (Tagalog); Bamoki ku is Sorani (ckb), the separate kur macro row has a Kurmanji edition (kmr), not whole-macro parity; generic Fula not mapped to Adlam; macro language match not script coverage','targets':[{'iso6393':k,**v,'editions':out[k],'supplemental_editions':sup[k],'arabic_portal':k=='ara'} for k,v in targets.items()],'unmatched_publisher_editions':unmatched}
    (ROOT/'portfolio/islamglobal-quran-download-catalog.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')
    cards=[]
    for k,v in sorted(targets.items(),key=lambda x:(not (out[x[0]] or sup[x[0]] or x[0]=='ara'),x[1]['name'].casefold())):
        has=bool(out[k] or sup[k] or k=='ara'); entries=[]
        if k=='ara':
            entries.append('<p><strong>Arapça asıl metin · Tanzil</strong></p><p>Yayıncının TXT/XML indirme sayfası. Özgün metin değiştirilmez; kaynak ve telif bildirimi korunur.</p><p><a class="file" href="https://tanzil.net/download/" rel="noopener noreferrer">Yayıncıdan indir</a> <a href="https://tanzil.net/docs/Text_License" rel="noopener noreferrer">Lisans</a></p>')
        for e in out[k]:
            links=' '.join(f'<a class="file" href="{esc(u)}" rel="noopener noreferrer" aria-label="{esc(e["title"]+" — "+label)}">{esc(label)}</a>' for label,u in e['formats'].items())
            entries.append(f'<div class="edition"><p lang="en"><strong>{esc(e["title"])}</strong></p><p class="small">QuranEnc · Sürüm {esc(e["version"])} · Yayıncı güncellemesi {esc(e["updated_utc"])} UTC</p><div class="files">{links}</div></div>')
        for e in sup[k]:
            entries.append(f'<div class="edition"><p lang="en"><strong>{esc(e["title"])}</strong></p><p class="small">{esc(e["publisher"])} · Kayıt tarihi {esc(e["catalog_attachment_date"] or "belirlenmedi")} · {esc(e.get("edition_note",""))} · Güncel baskı, tam metin incelemesi ve yeniden dağıtım onayı bekleniyor.</p><p><a href="{esc(e["catalog"])}" rel="noopener noreferrer">Kaynak ve künye</a> · <a class="file" href="{esc(e["pdf"])}" rel="noopener noreferrer">PDF (yayıncı kataloğu)</a></p></div>')
        if not has:entries.append('<p>Bu hedef dil için eşleşen yayıncı indirme kaydı henüz doğrulanmadı. Yapay zekâ meali veya başka dil dosyası yerine konulmaz.</p>')
        if k=='ckb':entries.append('<p class="small">Bamoki baskısının yayıncı kodu ku; King Fahd/IslamHouse künye kaydı Soranice olarak tanımlar. <a href="https://islamhouse.com/ar/books/412678/" rel="noopener noreferrer">Künye kanıtı</a>.</p>')
        if k in ('zho','kur','aze','swa','aka','fil'):entries.append('<p class="small">Dil eşlemesi, bütün lehçe veya yazı sistemi varyantlarının doğrulandığı anlamına gelmez.</p>')
        cards.append(f'<details class="language" data-ready="{str(has).lower()}" data-iso="{esc(k)}" data-search="{esc(v["name"]+" "+" ".join(v["tags"])+" "+k+(" Türkçe Turkish" if k=="tur" else "")+(" Arapça Arabic" if k=="ara" else ""))}"><summary><span><strong lang="en">{esc(v["name"])}</strong><small>{esc(k)} · {esc(", ".join(v["tags"]))}</small></span><span class="badge">{"Yayıncı bağlantısı" if has else "Kaynak bekleniyor"}</span></summary><div class="body">{"".join(entries)}</div></details>')
    page=f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><meta name="description" content="181 dil Kur’an ve meal indirme hedefi; kaynak yayıncı, sürüm, dosya türü ve doğrulama durumu."><title>Kur’an indirme merkezi · ISLAMGLOBAL</title><link rel="stylesheet" href="/quran-download.css"><script src="/quran-download.js" defer></script></head><body><a class="skip" href="#main">İçeriğe geç</a><header><nav aria-label="Ana menü"><a href="/">ISLAMGLOBAL</a><a href="/kuran">Kur’an</a><a href="/offline-library.html">Çevrimdışı kitaplık</a></nav></header><main id="main" tabindex="-1"><section class="hero"><p class="eyebrow">KUR’AN-I KERÎM · ÖZGÜN KAYNAKLAR</p><h1>Kur’an indirme merkezi</h1><p class="lead">Hedefimiz: 181 dilde ücretsiz, reklamsız ve güvenilir Kur’an meali erişimi. Arapça Kur’an asıl metindir; diğer diller anlam çevirisidir.</p><div class="stats"><div><strong>181</strong><span>Hedef dil</span></div><div><strong>{total}</strong><span>Yayıncı seçeneği olan dil</span></div><div><strong>{181-total}</strong><span>Kaynak bekleyen dil</span></div><div><strong>0</strong><span>ISLAMGLOBAL onaylı yerel dosya</span></div></div><p class="note">30 Aralık 2026 kataloğu: QuranEnc {n} hedef dilde {editions} eşleşen meal baskısı listeliyor; ayrıca yayıncı/kurumsal kataloglarda {sn} hedef dil için PDF kaydı ve Arapça için Tanzil portalı var. QuranEnc’in {editions} baskısının her biri için en az bir dosya adresi, ayrıca {len(supplements)} ek PDF adresi HEAD veya doğrulanmış GET isteğiyle HTTP 200 yanıtı verdi. Bu yalnızca bağlantı kontrolüdür. Bağlantılar yayıncının kataloğundan alınmıştır; tüm biçimlerin erişimi, dosyaların tamlığı ve bağımsız ilmî onayı henüz doğrulanmadı. Henüz 181 dilin tamamı indirilebilir değildir.</p></section><section class="panel"><h2>Bir dil seçin</h2><p>Ücretsiz dosya seçenekleri: yayıncı PDF, EPUB, CSV ve diğer mevcut biçimler. Bağlantıyı açınca yayıncıya geçersiniz. Bu site kendiliğinden dosya indirmez ve haricî istek yapmaz.</p><div class="filters"><label for="qdc-search">Dil / ISO kodu ara</label><input type="search" id="qdc-search" placeholder="Türkçe, English, ceb…" autocomplete="off"><label for="qdc-status">Durum</label><select id="qdc-status"><option value="all">Tüm diller</option><option value="true">Yayıncı bağlantısı var</option><option value="false">Kaynak bekleniyor</option></select><button id="qdc-reset" type="button">Temizle</button></div><p id="qdc-count" role="status">181 / 181 dil</p><p id="qdc-empty" hidden>Bu aramaya uygun dil bulunamadı.</p><noscript><p>Arama için JavaScript gerekir; aşağıdaki tüm dil ve kaynak bağlantıları çalışır.</p></noscript><div class="directory">{"".join(cards)}</div></section><section class="panel"><h2>Kaynak, sürüm ve izin ilkesi</h2><p><a href="https://quranenc.com/en/home" rel="noopener noreferrer">QuranEnc yayıncı kataloğu</a> · <a href="https://quranenc.com/en/home/api" rel="noopener noreferrer">Yayıncı API ve kullanım koşulları</a> · <a href="https://tanzil.net/docs/Text_License" rel="noopener noreferrer">Tanzil metin lisansı</a>.</p><p>Yayıncı dosyaları değiştirilmeden sunulur; yeni meal veya yerel kopya için dosya bütünlüğü, sürüm ve dağıtım izni ile ehil uzman ve dil incelemesi zorunludur. Bağımsız onay olmadan “ISLAMGLOBAL onaylı” etiketi verilmez. Sürüm kayıtları karşılaştırılarak güncellenir.</p></section></main><footer>ISLAMGLOBAL · Ücretsiz · Reklamsız · Takipsiz · İnceleme sürümü</footer></body></html>'''
    (site/'quran-download.html').write_text(page+'\n')
if __name__=='__main__': main()
