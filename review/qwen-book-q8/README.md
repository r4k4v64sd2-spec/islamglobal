# ISLAMGLOBAL — Q4 Kitap Kabul ve Doğrulama Sistemi
Bağımsız, yerel ve ücretsiz çalışan kitap kabul/doğrulama modülü. Stdlib-only Python.
Ağ çağrısı yok, üçüncü tarafa veri gönderimi yok, halka yayın yok, gerçek onay iddiası yok.
Ana dal ve canlı yayın değiştirilmez; publish komutu daima BLOCKED döner.
## Çalıştırma
    cd review/qwen-book-q4
    python3 -m igbook.cli fixtures --root ./_work
    python3 -m igbook.cli ingest --root ./_work --bundle ./_work/data/synthetic_bundle.json --registry ./_work/data/language_registry.fixture.json --expected-languages 3 --now 2027-01-01 --out ./_work/out/report.json
    python3 -m igbook.cli coverage --report ./_work/out/report.json
    python3 -m igbook.cli quarantine --root ./_work
    python3 -m igbook.cli matrix --matrix ./matrix.json --report ./_work/out/report.json --out ./_work/out/matrix_merged.json
    python3 -m igbook.cli schema --out ./schema
    python3 -m igbook.cli publish
    python3 run_tests.py
    python3 tools/verify_files.py --write && python3 tools/verify_files.py --check
## Model
work (eser, yazar, tarih, tür) · edition (edisyon, yayınevi, mütercim, cilt, arşiv kimliği,
kaynak URL, dil, haklar) · asset (dosya yolu, biçim, MIME, SHA-256, boyut, sürüm, bölümler).
bcp47, iso639_3, script, direction ayrı alanlardır. content_kind ile Arapça özgün metin,
tıpkıbasım, tercüme ve yorum kesin ayrılır.
## Dört bağımsız kullanım biçimi
digital · download · print (>=300 ppi, yapay büyütme reddi) · listen (ana dil uzmanı kontrolü).
## Kapılar
SHA, yol güvenliği, ZIP traversal/zip bomb, bozuk PDF/EPUB, yanlış MIME/dil, eksik sayfa,
düzmece lisans, eksik eser, tekrarlı dosya. Dört hak birbirinin yerine geçmez. Geçmeyen dosya
karantinaya alınır; halka yayınlanmaz. Yalnız katalog kaydı CATALOG_ONLY'dir.
## 181 dil
Kanonik kayıt girdi olarak verilir. Yoksa BLOCKED / LANGUAGE_REGISTRY_MISSING; sayı uyuşmazsa
LANGUAGE_REGISTRY_COUNT_MISMATCH. Boş arşiv EMPTY_ARCHIVE_NO_PASS. Sahte kapsam üretilmez.
## Matris adaptörü
completed girdiler korunur, eski kanıt silinmez; yeniden açma yalnız --force-reopen ile.
## Ölçülen sonuç
python3 run_tests.py --no-report -> RC 0 · PASS 66, FAIL 0, NOT RUN 2, BLOCKED 4.

## Q8 bağımsız inceleme (2027-01-02)
Bu paket Qwen'in Q8 tesliminden çıkarılan ve bağımsız olarak düzeltilen sürümdür.
Yalnız sentetik test kabulü açıktır. Gerçek kitapların kabulü, izin/onay kanıtının
bağımsız olarak doğrulanacağı bir kaynak doğrulayıcı tamamlanana kadar BLOCKED.
Matris çıktıları yalnız test içindir; mevcut gerçek matris üzerine yazılmaz.
Manifest paket köküne göredir, doğrulama: python3 tools/verify_files.py --check.
--write devre dışıdır. 181 gerçek dil kaydı ve gerçek ilmî/telif/ses onayları yoktur.

### Gerçek proje eşleştirmesi (Q8, ikinci inceleme)
`python3 -m igbook.project_intake --source-root ../..` komutu depo kökünden beş
SHA-256 sabit kaynak dosyasını okur. 181 ISO kimliği ve 195 BCP 47 etiketi, mevcut
66 aday/katalog satırı ve dört modla birebir eşleştirilir. 47.784 plan hücresi
açıktır; kütüphane matrisine yazılmaz. 19 arşiv kaydının sıra ve sayfa sayıları
iki tarihî şerh serisinde doğrulanır; gerçek edisyon/kitap kimliği ilmî onay değildir.
`PYTHONPATH=. python3 project/check_integration.py ../..` doğrular.
`project/pilot-audit.json` özel PDF'nin SHA, 392 sayfa, 200 PPI sonucu ve dört ayrı
kabul kararıdır. PDF dosyası redistribüsyon izni olmadan depoya eklenmemiştir.
Hak kayıtları yalnız bağımsız denetlenmiş ve kodda sabitlenmiş karar belgesinden
kabul edilir. Güvenilen karar listesi boştur; öz-beyan ve teknik geçiş yeterli
değildir. Özgün metin/çeviri/yorum ve dil/edisyon/cilt/SHA/mod ayrı tutulur.
Tam edisyon değerlendirmesi için bağımsız doğrulanmış gereken cilt dizisi şarttır.
Bu modül halka yayın, gerçek matriste otomatik kapanış veya yeni ilmî karar vermez.
