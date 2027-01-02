# ISLAMGLOBAL — Gönüllü geliştirici katkıları / Developer contributions

ISLAMGLOBAL ücretsiz, reklamsız ve kaynak odaklıdır. Geliştirme sürümü henüz yayına hazır değildir. Kamuya açık kaynak kodu inceleme ve katkı önerileri içindir. Bu depoda genel bir açık kaynak lisansı henüz doğrulanmadığından, kodun veya üçüncü taraf içeriğinin yeniden dağıtım izni olduğu varsayılmamalıdır. Katkı sahipleri özgün değişikliklerinin kullanım iznini belirtmeli; müellif/yayıncı hakları korunmalıdır.

## Nereden başlamalı?

- [Mevcut kamuya açık iş kaydı #21](https://github.com/r4k4v64sd2-spec/islamglobal/issues/21) üzerinden bir açık teknik işi ve kabul ölçütünü seçin.
- [Geliştirme ve inceleme PR #27](https://github.com/r4k4v64sd2-spec/islamglobal/pull/27) ve [açık kabul planı](portfolio/ISLAMGLOBAL-OPEN-RELEASE-PLAN-20261230.md) üzerinden mevcut çalışmalarla karşılaştırın; mükerrer PR açmayın.
- İnceleme kodunu kendi izinli geliştirme ortamınızda çalıştırın. Canlı sitede izinsiz test, veri toplama veya yönetim işlemi yapmayın.

## İhtiyaç duyulan kod ve testler

| Alan | İlgili dosya veya dizin | Kabul örneği |
|---|---|---|
| 181 dil ve erişilebilirlik | `site/locales/`, `site/academy.js`, `scripts/check_equal_language_coverage.py` | ISO kimliği korunur, RTL ve klavye test edilir, eksik çeviri tamamlandı gösterilmez. |
| Kur’an indirme ve ses | `scripts/build_quran_download_center.py`, `scripts/build_quran_audio_directory.py`, `site/quran-download.js` | Güvenilir yayıncı bağlantısı, kapsam ve haklar ayrılır, otomatik haricî istek yok. |
| Tarihî kitap ve ansiklopedi | `portfolio/islamglobal-historical-manuscripts.json`, `scripts/build_historical_archive.py` | Edisyon, katalog, hak bildirimi, nüsha niteliği; doğrulanmamış tam metin yüklenmez. |
| Namaz ve kıble | `review/qibla/`, `scripts/check_qibla.mjs`, `scripts/check_prayer.mjs` | Koordinat, saat dilimi, yüksek enlem ve ülke yöntemi; fiziksel cihaz kanıtı ayrı. |
| Cihaz ve çevrimdışı erişim | `review/devices/`, `deploy/holding-20261230/app/` | Saat/TV yön tuşu, okunabilirlik, PWA önbellek, ZIP bütünlüğü; mağaza/native iddiası gerçek testle. |
| Güvenli yayın ve kalite | `scripts/check_flagship_design.py`, `scripts/check_support_archive_browser.mjs`, `.github/workflows/flagship-design.yml` | En küçük düzeltme, tekrarlanabilir test, cihaz/rota, aynı revizyon kontrolü ve güvenli geri dönüş. |

## Yerel denetim

Python 3 ve Node.js ile proje kökünde, ağ veya üretim erişimi gerektirmeyen yapısal kontroller:

```sh
python3 scripts/check_flagship_design.py
python3 scripts/check_quran_download_center.py
python3 scripts/check_quran_audio_directory.py
python3 scripts/check_equal_language_coverage.py
python3 scripts/build_public_support.py --check
node scripts/check_qibla.mjs
node scripts/check_prayer.mjs
```

Tarayıcı kontrolü için mevcut GitHub Actions iş akışındaki sürüm ve Playwright kurulumu esas alınır. `python3 scripts/serve.py` ile yerel önizleme açılabilir; gerçek cihazın yerine tarayıcı emülasyonu sayılmaz.

## Değişiklik önerisi

1. Issue bağlantısını, mevcut commit'i, etkilenen dosyayı ve **beklenen/gerçek sonucu** belirtin.
2. En küçük, anlaşılır değişikliği ve ilgili otomatik testi ekleyin.
3. Test komutu, sonucu, gerçek ekran/cihaz durumu ve kaynak/izin kanıtını yazın. Test edilmeyenleri açıkça belirtin.
4. PR onayını bekleyin. Üretim, dinî metin, telif, veri izni veya güvenlik ayarlarını kendiniz değiştirmeyin; gizli anahtar, kişisel veri, ücretli servis, izinsiz metin veya ses dosyası göndermeyin.

Dinî metin ve çeviriler için bağımsız ilmî inceleme ve yazılı telif/lisans izni gereklidir. Teknik testler bağımsız ilmî onay yerine geçmez.

## English

Volunteers can propose focused fixes to language coverage, accessibility, source metadata, prayer/qibla tests, offline device support and regression testing using the existing issues and PR above. Include the exact revision, reproducible test, expected/observed result and source/rights evidence. Do not send secrets, personal information or unlicensed content; do not deploy to production. Public source visibility is not a blanket reuse license. All religious content and distributions require independent review and applicable permissions.
