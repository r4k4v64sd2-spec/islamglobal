# ISLAMGLOBAL — Açık yayın kabul planı
2026-12-30 · Asia/Manila · GW-040 ve ilişkili mevcut iş kayıtları

Bu dosya **sadece açık kabul koşullarını** planlar. Üst iş sayısını değiştirmez. En güncel üç set ve zincir tablosu hemen aşağıdadır.
## 1 Ocak 2027 · 08:37 Manila — Son üç set / güncel kabul kapıları

Bu güncel kontrol tablosu önceki tarihli gözlemlerin üstüne yazmaz; çelişkide güncel kanıt esas alınır. Önceki 257 iş ve 446 kanıt korunur; aşağıdaki alt kabuller yeni üst iş veya yeniden tamamlanan iş sayılmaz.

| Set | Bağlantılı kabul alanları | Kapanış ölçütü | Güncel durum |
|---|---|---|---|
| 1 — Kaynak, içerik ve haklar | A3, B1–B4, C1–C4, D1–D5 | 181 ISO kimliği boyunca tam ve anlamca eşdeğer metin/ses/işlev; gerçek edisyon, izin, sha, bağımsız ilmî ve ana dil denetimi; 467 ders, 44 dal ve 45 inceleme paketinin konuya göre teslimi; hadis varyantları/eksik şerh karantinası; 365 günlük özgün öğretim ve 71 eser arşivi, tarihî kayıtların ayrı doğrulaması | Açık, uzman ve hak sahiplerinin yanıtları bekleniyor; katalog/API varlığı tam kabul değildir. |
| 2 — Güvenli yayın adayı | A1–A2, E1–E6, F1–F3, F5 | Exact-head CI, korumalı önizleme, güvenlik/WAF, bağımsız denetim, rollback, güncel kaynak bağlantısı, 181 dil eşdeğerliği/RTL/erişilebilirlik, arama ve ibadet hesabı, gerçek cihaz ve mağaza incelemesi; Ümmet sohbeti için güvenli Auth/RLS, moderasyon, itiraz ve anlam doğrulaması; bağış için ayrı fıkhî/hukukî kapılar | 32125b revizyonunda 9/9 CI; 83ba250d revizyonunda 8/9 CI başarılı, iOS 53061904106 çalışıyor. Aday ve canlı yayın ayrı. Fiziksel cihaz/mağaza/üretim önizleme kabulü tamamlanmadı. |
| 3 — Yayın, koruma ve sürdürülebilirlik | A3, F2–F5, D5 | Aynı revizyonlu bütün zorunlu kabul kapıları ve proje sahibinin nihai yazılı kararı; yayın SHA, DNS/TLS/HTTP içerik doğrulaması, uygulama mağazaları ve gerçek cihaz, geri dönüş, kaynak ve AI keşfi; yayın manifestinin bağımsız zaman damgaları; izinli katkıcı listesi; saatlik izleme ve günlük benzersiz iş raporu | Tam yayın beklemede; kamusal hazırlık ekranı canlı. Katkıcı listesi adayda mevcut, yazılı teyitli kayıt yok. |

### F3 — Blokzincir ve kalıcı bütünlük izleme alt kabulü

Blokzincir kanıtı yalnız belirtilmiş kamusal arşiv manifestinin bütünlüğünü ve zamanını destekler; dinî doğruluk, telif, devlet onayı veya tam yayım kanıtı değildir. Kişisel bilgiler, gizli kaynaklar ve lisanssız dosya gövdeleri zincire yazılmaz.

