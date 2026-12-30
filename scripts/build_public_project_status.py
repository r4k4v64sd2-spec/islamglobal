"""Generate a public ISLAMGLOBAL-only scope/status page with no cross-project records."""
from pathlib import Path
import argparse,json,html
ROOT=Path(__file__).resolve().parents[1]
def read(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def build():
    c=read('site/curriculum.json');d=read('site/ders-katalogu.json');langs=read('portfolio/islamglobal-quran-download-catalog.json')
    audio=read('portfolio/islamglobal-quran-audio-directory.json');books=read('portfolio/islamglobal-offline-library-audit.json');hist=read('portfolio/islamglobal-historical-manuscripts.json');refs=read('portfolio/islamglobal-reference-portals.json');sub=read('portfolio/islamglobal-subtopic-gap-review.json')
    assert len(c['areas'])==44 and sum(len(x['topics']) for x in c['areas'])==418
    assert len(d['lessons'])==473-len(read('review/islamglobal-editorial-withdrawals.json')['records']) and d['production_ready'] is False and d['review']=='pending' and d['rights_review']=='pending'
    assert langs['target_identities']==audio['target_languages']==181
    assert all(r['local_file'] is None for r in books['catalogue']+hist['records']+refs['records'])
    rows=[('44','İlim dalı','/akademi'),(str(418-len(read('review/islamglobal-editorial-withdrawals.json')['records'])),'Kapsam içi alt konu başlığı','/akademi'),(str(len(d['lessons'])),'İnceleme bekleyen ders taslağı','/akademi'),(str(len(d['sources'])),'Kaynak kaydı','/bilgi-bankasi.html'),(str(sum(len(x['refs']) for x in d['lessons'])),'Ders-kaynak ilişkisi','/bilgi-bankasi.html'),(str(len(sub['records'])),'Önerilen alt başlık','/alt-konu-inceleme.html'),('181','ISO dil kimliği hedefi','/world-languages'),(str(langs['target_with_publisher_option'])+' / 181','İndirme için kaynak seçeneği','/quran-download.html'),(str(audio['publisher_listed_full_meal_languages'])+' / 181','Yayıncı tam sesli meâl listesi','/quran-audio-languages.html'),(str(len(books['catalogue'])+len(hist['records'])),'Eser ve kaynak künyesi','/tarihi-eserler.html'),(str(len(refs['records'])),'Ek kurumsal kaynak','/ansiklopedi-kaynaklari.html'),('0','Yerel ilmî ve lisans onaylı özgün eser','/ansiklopedi-kaynaklari.html')]
    cards=''.join(f'<div><strong>{html.escape(n)}</strong><span>{html.escape(label)}</span><a href="{html.escape(url,quote=True)}">İncele</a></div>' for n,label,url in rows)
    result=f'''<!doctype html><html lang="tr" dir="ltr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>ISLAMGLOBAL · Açık kapsam ve doğrulama durumu</title><link rel="stylesheet" href="/quran-download.css"></head><body><a class="skip" href="#main">İçeriğe geç</a><header><nav aria-label="Ana menü"><a href="/">ISLAMGLOBAL</a><a href="/akademi">Akademi</a><a href="/destek.html">Açık işler</a><a href="/iletisim">İletişim</a></nav></header><main id="main" tabindex="-1"><section class="hero"><p class="eyebrow">KÜRESEL İLİM · DURUM KAYDI</p><h1>ISLAMGLOBAL kapsamı ve açık işler</h1><p class="lead">Yalnız bu platformun doğrulanabilir kaynak, içerik ve kapsam kayıtları. Rakamlar bu sürümün veri dosyalarından üretilir, canlı ziyaret sayısı veya tamamlanmış yayın değildir.</p><div class="stats">{cards}</div><p class="note">Teknik yapı, özgün dosya erişimi, telif, çeviri, bağımsız ilmî onay ve gerçek yayın farklı aşamalardır. Tam 181 dilde içerik henüz doğrulanmadı. Dünya çapında eşit öğrenme hedefi sürüyor.</p></section><section class="panel"><h2>İnceleme öncelikleri</h2><ul><li>Kaynak ve eser doğruluğu, bağımsız ilmî/telif onayı.</li><li>181 dilde aynı içerik ve erişilebilir tasarım.</li><li>Namaz, kıble, çevrimdışı ve gerçek cihaz kabul testleri.</li><li><a href="/destek.html">Eksikler ve katkı yolları</a>.</li></ul><p>Bu ekran dış hizmete otomatik bağlanmaz, diğer projelerin görevlerini veya kişisel iş kayıtlarını göstermez.</p></section></main><footer>ISLAMGLOBAL · İnceleme sürümü</footer></body></html>\n'''
    return result
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--check',action='store_true');args=a.parse_args();p=ROOT/'site/progress.html'
    result=build()
    if args.check:assert result==p.read_text(encoding='utf-8')
    else:p.write_text(result,encoding='utf-8')
    print('ISLAMGLOBAL-only generated status, no other-project task snapshot or remote fetch')
