(()=> {
'use strict';
const $=id=>document.getElementById(id),q=$('world-query'),type=$('world-type'),guide=$('world-guide'),clear=$('world-clear'),list=$('world-results'),status=$('world-status'),prev=$('world-prev'),next=$('world-next');
if(!q||!type||!guide||!clear||!list||!status||!prev||!next)return;
// SEARCH-NORMALIZER-BEGIN
const norm=s=>String(s).toLowerCase().normalize('NFKD').replace(/(\p{Script=Latin})\p{M}+/gu,'$1').replace(/ı/g,'i').normalize('NFC');
// SEARCH-NORMALIZER-END
const display=(tag,locale)=>{try{return new Intl.DisplayNames([locale],{type:'language',fallback:'none'}).of(tag)||'';}catch{return '';}};
const node=(tag,content,cls)=>{const el=document.createElement(tag);el.textContent=content;if(cls)el.className=cls;return el;};
// CATALOG-VALIDATOR-BEGIN
// Bind the review catalogue to the authorized locale, language identity and guide inventory.
const expectedLocaleIdentity={"ady":["ady",false,"basic"],"af":["afr",false,"modern"],"ak":["aka",false,"modern"],"am":["amh",true,"modern"],"ar":["ara",true,"modern"],"as":["asm",false,"modern"],"ast":["ast",false,"basic"],"az":["aze",false,"modern"],"ba":["bak",false,"basic"],"bal-Latn":["bal",false,"basic"],"be":["bel",false,"modern"],"bg":["bul",false,"modern"],"bgc":["bgc",false,"basic"],"bho":["bho",false,"basic"],"blo":["blo",false,"moderate"],"bn":["ben",true,"modern"],"br":["bre",false,"moderate"],"brx":["brx",false,"basic"],"bs":["bos",false,"modern"],"bs-Cyrl":["bos",false,"basic"],"bua":["bua",false,"basic"],"ca":["cat",false,"modern"],"ceb":["ceb",false,"moderate"],"chr":["chr",false,"modern"],"ckb":["ckb",false,"basic"],"cs":["ces",false,"modern"],"csw":["csw",false,"basic"],"cv":["chv",false,"modern"],"cy":["cym",false,"modern"],"da":["dan",false,"modern"],"de":["deu",true,"modern"],"doi":["doi",false,"basic"],"dsb":["dsb",false,"modern"],"ee":["ewe",false,"basic"],"el":["ell",false,"modern"],"en":["eng",true,"modern"],"es":["spa",true,"modern"],"et":["est",false,"modern"],"eu":["eus",false,"modern"],"fa":["fas",true,"modern"],"ff-Adlm":["ful",false,"basic"],"fi":["fin",false,"modern"],"fil":["fil",true,"modern"],"fo":["fao",false,"basic"],"fr":["fra",true,"modern"],"fy":["fry",false,"basic"],"ga":["gle",false,"modern"],"gaa":["gaa",false,"basic"],"gd":["gla",false,"modern"],"gl":["glg",false,"modern"],"gu":["guj",false,"modern"],"ha":["hau",true,"modern"],"he":["heb",false,"modern"],"hi":["hin",true,"modern"],"hi-Latn":["hin",false,"modern"],"hr":["hrv",false,"modern"],"hsb":["hsb",false,"modern"],"hu":["hun",false,"modern"],"hy":["hye",false,"modern"],"id":["ind",true,"modern"],"ig":["ibo",false,"modern"],"ii":["iii",false,"basic"],"is":["isl",false,"modern"],"it":["ita",true,"modern"],"ja":["jpn",true,"modern"],"jv":["jav",false,"modern"],"ka":["kat",false,"modern"],"kbd":["kbd",false,"basic"],"kea":["kea",false,"basic"],"kek":["kek",false,"basic"],"kgp":["kgp",false,"basic"],"ki":["kik",false,"basic"],"kk":["kaz",false,"modern"],"kk-Arab":["kaz",false,"modern"],"km":["khm",false,"modern"],"kn":["kan",false,"modern"],"ko":["kor",true,"modern"],"kok":["kok",false,"modern"],"kok-Latn":["kok",false,"basic"],"ks":["kas",false,"basic"],"ks-Deva":["kas",false,"basic"],"ksh":["ksh",false,"basic"],"ku":["kur",false,"basic"],"kxv":["kxv",false,"basic"],"kxv-Deva":["kxv",false,"basic"],"kxv-Orya":["kxv",false,"basic"],"kxv-Telu":["kxv",false,"basic"],"ky":["kir",false,"modern"],"lb":["ltz",false,"basic"],"lij":["lij",false,"basic"],"lld":["lld",false,"basic"],"lmo":["lmo",false,"basic"],"lo":["lao",false,"modern"],"lt":["lit",false,"modern"],"lv":["lav",false,"modern"],"mai":["mai",false,"basic"],"mi":["mri",false,"moderate"],"mk":["mkd",false,"modern"],"ml":["mal",false,"modern"],"mn":["mon",false,"modern"],"mni":["mni",false,"basic"],"mr":["mar",false,"modern"],"ms":["msa",true,"modern"],"mt":["mlt",false,"basic"],"my":["mya",false,"modern"],"nds":["nds",false,"basic"],"ne":["nep",false,"modern"],"nl":["nld",true,"modern"],"nn":["nno",false,"modern"],"no":["nor",false,"modern"],"nqo":["nqo",false,"basic"],"nso":["nso",false,"basic"],"oc":["oci",false,"basic"],"om":["orm",false,"basic"],"or":["ori",false,"modern"],"pa":["pan",true,"modern"],"pcm":["pcm",false,"modern"],"pl":["pol",true,"modern"],"pms":["pms",false,"basic"],"prg":["prg",false,"basic"],"ps":["pus",false,"modern"],"pt":["por",true,"modern"],"qu":["que",false,"modern"],"quc":["quc",false,"basic"],"raj":["raj",false,"basic"],"rm":["roh",false,"moderate"],"ro":["ron",false,"modern"],"ru":["rus",true,"modern"],"rw":["kin",false,"basic"],"sah":["sah",false,"basic"],"sat":["sat",false,"basic"],"sc":["srd",false,"basic"],"scn":["scn",false,"basic"],"sd":["snd",false,"modern"],"sd-Deva":["snd",false,"basic"],"shn":["shn",false,"moderate"],"si":["sin",false,"modern"],"sk":["slk",false,"modern"],"sl":["slv",false,"modern"],"so":["som",true,"modern"],"sq":["sqi",false,"modern"],"sr":["srp",false,"modern"],"sr-Latn":["srp",false,"modern"],"st":["sot",false,"basic"],"su":["sun",false,"basic"],"suz-Sunu":["suz",false,"basic"],"sv":["swe",false,"modern"],"sw":["swa",true,"modern"],"syr":["syr",false,"basic"],"szl":["szl",false,"basic"],"ta":["tam",true,"modern"],"te":["tel",true,"modern"],"tg":["tgk",false,"basic"],"th":["tha",true,"modern"],"ti":["tir",false,"moderate"],"tk":["tuk",false,"modern"],"tn":["tsn",false,"basic"],"to":["ton",false,"basic"],"tr":["tur",true,"modern"],"tt":["tat",false,"moderate"],"tyv":["tyv",false,"basic"],"ug":["uig",false,"basic"],"uk":["ukr",true,"modern"],"ur":["urd",true,"modern"],"uz":["uzb",true,"modern"],"uz-Cyrl":["uzb",false,"basic"],"vec":["vec",false,"basic"],"vi":["vie",true,"modern"],"vmw":["vmw",false,"basic"],"wo":["wol",false,"moderate"],"xh":["xho",false,"moderate"],"xnr":["xnr",false,"basic"],"yo":["yor",false,"modern"],"yrl":["yrl",false,"basic"],"yue":["yue",false,"modern"],"yue-Hans":["yue",false,"modern"],"za":["zha",false,"basic"],"zh":["zho",false,"modern"],"zh-Hans":["zho",true,"existing"],"zh-Hant":["zho",true,"modern"],"zu":["zul",false,"modern"]};
function validateTargetCatalog(d){
 const rtlScripts=new Set(['Adlm','Arab','Hebr','Nkoo','Syrc']);
 if(!d||!Array.isArray(d.rows)||d.rows.length!==181)throw Error('invalid target count');
 const seen=new Set();
 return d.rows.map(r=>{
  if(!r||typeof r.tag!=='string'||typeof r.name!=='string'||!r.name.trim()||r.name!==r.name.trim()||r.name.length>200||/[\u0000-\u001f\u007f-\u009f\u202a-\u202e\u2066-\u2069]/u.test(r.name)||typeof r.iso6393!=='string'||!/^[a-z]{3}$/.test(r.iso6393)||!['modern','moderate','basic','existing'].includes(r.level)||typeof r.existingGuide!=='boolean'||r.translationStatus!=='not_verified')throw Error('invalid catalog row');
  const [canonical]=Intl.getCanonicalLocales(r.tag);
  const locale=new Intl.Locale(canonical);
  if(canonical!==r.tag||locale.baseName!==canonical||seen.has(canonical))throw Error('noncanonical, duplicate or extended locale');
  const expected=Object.hasOwn(expectedLocaleIdentity,canonical)?expectedLocaleIdentity[canonical]:null;
  if(!expected||r.iso6393!==expected[0]||r.existingGuide!==expected[1]||r.level!==expected[2])throw Error('catalog identity or guide mismatch');
  seen.add(canonical);
  const script=locale.maximize().script;
  if(!script||!/^[A-Z][a-z]{3}$/.test(script))throw Error('script unavailable');
  return {...r,script,direction:rtlScripts.has(script)?'rtl':'ltr'};
 });
}
// CATALOG-VALIDATOR-END
// GOAL-VALIDATOR-BEGIN
const expectedSupplementalIdentity={"ilo":["Iloko","ilo"],"hil":["Hiligaynon","hil"],"war":["Waray (Philippines)","war"],"pam":["Pampanga","pam"],"mdh":["Maguindanaon","mdh"],"mrw":["Maranao","mrw"],"tsg":["Tausug","tsg"],"div":["Dhivehi","dv"],"ace":["Achinese","ace"],"min":["Minangkabau","min"],"mad":["Madurese","mad"],"lin":["Lingala","ln"],"hat":["Haitian","ht"],"nya":["Nyanja","ny"]};
function validateLanguageGoalExtension(targets,data){
 const baseIds=new Set(targets.map(r=>r.iso6393));
 if(!data||data.schema_version!==1||data.targetDistinctIsoLanguageIds!==181||data.baseIsoIds!==167||baseIds.size!==167||!Array.isArray(data.rows)||data.rows.length!==14)throw Error('invalid language goal');
 const seen=new Set(baseIds);
 for(const r of data.rows){
  if(!r||typeof r.iso6393!=='string'||!Object.hasOwn(expectedSupplementalIdentity,r.iso6393)||seen.has(r.iso6393))throw Error('invalid supplemental identity');
  const expected=expectedSupplementalIdentity[r.iso6393];
  if(r.name!==expected[0]||r.proposedTag!==expected[1]||Intl.getCanonicalLocales(r.proposedTag)[0]!==r.proposedTag||r.uiStatus!=='not_started'||r.contentStatus!=='not_started'||r.reviewStatus!=='pending'||r.rightsStatus!=='unverified'||r.routeStatus!=='not_published')throw Error('invalid supplemental status or metadata');
  seen.add(r.iso6393);
 }
 if(seen.size!==181)throw Error('distinct language goal mismatch');
 return {total:seen.size,base:baseIds.size,extra:data.rows.length,rows:data.rows};
}
// GOAL-VALIDATOR-END
function showLanguageGoal(targets){
 const status=$('world-goal-status'),list=$('world-goal-list');
 if(!status||!list)return;
 fetch('/locales/language-goal-extension.json').then(r=>{if(!r.ok)throw Error('goal unavailable');return r.json()}).then(data=>{
  const goal=validateLanguageGoalExtension(targets,data);
  $('world-goal-total').textContent=String(goal.total);
  $('world-goal-base').textContent=String(goal.base);
  $('world-goal-extra').textContent=String(goal.extra);
  list.replaceChildren();
  for(const r of goal.rows){const li=node('li',r.name+' · ISO '+r.iso6393+' · '+r.proposedTag+' · Taslak bekliyor / Draft pending');list.append(li);}
  status.textContent='İlk dalgada 181 ISO kimliği; bütün dünya dilleri nihai kapsamdır. Çeviri ve yayın doğrulanmadı. / Initial wave: 181 ISO IDs; global scope has no fixed ceiling. Translation and publication not verified.';
 }).catch(()=>{status.textContent='Dil hedefi doğrulanamadı. / Language goal could not be verified.';});
}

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
  ],
  "ceb": [
    "Pangunang panid",
    "Qur'an",
    "Paminaw",
    "Akademya",
    "Mga tinubdan",
    "Draft sa hubad — naghulat sa pagrepaso"
  ],
  "gu": [
    "મુખ્ય પાનું",
    "કુરઆન",
    "સાંભળો",
    "અકાદમી",
    "સ્રોતો",
    "અનુવાદનો મુસદ્દો — સમીક્ષા બાકી"
  ],
  "mr": [
    "मुख्यपृष्ठ",
    "कुरआन",
    "ऐका",
    "अकादमी",
    "स्रोत",
    "भाषांतराचा मसुदा — पुनरावलोकन बाकी"
  ],
  "ne": [
    "गृहपृष्ठ",
    "कुरआन",
    "सुन्नुहोस्",
    "अकादमी",
    "स्रोतहरू",
    "अनुवादको मस्यौदा — समीक्षा बाँकी"
  ],
  "kn": [
    "ಮುಖಪುಟ",
    "ಕುರ್‌ಆನ್",
    "ಆಲಿಸಿ",
    "ಅಕಾಡೆಮಿ",
    "ಮೂಲಗಳು",
    "ಅನುವಾದದ ಕರಡು — ಪರಿಶೀಲನೆ ಬಾಕಿ"
  ],
  "ml": [
    "മുഖപ്പേജ്",
    "ഖുർആൻ",
    "കേൾക്കുക",
    "അക്കാദമി",
    "ഉറവിടങ്ങൾ",
    "വിവർത്തന കരട് — അവലോകനം ബാക്കി"
  ],
  "si": [
    "මුල් පිටුව",
    "කුර්ආනය",
    "සවන් දෙන්න",
    "ඇකඩමිය",
    "මූලාශ්‍ර",
    "පරිවර්තන කෙටුම්පත — සමාලෝචනය අපේක්ෂිතයි"
  ],
  "ky": [
    "Башкы бет",
    "Куран",
    "Угуу",
    "Академия",
    "Булактар",
    "Котормонун долбоору — текшерүү күтүлүүдө"
  ],
  "tg": [
    "Саҳифаи асосӣ",
    "Қуръон",
    "Гӯш кардан",
    "Академия",
    "Сарчашмаҳо",
    "Тарҳи тарҷума — дар интизори баррасӣ"
  ],
  "mn": [
    "Нүүр хуудас",
    "Коран",
    "Сонсох",
    "Академи",
    "Эх сурвалж",
    "Орчуулгын ноорог — хяналт хүлээгдэж байна"
  ],
  "uz-Cyrl": [
    "Бош саҳифа",
    "Қуръон",
    "Тинглаш",
    "Академия",
    "Манбалар",
    "Таржима қораламаси — кўриб чиқиш кутилмоқда"
  ],
  "ps": [
    "کورپاڼه",
    "قرآن",
    "واورئ",
    "اکاډمي",
    "سرچینې",
    "د ژباړې مسوده — بیاکتنې ته په تمه"
  ],
  "jv": [
    "Kaca utama",
    "Al-Qur'an",
    "Rungokna",
    "Akademi",
    "Sumber",
    "Draf terjemahan — ngenteni pamriksa"
  ],
  "su": [
    "Kaca utama",
    "Al-Qur'an",
    "Dangukeun",
    "Akademi",
    "Sumber",
    "Draf tarjamahan — ngantosan pamariksaan"
  ],
  "lo": [
    "ໜ້າຫຼັກ",
    "ອັນກຸຣອານ",
    "ຟັງ",
    "ສະຖາບັນ",
    "ແຫຼ່ງຂໍ້ມູນ",
    "ຮ່າງຄຳແປ — ລໍຖ້າການກວດສອບ"
  ],
  "km": [
    "ទំព័រដើម",
    "គម្ពីរកូរ៉ាន",
    "ស្តាប់",
    "បណ្ឌិត្យសភា",
    "ប្រភព",
    "សេចក្តីព្រាងបកប្រែ — រង់ចាំការត្រួតពិនិត្យ"
  ],
  "my": [
    "ပင်မစာမျက်နှာ",
    "ကုရ်အာန်",
    "နားထောင်ရန်",
    "အကယ်ဒမီ",
    "ရင်းမြစ်များ",
    "ဘာသာပြန်မူကြမ်း — ပြန်လည်စစ်ဆေးရန် စောင့်ဆိုင်းနေသည်"
  ],
  "zh": [
    "首页",
    "古兰经",
    "聆听",
    "学院",
    "来源",
    "翻译草稿 — 待审核"
  ],
  "yue-Hans": [
    "主页",
    "古兰经",
    "收听",
    "学院",
    "资料来源",
    "翻译草稿 — 等候审核"
  ],
  "yue": [
    "主頁",
    "古蘭經",
    "收聽",
    "學院",
    "資料來源",
    "翻譯草稿 — 等候審核"
  ],
  "hi-Latn": [
    "Mukhya prishth",
    "Quran",
    "Sunein",
    "Akademi",
    "Srot",
    "Anuvaad ka masauda — sameeksha baaki"
  ],
  "tk": [
    "Baş sahypa",
    "Gurhan",
    "Diňle",
    "Akademiýa",
    "Çeşmeler",
    "Terjime taslamasy — gözden geçirilmegine garaşýar"
  ],
  "bs-Cyrl": [
    "Почетна страница",
    "Кур'ан",
    "Слушање",
    "Академија",
    "Извори",
    "Нацрт пријевода — чека преглед"
  ],
  "as": [
    "মুখ্য পৃষ্ঠা",
    "কোৰআন",
    "শুনক",
    "একাডেমী",
    "উৎসসমূহ",
    "অনুবাদৰ খচৰা — পৰ্যালোচনাৰ অপেক্ষাত"
  ],
  "ku": [
    "Malper",
    "Qur'an",
    "Guhdarî bike",
    "Akademî",
    "Çavkanî",
    "Pêşnûmeya wergerê — li benda nirxandinê"
  ],
  "ckb": [
    "سەرەکی",
    "قورئان",
    "گوێ بگرە",
    "ئەکادیمیا",
    "سەرچاوەکان",
    "ڕەشنووسی وەرگێڕان — چاوەڕوانی پێداچوونەوە"
  ],
  "or": [
    "ମୂଳ ପୃଷ୍ଠା",
    "କୁରଆନ",
    "ଶୁଣନ୍ତୁ",
    "ଏକାଡେମୀ",
    "ଉତ୍ସ",
    "ଅନୁବାଦ ଖସଡ଼ା — ସମୀକ୍ଷା ବାକି"
  ],
  "sd": [
    "مکيه صفحو",
    "قرآن",
    "ٻڌو",
    "اڪيڊمي",
    "ذريعا",
    "ترجمي جو مسودو — جائزو باقي"
  ],
  "sd-Deva": [
    "मुख्य सफ़हो",
    "क़ुरआन",
    "ॿुधो",
    "अकादमी",
    "ज़रिया",
    "तरिजमे जो मसौदो — जायज़ो बाक़ी"
  ],
  "tt": [
    "Баш бит",
    "Коръән",
    "Тыңларга",
    "Академия",
    "Чыганаклар",
    "Тәрҗемә проекты — тикшерү көтелә"
  ],
  "ba": [
    "Баш бит",
    "Ҡөрьән",
    "Тыңлау",
    "Академия",
    "Сығанаҡтар",
    "Тәржемә проекты — тикшереү көтөлә"
  ],
  "ug": [
    "باش بەت",
    "قۇرئان",
    "ئاڭلاڭ",
    "ئاكادېمىيە",
    "مەنبەلەر",
    "تەرجىمە دەسلەپكى نۇسخىسى — تەكشۈرۈشنى كۈتمەكتە"
  ],
  "ti": [
    "መበገሲ ገጽ",
    "ቁርኣን",
    "ስማዕ",
    "ኣካዳሚ",
    "ምንጭታት",
    "ረቂቕ ትርጉም — ገምጋም ይጽበ"
  ],
  "mi": [
    "Kāinga",
    "Te Kurāna",
    "Whakarongo",
    "Whare wānanga",
    "Ngā puna",
    "Hukihuki whakamāori — e tatari ana ki te arotake"
  ],
  "zu": [
    "Ikhasi lasekhaya",
    "IKhurani",
    "Lalela",
    "Isikhungo semfundo",
    "Imithombo",
    "Uhlaka lokuhumusha — lulinde ukubuyekezwa"
  ],
  "xh": [
    "Iphepha lasekhaya",
    "IKurani",
    "Mamela",
    "I-Akhademi",
    "Imithombo",
    "Uyilo loguqulelo — lulindele ukuphononongwa"
  ],
  "yo": [
    "Ojú ìwé àkọ́kọ́",
    "Al-Qur'ani",
    "Tẹ́tí sí",
    "Ilé ẹ̀kọ́",
    "Àwọn orísun",
    "Àkọ́kọ́ ìtumọ̀ — ń dúró de àyẹ̀wò"
  ],
  "ig": [
    "Ibe mbụ",
    "Koran",
    "Gee ntị",
    "Akademi",
    "Isi mmalite",
    "Ndepụta ntụgharị — na-eche nyocha"
  ],
  "pcm": [
    "Home page",
    "Quran",
    "Listen",
    "Academy",
    "Sources",
    "Translation draft — e dey wait for review"
  ],
  "ast": [
    "Páxina principal",
    "Corán",
    "Escuchar",
    "Academia",
    "Fontes",
    "Borrador de traducción — pendiente de revisión"
  ],
  "br": [
    "Degemer",
    "Koran",
    "Selaou",
    "Akademiezh",
    "Mammennoù",
    "Brouillon an droidigezh — o c'hortoz adweladenn"
  ],
  "fy": [
    "Thússide",
    "Koran",
    "Harkje",
    "Akademy",
    "Boarnen",
    "Oersettingsûntwerp — wachtet op beoardieling"
  ],
  "gd": [
    "Duilleag-dhachaigh",
    "An Qur'an",
    "Èist",
    "Acadamaidh",
    "Tùsan",
    "Dreach eadar-theangachaidh — a' feitheamh ri lèirmheas"
  ],
  "nds": [
    "Startsiet",
    "Koran",
    "Tohören",
    "Akademie",
    "Borns",
    "Översetten-Entworp — töövt op Pröven"
  ],
  "rw": [
    "Ahabanza",
    "Korowani",
    "Umva",
    "Ishuri",
    "Amasoko",
    "Umushinga w'ubuhinduzi — utegereje isuzuma"
  ],
  "kk-Arab": [
    "باستى بەت",
    "قۇران",
    "تىڭداۋ",
    "اكادەميا",
    "دەرەككٶزدەر",
    "اۋدارما نوبايى — تەكسەرۋدى كٷتۋدە"
  ],
  "tn": [
    "Tsebe ya gae",
    "Koran",
    "Reetsa",
    "Akademi",
    "Metswedi",
    "Thanolo ya ntlha — e emetse tshekatsheko"
  ],
  "bho": [
    "मुख पन्ना",
    "कुरआन",
    "सुनीं",
    "अकादमी",
    "स्रोत",
    "अनुवाद के मसौदा — जाँच बाकी बा"
  ],
  "mai": [
    "मुख्य पृष्ठ",
    "कुरआन",
    "सुनू",
    "अकादमी",
    "स्रोत",
    "अनुवादक मसौदा — समीक्षा बाकी"
  ],
  "oc": [
    "Acuèlh",
    "Alcoran",
    "Escotar",
    "Acadèmia",
    "Fonts",
    "Borrolhon de traduccion — en espèra de revision"
  ],
  "rm": [
    "Pagina iniziala",
    "Coran",
    "Tadlar",
    "Academia",
    "Funtaunas",
    "Sboz da translaziun — en spetga da revisiun"
  ],
  "st": [
    "Leqephe la lehae",
    "Koran",
    "Mamela",
    "Akademi",
    "Mehloli",
    "Moralo oa phetolelo — o emetse tlhahlobo"
  ],
  "nso": [
    "Letlakala la gae",
    "Koran",
    "Theeletša",
    "Akademi",
    "Methopo",
    "Sengwalwa sa phetolelo — se emetše tekolo"
  ],
  "om": [
    "Fuula jalqabaa",
    "Qur'aana",
    "Dhaggeeffadhu",
    "Akkaadaamii",
    "Maddoota",
    "Wixinee hiikkaa — gamaaggama eeggata"
  ],
  "bgc": [
    "मुख पन्ना",
    "कुरआन",
    "सुणो",
    "अकादमी",
    "स्रोत",
    "अनुवाद का मसौदा — जाँच बाकी सै"
  ],
  "doi": [
    "मुख पन्ना",
    "कुरआन",
    "सुनो",
    "अकादमी",
    "स्रोत",
    "अनुवाद दा मसौदा — समीक्षा बाकी ऐ"
  ],
  "raj": [
    "मुख पन्नो",
    "कुरआन",
    "सुणो",
    "अकादमी",
    "स्रोत",
    "अनुवाद रो मसौदो — जाँच बाकी है"
  ],
  "scn": [
    "Pàggina principali",
    "Curanu",
    "Ascutta",
    "Accademia",
    "Fonti",
    "Bozza di traduzzioni — n attisa di rivisioni"
  ],
  "vec": [
    "Pàjina prinsipałe",
    "Coràn",
    "Scolta",
    "Academia",
    "Fonti",
    "Boza de tradusion — in atesa de revixion"
  ],
  "sc": [
    "Pàgina printzipale",
    "Coranu",
    "Ascurta",
    "Academia",
    "Fontes",
    "Bògia de tradutzione — in atesa de revisione"
  ],
  "szl": [
    "Strōna gŏwno",
    "Koran",
    "Słuchej",
    "Akademijo",
    "Źrōdła",
    "Szkic przekładu — czeko na sprawdzynie"
  ],
  "pms": [
    "Pàgina prinsipàl",
    "Coran",
    "Scota",
    "Academia",
    "Sorgiss",
    "Bòssa ëd tradussion — an atèisa ëd revision"
  ],
  "hsb": [
    "Startowa strona",
    "Koran",
    "Słuchać",
    "Akademija",
    "Žórła",
    "Naćisk přełožka — přepruwowanje hišće poběži"
  ],
  "dsb": [
    "Startowy bok",
    "Koran",
    "Słuchaś",
    "Akademija",
    "Žrědła",
    "Pśełožkowy nacer — pśeglěd se hyšći wócakujo"
  ],
  "cv": [
    "Тĕп страница",
    "Коран",
    "Итле",
    "Академи",
    "Ҫăлкуҫсем",
    "Куҫару проектне тĕрĕслемелле"
  ],
  "sah": [
    "Сүрүн сирэй",
    "Коран",
    "Иһит",
    "Академия",
    "Төрүт хаһаайыстыбалар",
    "Тылбаас бырайыага — тургутуу кэтэһиллэр"
  ],
  "to": [
    "Peesi kamata",
    "Ko e Kōlani",
    "Fanongo",
    "Akoʻanga",
    "Ngaahi maʻuʻanga",
    "Fakaangaanga ʻo e liliu lea — tatali ki hono vakaiʻi"
  ],
  "wo": [
    "Xët wu njëkk",
    "Alxuraan",
    "Déglu",
    "Akademi",
    "Gongikuwaay",
    "Sàrtu tekki — seetlu des na"
  ],
  "ki": [
    "Mũno wa mbere",
    "Kurani",
    "Thikĩrĩria",
    "Akademĩ",
    "Thĩna wa ũhoro",
    "Mũhango wa gũtafsiri — ũrĩkũrũmaga kũhũthĩrĩrio"
  ],
  "kea": [
    "Pájina prinsipal",
    "Alkoron",
    "Skuta",
    "Akademia",
    "Fontis",
    "Ras kunhu di traduson — ta spera revizon"
  ],
  "qu": [
    "Qallariy p'anqa",
    "Qur'an",
    "Uyariy",
    "Yachay wasi",
    "Pukyu",
    "T'ikraypa ñawpaq qillqan — qhawarisqa kananpaq"
  ],
  "tyv": [
    "Кол арын",
    "Коран",
    "Тыӊна",
    "Академия",
    "Эге булактар",
    "Очулганыӊ черновиги — хынап көөрү манап турар"
  ]
};
// NAV-DRAFTS-END
 // DRAFT-VALIDATOR-BEGIN
 function validateNavigationDrafts(drafts,targets){
  if(!drafts||typeof drafts!=='object'||Array.isArray(drafts))throw Error('invalid navigation drafts');
  const allowed=new Map(targets.map(r=>[r.tag,r]));
  for(const [tag,labels] of Object.entries(drafts)){
   const target=allowed.get(tag);
   if(!target||target.existingGuide||target.translationStatus!=='not_verified'||!Array.isArray(labels)||labels.length!==6||labels.some(v=>typeof v!=='string'||!v.trim()||v!==v.trim()||v.length>240||/[\u0000-\u001f\u007f-\u009f\u202a-\u202e\u2066-\u2069]/u.test(v))||new Set(labels.slice(0,5)).size!==5)throw Error('invalid navigation draft: '+tag);
  }
  return drafts;
 }
 // DRAFT-VALIDATOR-END
