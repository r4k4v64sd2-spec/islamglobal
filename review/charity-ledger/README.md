# ISLAMGLOBAL — Filistin insani yardım amacı ve şeffaf kayıt taslağı
Durum: yalnızca test ve planlama. Gerçek bağış yok; canlı bağış butonu, alıcı hesabı, ödeme API'si, cüzdan veya para transferi yok.

## Amaç
ISLAMGLOBAL'da ticari kâr/komisyon, reklam, kişisel takip veya proje sahibine gelir dağıtımı yok. 30 Aralık tarihli insani yardım planı ve Filistin önceliği ayrı korunur. Yeni 2 Ocak dünya çapında kitap fonu yalnız kendi gönüllü bağışlarından, aşağıdaki V3 koşullarıyla değerlendirilir. Fonlar doğrudan bireylere veya kişisel hesaplara değil, acil ihtiyaçları ve teslimat planı doğrulanmış yetkili insani yardım kuruluşlarına tahsis edilir. Öncelik gıda, su ve hijyen, sağlık, geçici barınma, giyim, çocuk koruma ve eğitimdir; yardım inanç, etnik köken veya siyasi görüşe bağlanmaz. Cami/mescit veya dinî eğitim gibi ayrı kısıtlı amaçlar ancak güvenilir kurumun uygunluk, mevcut ihtiyaç ve hukuk/ilmî incelemesiyle ele alınır. 30 Aralık 13:09 Manila kullanıcı kararı önceki Mindanao hedefinin yerine geçer. Önceden gönderilen dört danışma e-postası tarihsel kayıt olup ortaklık veya taahhüt değildir; yeni yerel yardım süreci başlatılmaz. Zekât ve vakıf bağışları bağımsız ilmî ve hukuki şartlar belirlenmeden genel fonlara katılmaz. Bağışta görünen brüt tutar, işlem masrafı ve net tutar ayrı raporlanır. Bağışların tamamının net olarak hayra aktarılması ancak ücretler ayrıca karşılanabiliyorsa ve mutabakat kanıtlanıyorsa söylenebilir.

## Yasal hazırlık ve gerçek yayın kapıları
1. Filipinler’deki proje işletmecisi için uygulanabilir SEC/DSWD koşullarına uyumlu ve Filistin’e yasal sınır ötesi yardım iletebilen doğrulanmış insani kurumla yazılı iş birliğini tercih et; bağımsız vakıf kurmanın sermaye/masraf koşulları olabilir. Kurumun bankadaki unvanını, yetkisini, kayıt/izin süresini, proje bütçesi ve hak sahipliği niteliğini doğrula. Kişisel hesap yok.
2. Filipinler DSWD/ilgili yerel yetkiliden açık yazılı bağış toplama/online duyuru izni ve hangi faaliyetlerin kapsandığını teyit et; kayıtlı ortak üzerinden ödeme de otomatik muafiyet değildir. İzin yoksa bağış butonu, ödeme linki veya banka/wallet bilgisi yok. İzin kapsamı/yer/bütçe dışına fon kaydırma yok. Her fonun kendi ülke/amaç hedefi doğrulanmadan hiçbir işlem yok; Filistin insani yardım planı ayrı, dünya çapında kitap fonu ayrı; uluslararası transfer, kurum/yararlanıcı doğrulaması, uygulanabilir yaptırımlar, insani erişim ve bağımsız denetim belgelenmelidir.
3. Doğrulanmış banka veya BSP denetimli ödeme sağlayıcısının kurumsal kanalı, geçerli anlaşma ve gerçek işlem ücretleri; kart verisi ISLAMGLOBAL'e gelmez. Bağışçı ve alıcıya ilişkin BIR belge, makbuz, yükümlülük ve vergi muafiyetleri uzman tarafından teyit edilir. Vergi indirimi otomatik garanti edilmez.
4. SEC/AMLC risk-temelli kurum doğrulaması, gerçek yararlanıcı ve yetkili temsilci incelemesi, uygulanabilir yaptırım kontrolü, çıkar çatışması ve sahte fatura denetimi. Nitelikli bağımsız yerel denetçiler, ilmi danışmanlar ve CPA; yardım yapan ve alan kişi mahremiyeti.
5. Kullanıcı onayı, kayıtlı yetkili kurumun bütçesi, izin, güvenlik, sağlayıcı şartı, mutabakat, gerçek test ve bağımsız dış inceleme tamamlandıktan sonra ayrıca canlıya alma kararı. Mevcut masrafsız geliştirme ilkesi korunur; hiçbir ücret, hesap, gerçek ödeme veya bağış çağrısı bu taslaktan yetkilendirilmez.

