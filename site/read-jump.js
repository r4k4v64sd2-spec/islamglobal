(() => {
  'use strict';
  const field = document.getElementById('filter');
  const lang = document.documentElement.lang;
  const labels = {
    tr: ['Ayete git', 'Sûre ve ayet (ör. 2:255)', 'Ayet seç', 'Quran.com’da aç', 'Sûre ve ayet numarasını kontrol edin.', 'Seçilen ayet:', 'Kaynak sitesinde meal dili ayrıca seçilir.'],
    en: ['Go to a verse', 'Surah and verse (e.g. 2:255)', 'Select verse', 'Open on Quran.com', 'Check the surah and verse numbers.', 'Selected verse:', 'Choose a translation language separately on the source site.'],
    es: ['Ir a una aleya', 'Sura y aleya (p. ej. 2:255)', 'Seleccionar aleya', 'Abrir en Quran.com', 'Comprueba los números de sura y aleya.', 'Aleya seleccionada:', 'El idioma de la traducción se elige en el sitio de origen.'],
    ru: ['Перейти к аяту', 'Сура и аят (например, 2:255)', 'Выбрать аят', 'Открыть на Quran.com', 'Проверьте номера суры и аята.', 'Выбранный аят:', 'Язык перевода выбирается отдельно на сайте источника.'],
    pt: ['Ir para um versículo', 'Surata e versículo (ex.: 2:255)', 'Selecionar versículo', 'Abrir no Quran.com', 'Verifique os números da surata e do versículo.', 'Versículo selecionado:', 'O idioma da tradução é selecionado separadamente na página de origem.'],
    de: ['Zu einem Vers springen', 'Sure und Vers (z. B. 2:255)', 'Vers auswählen', 'Auf Quran.com öffnen', 'Bitte prüfen Sie die Suren- und Versnummer.', 'Ausgewählter Vers:', 'Die Übersetzungssprache wird auf der Quellseite separat ausgewählt.'],
    fr: ['Aller à un verset', 'Sourate et verset (ex. 2:255)', 'Sélectionner le verset', 'Ouvrir sur Quran.com', 'Vérifiez les numéros de sourate et de verset.', 'Verset sélectionné :', 'Choisissez séparément la langue de traduction sur le site source.'],
    ar: ['الانتقال إلى آية', 'رقم السورة والآية (مثال: ٢:٢٥٥)', 'اختيار الآية', 'افتح في Quran.com', 'تحقّق من رقمَي السورة والآية.', 'الآية المختارة:', 'يمكن اختيار لغة ترجمة المعاني في موقع المصدر.']
  }[lang];
  if (!field || !labels) return;
  const routes = {'/kuran':'tr','/kuran-en':'en','/kuran-es':'es','/kuran-ar':'ar','/kuran-fr':'fr','/kuran-de':'de','/kuran-pt':'pt','/kuran-ru':'ru'};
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