// GUIDE-FILTER-BEGIN
function matchesGuideFilter(row,drafts,filter){
 const hasDraft=Object.hasOwn(drafts,row.tag);
 switch(filter){
  case 'all':return true;
  case 'available':return row.existingGuide===true;
  case 'pending':return row.existingGuide===false;
  case 'draft':return row.existingGuide===false&&hasDraft;
  case 'missing':return row.existingGuide===false&&!hasDraft;
  default:return false;
 }
}
// GUIDE-FILTER-END
const route=tag=>tag==='tr'?'/':tag==='en'?'/en':'/locale?lang='+encodeURIComponent(tag);
fetch('/locales/current-languages.json').then(r=>{if(!r.ok)throw Error('catalog unavailable');return r.json()}).then(d=>{
 const targets=validateTargetCatalog(d);
 showLanguageGoal(targets);
 validateNavigationDrafts(navigationDrafts,targets);
 const rows=targets.map(row=>{const native=display(row.tag,row.tag),turkish=display(row.tag,'tr');return {row,native,turkish,key:norm([row.tag,row.name,row.iso6393,native,turkish].join(' '))};});
 $('world-total').textContent=String(rows.length);
 $('world-distinct').textContent=String(new Set(d.rows.map(r=>r.iso6393)).size);
 $('world-guides').textContent=String(d.rows.filter(r=>r.existingGuide).length);
 $('world-drafts').textContent=String(targets.filter(r=>!r.existingGuide&&Object.hasOwn(navigationDrafts,r.tag)).length);
 $('world-missing').textContent=String(targets.filter(r=>matchesGuideFilter(r,navigationDrafts,'missing')).length);
 let page=0;const size=50;
 function render(){
  const terms=norm(q.value).trim().split(/\s+/).filter(Boolean);
  const hits=rows.filter(x=>(type.value==='all'||x.row.level===type.value)&&matchesGuideFilter(x.row,navigationDrafts,guide.value)&&terms.every(t=>x.key.includes(t)));
  const max=Math.max(0,Math.ceil(hits.length/size)-1);page=Math.max(0,Math.min(page,max));list.replaceChildren();list.start=page*size+1;
  for(const {row:r,native,turkish} of hits.slice(page*size,(page+1)*size)){
   const li=node('li','','world-language'),title=node('strong',r.name,'world-name');title.dir='auto';li.append(title);
   if(native&&native!==r.name){const label=node('span',native,'world-native');label.lang=r.tag;label.dir=r.direction;li.append(label);}
   if(turkish&&turkish!==r.name&&turkish!==native)li.append(node('span',turkish,'world-native'));
   li.append(node('span',r.tag+' · ISO '+r.iso6393+' · '+r.script+' · '+r.direction.toUpperCase()+' · '+r.level,'world-code'));
   li.append(node('span',r.existingGuide?'Mevcut rehber / Existing guide':'Rehber bekliyor / Guide pending','world-state'));
   li.append(node('small','Tam çeviri doğrulanmadı / Full translation not verified'));
   if(matchesGuideFilter(r,navigationDrafts,'missing'))li.append(node('small','Arayüz taslağı bekliyor / UI draft pending','world-state'));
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
 function turnPage(delta){page+=delta;render();list.focus();list.scrollIntoView({block:'start',behavior:'instant'});}
 prev.addEventListener('click',()=>turnPage(-1));next.addEventListener('click',()=>turnPage(1));render();
}).catch(()=>{status.textContent='Katalog yüklenemedi. JSON bağlantısını deneyin. / Catalog unavailable. Try the JSON link.'});
})();