## Sistem hedefi
- Fonlar: cami/mescit, gıda, giyim, eğitim ve yalnız belgelenmiş diğer ihtiyaç. Finansman kaynağı, bağış amacı, brüt, ücret, net, iade ve kalan tahsis ayrı. Platform gideri varsa ayrı açık finansman hesabında; bağış fonuna karıştırılmaz.
- Her makbuz ve sağlayıcı olayının benzersiz kimliği, imzalı webhook doğrulaması, idempotency, para birimi/kur ve kuruş bazlı çift taraflı muhasebe. Brüt-net ve fon bakiyesi denge kontrolü. Bekleyen ödeme gerçek tamamlanan sayılmaz.
- Önceden onaylanan doğrulanmış kurum/bütçe/amaç üzerinden sistem ödeme önerisi hazırlar. Yeni alıcı, banka hesabı değişikliği, onaysız tutar, izin bitişi, kara para risk uyarısı veya mutabakat farkı bloklar. Ayrı yetkili iki kişi alıcı ve bütçeyi onaylar; gerçek transfer yalnız yetkili kurumun banka/PSP iş akışında bağımsız onay ve kesin banka kanıtıyla tamamlanır. AI tek başına para gönderemez.
- İade/chargeback ve başarısız işlem, mükerrer önleme, günlük üçlü mutabakat (sağlayıcı/banka/defter), uzlaştırılamayan farkta otomatik durdurma. Yetkili insan denetimi ve bağımsız muhasebe kontrolü kaldırılmaz.
- Halka anonimleştirilmiş aylık brüt bağış, kesintiler, iadeler, net fon, doğrulanmış gider ve kalan bakiye; harcama kategorisi, tarih ve bağımsız rapor. Ham finansal kayıt, çocuk/bağışçı kimliği veya hesap bilgisi blockchain'e yazılmaz; yalnız toplu raporun hash'i ayrı doğrulanabilir.

## Bu prototipin gerçek sınırları
`ledger.py` yalnız sentetik DEMO kimlikleri kabul eden kısıtlı-fon alt defteridir. 23 testle tam sayı kuruş, brüt/net denklik, ayrılmış fonlar, benzersiz işlem/banka kanıtı, bütçe, iki farklı örnek onay kimliği, alıcı değişikliği, durdurma, iade, yeniden oynatma ve hash zinciri sınanır. Gerçek kimlik doğrulama, kalıcı transactional veritabanı, çift taraflı genel muhasebe, imzalı webhook, banka/PSP entegrasyonu, gerçek ödemeler ve izinler henüz yok. Hash zinciri değişikliği gösterebilir; tek başına defterin gerçeğe uygunluğunu veya harici denetimi kanıtlamaz.

`example-demo-report.json` tamamen kurgusal sayısal örnektir; alınan gerçek bağış veya yapılan ödeme değildir.
```sh
cd review/charity-ledger
python -m unittest -v
```

Resmî ön inceleme kaynakları (erişim 2026-12-30):
- DSWD kamu bağış izni ve online kapsam: https://helps.dswd.gov.ph/Home/PubSolFAQ/ ve https://dswd.gov.ph/issuances/MCs/MC_2024-009.pdf
- DSWD Kaagapay yetkili kuruluş altyapısı: https://www.dswd.gov.ph/dswds-kaagapay-portal-ensures-legitimacy-of-public-solicitation-activities/
- SEC kayıtlı hayır kuruluşları: https://www.sec.gov.ph/foundations/frequently-asked-questions/
- BIR nakdi bağış makbuz/vergilendirme: https://bir-cdn.bir.gov.ph/BIR/pdf/RMC%20No.%2010-2026%20Digest.pdf
- BSP ödeme sistemi: https://www.bsp.gov.ph/PaymentAndSettlement/FAQ_OPS_Registration.pdf
- SEC AML NPO denetimi: https://www.sec.gov.ph/wp-content/uploads/2020/02/2019MCNo25.pdf
- NPC kişisel veri: https://privacy.gov.ph/data-privacy-act/
Hukuki ve vergisel koşullar, ilgili yetkili kurum ve yerel uzman tarafından özel durum için doğrulanmalıdır.

