"""Generate device-specific public preparation views; no native or full-content claim."""
import json,pathlib,html,argparse
ROOT=pathlib.Path(__file__).resolve().parents[1]
APP=ROOT/'deploy/holding-20261230/app'
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def render(mode):
    q=read('portfolio/islamglobal-quran-download-catalog.json')
    a=read('portfolio/islamglobal-quran-audio-directory.json')
    n=q['target_identities']; ready=q['target_with_publisher_option']; aud=a['publisher_listed_full_meal_languages']
    if n!=181 or ready+q['target_missing']!=n or a['target_languages']!=n:raise ValueError('invalid coverage')
    tv=mode=='tv'
    title='TV hazırlık ekranı' if tv else 'Küçük ekran hazırlığı'
    desc='Kumanda yön tuşlarıyla gezinebilirsiniz. Bu bir Smart TV mağaza uygulaması değildir.' if tv else 'Saat boyutlarında sade web görünümü. Native akıllı saat uygulaması değildir.'
    items=[('/app/#kurulum','Uygulama','Kurulum ve ZIP'),('/app/#destek','Destek','Açık işler'),('/app/#gelistirici','GitHub','Kod katkısı'),('/','Ana sayfa','Canlı proje')]
    cards=''.join(f'<a class="tile" href="{html.escape(url,quote=True)}"><strong>{html.escape(name)}</strong><span>{html.escape(detail)}</span></a>' for url,name,detail in items)
    return f'''<!doctype html><html lang="tr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,follow"><meta name="theme-color" content="#143e2e"><title>ISLAMGLOBAL · {title}</title><link rel="icon" href="/app/icon-192.png" type="image/png"><link rel="stylesheet" href="/app/device-view.css"><script src="/app/device-nav.js" defer></script></head><body class="{mode}"><main id="main"><header><p class="mark">ISLAMGLOBAL</p><h1>{title}</h1><p class="status">Tam sürüm hazırlanıyor.</p></header><p class="description">{desc}</p><div class="metrics" aria-label="Araştırma durumu"><div><strong>{n}</strong><span>İlk dil dalgası</span></div><div><strong>{ready}</strong><span>İndirme kaynağı</span></div><div><strong>{aud}</strong><span>Sesli meal listesi</span></div></div><p class="notice">Tüm dünya dilleri hedeflenir. Kaynak sayıları onaylı içerik veya uygulama yayını değildir. İlmî, telif, dil ve gerçek cihaz incelemesi bekliyor.</p><nav id="tiles" aria-label="Hazırlık menüsü">{cards}</nav><p class="help">ISLAMGLOBAL · Hazırlık</p></main></body></html>\n'''
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--check',action='store_true');args=p.parse_args()
    for m in ('compact','tv'):
        f=APP/(m+'.html');s=render(m)
        if args.check:assert f.read_text(encoding='utf-8')==s,f
        else:f.write_text(s,encoding='utf-8')
    print('Two device-adapted public holding views, exact catalog metrics; no physical/native claim.')
if __name__=='__main__':main()