| Hedef | Gözlenen kanıt | Açık iş |
|---|---|---|
| Bitcoin | Hazırlık ekranı ve tarihî arşiv için ayrı OTS kayıtları; arşiv taahhüdü 7fff695287439e9a08525a16fc9dbd5e604050486e0071acf2e887db083a0094, 982265/982266/982268 blok doğrulaması. | Tam ve izinli yeni yayın manifesti için ayrı SHA ve bağımsız doğrulama; aynı arşivi tekrar damgalama. |
| Gridcoin | Aynı arşiv özeti, mainnet blok 4177761, işlem cf7a737f87ff129bf6627d9cd0f0ebe9645b6a7411ec6c8f8c912686ce6f4feb; iki sağlayıcı ve Merkle eşleşmesi. | Nihai yayın için gerektiğinde yeni ayrı kanıt. |
| Ethereum | OriginStamp ücretsiz kabul 07:35 Manila; aynı SHA, proof üretimi bekliyor. Henüz doğrulanmış mainnet işlem/blok yok. | 19:35 Manila ve sonrasında mevcut başvurunun proof, zincir kimliği ve bağımsız işlem/blok kanıtını doğrula; yeniden başvurma, ücret yok. |
| İİT 57 üye ülke (öncelik) | oic-priority.json: 12 kısıtlı işletim, 26 pilot/politika, 2 finans odaklı kısıtlı, 17 doğrulanamadı. Haricî arşiv kayıt yetkisi ve devlet zincirine gerçek kayıt 0. | Türkiye, Malezya, Filistin ve COMSTECH resmî izin/işbirliği yanıtlarını takip et. Ülke başına geçerli yetkilendirme, ücretsiz erişim, SHA/işlem/blok ve geri doğrulama olmadan tamamlandı işaretleme. Sonra diğer ülkeler. |
| İlave açık ağlar | Polygon, Hedera, BSV, bloxberg ve EAS benzeri adaylar; zincir ve sağlayıcı koşulları henüz doğrulanmadı. | Yalnız sıfır proje harcaması ve kamusal digest ile izinli hizmet; ücret, cüzdan veya kişisel veri gerektiriyorsa ayrı sahip onayı. Ağ/işlem/blok/bütünlük kanıtı yoksa beklemede. |

Kanıt dosyaları: `review/provenance/oic-priority.json`, `review/provenance/gridcoin-confirmed.json`, `review/provenance/multi-chain-intake.json`, `review/provenance/work-archive-4076e25/ISLAMGLOBAL-work-archive-commitment.json`. Tam yayın adayı arşivlenince yeni imzalı manifesto oluşturulur; kaynak lisansları, sürüm, SHA, dağıtım, bağımsız inceleme ve geri dönüş kanıtlarının bağı korunur.

### D5 — Kurumsal ve gönüllü katkılar

- Küresel kapsam: 250 ülke/bölge hedefi ve 181 dil eşitliği; İİT 57 ülke önceliği yalnız planlama sırası, yerel kapsam dayatmaz.
- Türkiye'de 15, küresel akademik/dijital grupta 22, dijital ekiplerde 13 yeni davet Gmail gönderim kaydıyla doğrulandı. Gönderim, teslim, otomatik yanıt, yazılı izin, somut iş birliği ve public isim izni birbirinden ayrı. Otomatik yanıt onay değildir; Türkiye İletişim Başkanlığı e-postası geri dönmüştür.
- Aynı onaylı gönüllü ücretsiz iş birliği daveti, tek seferlik ve doğrulanmış kamuya açık mesleki/kurumsal adreslere; mükerrer veya istenmeyen iletişim yok. Yeni yükümlülük ve maliyet için ayrı onay. Yeni kaynak, yazılım veya kamuya açık isim ancak uygun lisans, karşılıklı mutabakat ve izin sonrasında.
- `portfolio/islamglobal-collaborators.json` ve `portfolio/ISLAMGLOBAL-COLLABORATION-POLICY.md`: gerçek katkı ve açık isim yayın izni şart; 0 uygun kayıt, 181 dil hedefi. İletişim sayfasındaki İşbirlikçi Yoldaşlarımız bağlantısı destek sayfasına bağlı. Yeni kişi veya kurum adına endorsement üretilmez.

### Saatlik takip ve kapanış disiplini

