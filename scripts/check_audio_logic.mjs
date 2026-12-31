import assert from 'node:assert/strict';
import fs from 'node:fs';
const js=fs.readFileSync('site/academy.js','utf8');
const vals={edition:{value:'english_rwwad',options:[{value:'english_rwwad'},{value:'french_rashid'}]},surah:{value:'1',max:114},ayah:{value:'1',max:7},'audio-msg':{textContent:''},'audio-source':{},play:{},next:{}};
let src='',writes=0,plays=0,pauses=0;const pending=[],events={};
vals.audio={get src(){return src},set src(v){src=v;writes++},getAttribute(k){return k==='src'?src:null},removeAttribute(){src=''},pause(){pauses++},load(){},play(){plays++;return new Promise((resolve,reject)=>pending.push({resolve,reject}))},get currentSrc(){return src},paused:false,ended:false,error:null,addEventListener(n,fn){events[n]=fn}};
const doc={getElementById:id=>vals[id]??null,querySelectorAll:()=>[]};
new Function('document',js.slice(0,js.indexOf('\n;(()=>')))(doc);
assert.ok(src.endsWith('/english_rwwad/001001.mp3'));
vals.play.onclick();assert.ok(writes===1&&plays===1);
vals.next.onclick();assert.ok(src.endsWith('/001002.mp3')&&plays===2&&writes===2);
pending[0].reject(Error('old request'));await Promise.resolve();await Promise.resolve();assert.equal(vals['audio-msg'].textContent,'Ses kaydı yükleniyor…');
pending[1].resolve();vals.ayah.value='8';vals.ayah.onchange();assert.ok(src===''&&vals['audio-msg'].textContent.includes('Geçerli sûre'));
vals.surah.value='1';vals.ayah.value='7';vals.next.onclick();assert.ok(vals.surah.value==2&&vals.ayah.value===1&&src.endsWith('/002001.mp3'));
vals.edition.value='../unknown';vals.edition.onchange();assert.ok(src===''&&vals['audio-msg'].textContent.includes('meal dili'));
vals.edition.value='french_rashid';vals.surah.value='114';vals.ayah.value='6';vals.edition.onchange();const before=plays;vals.next.onclick();assert.ok(plays===before&&src.endsWith('/french_rashid/114006.mp3'));
console.log('8 audio logic checks passed (simulated media element, not live playback).');