Önceki 23 testin sentetik PHP ve beş fon örneği, gerçek Filistin ödeme desteği değildir. Yeni hedef manifesti ayrı doğrulanır; kaynaklar yalnız kurumsal başvuru niteliğindedir, ödeme bağlantısı veya ortaklık değildir.

Filistin ihtiyaç araştırması (kurumsal kaynak, ortaklık değildir):
- UN OCHA 2027 Humanitarian Needs and Response Plan: https://www.ochaopt.org/sites/default/files/OPT_HNRP_2027.pdf
- UNICEF State of Palestine Appeal: https://www.unicef.org/appeals/state-of-palestine
- OCHA oPt Humanitarian Fund: https://www.ochaopt.org/page/opt-humanitarian-fund/monthly-update

## 31 Aralık — üç ayrı fon (V2, sentetik)
`restricted_funds.py` ek modüldür; eski defter ve test kanıtı korunur. İki ayrı zekât ve bir sadaka-i câriye fonu; hak sahipliği, fıkhî inceleme ve temlik delili, ayrı makbuz, çift insan onayı, mutabakat, değişikliğe duyarlı defter, fatura/teslim teyidi ve yalnız temizlenmiş belge alanlarının kamu projeksiyonu sınanır. Uygulama ödeme yapmaz. Fon bakiyeleri yalnız sentetik PHP centavo örnekleridir; üretimde para birimi başına ayrı muhasebe, geçerli izinler, kurumsal hesap, gerçek imzalı banka kanıtı, bağımsız uzman ve güvenli belge redaksiyonu gereklidir. Gerçek faturaların tamamı kamusal değil; yetkili denetimde saklanır. Kamuya yalnız mahremiyet denetiminden geçmiş belge kopyası ve tutar/amaç/kur bilgisi çıkar.

Sentetik imzalı olmayan olay zincirinden yerel redakte demo JSON çıktısı: `python export_public_demo.py synthetic-journal.json public-demo.json`. Zincir bozulursa önceki çıktı korunur. Bu çıktı gerçek fatura değildir; gerçek redakte PDF/dijital makbuz dosyası ve finansal doğrulama üretim kapısına bağlıdır.

## 2 Ocak — dünya çapında ücretsiz kitap setleri (V3, sentetik)
Kullanıcının yeni talebi: basım bütçesi olmayan kişilere, talep ettikleri onaylı kitap veya seti kendi dilinde ücretsiz ulaştırmak. `sadaqa_books_worldwide` yeni bir opt-in gönüllü sadaka fonudur; zekât veya önceki sadaka-i câriye fonu değildir ve tarihsel kayıtların amaçları değiştirilmez. Genel gider, fonlar arası aktarım, kişisel hesap veya alıcı ücreti yok. Diğer üç fon, makbuz ve kısıtlı bakiyeleri olduğu gibi korunur.