Her saat önce son revizyon/CI, yeni gerçek kaynak veya izin, yeni doğrulanmış katkı, Bitcoin/Ethereum/diğer ağ kayıtları ve canlı hazırlık sağlık durumunu kontrol et. Aynı işi yeniden başlatma; kanıta dayalı farkı kaydet. Engelli işlerde bağımsız ilerletilebilir alt kabulü seç. Tam yayın ve mağaza durumları yalnız gerçek sürüm/URL/işlem kanıtıyla tamamlanır. Gün sonunda aynı işi bir kez say ve açık blokajları ayır. Üç setin tamamı için tek nihai yayın kararı; hiçbir gerçek bağış veya ödeme yetkisi tanımlanmaz.

## 30 Aralık tarihli baz plan (tarihsel)
Kanıt baz çizgisi: önceki 257 iş/446 kanıt korunur. 3739bcd6 adayında flagship 52675287561 ve macOS/Windows 52675287613 başarılı; f3dc060 güvenlik eklentisi 52677280326 başarılı; 644f8bca medya/kanıt adayı test ve readback ile kaydedildi, sonraki adayın exact CI sonucu ayrıca aranır.
Kamusal hazırlık ekranı production 7585018f-0fa4-4c2e-870d-9444878801b1 (7443d653); tam sürüm değildir. Mevcut Cloudflare bağlantısı doğru hesabı göstermediğinden yeni aday bu ekrana dağıtılmadı. Tam sürüm incelemesi ve onay kapıları açık.

