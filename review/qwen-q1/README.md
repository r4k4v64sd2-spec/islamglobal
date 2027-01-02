# review/qwen-q1 — ISLAMGLOBAL Q1 Bağımsız İnceleme/Test Kiti

Sürüm 1.0.0 · 2027-01-01 · Lisans: MIT (tüm dosyalar; bkz. `LICENSE`, `files.json`)
Rol: bağımsız kıdemli QA/güvenlik incelemesi. **Bu paket yalnız Q1'dir.** Q2 (Ümmet sohbeti)
ve Q3 (namaz vakitleri/kıble/MCP) bu pakette KODLANMAMIŞTIR; ayrı istekte üretilecektir.

## 1. Kapsam ve dayanak

- Plan kodları: **B1–B4, C4, E3–E5, F1/F3**. Depo, PR #27 ve
  `portfolio/ISLAMGLOBAL-OPEN-RELEASE-PLAN-20261230.md` baz revizyon
  `f2f748936cd53700f254961ae95e0be777365c58de46652d3849fc72a823959a` üzerinden
  2027-01-01'de kamuya açık olarak OKUNDU; plan satırları doğrulandı.
- B1 sayım politikası depodaki `portfolio/islamglobal-language-target.json` ile uyumludur:
  **181 ayrı ISO 639-3 kimliği**; BCP 47 script/bölge varyantları (ör. `zh-Hans`/`zh-Hant` → `zho`,
  `tr-TR` → `tur`) kimlik SAYMAZ; **fallback çeviri değildir**; hedef seçimi tamamlanma değildir.
