"""Build public open-work/support page from the holding status; no private records."""
import pathlib,re,json,argparse,datetime,hashlib,zipfile,io
ROOT=pathlib.Path(__file__).resolve().parents[1]
H=ROOT/'deploy/holding-20261230/index.html'
SITE=ROOT/'site'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def update_counts(s):
    q=read('portfolio/islamglobal-quran-download-catalog.json')
    a=read('portfolio/islamglobal-quran-audio-directory.json')
    n=q['target_identities']; dl=q['target_with_publisher_option']; missing=q['target_missing']; al=a['publisher_listed_full_meal_languages']
    if n!=181 or a['target_languages']!=n or dl+missing!=n or not 0<=al<=n:raise ValueError('Invalid evidence counts')
    lessons=read('site/ders-katalogu.json');source_count=f"{len(lessons['sources']):,}".replace(',','.')
    for pattern,repl in [
      (r"\d+ ders taslağı, [0-9.]+ kaynak kaydı",f"{len(lessons['lessons'])} ders taslağı, {source_count} kaynak kaydı"),
      (r'<strong>\d+ / 181</strong><span>İndirme için yayıncı kaynak seçeneği',f'<strong>{dl} / 181</strong><span>İndirme için yayıncı kaynak seçeneği'),
      (r'<strong>\d+</strong><span>İndirme kaynağı araştırılan dil',f'<strong>{missing}</strong><span>İndirme kaynağı araştırılan dil'),
      (r'<strong>\d+ / 181</strong><span>Yayıncı listesinde tam sesli meal kaynağı',f'<strong>{al} / 181</strong><span>Yayıncı listesinde tam sesli meal kaynağı'),
      (r'İlk dalgada eksik \d+ dilde tam meâl kaynakları',f'İlk dalgada eksik {missing} dilde tam meâl kaynakları'),
      (r'\d+ dilde tam sesli meâl kaynağı henüz bu ölçütte doğrulanmadı',f'{n-al} dilde tam sesli meâl kaynağı henüz bu ölçütte doğrulanmadı')]:
        s,count=re.subn(pattern,repl,s)
        if count!=1:raise ValueError('Support text changed: '+pattern)
    links='<p class="language-gap-links"><a class="btn secondary" href="/language-gaps.html">İlk 181 dilin araştırma tablosu</a> <a class="btn secondary" href="/language-gaps.csv" download>CSV indir</a> <a class="btn secondary" href="/language-gaps.json" download>JSON indir</a></p>'
    if links not in s:
        s,count=re.subn(r'(<p class="asof">.*?</p>)',lambda m:m.group(1)+links,s,count=1,flags=re.S)
        if count!=1:raise ValueError('Support evidence anchor missing')
    return s
def section(s):
    start=s.index('<section class="wrap roadmap" id="destek"')
    end=s.index('</section>',start)+len('</section>')
    return s[start:end]
def render(s):
    content=section(s)
    return '''<!doctype html><html lang="tr" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="robots" content="noindex,follow"><meta name="description" content="ISLAMGLOBAL açık iş planı, doğrulanmış geliştirme envanteri ve gönüllü destek çağrısı."><title>Açık işler ve gönüllü destek · ISLAMGLOBAL</title><link rel="icon" href="/ig-book.svg"><link rel="stylesheet" href="/support.css"></head><body><a class="skip" href="#main">İçeriğe geç</a><header class="bar"><div class="wrap nav"><a class="brand" href="/" aria-label="ISLAMGLOBAL ana sayfa"><span class="brand-mark" aria-hidden="true">✧</span>ISLAMGLOBAL</a><a class="btn secondary" href="/gelistirme">Geliştirme durumu</a></div></header><main id="main" tabindex="-1"><section class="wrap" aria-labelledby="page-title"><p class="eyebrow">AÇIK İŞLER · İŞ BİRLİĞİ</p><h1 id="page-title">Birlikte geliştirelim.</h1><p class="lead">ISLAMGLOBAL ücretsiz ve reklamsız bilgi erişimi için doğruluğu, şeffaflığı ve gönüllü katkıyı esas alır. Tamamlanan teknik çalışmalar ve halen gereken bağımsız onaylar ayrı izlenir.</p><div class="hero-actions"><a class="btn secondary" href="/quran-download.html">Kur’an kaynakları</a><a class="btn secondary" href="/quran-audio-languages.html">Sesli kaynaklar</a><a class="btn secondary" href="/iletisim">İletişim</a><a class="btn secondary" href="/iletisim#ortaklarimiz">İşbirlikçi Yoldaşlarımız</a></div></section>'''+content+'''</main><footer><div class="wrap foot"><p>ISLAMGLOBAL · Ücretsiz · Reklamsız · Takipsiz</p><a href="/">Ana sayfa</a></div></footer></body></html>\n'''