| Açık kabul alanı | Mevcut bağ | Gerçek teslim koşulu | Durum |
|---|---|---|---|
| A1 Tam aday paketinin güvenli önizlemesi | YAY-04,06,07 | 884b61cb adayında 245/245 doğrulanmış dosya özel sahip inceleme V3 ortamına yüklendi; üç anonim istek 401, erişim sahibi dışında kapalı; 644f8bca ve sonraki revizyon için exact-head güvenli önizleme açık | Kısmi |
| A2 Geri dönüş | YAY-01,11,12 | Tam yedek envanteri, test edilen geri yükleme, önbellek geçişi ve okuma verisi korunması; 4b408f69 aday paketi SHA-256 ve 239 dosya çevrimdışı geri yükleme provası geçti, canlı rollback yapılmadı | Kısmi |
| A3 İnsan onayı | YAY-08,09 | Gerçek bağımsız uzman/inceleme, haklar ve yayım onayları aynı revizyona bağlı | Dış bağımlılık |
| B1 181 ISO dil kimliği | DIL-01–10 | 181 ayrı dilde bütün içerik ve işlev; varyantlar ve fallback sayılmaz. Locale sayfa birimi her varyantın SHA-256 özetiyle bağlı; çeviri revizyonu değişince önceki kabul kanıtı geçersizleşir | Açık |
| B2 Anlam eşdeğerliği | DIL, ILM | Ehil ilmî ve ana dil uzmanı onayı, kaynak revizyonu, yeniden kullanım hakkı | Dış bağımlılık |
| B3 Erişilebilir çeviri | DIL, TAS, APP | RTL, metin yakınlaştırma, font, klavye, ekran okuyucu, gerçek etkileşim, hata ve offline durumları | Açık |
| B4 Arama ve kaynak eşitliği | DIL, HAZ, VER | Başlık, gövde, kaynak açıklamaları, sözlük, arama, 365 günlük eğitim ve tüm araçlar aynı kapsam | Açık |
| C1 Kur’an indir | KUR, DIL, HAZ | 181 dilin gerçek yayıncı edisyonu; 87 kaynak seçeneği / 94 eksik; 0 tam izinli ve bağımsız onaylı dosya (Soranice Bamoki ayrı ckb kaydında; kur makro hedefinde King Fahd Kurmancî seçeneği, tam makro eşdeğerliği değil; bağımsız onay yok). Dosya, edisyon, lisans, kaynak, bütünlük ve inceleme ayrı | Açık |
| C2 Özgün Arapça mushaf | KUR, ILM | Tanzil özgün dosya/hash, 114 sûre/6236 ayet, bağımsız karşılaştırma ve uzman incelemesi | Kısmi |
| C3 Sesli mealler | KUR, DIL | 32 dil yayıncı tarafından tam kapsamlı meal kaynağı olarak listelenmiş; diğer 149 bu ölçütte doğrulanmamış; toplam 44 kaynak/araştırma adayı. Özgün tilavet ayrı; insan dinleme ve izin ayrı | Açık |
| C4 İndirme ve oynatma deneyimi | KUR, APP, TAS | Doğru dosya tipi, güvenli bağlantı, offline/erişilebilir seçenekler, cihaz üstünde dinleme | Açık |
| D1 Ders tahkiki | ILM, MAR | 467 taslak, 1446 kaynak, 2175 ilişki; ayet/hadis/eser referans doğruluğu ve bağımsız ilmî onay | Açık / dış bağımlılık |
| D2 Hadis kalitesi | ILM, KUR | Eser/baskı/numara/metin/sıhhat, şerh ve görüş farklılığı; bağımsız uzman kaydı | Açık / dış bağımlılık |
| D3 Günlük öğrenme | MAR | 365 günün özgün kaynaklı eğitim içeriği; 20 dönüşümlü günlük tema var, 345 benzersiz gün teması açık. Ayrı 30 Mârifetullah taslağı / 335 eksik; 365 gün Kur’an okuma dağılımı ayrı. Delilsiz özel fazilet iddiası yok | Açık |
| D4 Kitap ve tarih arşivi | HAZ, ILM | 71 kayıt ve 12 yeni tarihî eser adayı için gerçek edisyon, link, yazılı izin/PD gerekçesi ve tam metin izinli dağıtım; yeni kaynaklar aynı şema | Açık / dış bağımlılık |
| D5 Küresel destek | ILM, VER, DEN | Cevap ve onay ayrımı, muhatap kapsamı, 250 ülke/bölge uygulama araştırmasındaki eksikler. 8 yeni gönüllü medya ve 2 güvenlik destek daveti gönderildi; gerçek yanıt/katkı ayrı. Yeni muhataplar doğrulanır, mükerrer ve ücretli kampanya yok | Açık |
| E1 Namaz vakitleri | APP, KUR, ILM | IANA TZ, DST, yüksek enlem, Hanefî ikindi, ülke yöntemi ve resmî örnek karşılaştırması; Diyanet ve MUIS 24-örnek fark benchmarkı, resmî yöntem eşleşmesi yok | Açık |
| E2 Kıble | APP, KUR | Gerçek kuzey, koordinat/sapma, hata ve izinler; gerçek fiziksel cihaz doğrulaması | Açık |
| E3 Web/PWA | APP, TAS | iPhone/iPad/Android/desktop ve offline/yeniden bağlanma; Android debug APK derlendi ve imzalandı, gerçek cihaz bekliyor; iOS/iPadOS simulator derleme ve iki açılış testi geçti; Windows EXE üç dil konsol testi geçti, arşiv bütünlüğü doğrulandı; macOS ARM64 native derlendi, üç dil yürütülebilir test ve paket SHA doğrulandı; gerçek ekran okuyucu ve klavye | Açık |
| E4 Akıllı saat | APP, TAS | Sadece kullanıcının seçtiği namaz/okuma/dua/zikir bildirimleri; watchOS, Wear OS, HarmonyOS ve destekli eşleşen saatler. Telefon planlaması ve bildirim yansıtma; gerçek cihaz, iptal/tekrar/DST ve mağaza incelemesi açık. Saatte ayrıntılı ders uygulaması yok. | Kısmi / dış bağımlılık |
| E5 Akıllı TV | APP, TAS | Android TV/Google TV, tvOS, Tizen/webOS; yön tuşu, 720p/1080p/4K, okunabilirlik, gerçek donanım | Açık / dış bağımlılık |
| E6 Kişisel veri | APP, VER | Zorunlu olmayan giriş, OAuth/RLS, veri export/silme, izin, takip yok, cihazlar arası güvenlik | Açık |
| F1 Tam tasarım | TAS | Islamic zümrüt/mat beyaz/yumuşak pembe; ana sayfa ilke sloganları yok, kişisel imza yalnız iletişimde; tüm sayfa içerik ve durumları, dar/mobil/RTL/ekran okuyucu/gerçek etkileşim | Açık |
| F2 SEO ve AI keşif | DEN | Gerçek canonical, hreflang, sitemap, llms.txt, structured data, açık izinli indeksleme; yerel ISLAMGLOBAL MCP kaynak-durum eklentisi (181 dil + 4 proje kaydı, search/fetch, yalnız kamusal durum verisi); 208 SDK remote aday testi, 50 yerel SDK testi, bağımlılık güvenlik denetimi başarılı; HTTPS gerçek sağlayıcı, kimlik/alan doğrulaması, araç taraması, eklenti inceleme ve dizin yayını açık. Mevcut isimle benzer bağımsız uygulama bulunması nedeniyle marka ayrıştırma ve hak kontrolü; tescil/patent iddiası yok; tam yayından sonra erişim ve sonuç ölçümü | Açık |
| F3 Son bütünlük | DEN, YAY | Yeni head için exact CI, güvenlik, tüm bağlantılar, kaynak lisansı, erişilebilirlik. 7 bağımlılık bildirimi giderildi; sıfır bilinen bildirim yalnız ölçülen sürümler için, canlı HSTS/WAF/koruma ve bağımsız siber inceleme bekliyor. 22 dosyalı mevcut hazırlık kaynağı Merkle kanıtı 3 ücretsiz OpenTimestamps takvimince kabul edildi, Bitcoin blok doğrulaması bekliyor; yeni gerçek yayın için ayrı kanıt | Açık |
| F4 Gerçek canlı tam yayın | YAY-09,10,12 | Yalnız bağımsız onay ve yönetici yayım kararı sonrası canlı revizyon eşleşmesi, kanıt defteri | Beklemede |
| F5 Filistin insani yardım ve bağış yönetişimi | VER, DEN, YAY | Ticari kâr yok; Filistin’deki acil ihtiyaçları belgelenmiş yetkili insani yardım dernekleri/kuruluşları aracılığıyla siviller için gıda, su, sağlık, barınma, giyim, çocuk koruma ve eğitim; ayrı kısıtlı amaçlar bağımsız inceleme. Filipinler işletmeci izinleri ve sınır ötesi hukuki/kurum doğrulaması, mahremiyet; gerçek bağış/ödemeler kapalı. 23/23 geçmiş sentetik alt defter testi; Filistin hedef manifesti yeni, bağımsız çift onay ve mutabakat zorunlu. NCMF/BARMM dört eski danışma talebi tarihsel kayıt, yeni hedef değil; yeni kurum ortaklığı/onayı yok. | Açık / dış bağımlılık |

