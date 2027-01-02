# ISLAMGLOBAL Ümmet Merkezi — özel inceleme 2026-12-31

**Durum:** Qwen V9 aktarımı tam. 7/7 script sözdizimi başarılı. Üretim sohbeti DEĞİL. Qwen kaynak metni Google Docs'ta korunmuştur; normalize edilen HTML SHA-256 değeri data.json'da bulunur. Kaynak V9 doğrudan çalıştırılmadı veya canlıya alınmadı.

## İnceleme bulguları
- 181 etiketin 178 temel kodu vardı; mevcut proje envanteriyle uyumsuz. Kısaltma/ISO eşlemesi yapılan 129 farklı hedef örtüşür; 52 hedef için eşdeğer kaydı otomatik varsaymadık. Yeni örnek, var olan 181 ISO 639-3 hedefine birebir bağlanır.
- 33 arayüz taslağı ve beş sabit ifade tam sohbet çevirisi değildir. Yeni örnekte 31 hedef dilde bu beş taslak ifade bulunur. Dil uzmanı incelemesi yok; tüm 181 dil için keyfi mesaj çevirisi yok.
- Dış MyMemory/LibreTranslate isteği, metin aktarımı ve rıza/PII riskleri, istemcide rol seçimi, localStorage ve BroadcastChannel tabanlı yerel senkron, düzenleme ve önbellek riskleri gerçek sunucu yetkilendirmesi olarak kabul edilmedi. Yeni örnek gerçek kullanıcı hesabı, ağ bağlantısı, kalıcı depolama, dış çeviri, para ve dinî onay içermez.
- Ayet/hadis/ilmî metinde makine çevirisi yok; orijinal korunur. Regex yalnız bir ek uyarıdır, gerçek dinî içerik sınıflandırması veya moderasyon değildir.
- Tasarım zümrüt, mat beyaz, zarif pembe; iki kişilik yerel deneme, gerçek odalar/şûra/soru-cevap/moderasyon/bağış yoktur.

## İnceleme
offline.html tek dosya olarak çevrimdışı açılabilir. Modüler geliştirme: index.html, style.css, app.mjs, core.mjs, data.json. Test: node test.mjs. 12 test grubu başarılı; 181 kaynak ve 181 hedef kontrolü ile beş sözlük kalıbının bütün mevcut dil çiftleri. Offline CSP hash kontrolü ve JS sözdizimi başarılı. Chromium önceki CI'da 4/4, WebKit düzeltilmiş yerel tarayıcı koşusunda 4/4 (390/1440, modüler ve çevrimdışı) başarılı; birleşik yeni CI bekleniyor. Ayrıntı: browser-regression-20261231.json. Fiziksel cihaz, WCAG, sunucu, insan moderasyonu, çeviri doğruluğu, telif ve ilmî onay bekleyen kapılardır.

Üretime bağlanmadan önce gerçek çeviri kapsamı ve kalite ölçümü, sunucu taraflı yetki, raporlama/itiraz, çocuk güvenliği, saklama-silme politikası, veri koruma ve bağımsız ilmî inceleme tamamlanmalı. Önceki 257 iş ve mevcut proje yayın kapıları korunur. Bu değişiklik sadece inceleme paketi, gerçek yayın değil.

## Güvenli moderasyon incelemesi
`moderation-policy.mjs` ve `test-moderation-policy.mjs`: 14 sentetik test grubu; gerçek sunucu yetkilendirmesi veya yayına hazır sohbet iddiası yok. Ayrıntı: `moderation-review.md`.
