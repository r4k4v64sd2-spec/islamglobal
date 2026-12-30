# ISLAMGLOBAL — Açık yayın kabul planı
2026-12-30 · Asia/Manila · GW-040 ve ilişkili mevcut iş kayıtları

Bu dosya **sadece açık kabul koşullarını** planlar. Üst iş sayısını değiştirmez.
Kanıt baz çizgisi: `d9a024f42b36e306462c146d38f8a25067a9fae811deda01b7baac36e9c4700a` revizyonunda 4/4 GitHub Actions başarılı (52646636094, 52646636064, 52646636104, 52646636087).
Kamusal hazırlık ekranı production 93dc9006-e0e9-4270-89e1-45dacc30677e; tam sürüm değildir. Tam sürüm incelemesi ve onay kapıları açık.

| Açık kabul alanı | Mevcut bağ | Gerçek teslim koşulu | Durum |
|---|---|---|---|
| A1 Tam aday paketinin güvenli önizlemesi | YAY-04,06,07 | Aynı adayın 9b112ccd revizyonunda 5/5 CI, 244/244 doğrulanmış dosyası özel sahip inceleme ortamına yüklendi; anonim istek 401, erişim sahibi dışında kapalı; yetkili ekran denetimi ve sonraki revizyon farkları açık | Kısmi |
| A2 Geri dönüş | YAY-01,11,12 | Tam yedek envanteri, test edilen geri yükleme, önbellek geçişi ve okuma verisi korunması; 4b408f69 aday paketi SHA-256 ve 239 dosya çevrimdışı geri yükleme provası geçti, canlı rollback yapılmadı | Kısmi |
| A3 İnsan onayı | YAY-08,09 | Gerçek bağımsız uzman/inceleme, haklar ve yayım onayları aynı revizyona bağlı | Dış bağımlılık |
| B1 181 ISO dil kimliği | DIL-01–10 | 181 ayrı dilde bütün içerik ve işlev; varyantlar ve fallback sayılmaz | Açık |
| B2 Anlam eşdeğerliği | DIL, ILM | Ehil ilmî ve ana dil uzmanı onayı, kaynak revizyonu, yeniden kullanım hakkı | Dış bağımlılık |
| B3 Erişilebilir çeviri | DIL, TAS, APP | RTL, metin yakınlaştırma, font, klavye, ekran okuyucu, gerçek etkileşim, hata ve offline durumları | Açık |
| B4 Arama ve kaynak eşitliği | DIL, HAZ, VER | Başlık, gövde, kaynak açıklamaları, sözlük, arama, 365 günlük eğitim ve tüm araçlar aynı kapsam | Açık |
| C1 Kur’an indir | KUR, DIL, HAZ | 181 dilin gerçek yayıncı edisyonu; 87 kaynak seçeneği / 94 eksik (Soranice Bamoki ayrı ckb kaydında; kur makro hedefinde King Fahd Kurmancî seçeneği, tam makro eşdeğerliği değil; bağımsız onay yok). Dosya, edisyon, lisans, kaynak, bütünlük ve inceleme ayrı | Açık |
| C2 Özgün Arapça mushaf | KUR, ILM | Tanzil özgün dosya/hash, 114 sûre/6236 ayet, bağımsız karşılaştırma ve uzman incelemesi | Kısmi |
| C3 Sesli mealler | KUR, DIL | 32 dil yayıncı tarafından tam kapsamlı meal kaynağı olarak listelenmiş; diğer 149 bu ölçütte doğrulanmamış; toplam 44 kaynak/araştırma adayı. Özgün tilavet ayrı; insan dinleme ve izin ayrı | Açık |
| C4 İndirme ve oynatma deneyimi | KUR, APP, TAS | Doğru dosya tipi, güvenli bağlantı, offline/erişilebilir seçenekler, cihaz üstünde dinleme | Açık |
| D1 Ders tahkiki | ILM, MAR | 473 taslak, 1459 kaynak, 2191 ilişki; ayet/hadis/eser referans doğruluğu ve bağımsız ilmî onay | Açık / dış bağımlılık |
| D2 Hadis kalitesi | ILM, KUR | Eser/baskı/numara/metin/sıhhat, şerh ve görüş farklılığı; bağımsız uzman kaydı | Açık / dış bağımlılık |
| D3 Günlük öğrenme | MAR | 365 günün özgün kaynaklı eğitim içeriği, delilsiz özel fazilet iddiası yok | Açık |
| D4 Kitap ve tarih arşivi | HAZ, ILM | 71 kayıt ve 12 yeni tarihî eser adayı için gerçek edisyon, link, yazılı izin/PD gerekçesi ve tam metin izinli dağıtım; yeni kaynaklar aynı şema | Açık / dış bağımlılık |
| D5 Küresel destek | ILM, VER, DEN | Cevap ve onay ayrımı, muhatap kapsamı, bölge kaynakları, 250 ülke/bölge uygulama karşılaştırmasındaki eksikler | Açık |
| E1 Namaz vakitleri | APP, KUR, ILM | IANA TZ, DST, yüksek enlem, Hanefî ikindi, ülke yöntemi ve resmî örnek karşılaştırması; Diyanet ve MUIS 24-örnek fark benchmarkı, resmî yöntem eşleşmesi yok | Açık |
| E2 Kıble | APP, KUR | Gerçek kuzey, koordinat/sapma, hata ve izinler; gerçek fiziksel cihaz doğrulaması | Açık |
| E3 Web/PWA | APP, TAS | iPhone/iPad/Android/desktop ve offline/yeniden bağlanma; Android debug APK derlendi ve imzalandı, gerçek cihaz bekliyor; iOS/iPadOS simulator derleme ve iki açılış testi geçti; Windows EXE üç dil konsol testi geçti, arşiv bütünlüğü doğrulandı; macOS derleme bekliyor; gerçek ekran okuyucu ve klavye | Açık |
| E4 Akıllı saat | APP, TAS | watchOS, Wear OS, HarmonyOS; gerçek cihaz ve gerektiğinde native mağaza incelemesi | Açık / dış bağımlılık |
| E5 Akıllı TV | APP, TAS | Android TV/Google TV, tvOS, Tizen/webOS; yön tuşu, 720p/1080p/4K, okunabilirlik, gerçek donanım | Açık / dış bağımlılık |
| E6 Kişisel veri | APP, VER | Zorunlu olmayan giriş, OAuth/RLS, veri export/silme, izin, takip yok, cihazlar arası güvenlik | Açık |
| F1 Tam tasarım | TAS | Mat beyaz/zümrüt, tüm sayfa içerik ve durumları, dar/mobil/RTL/ekran okuyucu/gerçek etkileşim | Açık |
| F2 SEO ve AI keşif | DEN | Gerçek canonical, hreflang, sitemap, llms.txt, structured data, açık izinli indeksleme; yerel ISLAMGLOBAL MCP kaynak-durum eklentisi (181 dil + 4 proje kaydı, search/fetch, yalnız kamusal durum verisi); HTTPS sunucu, kimlik/alan doğrulama, eklenti inceleme ve dizin yayını açık; tam yayından sonra erişim ve sonuç ölçümü | Açık |
| F3 Son bütünlük | DEN, YAY | Yeni head için exact CI, güvenlik, tüm bağlantılar, kaynak lisansı, erişilebilirlik ve açık engel yok | Açık |
| F4 Gerçek canlı tam yayın | YAY-09,10,12 | Yalnız bağımsız onay ve yönetici yayım kararı sonrası canlı revizyon eşleşmesi, kanıt defteri | Beklemede |

## İş yürütme sırası
A → B → C → D → E → F; bağımsız araştırma ve teknik testler paralel yapılabilir. Her turda yalnız yukarıdaki açık alt kabulün kanıtını ilerlet. Bir saat hedefi dış incelemenin kabul süresini veya fiziksel testlerin yapıldığını garanti etmez. Gözlem, taslak, link erişimi, teknik CI, bağımsız onay ve yayın statüleri birbirinden ayrıdır. Güncel testin kanıtı sonraki revizyon için geçerli kabul edilmez. Kamusal hazırlık ekranı tam sürüm kapıları sağlanmadan değiştirilmez.
