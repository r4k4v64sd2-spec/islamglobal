'use strict';
const $=id=>document.getElementById(id);
const regions=[["Frontal lobe","Frontal lob","Planning, voluntary movement and aspects of language.","Planlama, istemli hareket ve dilin bazı işlevleri."],["Parietal lobe","Parietal lob","Integrates body sensation and spatial information.","Beden duyularını ve mekânsal bilgileri bütünleştirir."],["Temporal lobe","Temporal lob","Hearing, language and memory networks.","İşitme, dil ve bellek ağlarında görev alır."],["Occipital lobe","Oksipital lob","Visual processing.","Görsel bilginin işlenmesinde görev alır."],["Cerebellum","Beyincik","Movement coordination, timing and learning.","Hareket koordinasyonu, zamanlama ve öğrenmeye katkı sağlar."],["Brainstem","Beyin sapı","Connects the brain and spinal cord; regulates vital functions.","Beyin ile omuriliği bağlar; yaşamsal işlevlerin düzenlenmesine katılır."],["Hippocampus","Hipokampus","Important for forming new declarative memories.","Yeni bildirimsel anıların oluşumunda önemlidir."],["Amygdala","Amigdala","Participates in emotional learning and salience.","Duygusal öğrenme ve önem atfetmede görev alır."],["Thalamus","Talamus","Relays and regulates information across brain networks.","Beyin ağları arasında bilginin iletilmesi ve düzenlenmesine katılır."]];
let lang='en';
const tx=(en,tr)=>lang==='tr'?tr:en;
function syncTheme(){const dark=document.documentElement.dataset.theme==='dark';$('theme').setAttribute('aria-label',tx('Dark theme','Koyu tema'));$('theme').setAttribute('aria-pressed',String(dark))}
function syncLanguageChrome(){
 const skip=document.querySelector('.skip');if(skip)skip.textContent=tx('Skip to content','İçeriğe geç');
 const nav=document.querySelector('header nav');if(nav)nav.setAttribute('aria-label',tx('Sections','Bölümler'));
 $('search').placeholder=tx('Brain / nervous system','Beyin / sinir sistemi');
 syncTheme();syncMemoryLabels();memoryStatus();
 $('reaction-status').textContent='';$('share-status').textContent='';
}
function setLanguage(value){lang=value==='tr'?'tr':'en';document.documentElement.lang=lang;$('language').value=lang;document.querySelectorAll('[data-en]').forEach(n=>n.hidden=lang!=='en');document.querySelectorAll('[data-tr]').forEach(n=>n.hidden=lang!=='tr');showRegion(selectedRegion);showQuestion();search();resetReaction();syncLanguageChrome();}
$('language').addEventListener('change',e=>setLanguage(e.target.value));
$('theme').addEventListener('click',()=>{document.documentElement.dataset.theme=document.documentElement.dataset.theme==='dark'?'light':'dark';syncTheme()});
let selectedRegion=0;function showRegion(i){selectedRegion=i;document.querySelectorAll('.region').forEach(b=>b.setAttribute('aria-pressed',String(Number(b.dataset.region)===i)));$('region-output').textContent=regions[i][lang==='tr'?3:2]}
document.querySelectorAll('.region').forEach(b=>b.addEventListener('click',()=>showRegion(Number(b.dataset.region))));
function search(){const q=$('search').value.toLocaleLowerCase(lang).trim();let n=0;document.querySelectorAll('.searchable').forEach(c=>{const ok=c.textContent.toLocaleLowerCase(lang).includes(q);c.hidden=!ok;if(ok)n++});$('search-status').textContent=q?tx(n+' matching cards',n+' eşleşen kart'):''}
$('search').addEventListener('input',search);
let generation=0,opened=[],moves=0,pairs=0,locked=false;
function labelMemoryCard(b){
 const name=tx('Card ','Kart ')+b.dataset.position;
 const label=b.disabled?tx('matched ','eşleşti ')+b.dataset.value:b.dataset.open==='true'?tx('revealed ','açıldı ')+b.dataset.value:tx('closed','kapalı');
 b.setAttribute('aria-label',name+', '+label);
}
function syncMemoryLabels(){$('memory-grid').querySelectorAll('button').forEach(labelMemoryCard)}
function memory(){generation++;opened=[];moves=0;pairs=0;locked=false;const deck=[1,2,3,4,5,6,7,8,1,2,3,4,5,6,7,8];for(let i=deck.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[deck[i],deck[j]]=[deck[j],deck[i]]}$('memory-grid').replaceChildren();for(const [index,value] of deck.entries()){const b=document.createElement('button');b.type='button';b.textContent='?';b.dataset.value=String(value);b.dataset.position=String(index+1);b.dataset.open='false';labelMemoryCard(b);b.addEventListener('click',()=>flip(b));$('memory-grid').append(b)}memoryStatus()}
function memoryStatus(){const summary=tx('Moves: '+moves+' • Pairs: '+pairs+'/8','Hamle: '+moves+' • Çift: '+pairs+'/8');$('memory-status').textContent=summary+(pairs===8?tx(' • Game complete!',' • Oyun tamamlandı!'):'')}
function flip(b){if(locked||b.disabled||opened.includes(b))return;b.textContent=b.dataset.value;b.dataset.open='true';labelMemoryCard(b);opened.push(b);if(opened.length!==2)return;moves++;const [a,c]=opened;
 if(a.dataset.value===c.dataset.value){const moveFocus=document.activeElement===a||document.activeElement===c;a.disabled=c.disabled=true;labelMemoryCard(a);labelMemoryCard(c);pairs++;opened=[];memoryStatus();if(moveFocus){const next=[...$('memory-grid').querySelectorAll('button')].find(x=>!x.disabled);(next||$('memory-start')).focus()}return}
 locked=true;const g=generation;setTimeout(()=>{if(g!==generation)return;for(const x of [a,c]){x.textContent='?';x.dataset.open='false';labelMemoryCard(x)}opened=[];locked=false},650);memoryStatus()}
