(()=>{
 'use strict';
 const by=id=>document.getElementById('source-'+id);
 const lessons={"21-T001": "/peygamberler-dersleri.html#adem", "21-T004": "/peygamberler-dersleri.html#yusuf", "21-T009": "/peygamberler-dersleri.html#kissa-kaynagi", "22-T002": "/siyer-dersleri.html#ilk-vahiy", "22-T004": "/siyer-dersleri.html#hicret", "22-T006": "/siyer-dersleri.html#aile", "22-T008": "/siyer-dersleri.html#hudeybiye", "22-T010": "/siyer-dersleri.html#vefat", "23-T002": "/sahabe-dersleri.html#iki-calisma", "23-T003": "/sahabe-dersleri.html#aile-baglami", "23-T004": "/sahabe-dersleri.html#ders-talebi", "23-T008": "/sahabe-dersleri.html#nispet-sihhat", "24-T001": "/alimler-dersleri.html#taberi", "24-T005": "/alimler-dersleri.html#kuseyri", "24-T008": "/alimler-dersleri.html#mukaddime", "24-T009": "/alimler-dersleri.html#makale-okuma"};
 const questions=[
  ["21-T001", "Âdem ile eşinin birlikte bağışlanma istediği duayı nerede okursun?", ["A‘râf 7/23", "Bakara 2/31"], 0, "Bakara 2/31 isimlerin öğretilmesini, A‘râf 7/23 ise ikisinin birlikte yakarışını aktarır."],
  ["21-T004", "Ürünün başağında bırakılması önerisini hangi âyette izlersin?", ["Yûsuf 12/43", "Yûsuf 12/47"], 1, "43. âyette hükümdar rüyasını anlatır. Hazırlık önerisi Hz. Yûsuf’un cevabında yer alır."],
  ["21-T009", "Mağaradakilerin sayısı konusunda Sa‘dî’nin tercihinin türü nedir?", ["Tefsir yorumu", "Sahâbî sözü"], 0, "Müfessirin Kehf 18/22’den çıkardığı sonucu kendisine nispet et."],
  ["22-T002", "Hz. Hatice’nin Hira dönüşündeki tesellisini hangi kayıtta bulursun?", ["Alak 96/1", "Buhârî 3"], 1, "Bu sözler Hz. Âişe’nin naklettiği olayın parçasıdır."],
  ["22-T004", "Mağarada kalınan gece sayısı için hangi kaynağa bakarsın?", ["Buhârî 3905", "Tevbe 9/40"], 0, "Hz. Âişe’nin rivayetinde üç gece ayrıntısı yer alır."],
  ["22-T006", "Hz. Âişe’nin aile hayatı hakkındaki cevabını nerede okursun?", ["Kalem 68/4", "Buhârî 676"], 1, "Esved’in sorusuyla Hz. Âişe’nin cevabı hadis kaydında bulunur."],
  ["22-T008", "Buhârî 2731 ve 2732 için buradaki dizin kaç ayrı sayfaya yönlendirir?", ["Bir", "İki"], 0, "İki numara aynı bağlantılı kayıtta yer alır. Sayfa sayısı ile rivayet sayısını ayır."],
  ["22-T010", "Hz. Ebû Bekir’in âyeti okuduğu olayı hangi kaynak aktarır?", ["Âl-i İmrân 3/144", "Buhârî 4452–4454"], 1, "Âyetin metni ile o gün okunmasını anlatan rivayeti ayrı kaydet."],
  ["23-T002", "Hangi kayıt, Hafsa’daki sahifelerin çoğaltılmasıyla ilgilidir?", ["Buhârî 4986", "Buhârî 4987"], 1, "Enes b. Mâlik’in aktarımında Hz. Osman’ın görevlendirdiği heyet yer alır. 4986’da ise Zeyd önceki çalışmayı anlatır."],
  ["23-T003", "Müslim 2408a’da aile hakkındaki soruya cevap veren kimdir?", ["Zeyd b. Erkam", "Hz. Âişe"], 0, "Rivayette konuşma aktarılır, ardından dinleyiciler Zeyd’e soru sorar. Hz. Âişe’nin örtü anlatımı Müslim 2424’tedir."],
  ["23-T004", "Kadınların kendilerine zaman ayrılması talebini hangi kayıtta bulursun?", ["Buhârî 101", "Müslim 2424"], 0, "Ebû Saîd’in nakli talebi ve verilen cevabı içerir. Örtü olayı ayrı bir anlatımdır."],
  ["23-T008", "Bir naklin “mevkuf” diye anılması öncelikle hangi soruyu cevaplar?", ["Senedin sıhhat derecesi nedir?", "Nakil kimde kalıyor?"], 1, "Mevkuf bir aktarım sahâbîde kalır. Sağlamlığı ayrı incelenir."],
  ["24-T001", "Taberî’nin bir açıklamayı benimsediğini göstermek için ne ararsın?", ["Onu ilk sırada nakletmesini", "Tercihini gösteren değerlendirmesini"], 1, "Bir yorumu derlemek ile onu gerekçelendirerek seçmek farklı işlemlerdir."],
  ["24-T005", "Tasavvuf terimleri üzerine çalışıyorsun. Hangi er-Risâle’yi ararsın?", ["Kuşeyrî’nin eseri", "Şâfiî’nin eseri"], 0, "Aynı kısa başlık iki esere aittir. Şâfiî’nin kitabı fıkıh usulünü konu alır."],
  ["24-T008", "İbn Haldûn’un Mukaddime’sini tanıtan TDV maddesini kim yazdı?", ["İbn Haldûn", "Tahsin Görgün"], 1, "Kitap İbn Haldûn’a, başvuru maddesi Tahsin Görgün’e aittir."],
  ["24-T009", "Bir araştırma makalesindeki savın hangi kitaba dayandığını nasıl kontrol edersin?", ["İlgili atfı ve gösterilen yeri karşılaştırırım.", "Yalnız kaynakçadaki kitap sayısına bakarım."], 0, "Kaynakça tek başına bir iddia ile onu destekleyen bölüm arasındaki bağı göstermez."]
 ];
 let i=0;
 const attempts=new Map();
 function score(){
  const first=[...attempts.values()].filter(Boolean).length;
  by('score').textContent=attempts.size+' soru yanıtlandı · İlk seçimde '+first+' doğru';
  by('meter').value=attempts.size;
 }
 function show(){
  const [target,prompt,choices,correct,reason]=questions[i];
  by('index').textContent=(i+1)+' / '+questions.length;
  by('question').textContent=prompt;
  by('read').href=lessons[target];
  by('result').textContent='';score();
  by('next').textContent=i===questions.length-1?'Baştan başla':'Sonraki soru';
  const buttons=choices.map((option,n)=>{
   const b=document.createElement('button');b.type='button';b.textContent=option;b.setAttribute('aria-pressed','false');
   b.onclick=()=>{
    if(!attempts.has(i)){attempts.set(i,n===correct);score()}
    for(const each of buttons)each.setAttribute('aria-pressed',String(each===b));
    by('result').textContent=(n===correct?'Doğru. ':'Doğru seçenek “'+choices[correct]+'”. ')+reason;
   };
   return b;
  });
  by('options').replaceChildren(...buttons);
 }
 by('next').onclick=()=>{i=(i+1)%questions.length;if(i===0)attempts.clear();show();by('question').focus()};
 show();by('test').hidden=false;
})();