for(const [code,edition,prefix,invalid] of [['fr','french_rashid','Traduction audio','Saisissez'],['pt','portuguese_nasr','Tradução em áudio','Introduza'],['fa','persian_ih','ترجمه صوتی','شماره'],['nl','dutch_center','Audiovertaling','Voer'],["vi","vietnamese_rwwad","Bản dịch âm thanh","Nhập số chương và câu hợp lệ."],["so","somali_yacob","Tarjumaad cod ah","Geli lambarka suuradda iyo aayadda oo sax ah."],["fil","tagalog_rwwad","Audio ng salin","Maglagay ng wastong numero ng surah at talata."],["ta","tamil_omar_brief","ஒலி மொழிபெயர்ப்பு","சரியான சூரா மற்றும் வசன எண்ணை உள்ளிடவும்."],["de","english_rwwad","Audioübersetzung","Geben Sie eine gültige Suren- und Versnummer ein."],["ru","english_rwwad","Аудиоперевод","Введите действительные номера суры и аята."],["id","english_rwwad","Audio terjemahan","Masukkan nomor surah dan ayat yang valid."],["ms","english_rwwad","Audio terjemahan","Masukkan nombor surah dan ayat yang sah."],["ur","english_rwwad","صوتی ترجمہ","درست سورت اور آیت کا نمبر درج کریں۔"],["hi","english_rwwad","ऑडियो अनुवाद","सूरा और आयत की मान्य संख्या दर्ज करें।"],["bn","english_rwwad","অডিও অনুবাদ","সূরা ও আয়াতের বৈধ নম্বর লিখুন।"],["zh-Hans","chinese_suliman","译文音频","请输入有效的章号和节号。"],["zh-Hant","chinese_suliman","譯文音訊","請輸入有效的章號與節號。"],["ja","english_rwwad","翻訳音声","有効な章番号と節番号を入力してください。"],["ko","english_rwwad","번역 음성","유효한 수라 번호와 절 번호를 입력하세요."],["en","english_rwwad","Audio translation","Enter a valid surah and verse number."],["es","english_rwwad","Traducción en audio","Introduzca números válidos de sura y versículo."],["ar","english_rwwad","ترجمة صوتية","أدخل رقم سورة وآية صحيحين."],["it","english_rwwad","Traduzione audio","Inserisci numeri validi di sura e versetto."],["pl","english_rwwad","Tłumaczenie audio","Wprowadź prawidłowy numer sury i wersetu."],["uk","english_rwwad","Аудіопереклад","Введіть дійсні номери сури й аята."],["sw","english_rwwad","Tafsiri ya sauti","Weka nambari halali za sura na aya."],["th","english_rwwad","เสียงคำแปล","กรุณากรอกหมายเลขซูเราะฮ์และอายะฮ์ที่ถูกต้อง"],["te","english_rwwad","ధ్వని అనువాదం","చెల్లుబాటు అయ్యే సూరా మరియు ఆయత్ సంఖ్యను నమోదు చేయండి."],["pa","english_rwwad","ਆਡੀਓ ਅਨੁਵਾਦ","ਸੂਰਾ ਅਤੇ ਆਇਤ ਦਾ ਸਹੀ ਨੰਬਰ ਦਰਜ ਕਰੋ।"],["ha","english_rwwad","Fassarar sauti","Shigar da ingantattun lambobin sura da aya."],["am","english_rwwad","የድምፅ ትርጉም","ትክክለኛ የሱራ እና የአንቀጽ ቁጥር ያስገቡ።"],["uz","english_rwwad","Audio tarjima","Sura va oyatning to‘g‘ri raqamini kiriting."]]){
 const page=fs.readFileSync('site/dinle-'+code+'.html','utf8');
 assert.ok(page.includes('<html lang="'+code+'" dir="'+(['fa','ur','ar'].includes(code)?'rtl':'ltr')+'">')&&page.includes('noindex,follow'));
 const optionKeys=[...page.matchAll(/<option value="([^"]+)"/g)].map(m=>m[1]);
 assert.equal(optionKeys.length,13);assert.equal(new Set(optionKeys).size,13);
 for(const key of ["chinese_suliman","assamese_rafeeq"]){assert(optionKeys.includes(key));assert(page.includes(`<a class="card" href="https://d.quranenc.com/data/audio/${key}/index.html">`));}
 assert.ok(page.includes('value="'+edition+'" selected'));
 assert.ok(page.includes('data-prefix="'+prefix+'"')&&page.includes('data-invalid="'+invalid));
 assert.ok(fs.readFileSync('site/kuran-'+code+'.html','utf8').includes('href="/dinle-'+code+'"'));
 assert.ok(fs.readFileSync('site/locale.js','utf8').includes(code+":'/dinle-"+code+"'")||fs.readFileSync("site/locale.js","utf8").includes("'"+code+"':'/dinle-"+code+"'"));
 vals['audio-msg'].dataset={prefix,invalid:invalid+' test'};
 vals.edition.options.push({value:edition});
 vals.edition.value=edition;vals.surah.value='1';vals.ayah.value='1';vals.edition.onchange();
 assert.ok(src.endsWith('/'+edition+'/001001.mp3'));assert.ok(vals['audio-msg'].textContent.startsWith(prefix));
 vals.ayah.value='8';vals.ayah.onchange();assert.equal(vals['audio-msg'].textContent,invalid+' test');
}
console.log('Thirty-two localized listening routes and localized audio logic regression passed (simulated audio, not playback).');