## İş yürütme sırası
A → B → C → D → E → F; bağımsız araştırma ve teknik testler paralel yapılabilir. Her turda yalnız yukarıdaki açık alt kabulün kanıtını ilerlet. Bir saat hedefi dış incelemenin kabul süresini veya fiziksel testlerin yapıldığını garanti etmez. Gözlem, taslak, link erişimi, teknik CI, bağımsız onay ve yayın statüleri birbirinden ayrıdır. Güncel testin kanıtı sonraki revizyon için geçerli kabul edilmez. Kamusal hazırlık ekranı tam sürüm kapıları sağlanmadan değiştirilmez.

## Proje kimliği ve fikrî mülkiyet
Mevcut proje, canonical halka açık hazırlık URL’si ve resmî kaynak deposuyla tanımlanır; benzer isimli bağımsız uygulamalara bağlılık, marka/patent tescili veya münhasır dinî bilgi sahipliği iddiası yoktur. İsim çakışması kontrolü açık; izin verilmedikçe ücretli tescil veya dış iletişim yapılmaz. İnsan katkısı, özgün yazılım hakları, üçüncü taraf lisansları ayrı belgelenir. Kullanıcı resmî danışma e-postasını istemediğinden gönderilmez.

## Son kullanıcı yolu ve unutulmaması gereken ayrıntılar (12:59 Manila)
- F3: Tam aday ve hazırlık ekranının tüm statik HTML bağlantıları, sayfa içi kimlikleri ve dosya indirme hedefleri CI'da denetlenir. 2 yanlış destek bağlantısı düzeltildi. Gerçek harici kaynak/erişim ve JS tarafından üretilen bağlantılar ayrı; yayıncı bağlantısı HTTP 200 olsa da eser/izin onayı değildir.
- F1/D5: Eski sabit Ramazan açılış ifadesi kaldırıldı; yalnızca gerçek kabul ve sahip onayı sonrası yayın. Bireysel, kurumsal ve gönüllü yazılım/çeviri katkıları aynı ilkelerle kabul incelemesine girebilir. Bağış, kişisel mesaj veya hesap bilgisi toplama henüz açık değildir.
- F3 (hata bildirimi/olay yönetimi): dil/eser/ayet numarası/revizyonla hata bildirme, ilmî ve güvenlik bildiriminin ayrı özel kanalları, yanlış metnin derhal geri çekilmesi, düzeltilen sürümün aynı dil ve cihazlarda doğrulanması, erişilebilir düzeltme geçmişi. Kanallar ve gerçek operasyon prova edilmeden tamam sayılmaz.
- F3 (felaket ve bağımlılık): geri dönüş noktası, bağımsız ikinci yedek, kontrollü süre içinde restore, DNS/TLS sona erme uyarısı, imzalı kaynak/paket envanteri ve bağımlılık lisansları. F3 güvenli yayın kanıtına bağlanır, 257 ana iş yeniden açılmaz.
- B3/E3/E4/E5: klavye ve ekran okuyucuda odak, dil yönü, yüzde 200/400 yakınlaştırma, düşük bağlantı/kapalı JS/izin reddi, baskı, depolama dolu, eski cihaz, büyük metin, TV uzaktan kumanda, yerel saat değişimi ve renk körlüğü senaryoları. Gerçek cihaz bulgusu ayrı kaydedilir.
-  dcf74b98 exact CI: 7/8 workflow başarılı; Windows işi başarılı, macOS işi iptal edildi (kod hatası kanıtı yok), bu revizyonun macOS kabulü açık. Önceki başarılı macOS kanıtı korunur ancak yeni head'e taşınmaz.

