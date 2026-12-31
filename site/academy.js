
// QuranEnc recordings are played through their original native media element.
// Do not add an application audio graph without explicit edition-specific permission.
function igSurahLengths(){const limits=[7,286,200,176,120,165,206,75,129,109,123,111,43,52,99,128,111,110,98,135,112,78,118,64,77,227,93,88,69,60,34,30,73,54,45,83,182,88,75,85,54,53,89,59,37,35,38,29,18,45,60,49,62,55,78,96,29,22,24,13,14,11,11,18,12,12,30,52,52,44,28,28,20,56,40,31,50,40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,4,5,6];return limits;}
(()=>{const theme=document.getElementById('theme');if(theme)theme.onclick=()=>{document.documentElement.classList.toggle('dark');theme.setAttribute('aria-pressed',String(document.documentElement.classList.contains('dark')))};const all=[...document.querySelectorAll('.area')],q=document.getElementById('search'),r=document.getElementById('results');const norm=s=>s.toLocaleLowerCase(document.documentElement.lang==='en'?'en':'tr').normalize('NFD').replace(/\p{M}/gu,'').replace(/[ـ’‘']/g,'').replace(/ٱ/g,'ا').replace(/ى/g,'ي').replace(/ı/g,'i');if(q){const clear=document.getElementById('ig-clear-search');const only=document.getElementById('only-lessons');
const records=all.map(area=>({
  area,
  lesson:norm([...area.querySelectorAll('.ig-lesson h4,.ig-lesson p,.citation a')].map(n=>n.textContent).join(' ')),
  heading:norm(area.querySelector('summary .name')?.firstChild?.textContent||''),
  topics:[...area.querySelectorAll('ol li:not([data-scope-withheld])')].map(el=>{
    const entry=el.querySelector('a.sublesson');
    return {el,ready:!!entry,value:norm(el.textContent+' '+(entry?.dataset.question||'')+' '+(entry?.dataset.term||''))};
  })
}));
const filter=()=>{
  const words=norm(q.value.trim()).split(/\s+/).filter(Boolean);
  const readyOnly=!!only?.checked;
  let areas=0,topics=0;
  for(const {area,lesson,heading,topics:rows} of records){
    const whole=words.every(w=>heading.includes(w));
    let count=0;
    for(const {el,value,ready} of rows){
      const match=(!readyOnly||ready)&&(whole||words.every(w=>(heading+' '+value).includes(w)));
      el.hidden=!match;
      if(match)count++;
    }
    const inLesson=!readyOnly&&lesson&&words.every(w=>(heading+' '+lesson).includes(w));
    area.hidden=!count&&!inLesson;
    const caption=area.querySelector('.study-index');
    if(caption)caption.hidden=!count;
    const intro=area.querySelector('.ig-lesson');
    if(intro)intro.hidden=readyOnly;
    if(!area.hidden){
      areas++;topics+=count;
      if(words.length||readyOnly)area.open=true;
    }
  }
  document.querySelectorAll('.group').forEach(g=>g.hidden=![...g.querySelectorAll('.area')].some(d=>!d.hidden));
  r.textContent=readyOnly?areas+' alanda '+topics+' alt ders gösteriliyor.':
    areas+' / '+all.length+' '+(r.dataset.areaLabel||(records[0]?.lesson?'giriş dersi':'alan'))+' · '+topics+' '+(r.dataset.topicLabel||'konu başlığı gösteriliyor.');
  const empty=document.getElementById('ig-no-results');
  if(empty)empty.hidden=areas!==0;
  if(clear)clear.hidden=!q.value&&!readyOnly;
  document.querySelectorAll('.ig-group-nav a').forEach(link=>{
    const group=document.getElementById(link.hash.slice(1));
    link.hidden=!!group?.hidden;
  });
};
// Discard a stale incoming search on edit. Never put typed terms in the URL.
function editSearch(){
  filter();
  if(!location.search)return;
  const url=new URL(location.href);
  if(!url.searchParams.has('q'))return;
  url.searchParams.delete('q');
  try{history.replaceState(history.state,'',url.href)}catch{/* Local files may restrict history. */}
}
q.oninput=editSearch;
if(only){
  document.getElementById('only-lessons-label').hidden=false;
  only.onchange=()=>{
    if(!only.checked&&!q.value)all.forEach(d=>d.open=false);
    editSearch();
  };
}
if(clear)clear.onclick=()=>{
  q.value='';
  if(only){only.checked=false;all.forEach(d=>d.open=false)}
  editSearch();q.focus();
};
// Legacy shared links still work. New searches travel only in the fragment.
const fragment=location.hash.startsWith('#ig-find=')?new URLSearchParams(location.hash.slice(1)).get('ig-find'):null;
const initial=fragment??new URLSearchParams(location.search).get('q');
if(fragment!==null){
  try{history.replaceState(history.state,'',location.pathname+location.search)}catch{/* history restricted */}
}
if(initial)q.value=initial.slice(0,160);
filter();q.disabled=false;
// Native topic anchors remain usable with JS disabled. Reveal a lesson on deep links.
if (records[0]?.lesson) {
  function openLesson(){
    if(!/^#a[1-9][0-9]*$/.test(location.hash))return;
    const target=document.getElementById(location.hash.slice(1));
    if(!target?.matches('details.area'))return;
    if(target.hidden||only?.checked){q.value='';if(only)only.checked=false;editSearch()}
    target.open=true;
    target.querySelector('summary').focus({preventScroll:true});
    target.scrollIntoView({block:'start',behavior:'instant'});
  }
  window.addEventListener('hashchange',openLesson);
  document.querySelectorAll('.lesson-nav a[href^="#a"]').forEach(link=>link.addEventListener('click',()=>{
    if(location.hash===link.hash)openLesson();
  }));
  if(!initial)openLesson();
}
document.getElementById('expand').onclick=()=>all.forEach(d=>{if(!d.hidden)d.open=true});document.getElementById('collapse').onclick=()=>all.forEach(d=>d.open=false)}let a=document.getElementById('audio');const lang=document.getElementById('edition'),sur=document.getElementById('surah'),ay=document.getElementById('ayah'),msg=document.getElementById('audio-msg');if(a){const limits=igSurahLengths();const pad=x=>String(x).padStart(3,'0');const valid=()=>{let s=Number(sur.value),v=Number(ay.value);return Number.isInteger(s)&&s>=1&&s<=114&&Number.isInteger(v)&&v>=1&&v<=limits[s-1]};const allowedEditions=new Set(['english_rwwad','french_rashid','portuguese_nasr','persian_ih','dutch_center','sinhalese_mahir','vietnamese_rwwad','somali_yacob','tagalog_rwwad','azeri_musayev','tamil_omar_brief','chinese_suliman','assamese_rafeeq']);let playRequest=0;let editing=false;
const toggle=document.getElementById('play'),nextVerse=document.getElementById('next');
const tr=document.documentElement?.lang==='tr';
// A preload hint alone cannot prevent early requests in all browsers.
const manual=a.getAttribute('data-load')==='manual';
const clearAudio=()=>{
 a.pause();a.removeAttribute('src');a.load();
 if(manual){a.hidden=true;delete a.dataset.selectedSrc}
};
const bind=(event,handler)=>a.addEventListener(event,handler);
const originalPlay=toggle.textContent;
const originalNext=nextVerse.textContent;
const offlineText='Çevrimdışısınız. Bağlanınca yeniden dinleyebilirsiniz.';
msg.setAttribute?.('role','status');
msg.setAttribute?.('aria-atomic','true');
for(const btn of [toggle,nextVerse])btn.setAttribute?.('aria-controls','audio');
const updateControls=()=>{
 if(!tr)return;
 const available=!editing&&valid()&&(manual?!!a.dataset.selectedSrc:!!a.getAttribute('src'));
 const running=available&&!a.paused&&!a.ended&&!a.error;
 const resume=available&&!a.error&&!a.ended&&a.currentTime>0;
 toggle.textContent=running?'Duraklat':resume?'Devam et':originalPlay;
 const atEnd=available&&+ay.value===limits[+sur.value-1];
 nextVerse.textContent=atEnd&&+sur.value<114?'Sonraki sûre':originalNext;
 nextVerse.disabled=!!(atEnd&&+sur.value===114);
};
const stopForEdit=()=>{editing=true;++playRequest;updateControls();clearAudio();msg.textContent=(msg.dataset?.invalid||'Geçerli sûre ve ayet numarası girin.');};const load=(play=false)=>{editing=false;const request=++playRequest;if(!valid()){clearAudio();msg.textContent=(msg.dataset?.invalid||'Geçerli sûre ve ayet numarası girin.');return}const s=+sur.value,v=+ay.value;const edition=lang.value;if(!allowedEditions.has(edition)||!Array.from(lang.options).some(o=>o.value===edition)){clearAudio();msg.textContent=(msg.dataset?.invalidEdition||'Geçerli bir meal dili seçin.');return}const source='https://d.quranenc.com/data/audio/'+edition+'/'+pad(s)+pad(v)+'.mp3';document.getElementById('audio-source').href='https://d.quranenc.com/data/audio/'+edition+'/index.html';
if(manual){
 const current=a.getAttribute('src');
 if(current&&current!==source)clearAudio();
 a.dataset.selectedSrc=source;
 a.hidden=!a.getAttribute('src');
 if(!play||navigator.onLine===false&&(current!==source||a.readyState<2||a.error)){
  updateControls();
  msg.textContent=play?(tr?offlineText:msg.dataset?.fail):(msg.dataset?.prefix||'Sesli meal')+' • '+s+':'+v+' • QuranEnc';
  return;
 }
 a.hidden=false;
}
if(a.getAttribute('src')!==source||a.error){a.pause();a.src=source}
updateControls();
msg.textContent=(msg.dataset?.prefix||'Sesli meal')+' • '+s+':'+v+' • QuranEnc';if(play){
 if(tr&&navigator.onLine===false&&a.readyState<2){msg.textContent=offlineText;return}
 msg.textContent=(msg.dataset?.loading||'Ses kaydı yükleniyor…');
 a.play().catch(()=>{
 if(request===playRequest){updateControls();if(tr&&navigator.onLine===false){msg.textContent=offlineText;return}}if(request===playRequest)msg.textContent=(msg.dataset?.fail||'Tarayıcı oynatamadı. Oynat düğmesini veya kaynak sayfasını kullanın.')})}};sur.oninput=stopForEdit;ay.oninput=stopForEdit;sur.onchange=()=>{let s=+sur.value;if(s>=1&&s<=114&&Number.isInteger(s)){ay.max=limits[s-1];ay.value=1}load()};lang.onchange=()=>load();ay.onchange=()=>load();toggle.onclick=()=>{
 if(tr&&!a.paused&&!a.ended&&!a.error){++playRequest;a.pause();updateControls();return}
 load(true);
};
document.getElementById('next').onclick=()=>{if(!valid())return;if(+ay.value<limits[+sur.value-1])ay.value=+ay.value+1;else if(+sur.value<114){sur.value=+sur.value+1;ay.max=limits[+sur.value-1];ay.value=1}else return;load(true)};const activeMedia=()=>!editing&&valid()&&!!a.getAttribute('src')&&a.currentSrc===a.getAttribute('src');bind('playing',()=>{if(!activeMedia()||a.paused)return;msg.textContent=(msg.dataset?.playing||'Oynatılıyor')+' • '+sur.value+':'+ay.value+' • QuranEnc'});bind('ended',()=>{if(!activeMedia()||!a.ended)return;msg.textContent=(msg.dataset?.ended||'Ayet kaydı tamamlandı. Sonraki ayeti seçebilirsiniz.')});if(tr){
 for(const event of ['play','playing','ended','emptied','error','loadedmetadata'])bind(event,updateControls);
 bind('pause',()=>{
  updateControls();
  if(activeMedia()&&a.paused&&!a.ended&&!a.error&&a.currentTime>0)msg.textContent='Duraklatıldı • '+sur.value+':'+ay.value;
 });
 const waiting=()=>{
  if(activeMedia()&&!a.paused&&!a.ended&&!a.error&&a.readyState<3)
   msg.textContent=navigator.onLine===false?offlineText:'Ses yükleniyor. Bağlantı yavaşsa biraz bekleyin veya duraklatın.';
 };
 for(const event of ['waiting','stalled'])bind(event,waiting);
 window.addEventListener('offline',()=>{
  if(!editing&&valid()&&(a.paused||a.readyState<3))msg.textContent=offlineText;
 });
 window.addEventListener('online',()=>{
  if(msg.textContent===offlineText)msg.textContent=a.paused?'Bağlantı geldi. Dinlemeyi siz başlatabilirsiniz.':'Bağlantı geldi. Ses bekleniyor.';
 });
}
a.onerror=()=>{
 if(!a.error||editing||!valid()||!a.getAttribute('src'))return;
 if(!activeMedia())return;if(tr&&navigator.onLine===false){msg.textContent=offlineText;return}
msg.textContent=(msg.dataset?.error||'Ses kaydı bu tarayıcıda açılamadı. Kaynak sayfasını kullanın.')};
load()}})();
;(()=>{if(document.querySelector('.ig-language'))return;const h=document.querySelector('header');if(h)h.insertAdjacentHTML('afterbegin',"<div class=\"ig-language\" aria-label=\"Language / Dil\"><details><summary>🌐 Language / Dil · 33</summary><div class=\"ig-panel\"><p>33 language entry points · Tam ders çevirileri doğrulanmadı / Full lesson translations not verified.</p><ul><li><a lang=\"tr\" href=\"/\">Türkçe</a></li><li><a lang=\"en\" href=\"/en\">English</a></li><li><a lang=\"es\" href=\"/locale?lang=es\">Español</a></li><li><a lang=\"ar\" href=\"/locale?lang=ar\" dir=\"rtl\">العربية</a></li><li><a lang=\"fr\" href=\"/locale?lang=fr\">Français</a></li><li><a lang=\"de\" href=\"/locale?lang=de\">Deutsch</a></li><li><a lang=\"pt\" href=\"/locale?lang=pt\">Português</a></li><li><a lang=\"ru\" href=\"/locale?lang=ru\">Русский</a></li><li><a lang=\"zh-Hans\" href=\"/locale?lang=zh-Hans\">简体中文</a></li><li><a lang=\"zh-Hant\" href=\"/locale?lang=zh-Hant\">繁體中文</a></li><li><a lang=\"hi\" href=\"/locale?lang=hi\">हिन्दी</a></li><li><a lang=\"bn\" href=\"/locale?lang=bn\">বাংলা</a></li><li><a lang=\"ur\" href=\"/locale?lang=ur\" dir=\"rtl\">اردو</a></li><li><a lang=\"id\" href=\"/locale?lang=id\">Bahasa Indonesia</a></li><li><a lang=\"ms\" href=\"/locale?lang=ms\">Bahasa Melayu</a></li><li><a lang=\"fil\" href=\"/locale?lang=fil\">Filipino</a></li><li><a lang=\"ja\" href=\"/locale?lang=ja\">日本語</a></li><li><a lang=\"ko\" href=\"/locale?lang=ko\">한국어</a></li><li><a lang=\"it\" href=\"/locale?lang=it\">Italiano</a></li><li><a lang=\"nl\" href=\"/locale?lang=nl\">Nederlands</a></li><li><a lang=\"pl\" href=\"/locale?lang=pl\">Polski</a></li><li><a lang=\"fa\" href=\"/locale?lang=fa\" dir=\"rtl\">فارسی</a></li><li><a lang=\"sw\" href=\"/locale?lang=sw\">Kiswahili</a></li><li><a lang=\"vi\" href=\"/locale?lang=vi\">Tiếng Việt</a></li><li><a lang=\"th\" href=\"/locale?lang=th\">ไทย</a></li><li><a lang=\"ta\" href=\"/locale?lang=ta\">தமிழ்</a></li><li><a lang=\"te\" href=\"/locale?lang=te\">తెలుగు</a></li><li><a lang=\"pa\" href=\"/locale?lang=pa\">ਪੰਜਾਬੀ</a></li><li><a lang=\"ha\" href=\"/locale?lang=ha\">Hausa</a></li><li><a lang=\"am\" href=\"/locale?lang=am\">አማርኛ</a></li><li><a lang=\"so\" href=\"/locale?lang=so\">Soomaali</a></li><li><a lang=\"uz\" href=\"/locale?lang=uz\">O‘zbekcha</a></li><li><a lang=\"uk\" href=\"/locale?lang=uk\">Українська</a></li></ul><p><a href=\"/languages\">Dil kapsamı / Language coverage</a></p></div></details></div>");})();
;(()=>{const b=document.getElementById('theme');if(!b)return;const k='islamglobal-theme';let saved=null;try{saved=localStorage.getItem(k)}catch{}if(saved==='dark'||saved==='light')document.documentElement.classList.toggle('dark',saved==='dark');const sync=()=>{const on=document.documentElement.classList.contains('dark');b.setAttribute('aria-pressed',String(on));b.textContent=on?(b.dataset.light||'Açık tema'):(b.dataset.dark||'Koyu tema')};sync();b.onclick=()=>{document.documentElement.classList.toggle('dark');sync();try{localStorage.setItem(k,document.documentElement.classList.contains('dark')?'dark':'light')}catch{}}})();
;(()=>{const a=document.getElementById('audio');if(!a)return;const status=document.createElement('p');status.id='audio-progress-evidence';status.setAttribute('aria-live','off');status.setAttribute('aria-label',document.getElementById('audio-msg')?.dataset?.timeLabel||'Ses kaydı oynatma süresi');status.dir='ltr';a.insertAdjacentElement('afterend',status);const format=n=>Number.isFinite(n)?Math.max(0,n).toFixed(1):'—';const sync=()=>{const a=document.getElementById('audio');if(!a)return;status.textContent=(document.getElementById('audio-msg')?.dataset?.time||'Süre / Time')+': '+format(a.currentTime)+' / '+format(a.duration)+' s';status.dataset.currentTime=String(a.currentTime);status.dataset.readyState=String(a.readyState);status.dataset.paused=String(a.paused)};for(const event of ['timeupdate','durationchange','loadedmetadata','playing','pause','ended','emptied','error','seeked']){a.addEventListener(event,sync)}sync()})();

;(()=>{
 const count=document.getElementById('home-reading-count'),meter=document.getElementById('home-reading-meter');
 if(!count||!meter)return;
 const key='islamglobal-quran365-v1';
 const update=()=>{
  try{
   const raw=localStorage.getItem(key);
   const days=raw===null?[]:JSON.parse(raw);
   if(!Array.isArray(days))throw Error('Invalid local progress');
   const n=new Set(days.filter(d=>Number.isInteger(d)&&d>=1&&d<=365)).size;
   meter.value=n;meter.hidden=false;count.textContent=n+' / 365 gün işaretlendi.';
  }catch{meter.hidden=true;count.textContent='Bu cihazdaki ilerleme okunamadı. Okuma planını açabilirsin.';}
 };
 window.addEventListener('pageshow',update);
 window.addEventListener('storage',e=>{if(e.key===key||e.key===null)update()});
 update();
})();

;(()=>{
  const home=document.getElementById('home-search');
  if(home?.form){
    home.form.addEventListener('submit',event=>{
      event.preventDefault();
      const term=home.value.trim().slice(0,160);
      home.value='';
      location.assign(term?'/akademi#'+new URLSearchParams({'ig-find':term}):'/akademi');
    });
    // Without a handler, the disabled field is excluded from native submissions.
    home.disabled=false;
  }
  const plan=document.getElementById('ig-plan');
  if(plan){
    plan.hidden=false;
    plan.onclick=()=>{
      const rows=Array.from({length:30},(_,i)=>String(i+1).padStart(2,'0')+'   [ ]   __________________________   ____________________');
      const file=new Blob(['\uFEFFISLAMGLOBAL · Kişisel okuma çizelgesi\r\nİstediğiniz gün başlayın. Bu boş çizelge bir takvim değildir.\r\nGün       Okuduğum kaynak              Notum\r\n'+rows.join('\r\n')],{type:'text/plain;charset=utf-8'});
      const url=URL.createObjectURL(file),a=document.createElement('a');
      a.href=url;a.download='islamglobal-okuma.txt';document.body.append(a);a.click();a.remove();
      setTimeout(()=>URL.revokeObjectURL(url),30000);
    };
  }
  const panel=document.getElementById('ig-guide');
  if(!panel)return;
  const input=document.getElementById('ig-question'),answer=document.getElementById('ig-answer');
  const lengths=igSurahLengths();
  const aliases=new Map([['zekatin','zekat'],['zekati','zekat'],['kurani','kuran'],['kuranin','kuran'],['namazin','namaz'],['namazi','namaz'],['orucun','oruc'],['abdestin','abdest']]);
  const tokens=s=>s.toLocaleLowerCase('tr').replace(/['’‘ʼ]/g,'').normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ı/g,'i').match(/[a-z0-9]+/g)||[];
  const terms=s=>new Set(tokens(s).map(w=>aliases.get(w)||w));
  const areas=[...document.querySelectorAll('.area')].map(area=>{
    const title=area.querySelector('summary .name').firstChild.textContent.trim();
    return {area,title,terms:terms(title)};
  });
  const topics=[...document.querySelectorAll('.area ol li:not([data-scope-withheld])')].map(item=>{
    const title=item.textContent.trim(),area=item.closest('.area');
    return {title,area,terms:terms(title.replace(/^\d+\.\d+ · /,''))};
  });
  if(!topics.length)return;
  const freq=new Map();
  for(const row of topics)for(const word of row.terms)freq.set(word,(freq.get(word)||0)+1);
  function rank(question){
    const words=[...terms(question)].filter(w=>w.length>2&&!['bir','ile','icin','nereden','baslayabilirim','baslamaliyim','ilgili','nasil','hakkinda','istiyorum','nedir','hangi','konu','var'].includes(w));
    const headings=areas.filter(row=>words.length&&words.every(w=>row.terms.has(w)));
    const matches=topics.map(row=>{
      let score=0;
      if(!words.every(w=>row.terms.has(w)))return {row,score};
      for(const w of words)if(row.terms.has(w))score+=Math.log(1+topics.length/freq.get(w));
      return {row,score:score/Math.sqrt(row.terms.size||1)};
    }).filter(x=>x.score>0).sort((a,b)=>b.score-a.score).slice(0,3);
    return matches.length?matches:headings.slice(0,3).map(row=>({row}));
  }
  function clear(){
    input.value='';answer.replaceChildren();
  }
  function ask(){
    answer.replaceChildren();
    const query=input.value.trim().normalize('NFKC').replace(/[٠-٩۰-۹]/g,d=>String(d.charCodeAt(0)&15));
    // Never interpret verse numbers, even invalid ones, as ranked topic words.
    if(/\d\s*:|:\s*\d|^\d/.test(query)){
      const ref=/^(\d{1,3})\s*:\s*(\d{1,3})(?:\s*[-–—]\s*(\d{1,3}))?$/.exec(query);
      if(ref){
        const surah=+ref[1],start=+ref[2],end=+(ref[3]||ref[2]);
        if(surah>=1&&surah<=lengths.length&&start>=1&&start<=end&&end<=lengths[surah-1]){
          const key=surah+':'+start+(end===start?'':'-'+end);
          const link=document.createElement('a');
          link.href='/kuran#verse='+encodeURIComponent(key);
          link.textContent='Kur’an fihristinde aç · '+key;
          answer.append(link);
          return;
        }
      }
      answer.textContent='Sûre ve ayet numaralarını kontrol edin. Örnek: 2:255 veya 94:5–6.';
      return;
    }
    const hits=rank(query);
    answer.textContent=hits.length?'İlgili fihrist başlıkları':'Eşleşme bulamadım. Tek bir konu adı deneyin.';
    for(const {row} of hits){
      const b=document.createElement('button');b.type='button';b.textContent=row.title;
      b.onclick=()=>{
        const search=document.getElementById('search');
        const only=document.getElementById('only-lessons');if(only)only.checked=false;
        search.value='';search.dispatchEvent(new Event('input',{bubbles:true}));
        row.area.open=true;row.area.querySelector('summary').focus();
      };
      answer.append(document.createElement('br'),b);
    }
  }
  document.getElementById('ig-ask').onclick=ask;
  document.getElementById('ig-forget').onclick=()=>{clear();input.focus()};
  input.addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.isComposing){e.preventDefault();ask()}});
  input.addEventListener('input',()=>answer.replaceChildren());
  window.addEventListener('pagehide',clear);
  panel.hidden=false;
})();