// Even a malformed option injected into the DOM cannot become an audio URL.
for(const value of ['../unknown','english_rwwad/../../other','evil','english_rwwad?x=1']){
 vals.edition.options.push({value});vals.edition.value=value;vals.surah.value='1';vals.ayah.value='1';vals.edition.onchange();assert.equal(src,'');
}
console.log('4 unexpected audio-edition fixtures rejected.');
for(const edition of ['chinese_suliman','assamese_rafeeq']){
 vals.edition.options.push({value:edition});vals.edition.value=edition;vals.surah.value='114';vals.ayah.value='6';vals.edition.onchange();
 assert.ok(src.endsWith('/'+edition+'/114006.mp3'));
}
console.log('Two new QuranEnc documented editions accepted; original 11 preserved.');


 // Editing a verse cancels the current source before blur, including pending promises.
 vals.edition.value='english_rwwad';vals.surah.value='1';vals.ayah.value='1';vals.edition.onchange();
 vals.play.onclick();const oldPlay=pending.at(-1),oldPauses=pauses;
 vals.ayah.value='2';vals.ayah.oninput();assert.equal(src,'');assert.ok(pauses>oldPauses);
 const editMessage=vals['audio-msg'].textContent;
 events.playing();events.ended();vals.audio.onerror();oldPlay.reject(Error('stale'));
 await Promise.resolve();await Promise.resolve();assert.equal(vals['audio-msg'].textContent,editMessage);
 vals.ayah.onchange();assert.ok(src.endsWith('/001002.mp3'));
 vals.audio.paused=false;events.playing();assert.ok(vals['audio-msg'].textContent.includes('1:2'));
 vals.audio.error={code:4};vals.audio.onerror();assert.ok(vals['audio-msg'].textContent.includes('açılamadı'));
 console.log('Audio edit cancellation and stale media event regressions passed.');

// Exercise the Turkish transport, including live feedback, without a network.
{
 const listeners={},network={},nav={onLine:true};
 const node=textContent=>({textContent,setAttribute(key,value){this[key]=value}});
 for(const filename of fs.readdirSync('site').filter(x=>/^dinle(?:-[\w-]+)?\.html$/.test(x))){
  const tag=fs.readFileSync('site/'+filename,'utf8').match(/<audio\b[^>]*>/)[0];
  assert(tag.includes('data-load="manual"')&&!/\ssrc\s*=/.test(tag),filename);
 }
 const audio={...node(''),dataset:{},'data-load':'manual',src:'',paused:true,ended:false,error:null,currentTime:0,readyState:0,
  get currentSrc(){return this.src},getAttribute(k){return this[k]},removeAttribute(k){this[k]=''},
  addEventListener(event,fn){(listeners[event]??=[]).push(fn)},
  emit(event){for(const fn of listeners[event]??[])fn()},
  play(){this.paused=false;this.emit('play');return Promise.resolve()},
  pause(){this.paused=true;this.emit('pause')},load(){this.currentTime=0;this.emit('emptied')}};
 const controls={audio,play:node('Dinle'),next:node('Sonraki ayet'),'audio-msg':node(''),'audio-source':{},
  edition:{value:'english_rwwad',options:[{value:'english_rwwad'}]},
  surah:{value:'1',max:114},ayah:{value:'7',max:7}};
 const localDocument={documentElement:{lang:'tr'},getElementById:id=>controls[id]??null,querySelectorAll:()=>[]};
 const localWindow={addEventListener(name,fn){network[name]=fn}};
 new Function('document','window','navigator',js.slice(0,js.indexOf('\n;(()=>')))(localDocument,localWindow,nav);
 const {play,next}=controls, status=controls['audio-msg'];
 assert.equal(status.role,'status');assert.equal(status['aria-atomic'],'true');
 assert(!audio.src);assert(audio.dataset.selectedSrc.endsWith('/001007.mp3'));assert.equal(play['aria-controls'],'audio');assert.equal(next.textContent,'Sonraki sûre');
 play.onclick();audio.emit('waiting');assert.match(status.textContent,/yavaşsa/);
 audio.readyState=4;audio.currentTime=1.2;audio.emit('playing');assert.equal(play.textContent,'Duraklat');
 play.onclick();assert(audio.paused);assert.equal(play.textContent,'Devam et');
 play.onclick();assert(!audio.paused);assert.equal(audio.currentTime,1.2);
 audio.readyState=0;nav.onLine=false;network.offline();assert.match(status.textContent,/Çevrimdışı/);
 next.onclick();assert(!audio.src);assert(audio.dataset.selectedSrc.endsWith('/002001.mp3'));assert(audio.paused);
 nav.onLine=true;network.online();assert(audio.paused);assert.match(status.textContent,/Bağlantı geldi/);
 controls.surah.value=114;controls.surah.onchange();controls.ayah.value=6;controls.ayah.onchange();
 assert(next.disabled);assert(!audio.src);play.onclick();const end=audio.src;assert(end.endsWith('/114006.mp3'));next.onclick();assert.equal(audio.src,end);
 console.log('Turkish controls, slow response, pause/resume, offline boundary and final verse passed with simulated media.');
}