## 13:09–13:11 Manila kapsam düzeltmesi
- Kullanıcının yeni kararı: dünya çapında bilgi ve eşit 181 dil hedefi; Filistin insani yardım hedefi, önceki Filipinler/Mindanao yardım yönünü değiştirir. Gerçek bağış ve transfer yok; dört daha önceki e-posta tarihsel olarak korunur.
- D4: 83 mevcut eser/kaynak künyesi, sıfır yerel onaylı kitap. 8 yeni kurumsal portal ve 1 Princeton/NYU PDF (28 sayfa, SHA ve render doğrulandı) ayrı. Dosya yayıncıdan erişilir; yerel dosya/izin/ilmî kabul varsayılmaz.
- D1/B4: 44 dal, 418 konu, 473 benzersiz taslak, 2.191 geçerli kaynak ilişkisi; 50 kaynaklı alt konu önerisi mevcut üst derslere bağlı. 2.000 alt başlık hedefi açık. Yeni ders ve onay sayısı üretilmedi.
- F1/B1: eski 33 dil hedefi ifadesi düzeltildi; 181 ISO kimliği tek hedef, 33 mevcut rehber girişi farklı ölçüm.

## 13:15 ek doğruluk denetimi
- D4: 83 kaynak kartına yanlış teknik hazır bayrağı atanmıştı; yeni durumlar 66 künye/harici okuma/portal, 17 harici tarihî kayıt, 0 yerel onaylı, 0 bağımsız onaylı yerel eser. 11 arama/süzgeç vakası ve iki sıfırlama kontrolü; Kur’an merkezlerinin ikili filtreleri korunur.
- F5: OCHA 30 Kasım proje tablosunda iki Gazze kuruluşunun mevcut beslenme ve WASH finansmanı doğrulandı; yeni karşılanmamış acil ihtiyaç, teslimat erişimi ve yasal alıcı doğrulanmadı. Hiçbir ödeme veya yeni iletişim yok. Önceki Mindanao dört gönderimden biri NCMF BPE adresinde kalıcı teslim hatası; eski hedefe tekrar gönderilmez.