$('memory-start').addEventListener('click',memory);
let reactionState='idle',reactionTimeout=0,stamp=0;
function resetReaction(){clearTimeout(reactionTimeout);reactionState='idle';$('reaction').dataset.state='idle';$('reaction').textContent=tx('Start','Başla')}
$('reaction').addEventListener('click',()=>{if(reactionState==='idle'){reactionState='waiting';$('reaction').textContent=tx('Wait…','Bekle…');reactionTimeout=setTimeout(()=>{if(reactionState!=='waiting')return;reactionState='ready';$('reaction').dataset.state='ready';$('reaction').textContent=tx('NOW','ŞİMDİ');stamp=performance.now()},1200+Math.random()*2200)}else if(reactionState==='waiting'){resetReaction();$('reaction-status').textContent=tx('Too soon. Try again.','Çok erken. Tekrar deneyin.')}else{const n=Math.round(performance.now()-stamp);resetReaction();$('reaction-status').textContent=n+' ms'}});
let remaining=600,deadline=0,interval=0;
function displayTimer(){const n=Math.max(0,Math.ceil(remaining));$('timer').textContent=Math.floor(n/60)+':'+String(n%60).padStart(2,'0')}
function pause(){if(interval){remaining=Math.max(0,(deadline-performance.now())/1000);clearInterval(interval);interval=0}displayTimer()}
function resetTimer(){pause();remaining=Number($('minutes').value)*60;displayTimer()}
$('minutes').addEventListener('change',resetTimer);$('timer-reset').addEventListener('click',resetTimer);$('timer-start').addEventListener('click',()=>{if(interval){pause();return}if(remaining<=0)resetTimer();deadline=performance.now()+remaining*1000;interval=setInterval(()=>{remaining=Math.max(0,(deadline-performance.now())/1000);displayTimer();if(remaining<=0)pause()},200)});
const quiz=[['Which region is mainly involved in visual processing?','Görsel bilginin işlenmesinde hangi bölge önemlidir?',['Occipital lobe','Brainstem','Cerebellum'],['Oksipital lob','Beyin sapı','Beyincik'],0],['Which is a major inhibitory transmitter?','Temel inhibitör ileticilerden biri hangisidir?',['Glutamate','GABA','Melatonin'],['Glutamat','GABA','Melatonin'],1],['Can a browser game diagnose brain disease?','Tarayıcı oyunu beyin hastalığı tanısı koyabilir mi?',['Yes','No'],['Evet','Hayır'],1],['Which structure helps form new declarative memories?','Yeni bildirimsel anıların oluşumunda hangi yapı önemlidir?',['Brainstem','Hippocampus','Occipital lobe'],['Beyin sapı','Hipokampus','Oksipital lob'],1]];
let qi=0;function showQuestion(){const q=quiz[qi];$('question').textContent=q[lang==='tr'?1:0];$('answers').replaceChildren();$('quiz-status').textContent='';q[lang==='tr'?3:2].forEach((v,i)=>{const b=document.createElement('button');b.type='button';b.textContent=v;b.addEventListener('click',()=>{$('quiz-status').textContent=i===q[4]?tx('Correct','Doğru'):tx('Review the atlas and try again.','Atlası inceleyip yeniden deneyin.')});$('answers').append(b)})}
$('quiz-next').addEventListener('click',()=>{qi=(qi+1)%quiz.length;showQuestion()});
document.addEventListener('visibilitychange',()=>{if(document.hidden){resetReaction();pause()}});
setLanguage('en');memory();
const shareUrl='https://neuropediaglobal.onrender.com/';
$('share-copy').addEventListener('click',async()=>{try{if(!navigator.clipboard)throw Error('clipboard unavailable');await navigator.clipboard.writeText(shareUrl);$('share-status').textContent=tx('Link copied.','Bağlantı kopyalandı.')}catch{$('share-status').textContent=tx('Copy the visible link manually.','Görünen bağlantıyı elle kopyalayın.')}});
$('share-native').addEventListener('click',async()=>{if(!navigator.share){$('share-status').textContent=tx('Use the copy link or social links.','Bağlantıyı kopyalayın veya sosyal bağlantıları kullanın.');return}try{await navigator.share({title:'NeuroPediaGlobal',text:tx('Open neuroscience learning preview','Açık nörobilim eğitim önizlemesi'),url:shareUrl})}catch(e){if(e.name!=='AbortError')$('share-status').textContent=tx('Sharing unavailable.','Paylaşım kullanılamıyor.')}});