// Fail closed: the 13 verified edition IDs must never construct a DSP graph.
assert(!/createMediaElementSource|createPanner|AudioContext|igAlternate/.test(js));
for(const file of fs.readdirSync('site').filter(x=>/^dinle(?:-[\w-]+)?\.html$/.test(x))){
 const source=fs.readFileSync('site/'+file,'utf8');
 const audio=source.match(/<audio\b[^>]*>/)[0];
 assert(!/\s(?:src|crossorigin)\s*=/.test(audio),file);
 assert(!/id=["']ig-(?:space|bearing|center)["']/.test(source),file);
}
console.log('Original-audio policy check: 33 routes, no source before play and no DSP graph.');

// Simulate manual playback with an available but forbidden DSP API; every edition must use the same native media element.
{
 const editions=['english_rwwad','french_rashid','portuguese_nasr','persian_ih','dutch_center','sinhalese_mahir','vietnamese_rwwad','somali_yacob','tagalog_rwwad','azeri_musayev','tamil_omar_brief','chinese_suliman','assamese_rafeeq'];
 let graphAttempts=0,clones=0,plays=0;
 const plain=()=>({textContent:'',setAttribute(k,v){this[k]=v}});
 const a={...plain(),src:'',dataset:{},parentElement:{},paused:true,ended:false,error:null,readyState:4,currentTime:0,volume:1,playbackRate:1,
  cloneNode(){clones++;throw Error('No cloning of original media allowed')},
  get currentSrc(){return this.src},getAttribute(k){return k==='data-load'?'manual':this[k]||null},removeAttribute(k){this[k]=''},
  addEventListener(){},load(){},pause(){this.paused=true},play(){this.paused=false;plays++;return Promise.resolve()}};
 const controls={audio:a,edition:{value:editions[0],options:editions.map(value=>({value}))},surah:{value:'1'},ayah:{value:'1'},'audio-msg':plain(),'audio-source':{},play:plain(),next:plain()};
 const d={documentElement:{lang:'en'},getElementById:id=>controls[id]??null,querySelectorAll:()=>[]};
 const w={AudioContext:class {constructor(){graphAttempts++;throw Error('DSP forbidden')}},addEventListener(){}};
 new Function('document','window','navigator',js.slice(0,js.indexOf('\n;(()=>')))(d,w,{onLine:true});
 for(const edition of editions){controls.edition.value=edition;controls.edition.onchange();assert.equal(a.src,'');assert(a.dataset.selectedSrc.endsWith('/'+edition+'/001001.mp3'));controls.play.onclick();assert(a.src.endsWith('/'+edition+'/001001.mp3'));assert.equal(controls.audio,a);assert.equal(a.volume,1);assert.equal(a.playbackRate,1);assert.equal(a.crossOrigin,undefined);}
 assert.equal(plays,13);assert.equal(graphAttempts,0);assert.equal(clones,0);
 console.log('13/13 editions: native manual playback, no clone, no DSP, no cross-origin override (simulated).');
}