- F3: Önceki kamusal hazırlık OTS kanıtı Bitcoin 982258 blok başlığına yükseldi; iki ayrı sağlayıcı üzerinden hash, Merkle, PoW eşleşti; 7 onay gözlendi. Yerel tam düğüm yok. Yeni 5 katalog + 1 gerçek kaynak PDF Merkle kanıtı dört ücretsiz takvim tarafından kabul edildi; zincir onayı ayrıca beklenir. Eser içeriği, kişisel veri, telif onayı veya patent zincirde değildir.

## 13:24 Manila küresel kapsam denetimi
- Önceden kamu adayına karışan GLOBALWEP/Vaulta/kripto görevleri artık yalnız eski inceleme panosu olarak korunur; 257 iş ve kanıt silinmedi. ISLAMGLOBAL durum sayfası sadece gerçek proje ölçümlerinden üretilir, dış GitHub isteği yok.
- IG-26-T009/T010 ülke odaklı acil yardım ve aile hukuku örnekleri kaldırıldı; evrensel güvenli başvuru ilkeleri ve uluslararası DSÖ/BM kaynakları kullanıldı. 473 ders korunuyor, 1457 kaynak ve 2188 ilişki güncel; ülkeye özgü eski kaynakların önceki revizyonu korunur.
- Genel sayfalarda kişisel/yerel bölge ayrıntıları kullanılmaz. 181 dil ve 250 ülke/bölge eşit yaklaşımı (ülke kurumları ayrı kapsam, hiçbir ulusal mevzuat evrensel değil) korunur. Sağlık, bilim, felsefe, ekonomi gibi yardımcı alanlar kaynaklı ve açıkça eğitim/bağlam olarak ayrılır; dinî hüküm yerine sunulmaz.
- D4: Aynı isimli dört hadis eseri müellifleriyle ayrıldı; mükerrer sanılarak gerçek ayrı eserler silinmedi. Namaz vakti API/araç bağlantıları kitap olmayan teknik rafa taşındı. 250 ülke/bölge için ayrı, eşit dizin; yalnız 71 bölgede 83 incelenmiş konuya özgü kaynak bağlantısı gösterilir, diğer 179 bu ölçütte açık. Yerel ofis ve genel coğrafi kaynaklar ana bilgi rehberine alınmaz.

## 13:37 Manila kesin içerik kapsamı
- 6 genel tıp, egzersiz ve tarama ders gövdesi kamu adayından ve aramadan çıkarıldı; 418 tarihsel konu kimliği korunuyor, 412 görünür alt konu + 44 giriş + 11 temel = 467 taslak, 1446 kaynak ve 2175 ilişki. Önceki revizyon ve geri çekme nedenleri inceleme kaydında. 12 gerekli destek dersi açıkça kapsam gerekçesine bağlandı (onay değildir); güvenlik ve ehil yardım gereksinimi korunuyor.
- Kalıcı AGENTS/amaç kuralı ve 467 içerik + 276 kamusal dosya hash kapsam envanteri; doğrulanmamış yeni/düzenlenmiş içerik, kaynaksız kayıt, kapsam gerekçesi yokluğu veya sahte onay CI engelidir. Kapsam incelemesi ilmî onay yerine geçmez.
- Eski 11 sesli meâl sayısı gerçek arayüzdeki 13 dış edisyon seçeneğiyle düzeltildi; tüm sesli dil kapsamı ve izin ayrı.

