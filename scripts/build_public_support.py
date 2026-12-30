"""Build public open-work/support page from the holding status; no private records."""
import pathlib,re,json,argparse,datetime
ROOT=pathlib.Path(__file__).resolve().parents[1]
H=ROOT/'deploy/holding-20261230/index.html'
SITE=ROOT/'site'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def update_counts(s):
    q=read('portfolio/islamglobal-quran-download-catalog.json')
    a=read('portfolio/islamglobal-quran-audio-directory.json')
    n=q['target_identities']; dl=q['target_with_publisher_option']; missing=q['target_missing']; al=a['publisher_listed_full_meal_languages']
    if n!=181 or a['target_languages']!=n or dl+missing!=n or not 0<=al<=n:raise ValueError('Invalid evidence counts')
    for pattern,repl in [
      (r'<strong>\d+ / 181</strong><span>İndirme için yayıncı kaynak seçeneği',f'<strong>{dl} / 181</strong><span>İndirme için yayıncı kaynak seçeneği'),
      (r'<strong>\d+</strong><span>İndirme kaynağı araştırılan dil',f'<strong>{missing}</strong><span>İndirme kaynağı araştırılan dil'),
      (r'<strong>\d+ / 181</strong><span>Yayıncı listesinde tam sesli meal kaynağı',f'<strong>{al} / 181</strong><span>Yayıncı listesinde tam sesli meal kaynağı'),
      (r'Eksik \d+ dilde tam meâl kaynakları',f'Eksik {missing} dilde tam meâl kaynakları'),
      (r'\d+ dilde tam sesli meâl kaynağı henüz bu ölçütte doğrulanmadı',f'{n-al} dilde tam sesli meâl kaynağı henüz bu ölçütte doğrulanmadı')]:
        s,count=re.subn(pattern,repl,s)
        if count!=1:raise ValueError('Support text changed: '+pattern)
    return s
def section(s):
    start=s.index('<section class="wrap roadmap" id="destek"')
    end=s.index('</section>',start)+len('</section>')
    return s[start:end]
def render(s):
    content=section(s)
    return '''<!doctype html><html lang="tr" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="robots" content="noindex,follow"><meta name="description" content="ISLAMGLOBAL açık iş planı, doğrulanmış geliştirme envanteri ve gönüllü destek çağrısı."><title>Açık işler ve gönüllü destek · ISLAMGLOBAL</title><link rel="icon" href="/ig-book.svg"><link rel="stylesheet" href="/support.css"></head><body><a class="skip" href="#main">İçeriğe geç</a><header class="bar"><div class="wrap nav"><a class="brand" href="/" aria-label="ISLAMGLOBAL ana sayfa"><span class="brand-mark" aria-hidden="true">✧</span>ISLAMGLOBAL</a><a class="btn secondary" href="/gelistirme">Geliştirme durumu</a></div></header><main id="main" tabindex="-1"><section class="wrap" aria-labelledby="page-title"><p class="eyebrow">AÇIK İŞLER · İŞ BİRLİĞİ</p><h1 id="page-title">Birlikte geliştirelim.</h1><p class="lead">ISLAMGLOBAL ücretsiz ve reklamsız bilgi erişimi için doğruluğu, şeffaflığı ve gönüllü katkıyı esas alır. Tamamlanan teknik çalışmalar ve halen gereken bağımsız onaylar ayrı izlenir.</p><div class="hero-actions"><a class="btn secondary" href="/quran-download.html">Kur’an kaynakları</a><a class="btn secondary" href="/quran-audio-languages.html">Sesli kaynaklar</a><a class="btn secondary" href="/iletisim">İletişim</a></div></section>'''+content+'''</main><footer><div class="wrap foot"><p>ISLAMGLOBAL · Ücretsiz · Reklamsız · Takipsiz</p><a href="/">Ana sayfa</a></div></footer></body></html>\n'''
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--as-of',help='Verified evidence snapshot in ISO8601 with UTC+08:00 offset; only when facts updated')
    p.add_argument('--check',action='store_true')
    args=p.parse_args()
    old=H.read_text(encoding='utf-8');s=update_counts(old)
    if s!=old and not args.as_of:raise SystemExit('Evidence counts changed: --as-of verified timestamp required')
    if args.as_of:
        stamp=datetime.datetime.fromisoformat(args.as_of)
        if stamp.utcoffset()!=datetime.timedelta(hours=8):raise ValueError('Manila offset required')
        human=f'{stamp.day:02d}.{stamp.month:02d}.{stamp.year} · {stamp:%H:%M} (Manila)'
        s,count=re.subn(r'<time datetime="[^"]+">[^<]+</time>',f'<time datetime="{stamp.isoformat()}">{human}</time>',s)
        if count!=1:raise ValueError('Timestamp not unique')
    page=render(s);css=(H.parent/'holding.css').read_text(encoding='utf-8')
    if args.check:
        assert s==old and (SITE/'destek.html').read_text(encoding='utf-8')==page and (SITE/'support.css').read_text(encoding='utf-8')==css
        for f in ('index.html','gelistirme.html','iletisim.html'):assert 'href="/destek.html"' in (SITE/f).read_text(encoding='utf-8')
        print('Public support counts, persistent candidate page, navigation and stylesheet match.')
    else:
        H.write_text(s,encoding='utf-8');(SITE/'destek.html').write_text(page,encoding='utf-8');(SITE/'support.css').write_text(css,encoding='utf-8')
if __name__=='__main__':main()