def app_outputs(s,css):
    app=H.parent/'app'
    html=(app/'index.html').read_text(encoding='utf-8')
    html=html.replace(section(html),section(s),1).replace('href="./icon-192.png" type="image/svg+xml"','href="./icon-192.png" type="image/png"')
    link='<a class="btn secondary" href="#gelistirici">GitHub ile katkı</a>'
    if link not in html:html=html.replace('<a class="btn secondary" href="#kurulum">Uygulama ve indirme</a>','<a class="btn secondary" href="#kurulum">Uygulama ve indirme</a>'+link)
    app_css=css+'\nbutton.btn{font:inherit;border:0;cursor:pointer}button[hidden]{display:none!important}\n'
    payload=[html.encode(),app_css.encode()]
    for name in ('install.js','manifest.webmanifest','icon-192.png','icon-512.png','compact.html','tv.html','device-view.css','device-nav.js'):
        payload.append((app/name).read_bytes())
    # Rotate cache when the worker logic changes, while normalizing its own generated ID.
    sw_source=(app/'sw.js').read_text(encoding='utf-8')
    sw_normalized,version_count=re.subn(r"const CACHE='ig-holding-app-[^']+';","const CACHE='ig-holding-app-VERSION';",sw_source)
    if version_count!=1:raise ValueError('Invalid scoped service worker cache declaration')
    payload.append(sw_normalized.encode('utf-8'))
    version=hashlib.sha256(b'\0'.join(payload)).hexdigest()[:16]
    sw,count=re.subn(r"const CACHE='ig-holding-app-[^']+';",f"const CACHE='ig-holding-app-{version}';",sw_source)
    if count!=1:raise ValueError('Invalid scoped service worker cache declaration')
    offline=s.replace('href="/ig-holding.svg"','href="./ig-holding.svg"').replace('href="/holding.css"','href="./holding.css"').replace('href="/" aria-label="ISLAMGLOBAL ana sayfa"','href="./index.html" aria-label="ISLAMGLOBAL ana sayfa"').replace('<a class="btn secondary" href="/app/">Uygulama ve indirme</a>','')
    offline=offline.replace('href="/language-gaps.', 'href="./language-gaps.')
    offline=offline.replace('href="/media-kit"','href="./media-kit.html"').replace('href="/project-identity.json"','href="./project-identity.json"')
    gap_files=[]
    for name in ('language-gaps.html','language-gaps.css','language-gaps.csv','language-gaps.json'):
        data=(H.parent/name).read_bytes()
        if name.endswith('.html'):
            data=data.replace(b'href="/language-gaps.',b'href="./language-gaps.').replace(b'href="/#destek"',b'href="./index.html#destek"')
        gap_files.append((name,data))
    for name in ('media-kit.html','media-kit.css','project-identity.json'):
        data=(H.parent/name).read_bytes()
        if name.endswith('.html'):
            for old,new in [(b'href="/"',b'href="./index.html"'),(b'href="/#',b'href="./index.html#'),(b'href="/language-gaps"',b'href="./language-gaps.html"'),(b'href="/ig-holding.svg"',b'href="./ig-holding.svg"'),(b'href="/holding.css"',b'href="./holding.css"'),(b'href="/media-kit.css"',b'href="./media-kit.css"')]:
                data=data.replace(old,new)
        gap_files.append((name,data))
    with zipfile.ZipFile(app/'islamglobal-hazirlik.zip') as old_zip:
        readme=old_zip.read('README.txt')
    portable_links='<a class="btn secondary" href="./compact.html">Saat / küçük ekran</a><a class="btn secondary" href="./tv.html">TV görünümü</a>'
    offline=offline.replace('<a class="btn secondary" href="#gelistirici">GitHub ile katkı</a>','<a class="btn secondary" href="#gelistirici">GitHub ile katkı</a>'+portable_links)
    portable=[]
    for mode in ('compact','tv'):
        device=(app/(mode+'.html')).read_text(encoding='utf-8')
        device=device.replace('href="/app/icon-192.png"','href="./ig-holding.svg"').replace('type="image/png"','type="image/svg+xml"').replace('href="/app/device-view.css"','href="./device-view.css"').replace('<script src="/app/device-nav.js" defer></script>','')
        device=device.replace('href="/app/#kurulum"','href="./index.html"').replace('href="/app/#destek"','href="./index.html#destek"').replace('href="/app/#gelistirici"','href="./index.html#gelistirici"').replace('href="/"','href="./index.html"')
        device=device.replace('Kumanda yön tuşlarıyla gezinebilirsiniz.','Tarayıcının yerel gezinme kontrollerini kullanabilirsiniz.')
        portable.append((mode+'.html',device.encode()))
    if b'compact.html' not in readme:
        readme+=('\nKüçük ekran için compact.html, TV için tv.html dosyalarını açabilirsiniz. Çevrimdışı pakette komut dosyası yoktur; yerel tarayıcı gezinmesi kullanılır. Native uygulama değildir.\n').encode()
    if b'language-gaps.html' not in readme:readme+=b'\n181 ISO language gap ledger: language-gaps.html / CSV / JSON. Source and review status only.\n'
    readme=readme.replace(b'181 ISO language gap ledger:', b'Initial 181 ISO language research ledger (all world languages are in scope):')
    if b'media-kit.html' not in readme:readme+=b'\nVoluntary outreach: media-kit.html (TR/EN/AR/ES; full release in preparation).\n'
    archive=io.BytesIO()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for name,raw in [('index.html',offline.encode()),('holding.css',css.encode()),('ig-holding.svg',(H.parent/'ig-holding.svg').read_bytes()),('README.txt',readme),('device-view.css',(app/'device-view.css').read_bytes()),*portable,*gap_files]:
            info=zipfile.ZipInfo(name,date_time=(2026,12,30,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;info.external_attr=0o644<<16
            z.writestr(info,raw,compresslevel=9)
    return {app/'index.html':html.encode(),app/'holding.css':app_css.encode(),app/'sw.js':sw.encode(),app/'islamglobal-hazirlik.zip':archive.getvalue()}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--as-of',help='Verified evidence snapshot in timezone-aware ISO8601; public display UTC')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    old=H.read_text(encoding='utf-8');s=update_counts(old)
    if s!=old and not args.as_of:raise SystemExit('Evidence counts changed: --as-of verified timestamp required')
    if args.as_of:
        stamp=datetime.datetime.fromisoformat(args.as_of)
        if stamp.utcoffset() is None:raise ValueError('Timezone-aware timestamp required')
        stamp=stamp.astimezone(datetime.timezone.utc)
        human=f'{stamp.day:02d}.{stamp.month:02d}.{stamp.year} · {stamp:%H:%M} UTC'
        s,count=re.subn(r'<time datetime="[^"]+">[^<]+</time>',f'<time datetime="{stamp.isoformat()}">{human}</time>',s)
        if count!=1:raise ValueError('Timestamp not unique')
    page=render(s);css=(H.parent/'holding.css').read_text(encoding='utf-8')
    from build_holding_devices import render as render_device
    for mode in ('compact','tv'):
        target=H.parent/'app'/(mode+'.html'); device=render_device(mode)
        if args.check:assert target.read_text(encoding='utf-8')==device,'Stale device snapshot'
        else:target.write_text(device,encoding='utf-8')
    app_files=app_outputs(s,css)
    if args.check:
        assert all(path.read_bytes()==data for path,data in app_files.items()),'Holding app or ZIP snapshot is stale'
        assert s==old and (SITE/'destek.html').read_text(encoding='utf-8')==page and (SITE/'support.css').read_text(encoding='utf-8')==css
        for f in ('index.html','gelistirme.html','iletisim.html'):assert 'href="/destek.html"' in (SITE/f).read_text(encoding='utf-8')
        print('Public support counts, persistent candidate page, navigation and stylesheet match.')
    else:
        for path,data in app_files.items():path.write_bytes(data)
        H.write_text(s,encoding='utf-8');(SITE/'destek.html').write_text(page,encoding='utf-8');(SITE/'support.css').write_text(css,encoding='utf-8')
if __name__=='__main__':main()
