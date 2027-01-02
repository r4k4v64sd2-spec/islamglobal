# Q4 — bu teslimde GERÇEKTE çalıştırılan kontroller

Ölçüm: 2027-01-01 · CPython 3.10.9 / Linux. Bu dosya iddia değil, koşu kaydıdır.

## Gerçek koşu

Komut: `python3 run_tests.py --no-report`
Çıkış kodu: **0**
Sonuç: **PASS 66, FAIL 0, NOT RUN 2, BLOCKED 4** · çalıştırılan test: 66 (48 vektör/senaryo + 18 birim).

## Gözlenen ölçümler

| Kontrol | Gerçek sonuç |
|---|---|
| Uçtan uca kabul hattı | 40 varlık → 10 INGESTED / 28 QUARANTINED / 1 CATALOG_ONLY / 1 MISSING_SOURCE |
| Şema doğrulama | 0 şema hatası |
| PDF 300 ppi | efektif 299.97 ppi · 2/2 sayfa · font gömülü |
| PDF 150 ppi | efektif 149.96 ppi → baskı reddi |
| Kesik PDF | PDF_TRUNCATED |
| Sayfa uyuşmazlığı | actual 2 / declared 3 → PDF_PAGE_COUNT_MISMATCH |
| EPUB geçerli | reasons=[] · rtl · 2 bölüm · nav bulundu |
| ZIP traversal / bomb | ZIP_PATH_TRAVERSAL · ZIP_ENTRY_TOO_LARGE (arşiv açılmadan) |
| HTML | lang/dir/utf-8/NFC/alt doğrulandı · uzak bağlantı yok |
| WAV / MP3 | 3000 ms / 4000 ms · MP3 100 çerçeve / 2612 ms |
| SHA-256 | bilinen vektörler + hashlib ile birebir |
| Boş arşiv | BLOCKED / EMPTY_ARCHIVE_NO_PASS |
| Kayıt yok / 3≠181 | LANGUAGE_REGISTRY_MISSING · LANGUAGE_REGISTRY_COUNT_MISMATCH |
| Sahte kapsam | karantinadaki varlık → kapsanan dil 0 |
| Matris adaptörü | preserved=1 · reopened=0 · evidence_deleted=0 |
| CLI coverage/quarantine/matrix | 0/0/0 · eksik matris 2 · publish 2 |

## NOT RUN / BLOCKED

| Kontrol | Durum | Neden |
|---|---|---|
| canonical_language_registry_181 | BLOCKED | Kanonik proje dil kaydı girdi olarak sağlanmadı; liste uydurulmadı. |
| real_scholarly_approval | BLOCKED | Gerçek ilmî kurul onayı yok; kanıtlar sentetik. |
| real_copyright_translation_audio_rights | BLOCKED | Gerçek telif/tercüme/ses hakkı onayı yok; kanıtlar sentetik. |
| public_release | BLOCKED | Politika: halka yayın kapalı; ana dal ve canlı yayın değiştirilmez. |
| pdf_text_layer_accessibility | NOT RUN | PDF metin katmanı yerelde çıkarılmıyor; ilgili kapı NOT RUN. |
| live_publisher_fetch | NOT RUN | Politika: canlı ağ çağrısı yok. |

Bu sayfa testleri çalıştırmaz; yalnızca kaynak kodunu gösterir ve kopyalar.
