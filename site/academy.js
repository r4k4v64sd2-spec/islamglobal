
// Headphone rendering is optional. The original element never enters the audio graph.
function igPoint(panner,degrees,time,smooth){
 const a=degrees*Math.PI/180;
 const point=[Math.sin(a),0,-Math.cos(a)];
 if(panner.positionX){
  [panner.positionX,panner.positionY,panner.positionZ].forEach((param,i)=>{
   param.cancelScheduledValues(time);
   if(smooth)param.setTargetAtTime(point[i],time,0.025);
   else param.setValueAtTime(point[i],time);
  });
 }else panner.setPosition(...point);
}
function igHeadphones(original,restart){
 const lang=document.documentElement.lang;
 const words={
 "tr": [
  "Kulaklıkta uzamsal ses",
  "Orijinal ses",
  "Ses yönü",
  "Öne al",
  "Uzamsal ses kullanılamıyor. Orijinal ses seçildi.",
  "Dinle’ye basınca uygulanır."
 ],
 "en": [
  "Spatial headphones",
  "Original audio",
  "Sound direction",
  "Face forward",
  "Spatial audio unavailable. Original audio selected.",
  "Applies when you press Play."
 ],
 "ar": [
  "صوت مكاني للسماعات",
  "الصوت الأصلي",
  "اتجاه الصوت",
  "إلى الأمام",
  "الصوت المكاني غير متاح. تم اختيار الصوت الأصلي.",
  "يُطبّق عند الضغط على التشغيل."
 ],
 "fr": [
  "Son spatial au casque",
  "Son original",
  "Direction du son",
  "De face",
  "Son spatial indisponible. Son original sélectionné.",
  "Actif à la lecture."
 ],
 "es": [
  "Audio espacial con auriculares",
  "Audio original",
  "Dirección del sonido",
  "Al frente",
  "Audio espacial no disponible. Audio original seleccionado.",
  "Se aplica al pulsar Reproducir."
 ],
 "de": [
  "Raumklang für Kopfhörer",
  "Originalton",
  "Klangrichtung",
  "Nach vorn",
  "Raumklang nicht verfügbar. Originalton ausgewählt.",
  "Wirkt beim Start der Wiedergabe."
 ],
 "it": [
  "Audio spaziale in cuffia",
  "Audio originale",
  "Direzione del suono",
  "Davanti",
  "Audio spaziale non disponibile. Audio originale selezionato.",
  "Si applica alla riproduzione."
 ],
 "pt": [
  "Áudio espacial com fones",
  "Áudio original",
  "Direção do som",
  "Para a frente",
  "Áudio espacial indisponível. Áudio original selecionado.",
  "Aplicado ao reproduzir."
 ],
 "nl": [
  "Ruimtelijk geluid voor hoofdtelefoon",
  "Origineel geluid",
  "Geluidsrichting",
  "Naar voren",
  "Ruimtelijk geluid niet beschikbaar. Origineel gekozen.",
  "Bij het afspelen toegepast."
 ],
 "ru": [
  "Объёмный звук в наушниках",
  "Исходный звук",
  "Направление звука",
  "Спереди",
  "Объёмный звук недоступен. Выбран исходный звук.",
  "Применится при воспроизведении."
 ],
 "uk": [
  "Просторовий звук у навушниках",
  "Оригінальний звук",
  "Напрям звуку",
  "Спереду",
  "Просторовий звук недоступний. Вибрано оригінальний звук.",
  "Застосовується під час відтворення."
 ],
 "pl": [
  "Dźwięk przestrzenny w słuchawkach",
  "Oryginalny dźwięk",
  "Kierunek dźwięku",
  "Z przodu",
  "Dźwięk przestrzenny niedostępny. Wybrano oryginał.",
  "Działa po włączeniu odtwarzania."
 ],
 "zh-Hans": [
  "耳机空间音频",
  "原始音频",
  "声音方向",
  "正前方",
  "空间音频不可用。已选择原始音频。",
  "按播放键后生效。"
 ],
 "zh-Hant": [
  "耳機空間音訊",
  "原始音訊",
  "聲音方向",
  "正前方",
  "空間音訊無法使用。已選擇原始音訊。",
  "按播放鍵後生效。"
 ],
 "ja": [
  "ヘッドホンの空間オーディオ",
  "元の音声",
  "音の方向",
  "正面に戻す",
  "空間オーディオを利用できないため、元の音声を選択しました。",
  "再生時に適用されます。"
 ],
 "ko": [
  "헤드폰 공간 음향",
  "원본 오디오",
  "소리 방향",
  "정면으로",
  "공간 음향을 사용할 수 없어 원본 오디오를 선택했습니다.",
  "재생을 누르면 적용됩니다."
 ],
 "id": [
  "Audio spasial untuk headphone",
  "Audio asli",
  "Arah suara",
  "Ke depan",
  "Audio spasial tidak tersedia. Audio asli dipilih.",
  "Berlaku saat diputar."
 ],
 "ms": [
  "Audio ruang untuk fon kepala",
  "Audio asal",
  "Arah bunyi",
  "Ke hadapan",
  "Audio ruang tidak tersedia. Audio asal dipilih.",
  "Digunakan apabila dimainkan."
 ],
 "fil": [
  "Spatial na tunog sa headphone",
  "Orihinal na tunog",
  "Direksiyon ng tunog",
  "Sa harap",
  "Hindi magagamit ang spatial na tunog. Napili ang orihinal.",
  "Gagana sa pagpindot ng Play."
 ],
 "sw": [
  "Sauti ya anga kwenye vipokea sauti",
  "Sauti asili",
  "Mwelekeo wa sauti",
  "Mbele",
  "Sauti ya anga haipatikani. Sauti asili imechaguliwa.",
  "Hutumiwa unapoanza kucheza."
 ],
 "fa": [
  "صدای فضایی هدفون",
  "صدای اصلی",
  "جهت صدا",
  "روبه‌رو",
  "صدای فضایی در دسترس نیست. صدای اصلی انتخاب شد.",
  "با شروع پخش اعمال می‌شود."
 ],
 "ur": [
  "ہیڈ فون پر سہ جہتی آواز",
  "اصل آواز",
  "آواز کی سمت",
  "سامنے",
  "سہ جہتی آواز دستیاب نہیں۔ اصل آواز منتخب کی گئی۔",
  "پلے دبانے پر لاگو ہوگا۔"
 ],
 "hi": [
  "हेडफ़ोन में स्थानिक ऑडियो",
  "मूल ऑडियो",
  "ध्वनि की दिशा",
  "सामने",
  "स्थानिक ऑडियो उपलब्ध नहीं है। मूल ऑडियो चुना गया है।",
  "चलाने पर लागू होगा।"
 ],
 "bn": [
  "হেডফোনে স্থানিক শব্দ",
  "মূল অডিও",
  "শব্দের দিক",
  "সামনে",
  "স্থানিক শব্দ উপলব্ধ নেই। মূল অডিও বেছে নেওয়া হয়েছে।",
  "চালু করলে প্রয়োগ হবে।"
 ],
 "pa": [
  "ਹੈੱਡਫੋਨ ਵਿੱਚ ਸਥਾਨਿਕ ਆਵਾਜ਼",
  "ਅਸਲੀ ਆਵਾਜ਼",
  "ਆਵਾਜ਼ ਦੀ ਦਿਸ਼ਾ",
  "ਸਾਹਮਣੇ",
  "ਸਥਾਨਿਕ ਆਵਾਜ਼ ਉਪਲਬਧ ਨਹੀਂ ਹੈ। ਅਸਲੀ ਆਵਾਜ਼ ਚੁਣੀ ਗਈ।",
  "ਚਲਾਉਣ ਵੇਲੇ ਲਾਗੂ ਹੋਵੇਗਾ।"
 ],
 "vi": [
  "Âm thanh không gian qua tai nghe",
  "Âm thanh gốc",
  "Hướng âm thanh",
  "Phía trước",
  "Không có âm thanh không gian. Đã chọn âm thanh gốc.",
  "Áp dụng khi nhấn phát."
 ],
 "ta": [
  "ஹெட்ஃபோனில் முப்பரிமாண ஒலி",
  "அசல் ஒலி",
  "ஒலியின் திசை",
  "முன்புறம்",
  "முப்பரிமாண ஒலி கிடைக்கவில்லை. அசல் ஒலி தேர்ந்தெடுக்கப்பட்டது.",
  "இயக்கும்போது செயல்படும்."
 ],
 "te": [
  "హెడ్‌ఫోన్లలో ప్రాదేశిక ధ్వని",
  "అసలు ఆడియో",
  "ధ్వని దిశ",
  "ముందుకు",
  "ప్రాదేశిక ధ్వని అందుబాటులో లేదు. అసలు ఆడియో ఎంచుకోబడింది.",
  "ప్లే నొక్కితే అమలవుతుంది."
 ],
 "th": [
  "เสียงเชิงพื้นที่สำหรับหูฟัง",
  "เสียงต้นฉบับ",
  "ทิศทางเสียง",
  "ด้านหน้า",
  "ไม่รองรับเสียงเชิงพื้นที่ เลือกเสียงต้นฉบับแล้ว",
  "มีผลเมื่อกดเล่น"
 ],
 "ha": [
  "Sautin sarari a belun kunne",
  "Sauti na asali",
  "Hanyar sauti",
  "Gaba",
  "Babu sautin sarari. An zaɓi sauti na asali.",
  "Zai fara idan an danna kunnawa."
 ],
 "am": [
  "የጆሮ ማዳመጫ የቦታ ድምፅ",
  "የመጀመሪያው ድምፅ",
  "የድምፅ አቅጣጫ",
  "ወደ ፊት",
  "የቦታ ድምፅ አይገኝም። የመጀመሪያው ድምፅ ተመርጧል።",
  "ማጫወት ሲጀምሩ ይሠራል።"
 ],
 "so": [
  "Codka hareeraha ee dhegaha",
  "Codka asalka ah",
  "Jihada codka",
  "Hore",
  "Codka hareeraha lama heli karo. Codka asalka ah ayaa la doortay.",
  "Wuxuu shaqeeyaa marka la daarayo."
 ],
 "uz": [
  "Quloqchinda fazoviy ovoz",
  "Asl ovoz",
  "Ovoz yo‘nalishi",
  "Oldinga",
  "Fazoviy ovoz mavjud emas. Asl ovoz tanlandi.",
  "Ijro boshlanganda qo‘llanadi."
 ]
};
 const [title,normal,direction,front,failed,pending]=words[lang]||words.en;
 const Audio=window.AudioContext||window.webkitAudioContext;
 const box=document.createElement('div');
 box.className='ig-field';
 box.innerHTML='<div class="ig-audio-wrap"><div class="ig-compass" aria-hidden="true" dir="ltr"><span class="ig-listener"></span><span class="ig-needle"></span></div><div class="ig-modes"><button type="button" id="ig-space" aria-pressed="false" aria-controls="ig-angles"></button><div id="ig-space-status" role="status" aria-atomic="true"></div></div></div><div id="ig-angles" hidden><div class="ig-angle-title"><label for="ig-bearing"></label><b dir="ltr" aria-hidden="true"></b></div><input dir="ltr" type="range" id="ig-bearing" min="-180" max="180" step="5" value="0"><button id="ig-center" type="button"></button></div>';
 original.insertAdjacentElement('beforebegin',box);
 const $=s=>box.querySelector(s),button=$('#ig-space'),angles=$('#ig-angles'),slider=$('#ig-bearing'),status=$('#ig-space-status');
 button.textContent=title;
 $('#ig-center').textContent=front;
 $('label').textContent=direction;
 const wet=original.cloneNode(false);
 wet.removeAttribute('src');wet.crossOrigin='anonymous';wet.preload='none';
 let wanted=false,context=null,panner=null,input=null,level=null,token=0;
 const mode=(state,message)=>{
  box.dataset.state=state;
  status.textContent=message;
  button.setAttribute('aria-pressed',String(wanted));
  angles.hidden=!wanted;
 };
 const setAngle=()=>{
  const degrees=Number(slider.value);
  $('b').textContent=degrees+'°';
  slider.setAttribute('aria-valuetext',degrees===0?'0° · '+front:degrees+'°');
  $('.ig-needle').style.transform='rotate('+degrees+'deg)';
  if(panner)igPoint(panner,degrees,context.currentTime,true);
 };
 slider.oninput=setAngle;
 $('#ig-center').onclick=()=>{slider.value='0';setAngle();slider.focus()};
 setAngle();
 const release=()=>{
  ++token;
  for(const node of [input,panner,level])if(node)node.disconnect();
  if(context&&context.state!=='closed')context.close().catch(()=>{});
  context=panner=input=level=null;
 };
 const unavailable=()=>{wanted=false;mode('fallback',failed)};
 const fallback=()=>{
  if(!wanted||!wet.isConnected||!wet.getAttribute('src'))return false;
  ++token;unavailable();restart(true);return true;
 };
 const choose=()=>{
  const attempt=++token;
  if(!wanted)return original;
  try{
   if(!context){
    context=new Audio();
    panner=context.createPanner();panner.panningModel='HRTF';
    if(panner.panningModel!=='HRTF')throw Error('HRTF');
    panner.rolloffFactor=0;
    igPoint(panner,Number(slider.value),context.currentTime,false);
    level=context.createGain();level.gain.value=.8;
    input=context.createMediaElementSource(wet);
    input.connect(panner);panner.connect(level);level.connect(context.destination);
   }
   const resumed=context.resume();
   Promise.resolve(resumed).then(()=>{
    if(token===attempt&&wanted&&context.state!=='running')fallback();
   },()=>{if(token===attempt)fallback()});
   mode('pending',pending);
   return wet;
  }catch{release();unavailable();return original}
 };
 button.onclick=()=>{
  if(!Audio){unavailable();return}
  wanted=!wanted;
  mode(wanted?'pending':'original',wanted?pending:normal);
  restart(false);
 };
 wet.addEventListener('playing',()=>{
  if(wanted&&wet.isConnected&&!wet.paused&&context?.state==='running')mode('spatial',title+' · HRTF');
 });
 wet.addEventListener('emptied',()=>{if(wanted&&wet.isConnected&&!wet.getAttribute('src'))mode('pending',pending)});
 if(!Audio){button.disabled=true;unavailable()}else mode('original',normal);
 window.addEventListener('pagehide',e=>{if(!e.persisted)release()});
 for(const media of [original,wet])media.addEventListener('play',()=>{
  if(media.isConnected&&!media.paused&&media!==(wanted?wet:original)&&media.getAttribute('src'))restart(false);
 });
 return {wet,choose,fallback};
}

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
const dry=a;
const stage=manual&&a.cloneNode&&a.parentElement?igHeadphones(dry,failed=>{
 if(editing||!valid()||!a.getAttribute('src')||navigator.onLine===false)return;
 if(failed||(!a.paused&&!a.ended))load(true);
}):null;
const bind=(event,handler)=>{
 for(const media of stage?[dry,stage.wet]:[dry]){
  media.addEventListener(event,e=>{if(a===media)handler(e)});
 }
};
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
let seek=0;
if(stage&&play){
 const target=stage.choose();
 if(target!==a){
  const previous=a;
  if(previous.getAttribute('src')===source&&!previous.ended)seek=previous.currentTime||0;
  target.dataset.selectedSrc=source;
  target.muted=previous.muted;
  try{target.volume=previous.volume;target.playbackRate=previous.playbackRate}catch{}
  target.hidden=false;
  previous.pause();
  previous.replaceWith(target);
  a=target;
  previous.removeAttribute('src');
  previous.load();
 }
}
if(a.getAttribute('src')!==source||a.error){a.pause();a.src=source}
if(seek>0){
 try{a.currentTime=seek}catch{
  const started=a;
  a.addEventListener('loadedmetadata',()=>{
   if(a===started&&request===playRequest&&seek<a.duration)a.currentTime=seek
  },{once:true});
 }
}
updateControls();
msg.textContent=(msg.dataset?.prefix||'Sesli meal')+' • '+s+':'+v+' • QuranEnc';if(play){
 if(tr&&navigator.onLine===false&&a.readyState<2){msg.textContent=offlineText;return}
 msg.textContent=(msg.dataset?.loading||'Ses kaydı yükleniyor…');const playing=a;
 a.play().catch(err=>{
 if(request===playRequest&&playing===a&&stage&&a===stage.wet&&err?.name!=='AbortError'&&navigator.onLine!==false&&stage.fallback())return;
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
for(const media of stage?[dry,stage.wet]:[dry])media.onerror=()=>{
 if(media!==a||!a.error||editing||!valid()||!a.getAttribute('src'))return;
 if(stage&&a===stage.wet&&navigator.onLine!==false&&stage.fallback())return;
 if(!activeMedia())return;if(tr&&navigator.onLine===false){msg.textContent=offlineText;return}
msg.textContent=(msg.dataset?.error||'Ses kaydı bu tarayıcıda açılamadı. Kaynak sayfasını kullanın.')};
if(stage)dry.igAlternate=stage.wet;
load()}})();
;(()=>{if(document.querySelector('.ig-language'))return;const h=document.querySelector('header');if(h)h.insertAdjacentHTML('afterbegin',"<div class=\"ig-language\" aria-label=\"Language / Dil\"><details><summary>🌐 Language / Dil · 33</summary><div class=\"ig-panel\"><p>33 language entry points · Tam ders çevirileri doğrulanmadı / Full lesson translations not verified.</p><ul><li><a lang=\"tr\" href=\"/\">Türkçe</a></li><li><a lang=\"en\" href=\"/en\">English</a></li><li><a lang=\"es\" href=\"/locale?lang=es\">Español</a></li><li><a lang=\"ar\" href=\"/locale?lang=ar\" dir=\"rtl\">العربية</a></li><li><a lang=\"fr\" href=\"/locale?lang=fr\">Français</a></li><li><a lang=\"de\" href=\"/locale?lang=de\">Deutsch</a></li><li><a lang=\"pt\" href=\"/locale?lang=pt\">Português</a></li><li><a lang=\"ru\" href=\"/locale?lang=ru\">Русский</a></li><li><a lang=\"zh-Hans\" href=\"/locale?lang=zh-Hans\">简体中文</a></li><li><a lang=\"zh-Hant\" href=\"/locale?lang=zh-Hant\">繁體中文</a></li><li><a lang=\"hi\" href=\"/locale?lang=hi\">हिन्दी</a></li><li><a lang=\"bn\" href=\"/locale?lang=bn\">বাংলা</a></li><li><a lang=\"ur\" href=\"/locale?lang=ur\" dir=\"rtl\">اردو</a></li><li><a lang=\"id\" href=\"/locale?lang=id\">Bahasa Indonesia</a></li><li><a lang=\"ms\" href=\"/locale?lang=ms\">Bahasa Melayu</a></li><li><a lang=\"fil\" href=\"/locale?lang=fil\">Filipino</a></li><li><a lang=\"ja\" href=\"/locale?lang=ja\">日本語</a></li><li><a lang=\"ko\" href=\"/locale?lang=ko\">한국어</a></li><li><a lang=\"it\" href=\"/locale?lang=it\">Italiano</a></li><li><a lang=\"nl\" href=\"/locale?lang=nl\">Nederlands</a></li><li><a lang=\"pl\" href=\"/locale?lang=pl\">Polski</a></li><li><a lang=\"fa\" href=\"/locale?lang=fa\" dir=\"rtl\">فارسی</a></li><li><a lang=\"sw\" href=\"/locale?lang=sw\">Kiswahili</a></li><li><a lang=\"vi\" href=\"/locale?lang=vi\">Tiếng Việt</a></li><li><a lang=\"th\" href=\"/locale?lang=th\">ไทย</a></li><li><a lang=\"ta\" href=\"/locale?lang=ta\">தமிழ்</a></li><li><a lang=\"te\" href=\"/locale?lang=te\">తెలుగు</a></li><li><a lang=\"pa\" href=\"/locale?lang=pa\">ਪੰਜਾਬੀ</a></li><li><a lang=\"ha\" href=\"/locale?lang=ha\">Hausa</a></li><li><a lang=\"am\" href=\"/locale?lang=am\">አማርኛ</a></li><li><a lang=\"so\" href=\"/locale?lang=so\">Soomaali</a></li><li><a lang=\"uz\" href=\"/locale?lang=uz\">O‘zbekcha</a></li><li><a lang=\"uk\" href=\"/locale?lang=uk\">Українська</a></li></ul><p><a href=\"/languages\">Dil kapsamı / Language coverage</a></p></div></details></div>");})();
;(()=>{const b=document.getElementById('theme');if(!b)return;const k='islamglobal-theme';let saved=null;try{saved=localStorage.getItem(k)}catch{}if(saved==='dark'||saved==='light')document.documentElement.classList.toggle('dark',saved==='dark');const sync=()=>{const on=document.documentElement.classList.contains('dark');b.setAttribute('aria-pressed',String(on));b.textContent=on?(b.dataset.light||'Açık tema'):(b.dataset.dark||'Koyu tema')};sync();b.onclick=()=>{document.documentElement.classList.toggle('dark');sync();try{localStorage.setItem(k,document.documentElement.classList.contains('dark')?'dark':'light')}catch{}}})();
;(()=>{const a=document.getElementById('audio');if(!a)return;const status=document.createElement('p');status.id='audio-progress-evidence';status.setAttribute('aria-live','off');status.setAttribute('aria-label',document.getElementById('audio-msg')?.dataset?.timeLabel||'Ses kaydı oynatma süresi');status.dir='ltr';a.insertAdjacentElement('afterend',status);const format=n=>Number.isFinite(n)?Math.max(0,n).toFixed(1):'—';const sync=()=>{const a=document.getElementById('audio');if(!a)return;status.textContent=(document.getElementById('audio-msg')?.dataset?.time||'Süre / Time')+': '+format(a.currentTime)+' / '+format(a.duration)+' s';status.dataset.currentTime=String(a.currentTime);status.dataset.readyState=String(a.readyState);status.dataset.paused=String(a.paused)};for(const event of ['timeupdate','durationchange','loadedmetadata','playing','pause','ended','emptied','error','seeked']){a.addEventListener(event,sync);a.igAlternate?.addEventListener(event,sync)}sync()})();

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
