(()=> {
'use strict';
const $=id=>document.getElementById(id),q=$('world-query'),type=$('world-type'),guide=$('world-guide'),clear=$('world-clear'),list=$('world-results'),status=$('world-status'),prev=$('world-prev'),next=$('world-next');
if(!q||!type||!guide||!clear||!list||!status||!prev||!next)return;
const norm=s=>String(s).toLowerCase().normalize('NFKD').replace(/\p{M}/gu,'').replace(/ı/g,'i');
const display=(tag,locale)=>{try{return new Intl.DisplayNames([locale],{type:'language',fallback:'none'}).of(tag)||'';}catch{return '';}};
const node=(tag,content,cls)=>{const el=document.createElement(tag);el.textContent=content;if(cls)el.className=cls;return el;};
// CATALOG-VALIDATOR-BEGIN
function validateTargetCatalog(d){
 const rtlScripts=new Set(['Adlm','Arab','Hebr','Nkoo','Syrc']);
 if(!d||!Array.isArray(d.rows)||d.rows.length!==181)throw Error('invalid target count');
 const seen=new Set();
 return d.rows.map(r=>{
  if(!r||typeof r.tag!=='string'||typeof r.name!=='string'||!r.name.trim()||typeof r.iso6393!=='string'||!/^[a-z]{3}$/.test(r.iso6393)||!['modern','moderate','basic','existing'].includes(r.level)||typeof r.existingGuide!=='boolean'||r.translationStatus!=='not_verified')throw Error('invalid catalog row');
  const [canonical]=Intl.getCanonicalLocales(r.tag);
  const locale=new Intl.Locale(canonical);
  if(canonical!==r.tag||locale.baseName!==canonical||seen.has(canonical))throw Error('noncanonical, duplicate or extended locale');
  seen.add(canonical);
  const script=locale.maximize().script;
  if(!script||!/^[A-Z][a-z]{3}$/.test(script))throw Error('script unavailable');
  return {...r,script,direction:rtlScripts.has(script)?'rtl':'ltr'};
 });
}
// CATALOG-VALIDATOR-END
// NAV-DRAFTS-BEGIN
const navigationDrafts={
  "az": [
    "Ana səhifə",
    "Quran",
    "Dinlə",
    "Akademiya",
    "Mənbələr",
    "Tərcümə layihəsi — yoxlama gözlənilir"
  ],
  "bg": [
    "Начало",
    "Коран",
    "Слушане",
    "Академия",
    "Източници",
    "Чернова на превода — очаква проверка"
  ],
  "ca": [
    "Inici",
    "Alcorà",
    "Escolta",
    "Acadèmia",
    "Fonts",
    "Esborrany de traducció — pendent de revisió"
  ],
  "cs": [
    "Úvodní stránka",
    "Korán",
    "Poslech",
    "Akademie",
    "Zdroje",
    "Návrh překladu — čeká na kontrolu"
  ],
  "da": [
    "Forside",
    "Koranen",
    "Lyt",
    "Akademi",
    "Kilder",
    "Oversættelsesudkast — afventer gennemgang"
  ],
  "el": [
    "Αρχική σελίδα",
    "Κοράνι",
    "Ακρόαση",
    "Ακαδημία",
    "Πηγές",
    "Προσχέδιο μετάφρασης — εκκρεμεί έλεγχος"
  ],
  "et": [
    "Avaleht",
    "Koraan",
    "Kuula",
    "Akadeemia",
    "Allikad",
    "Tõlkemustand — ootab ülevaatamist"
  ],
  "fi": [
    "Etusivu",
    "Koraani",
    "Kuuntele",
    "Akatemia",
    "Lähteet",
    "Käännösluonnos — odottaa tarkistusta"
  ],
  "hr": [
    "Početna stranica",
    "Kuran",
    "Slušanje",
    "Akademija",
    "Izvori",
    "Nacrt prijevoda — čeka pregled"
  ],
  "hu": [
    "Kezdőlap",
    "Korán",
    "Hallgatás",
    "Akadémia",
    "Források",
    "Fordítási tervezet — ellenőrzésre vár"
  ],
  "lt": [
    "Pradžia",
    "Koranas",
    "Klausytis",
    "Akademija",
    "Šaltiniai",
    "Vertimo juodraštis — laukiama peržiūros"
  ],
  "lv": [
    "Sākumlapa",
    "Korāns",
    "Klausīties",
    "Akadēmija",
    "Avoti",
    "Tulkojuma melnraksts — gaida pārskatīšanu"
  ],
  "ro": [
    "Acasă",
    "Coranul",
    "Ascultă",
    "Academie",
    "Surse",
    "Traducere provizorie — în așteptarea revizuirii"
  ],
  "sk": [
    "Domov",
    "Korán",
    "Počúvanie",
    "Akadémia",
    "Zdroje",
    "Návrh prekladu — čaká na kontrolu"
  ],
  "sl": [
    "Domov",
    "Koran",
    "Poslušanje",
    "Akademija",
    "Viri",
    "Osnutek prevoda — čaka na pregled"
  ],
  "sv": [
    "Startsida",
    "Koranen",
    "Lyssna",
    "Akademi",
    "Källor",
    "Översättningsutkast — väntar på granskning"
  ],
  "af": [
    "Tuisblad",
    "Koran",
    "Luister",
    "Akademie",
    "Bronne",
    "Vertaalontwerp — wag op hersiening"
  ],
  "be": [
    "Галоўная старонка",
    "Каран",
    "Слухаць",
    "Акадэмія",
    "Крыніцы",
    "Чарнавы пераклад — чакае праверкі"
  ],
  "bs": [
    "Početna stranica",
    "Kur'an",
    "Slušanje",
    "Akademija",
    "Izvori",
    "Nacrt prijevoda — čeka pregled"
  ],
  "cy": [
    "Hafan",
    "Y Coran",
    "Gwrando",
    "Academi",
    "Ffynonellau",
    "Drafft cyfieithu — yn aros am adolygiad"
  ],
  "eu": [
    "Hasiera",
    "Korana",
    "Entzun",
    "Akademia",
    "Iturriak",
    "Itzulpen-zirriborroa — berrikuspenaren zain"
  ],
  "ga": [
    "Baile",
    "An Córán",
    "Éist",
    "Acadamh",
    "Foinsí",
    "Dréacht aistriúcháin — ag feitheamh le hathbhreithniú"
  ],
  "gl": [
    "Inicio",
    "Corán",
    "Escoitar",
    "Academia",
    "Fontes",
    "Borrador de tradución — pendente de revisión"
  ],
  "he": [
    "דף הבית",
    "הקוראן",
    "האזנה",
    "אקדמיה",
    "מקורות",
    "טיוטת תרגום — ממתינה לבדיקה"
  ],
  "hy": [
    "Գլխավոր էջ",
    "Ղուրան",
    "Լսել",
    "Ակադեմիա",
    "Աղբյուրներ",
    "Թարգմանության սևագիր — սպասում է ստուգման"
  ],
  "is": [
    "Forsíða",
    "Kóraninn",
    "Hlusta",
    "Akademía",
    "Heimildir",
    "Þýðingardrög — bíða yfirferðar"
  ],
  "ka": [
    "მთავარი გვერდი",
    "ყურანი",
    "მოსმენა",
    "აკადემია",
    "წყაროები",
    "თარგმანის მონახაზი — ელოდება შემოწმებას"
  ],
  "kk": [
    "Басты бет",
    "Құран",
    "Тыңдау",
    "Академия",
    "Дереккөздер",
    "Аударма нобайы — тексеруді күтуде"
  ],
  "mk": [
    "Почетна страница",
    "Куран",
    "Слушање",
    "Академија",
    "Извори",
    "Нацрт-превод — чека проверка"
  ],
  "mt": [
    "Paġna ewlenija",
    "Il-Koran",
    "Isma’",
    "Akkademja",
    "Sorsi",
    "Abbozz ta’ traduzzjoni — qed jistenna reviżjoni"
  ],
  "no": [
    "Forside",
    "Koranen",
    "Lytt",
    "Akademi",
    "Kilder",
    "Oversettelsesutkast — venter på gjennomgang"
  ],
  "sr": [
    "Почетна страница",
    "Куран",
    "Слушање",
    "Академија",
    "Извори",
    "Нацрт превода — чека проверу"
  ],
  "sq": [
    "Faqja kryesore",
    "Kurani",
    "Dëgjo",
    "Akademia",
    "Burimet",
    "Draft i përkthimit — në pritje të rishikimit"
  ],
  "fo": [
    "Forsíða",
    "Koranin",
    "Lurta",
    "Akademi",
    "Keldur",
    "Týðingaruppskot — bíðar eftir eftirkanning"
  ],
  "nn": [
    "Framside",
    "Koranen",
    "Lytt",
    "Akademi",
    "Kjelder",
    "Omsetjingsutkast — ventar på gjennomgang"
  ],
  "lb": [
    "Startsäit",
    "Koran",
    "Lauschteren",
    "Akademie",
    "Quellen",
    "Iwwersetzungsentworf — waart op Iwwerpréiwung"
  ],
  "sr-Latn": [
    "Početna stranica",
    "Kuran",
    "Slušanje",
    "Akademija",
    "Izvori",
    "Nacrt prevoda — čeka proveru"
  ]
};
// NAV-DRAFTS-END
const route=tag=>tag==='tr'?'/':tag==='en'?'/en':'/locale?lang='+encodeURIComponent(tag);
fetch('/locales/current-languages.json').then(r=>{if(!r.ok)throw Error('catalog unavailable');return r.json()}).then(d=>{
 const targets=validateTargetCatalog(d);
 const rows=targets.map(row=>{const native=display(row.tag,row.tag),turkish=display(row.tag,'tr');return {row,native,turkish,key:norm([row.tag,row.name,row.iso6393,native,turkish].join(' '))};});
 $('world-total').textContent=String(rows.length);
 $('world-distinct').textContent=String(new Set(d.rows.map(r=>r.iso6393)).size);
 $('world-guides').textContent=String(d.rows.filter(r=>r.existingGuide).length);
 $('world-drafts').textContent=String(targets.filter(r=>!r.existingGuide&&Object.hasOwn(navigationDrafts,r.tag)).length);
 let page=0;const size=50;
 function render(){
  const terms=norm(q.value).trim().split(/\s+/).filter(Boolean);
  const hits=rows.filter(x=>(type.value==='all'||x.row.level===type.value)&&(guide.value==='all'||(guide.value==='draft'?(!x.row.existingGuide&&Object.hasOwn(navigationDrafts,x.row.tag)):x.row.existingGuide===(guide.value==='available')))&&terms.every(t=>x.key.includes(t)));
  const max=Math.max(0,Math.ceil(hits.length/size)-1);page=Math.max(0,Math.min(page,max));list.replaceChildren();list.start=page*size+1;
  for(const {row:r,native,turkish} of hits.slice(page*size,(page+1)*size)){
   const li=node('li','','world-language'),title=node('strong',r.name,'world-name');title.dir='auto';li.append(title);
   if(native&&native!==r.name){const label=node('span',native,'world-native');label.lang=r.tag;label.dir=r.direction;li.append(label);}
   if(turkish&&turkish!==r.name&&turkish!==native)li.append(node('span',turkish,'world-native'));
   li.append(node('span',r.tag+' · ISO '+r.iso6393+' · '+r.script+' · '+r.direction.toUpperCase()+' · '+r.level,'world-code'));
   li.append(node('span',r.existingGuide?'Mevcut rehber / Existing guide':'Rehber bekliyor / Guide pending','world-state'));
   li.append(node('small','Tam çeviri doğrulanmadı / Full translation not verified'));
   if(Object.hasOwn(navigationDrafts,r.tag)&&!r.existingGuide){
    const values=navigationDrafts[r.tag],panel=node('details','','world-nav-draft');
    panel.append(node('summary','Gezinme taslağı / Navigation draft'));
    const text=node('p',values[5]);text.lang=r.tag;text.dir=r.direction;panel.append(text);
    const labels=node('p',values.slice(0,5).join(' · '));labels.lang=r.tag;labels.dir=r.direction;panel.append(labels);
    panel.append(node('small','Yalnızca arayüz metni; yeni rota veya dinî içerik çevirisi değildir. / UI text only; not a new route or religious translation.'));
    li.append(panel);
   }
   if(r.existingGuide){const a=node('a','Rehberi aç / Open guide');a.href=route(r.tag);li.append(a);}
   list.append(li);
  }
  status.textContent=hits.length+' / '+rows.length+' hedef / targets · '+(hits.length?'Sayfa / Page '+(page+1)+' / '+(max+1):'Sonuç yok / No results');
  prev.disabled=page===0;next.disabled=page===max;
 }
 [q,type,guide,clear].forEach(el=>el.disabled=false);
 q.addEventListener('input',()=>{page=0;render()});
 [type,guide].forEach(el=>el.addEventListener('change',()=>{page=0;render()}));
 clear.addEventListener('click',()=>{q.value='';type.value='all';guide.value='all';page=0;render();q.focus();});
 prev.addEventListener('click',()=>{page--;render()});next.addEventListener('click',()=>{page++;render()});render();
}).catch(()=>{status.textContent='Katalog yüklenemedi. JSON bağlantısını deneyin. / Catalog unavailable. Try the JSON link.'});
})();
