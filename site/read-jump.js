(() => {
  'use strict';
  const field = document.getElementById('filter');
  const lang = document.documentElement.lang;
  const labels = {
    tr: ['Ayete git', 'Sûre ve ayet (ör. 2:255)', 'Ayet seç', 'Quran.com’da aç', 'Sûre ve ayet numarasını kontrol edin.', 'Seçilen ayet:', 'Kaynak sitesinde meal dili ayrıca seçilir.'],
    en: ['Go to a verse', 'Surah and verse (e.g. 2:255)', 'Select verse', 'Open on Quran.com', 'Check the surah and verse numbers.', 'Selected verse:', 'Choose a translation language separately on the source site.'],
    es: ['Ir a una aleya', 'Sura y aleya (p. ej. 2:255)', 'Seleccionar aleya', 'Abrir en Quran.com', 'Comprueba los números de sura y aleya.', 'Aleya seleccionada:', 'El idioma de la traducción se elige en el sitio de origen.'],
    "zh-Hans": ["跳转到经文","章和节（例如 2:255）","选择经文","在 Quran.com 打开","请核对章和节的编号。","已选择经文：","译文语言需在来源网站另行选择。"],
    "zh-Hant": ["跳至經文","章和節（例如 2:255）","選擇經文","在 Quran.com 開啟","請核對章和節的編號。","已選擇經文：","譯文語言需在來源網站另行選擇。"],
    "hi": ["आयत पर जाएँ","सूरह और आयत (जैसे 2:255)","आयत चुनें","Quran.com पर खोलें","सूरह और आयत की संख्या जाँचें।","चुनी गई आयत:","अनुवाद की भाषा स्रोत वेबसाइट पर अलग से चुनें।"],
    "bn": ["আয়াতে যান","সূরা ও আয়াত (যেমন 2:255)","আয়াত নির্বাচন করুন","Quran.com-এ খুলুন","সূরা ও আয়াতের নম্বর যাচাই করুন।","নির্বাচিত আয়াত:","উৎসের ওয়েবসাইটে অনুবাদের ভাষা আলাদাভাবে নির্বাচন করুন।"],
    "id": ["Lompat ke ayat","Surah dan ayat (misalnya 2:255)","Pilih ayat","Buka di Quran.com","Periksa nomor surah dan ayat.","Ayat terpilih:","Pilih bahasa terjemahan secara terpisah di situs sumber."],
    "ms": ["Lompat ke ayat","Surah dan ayat (contohnya 2:255)","Pilih ayat","Buka di Quran.com","Semak nombor surah dan ayat.","Ayat dipilih:","Pilih bahasa terjemahan secara berasingan di laman sumber."],
    "fil": ["Pumunta sa talata","Surah at talata (hal. 2:255)","Piliin ang talata","Buksan sa Quran.com","Suriin ang bilang ng surah at talata.","Napiling talata:","Piliin nang hiwalay ang wika ng salin sa pinagmulang website."],
    "ur": ["آیت پر جائیں","سورت اور آیت (مثلاً 2:255)","آیت منتخب کریں","Quran.com پر کھولیں","سورت اور آیت کے نمبر چیک کریں۔","منتخب آیت:","ترجمے کی زبان اصل ویب سائٹ پر الگ سے منتخب کریں۔"],
    ru: ['Перейти к аяту', 'Сура и аят (например, 2:255)', 'Выбрать аят', 'Открыть на Quran.com', 'Проверьте номера суры и аята.', 'Выбранный аят:', 'Язык перевода выбирается отдельно на сайте источника.'],
    pt: ['Ir para um versículo', 'Surata e versículo (ex.: 2:255)', 'Selecionar versículo', 'Abrir no Quran.com', 'Verifique os números da surata e do versículo.', 'Versículo selecionado:', 'O idioma da tradução é selecionado separadamente na página de origem.'],
    de: ['Zu einem Vers springen', 'Sure und Vers (z. B. 2:255)', 'Vers auswählen', 'Auf Quran.com öffnen', 'Bitte prüfen Sie die Suren- und Versnummer.', 'Ausgewählter Vers:', 'Die Übersetzungssprache wird auf der Quellseite separat ausgewählt.'],
    fr: ['Aller à un verset', 'Sourate et verset (ex. 2:255)', 'Sélectionner le verset', 'Ouvrir sur Quran.com', 'Vérifiez les numéros de sourate et de verset.', 'Verset sélectionné :', 'Choisissez séparément la langue de traduction sur le site source.'],
    ko: ["구절로 이동","수라와 구절 (예: 2:255)","구절 선택","Quran.com에서 열기","수라와 구절 번호를 확인하세요.","선택한 구절:","번역 언어는 출처 웹사이트에서 별도로 선택하세요."],
    it: ["Vai al versetto","Sura e versetto (es. 2:255)","Seleziona il versetto","Apri su Quran.com","Verifica i numeri della sura e del versetto.","Versetto selezionato:","Seleziona la lingua della traduzione sul sito della fonte."],
    nl: ["Ga naar vers","Soera en vers (bijv. 2:255)","Selecteer het vers","Open op Quran.com","Controleer het soera- en versnummer.","Geselecteerd vers:","Kies de vertaaltaal afzonderlijk op de website van de bron."],
    ja: ['節へ移動', '章と節（例：2:255）', '節を選択', 'Quran.com で開く', '章と節の番号を確認してください。', '選択した節：', '翻訳言語は参照先のウェブサイトで別途選択してください。'],
    ar: ['الانتقال إلى آية', 'رقم السورة والآية (مثال: ٢:٢٥٥)', 'اختيار الآية', 'افتح في Quran.com', 'تحقّق من رقمَي السورة والآية.', 'الآية المختارة:', 'يمكن اختيار لغة ترجمة المعاني في موقع المصدر.']
  }[lang];
  if (!field || !labels) return;
  const routes = {'/kuran':'tr','/kuran-en':'en','/kuran-es':'es','/kuran-ar':'ar','/kuran-fr':'fr','/kuran-de':'de','/kuran-pt':'pt','/kuran-ru':'ru','/kuran-zh-Hans':'zh-Hans','/kuran-zh-Hant':'zh-Hant','/kuran-hi':'hi','/kuran-bn':'bn','/kuran-ur':'ur','/kuran-id':'id','/kuran-ms':'ms','/kuran-fil':'fil','/kuran-ja':'ja','/kuran-ko':'ko','/kuran-it':'it','/kuran-nl':'nl'};
  const toDigits = s => s.replace(/[\u0660-\u0669\u06f0-\u06f9]/g, d => String(d.charCodeAt(0) - (d.charCodeAt(0) <= 0x669 ? 0x660 : 0x6f0)));
  const rows = [...document.querySelectorAll('article[data-filter] .num')];
  const counts = new Map(rows.map(r => { const m = /^(\d+)\s*·\s*(\d+)/.exec(toDigits(r.textContent.trim())); return m ? [+m[1],+m[2]] : [0,0]; }));
  if (counts.has(0) || counts.size !== 114 || [...counts.values()].reduce((a,v)=>a+v,0) !== 6236) return;
  const node = (tag, text, props={}) => {const el=document.createElement(tag);el.textContent=text;for(const [k,v] of Object.entries(props))el.setAttribute(k,v);return el;};
  const form=node('form','',{class:'notice', id:'read-jump', novalidate:''});
  const heading=node('h2',labels[0]); const label=node('label',labels[1],{for:'read-reference'});
  const input=node('input','',{id:'read-reference',type:'text',dir:'ltr',inputmode:'text',maxlength:'12',autocomplete:'off','aria-describedby':'read-reference-status read-source-note'});
  const button=node('button',labels[2],{type:'submit',class:'btn'});
  const link=node('a',labels[3],{id:'read-source-link',class:'btn secondary',hidden:'',rel:'noreferrer'});
  const state=node('p','',{id:'read-reference-status',role:'status'});
  const destNote=node('p',labels[6],{id:'read-source-note',class:'muted'});
  const actions=node('div','',{class:'actions'}); actions.append(button,link);
  form.append(heading,label,document.createTextNode(' '),input,actions,state,destNote);
  field.closest('.tool')?.before(form);
  function parse(value) {
    const m=/^(\d{1,3})\s*[:：]\s*(\d{1,3})$/.exec(toDigits(value.trim()));
    if (!m) return null;
    const s=+m[1], a=+m[2];
    return s>=1 && s<=114 && a>=1 && a<=counts.get(s) ? [s,a] : null;
  }
  let verse=null;
  function saveHistory(push=false) {
    const u=new URL(location.href);
    const p=new URLSearchParams();
    if(verse)p.set('verse',verse.join(':'));
    if(p.size)u.hash=p.toString();
    else if(u.hash.startsWith('#verse='))u.hash='';
    if(u.href!==location.href) history[push?'pushState':'replaceState'](null,'',u);
  }
  const anchors=[...document.querySelectorAll('header a[lang], .ig-language a[lang]')];
  const syncNav=()=>{
    for(const l of anchors){
      const u=new URL(l.href);
      if(u.origin!==location.origin || routes[u.pathname.replace(/\.html$/,'')]!==l.lang)continue;
      u.hash=verse?'verse='+encodeURIComponent(verse.join(':')):'';
      l.href=u.href;
    }
  };
  function render(value) {
    verse=value; link.hidden=!verse;input.removeAttribute('aria-invalid');
    if(verse){const [s,a]=verse;link.href='https://quran.com/'+s+'/'+a;
      const ref=node('bdi',s+':'+a,{dir:'ltr'});state.replaceChildren(document.createTextNode(labels[5]+' '),ref);
    } else {link.removeAttribute('href');state.textContent='';}
    syncNav();
  }
  function restore(){
    const val=new URLSearchParams(location.hash.slice(1)).get('verse');
    const selection=val&&parse(val);input.value=selection?selection.join(':'):'';render(selection||null);
  }
  input.addEventListener('input',()=>{render(null);saveHistory();});
  form.addEventListener('submit',e=>{
    e.preventDefault();const value=parse(input.value);
    if(!value){render(null);input.setAttribute('aria-invalid','true');state.textContent=labels[4];input.focus();saveHistory();return;}
    render(value);saveHistory(true);
  });
  if (location.hash.startsWith('#verse='))restore();
  window.addEventListener('hashchange',()=>{if(location.hash.startsWith('#verse='))restore();});
  window.addEventListener('popstate',restore);
})();