## 15:02 Manila — İncelemeyi hızlandırma (gerçek onay değil)
- f6e4a1fc exact-head flagship 52697421269: tarayıcı, erişilebilirlik ve paketleme başarılı; paket 18219455996. Toplam 6/8 workflow başarılı, Windows başarılı; iOS ve macOS işleri iptal edildi, bu sürümde tamamlanmış sayılmaz. Kamuya tam yayın yapılmadı.
- D1: Özel kanıt kabul konsolu artık 467 açık ders, 1446 kaynak ve 2175 eşleşme ile eşleşir. 45 ayrı uzman paketi (11 temel ders grubu + 44 ilim dalı) mevcut gerçek kimliklerden oluşturulur, tam katalog/metin SHA-256 ile bağlanır. 467/467 benzersiz ders ve 2175/2175 kaynak ilişkisi doğrulandı; hiçbir inceleme/onay üretilmedi. Uzmanlar paralel çalışabilir, her kayıt ayrı karar ve belge gerektirir. Kayıtlar yerelde, kişi ve izin belgeleri kamu reposuna yüklenmez.
- Yayımcı lisansları: Yazılı kapsamlı koşullu izinlerin tam metinleri özel tutulur; her edisyon, sürüm, atıf, yeniden dağıtım formatı ve ses hakkı ayrı doğrulanır. Yayımcı meali/sesli meal hakkı tilavet veya bağımsız ilmî onay yerine geçmez. Bekleyen kurumlara mükerrer gönderim yapılmaz; öncelikli paketler konuya göre, kullanıcı onayı sonrası iletilir.

## 15:05 Manila — akıllı saatler yalnız bildirim
- Yeni kullanıcı kararı: saatler ve bileklikler yalnız bildirim; telefon/tablet/bilgisayar/TV tam öğrenme arayüzleri korunur. İnceleme dosyası review/devices/watch-notifications.html: onaylanmış saatleri kullanıcı girer; 150 olay, 90 gün, açık UTC farkı, RFC 5545 DISPLAY alarmı ve özel etiket varsayılanı. Yerel ICS dışa aktarımı gerçek, otomatik/native push ve fiziksel saat teslimi henüz yok. Kullanıcı takvime ekler ve çift cihaz teslimini test eder. 181 dil, model bazlı yansıtma, opt-in, iptal, saat dilimi/DST, cihaz/store ve ilmî vakit doğrulaması koşulları korunur. CI statik/JS test eklendi.

### 31 Aralık 2026 — F5 bağış fonları ve kamu şeffaflığı
- F5 kapsamında üç ayrı fon: zarar gören ehil kişiler için zekât; ihtiyaç sahibi ilim öğrencileri için zekât; cami/mescit için sadaka-i câriye. Acil ihtiyaçları doğrulanmış yetkili yardım kuruluşları, Filistin önceliği korunur. Zekâttan genel gider, yapı veya diğer fona aktarım yok; fon bazında makbuz ve mutabakat, temlik ve bağımsız fıkhî inceleme zorunlu.
- Otomatik muhasebe ve kamu raporunda fon/para birimi ayrımı, belge hash ve doğrulama, kişisel veri içermeyen redakte belge; özel orijinal belge yalnız yetkili denetimde. İki bağımsız insan onayı olmadan ödeme olmaz. Açık kodun lisans incelemesi, hukukî izin, gerçek sağlayıcı, belge redaksiyon kontrolü ve canlı denetim açık kalır.
- Eski 23 sentetik muhasebe testi korunur; `restricted_funds.py` ve `test_restricted_funds.py` ek üç fon simülasyonudur. Gerçek tahsilat, harcama ve kurumsal ortaklık 0. Yeni UI hazırlık ve aday kodudur; yayın/bağımsız onay değildir.