- Dünya kapsamı: ülke/alan kodu, özel bölge referansı ve istenen dil, mevcut ISO kaynak kataloglarından kontrol edilir. Tam dil, baskı/edisyon ve her kitaptaki adet eşleştirilir; eksik dil veya eser yerine başka bir dil ya da edisyon rızasız konmaz. İzin, ilmî/ana dil onayı ve baskıya uygunluk her edisyon için ayrı kanıttır; sahte onay veya izinsiz çoğaltma yapılamaz. Gerçek dosyaların çözünürlük, lisans, bütünlük ve telif kullanım kapsamı ayrıca denetlenir.
- Doğrulanmış yerel yardım kuruluşu, eğitim kurumu veya dernek üzerinden özel ihtiyaç incelemesi, isteğin doğrulanması, uygun maliyet, izin (operator + dağıtım ülkesi + gerekiyorsa sınır ötesi) ve güvenli teslimat planı. Her kurumla tek açık talep; yazılı kabul olmadan ortak veya dağıtım noktası ilan edilmez. Önce yerel basım/teslimat uygulanabilirliği, aksi halde güvenli yasal sevkiyat incelenir; kitap, dağıtım veya teslimat için alıcı ücret ödemez. Finansman/kapasite yoksa talep bekler; kesin teslim süresi vaadi yok.
- `book_request_review` gerçek bir form değil, sentetik inceleme olayıdır. Özel talep referansı, ISO ülke/alan ve dil, bölge referansı, edition/set/adet, gereksinim ve kuruluş kanıtı. Gerçek isim, adres, telefon, gelir, inanç, çocuk veya sağlık bilgisi kabul edilmez. Üretime geçişte güvenli ayrılmış rol tabanlı özel talep kanalı, kısa saklama ve silme süresi, asgari teslimat verisi (yalnız yetkili dağıtıcının gerçekten ihtiyacı olduğunda) ve gizlilik incelemesi gerekir.
- `reserve_books` sadece ayrı gönüllü fon ve basım+teslimat gideri için kullanılabilir; toplam, kalem giderleri, bütçe, izinler ve iki bağımsız insan onayı zorunlu. Eski genel `reserve` kitap fonunu kabul etmez. `simulate_confirm_books` tam eşleşen ülke/bölge/dil/kuruluş, edisyon+adet, ücretsiz teslimat ve banka/teslim/redaksiyon kanıtı olmadan defteri değiştirmez. Gerçek ödeme veya gerçek sevkiyat gerçekleştirmez. Kısmi/başka kitap teslimi başarı sayılmaz; iptal ve iade ayrı izlenir.
- Kamusal demo yalnız fonda toplam sentetik tutarı, kişisel veriden arındırılmış belge özetini ve toplu sentetik teslim-adedi gösterir. Talep, ülke/dil/bölge, kişi/kuruluş, adres, onaylayan kimlikleri ve küçük grupları belirleyebilecek veriler çıkmaz. Üretimde mahremiyet açısından düşük sayılı gruplar da bastırılır, gerçek fatura ve teslim kanıtı yalnız yetkili denetimde tutulur; kamusal kopya redaksiyon incelemesi ister. Sentetik olayların hash'i gerçek ödeme/yetki/teslim kanıtı değildir.

`target-policy.json` içindeki `book_fund_v3` yalnız yeni scoped hazırlık tanımıdır. `restricted_funds_v2` tarihsel üç fonu korur. Gerçek bağış, kitap isteği, basım, ödeme ve sevkiyat kapalı; kayıtlı gerçek ortaklık veya teslimat yok. Geliştirme maliyeti yok, bu değişiklik hiçbir hesap açmaz. Uygulanabilir hukuk/fıkıh, lisans ve teslimat denetimi ile sahibin ayrı güvenli yayın onayı olmadan canlıya alınamaz.

V3 için karşılaştırma ve hukukî ön inceleme (uygulanabilirlik yerel yetkili tarafından ayrıca doğrulanır; ortaklık/izin değil):
- UK Charity Commission, bağışın amaçlanan kullanımı ve kuruluş/son kullanım denetimi: https://www.gov.uk/government/publications/charities-due-diligence-monitoring-and-verifying-the-end-use-of-charitable-funds/chapter-2-due-diligence-monitoring-and-end-use-of-funds
- UK Charity Commission, kısıtlı bağış/bağış toplama: https://www.gov.uk/government/publications/charity-fundraising-a-guide-to-trustee-duties-cc20/charities-and-fundraising
- Türkiye Diyanet Vakfı, kitap hediye programı (yalnız örnek): https://tdv.org/tr-TR/faaliyetlerimiz/hediyem-kitap-olsun/

## 2 Ocak — son kapsam ve ihtiyaç önceliği (V4)
Dört ayrı amaç birlikte korunur: savaş ve afet mağdurlarının zekât fonu, ihtiyaç sahibi ilim öğrencilerinin zekât fonu, cami/mescit sadaka-i câriye fonu ve dünya çapında gönüllü kitap basım/dağıtım fonu. Ümmetin ve ihtiyaç sahiplerinin belgelenmiş acil ihtiyacı, yalnız bağışçının seçtiği fonun uygun amacı içinde önceliklendirilir. İhtiyaç, hak sahipliği/uygunluk, kuruluş ve yerel erişim, mevcut kısıtlı bütçe, güvenli ve yasal teslimat birlikte değerlendirilir; iki bağımsız insan incelemesi gerekir. Bir fonda aciliyet/bütçe farkı başka bir fondan para taşıma gerekçesi olamaz. Otomasyon tek başına hak sahibi seçmez, ödeme veya teslimat başlatmaz. Gerçek talep, öncelik kararı, bağış ve ödeme yoktur; gerçek kişi veya maddi ihtiyaç bilgisi kamuya çıkarılmaz. `need_priority_v4` bu amaçtaki hazırlık politikasıdır, üretimde işleyen sıralama algoritması değildir.