- Gerçek envanter dosyaları (yerel checkout'tan salt-okunur okunur):
  `portfolio/islamglobal-language-target.json`, `deploy/holding-20261230/language-gaps.json`
  (planın işaret ettiği katalog: `site/locales/current-languages.json`).
- Bu ortamda yerel checkout YOKTU; ağ zorunlu değildir. Bu yüzden gerçek envanter koşusu
  **NOT RUN**'dır; adaptör mantığı, gözlenen kamusal dosya biçimlerinin **sentetik yapısal
  replikaları** ile gerçekten koşuldu (`fixtures/repo-replica/`, repo verisi kopyası değildir).
- Baz revizyonda Playwright yapılandırması bulunamadı; bu ortamda Node da yoktu.
  Tarayıcı paketi bu yüzden burada **NOT RUN**'dır (mevcut Playwright varsa opsiyonel çalışır).
- Önceki 257 iş yeniden yapılmaz; bu paket mevcut kodu/routing'i/tasarımı DEĞİŞTİRMEZ,
  yalnız `review/qwen-q1/` altına eklenir. Üretim erişimi/yayın/mağaza onayı/ilmî onay/
  %100 doğruluk iddiası YOKTUR. İnsan onayı hiçbir yerde taklit edilmez.

## 2. Kurulum

- Python **3.9+** (zoneinfo için; 3.10.9'da koşuldu). Yalnız standart kütüphane. Kurulum gerekmez.
- tzdata: sistem saat dilimi verisi kullanılır; yoksa DST testleri BLOCKED olur (çökmez).
- Opsiyonel tarayıcı: **mevcut** Playwright + Node 18+. Paket hiçbir şey indirmez/kurmaz.
- Harici servis, izleyici, ücret, API anahtarı, ağ zorunluluğu yoktur.

## 3. Çalıştırma (klasör: review/qwen-q1)

```
python3 q1_check.py --config fixtures/config.sample.json --out out/report.json \
  --md out/report.md --self-test fixtures/expected-results.json
python3 q1_time.py --out out/report.time.json
python3 q1_adapter.py --self-test --out-dir out/adapter
python3 q1_check.py --config fixtures/config.adapter-sample.json --out out/report.adapter.json
# Gerçek envanter (yerel checkout; salt-okunur):
python3 q1_adapter.py --repo-root /yol/islamglobal --out-dir out/adapter
# Opsiyonel tarayıcı (yerel önizleme açıkken; üretim adresi VERMEYİN):
node browser/q1-browser.mjs browser/config.sample.json out/report.browser.json
```

Çıkış kodları: denetim modunda FAIL varsa 1, yoksa 0; `--self-test` modunda tüm
beklentiler eşleşirse 0, aksi halde 2. Adaptör/tarayıcı eksik önkoşulda BLOCKED
raporu yazar ve CI'ı kırmaz (0). `out/` üretilen çıktılardır, pakete dahil değildir.

## 4. Girdi şeması (özet; tam tanım `schemas/manifest.schema.json`)

| Alan | Anlam |
|---|---|
| `languages[].iso6393` | Dil KİMLİĞİ (ISO 639-3, 3 harf). Varyantlar `locales[]` içinde toplanır. |
| `languages[].locales` | BCP 47 erişim etiketleri; ayrı kimlik SAYILMAZ. |
| `languages[].dir` | `ltr`/`rtl`; RTL dillerde `rtl` zorunlu. |
| `languages[].fallback` | Bildirilen geri düşüş; FALLBACK kategorisi, çeviri sayılmaz. |
| `languages[].human_approval` | Yalnız BEYAN; kit asla doğrulamaz → daima NOT RUN. |
| `languages[].evidence_status` | `not_recorded` ise kapsam BLOCKED (UNKNOWN); kanıt uydurulmaz. |
| `content_ids` / `feature_ids` | null=kanıt yok (BLOCKED), []=boş (MISSING), eksik küme=MISSING/INCONSISTENT. |
| `downloads[]` (C4) | https, uzantı↔MIME, offline seçenek/gerekçe, transkript/erişilebilir alternatif. |
| config | `expected_language_count` (vars. 181), `reference_locale`, manifest yolları, `locale_file_pattern`, `max_expansion_ratio`, `iso_registry_file` (opsiyonel; yoksa üyelik BLOCKED). |

Şema, stdlib alt-küme doğrulayıcı ile denetlenir (desteklenen anahtarlar `q1_check.py`
docstring içinde listelidir); tam draft-07 aracı isterseniz ayrıca kullanılabilir.

## 5. Durum taksonomisi ve kategoriler

- **PASS / FAIL / NOT RUN / BLOCKED** her zaman ayrı: FAIL=koştu ve assertion başarısız;
  NOT RUN=koşulmadı (insan/cihaz gerekli ya da opsiyonel paket atlandı);
  BLOCKED=önkoşul eksik (girdi/Playwright/tzdata yok).
- Kategoriler ayrı tutulur: **FALLBACK, MISSING, INCONSISTENT, UNKNOWN** ile
  **HUMAN_APPROVAL / HUMAN_REQUIRED** (onay asla otomatik PASS olmaz).
- B1 kanıt bağı: her locale/manifest dosyasının **SHA-256** özeti rapora yazılır;
  çeviri revizyonu değişince önceki insan onayı kanıtı geçersizleşir (raporda belirtilir).
- Statik i18n: eksik anahtarlar, `{name}`/`{{x}}`/`%s`/ICU yer tutucu kümeleri,
  RTL `dir`, tehlikeli bidi override (U+202A–U+202E), NFC diakritik bütünlüğü,
  uzun kelime genişleme oranı + stres kelimeleri (Almanca bileşik, Türkçe, Fince).

## 6. Saat bildirimi (yalnız saat; E4 bağlantılı)

`q1_time.py` opt-in zorunluluğu, iptal, tekrar, UTC/DST için **referans politika**
testleridir (Berlin/NY ileri sıçrama, Berlin/Sydney geri katlanma, İstanbul sabit +03,
365 gün tekilleştirme). Uygulamayı SERTİFİKALAMAZ. Gerçek telefon/saat davranışı
(OEM pil, exact-alarm, APNs, reboot, saat yansıtma) **NOT RUN** olarak listelenir:
**simülatör fiziksel cihaz değildir.** Namaz vakti hesabı/hükmü bu pakette yoktur (Q3).

## 7. Koşum kanıtı (gerçek çıktı: `logs/run-log.txt`)

Bu ortamda (Python 3.10.9, Linux) gerçekten koşuldu:
- Sentetik fixture denetimi: **69 kontrol → PASS=21 FAIL=22 NOT RUN=19 BLOCKED=7**;
  FAIL satırları kasıtlı sentetik kusurlardır; **SELF-TEST: PASS (69/69 beklenti eşleşti)**.
- Saat politikası: **17 kontrol → PASS=12 NOT RUN=5** (cihaz senaryoları).
- Adaptör replika dönüşümü + denetimi: **61 kontrol → PASS=9 FAIL=0 NOT RUN=18 BLOCKED=34**
  (envanter kimlikleri tutarlı; çeviri/işlev kanıtı replikada kayıtlı değil → UNKNOWN).
- Tarayıcı paketi ve 13 manuel senaryo: **NOT RUN** (Node/Playwright/gerçek cihaz yok).
- `rtl.bidi_controls`/`unicode.nfc` yalnız sağlanan paketleri tarar; replika koşumunda
  taranan paket olmadığından sonuç boş küme üzerinden PASS olur (kanıt yokluğu BLOCKED olarak ayrıca raporlanır).

## 8. Entegrasyon sınırları

Salt-okunur; mevcut kod/routing/tasarım değişmez; üretim yok; ağ yok; gizli anahtar yok.
CI için tek satır yeter (ör. yalnız self-test komutu). Tarayıcı yapılandırması yerel hedef
dışını `allow_remote=true` olmadan reddeder. Raporlar `out/*.json` + `out/report.md`.

## 9. Dosyalar

Tüm yollar ve lisans: `files.json`. Kod isimleri İngilizce, açıklama Türkçedir.
Fixture içerikleri sentetiktir; dinî hüküm/meal içeriği içermez. Q2/Q3 burada yoktur.
