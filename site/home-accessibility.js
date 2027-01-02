/* Optional home navigation guide. Never read sacred text, user content or remote voices. */
(() => {
  'use strict';
  const lang = document.getElementById('home-voice-lang');
  const start = document.getElementById('home-voice-start');
  const stop = document.getElementById('home-voice-stop');
  const status = document.getElementById('home-voice-status');
  if (!lang || !start || !stop || !status) return;
  const synth = window.speechSynthesis;
  const Utterance = window.SpeechSynthesisUtterance;
  const guide = Object.freeze({
    tr: 'Dil seçmek için dünya dilleri bağlantısını, okumak için okuma menüsünü, öğrenmek için eğitim menüsünü kullanın.',
    en: 'Open the world languages link to choose a language. Use the reading and learning menus to explore the website.'
  });
  const supported = synth && typeof synth.getVoices === 'function' && typeof synth.speak === 'function' && typeof synth.cancel === 'function' && typeof Utterance === 'function';
  const unavailable = 'Bu dil için yerel cihaz sesi yok. Yazılı rehberi kullanın. / No local voice for this language; use the text guide.';
  if (!supported) { status.textContent = unavailable; return; }
  let current = null;
  function findVoice() {
    if (!Object.hasOwn(guide,lang.value)) return null;
    try {
      return synth.getVoices().find(v => v.localService === true &&
        typeof v.lang === 'string' && v.lang.toLowerCase().split(/[-_]/)[0] === lang.value) || null;
    } catch { return null; }
  }
  function ready() {
    if (current) return;
    start.disabled = !findVoice();
    stop.disabled = true;
    status.textContent = start.disabled ? unavailable :
      'Yerel rehber hazır; dinleme isteğe bağlıdır. / Local guide ready; listening is optional.';
  }
  function halt() {
    if (!current) return;
    current = null; // Ignore stale completion callbacks.
    try { synth.cancel(); } catch {}
    ready();
    status.textContent = 'Ses durduruldu. / Guide stopped.';
  }
  lang.disabled = false;
  lang.addEventListener('change', () => { halt(); ready(); });
  if (typeof synth.addEventListener === 'function') synth.addEventListener('voiceschanged',ready);
  stop.addEventListener('click',halt);
  start.addEventListener('click',() => {
    if (current) return;
    const voice = findVoice();
    if (!voice) { ready(); return; }
    const utterance = new Utterance(guide[lang.value]);
    utterance.voice = voice;
    utterance.lang = voice.lang;
    const finish = (failed) => {
      if (current !== utterance) return;
      current = null;
      ready();
      status.textContent = failed ? unavailable : 'Rehber tamamlandı. / Guide finished.';
    };
    utterance.onend = () => finish(false);
    utterance.onerror = () => finish(true);
    current = utterance;
    start.disabled = true;
    stop.disabled = false;
    status.textContent = 'Yerel sesli rehber oynatılıyor. / Local voice guide playing.';
    try { synth.speak(utterance); } catch { finish(true); }
  });
  window.addEventListener('pagehide',halt);
  ready();
})();

/* Appearance preferences are independent from speech; nothing is transmitted. */
(() => {
  'use strict';
  const fields=document.getElementById('home-access-options');
  const status=document.getElementById('home-access-settings-status');
  const remember=document.getElementById('home-access-remember');
  const reset=document.getElementById('home-access-reset');
  const body=document.body;
  const options={large:document.getElementById('home-access-large'),contrast:document.getElementById('home-access-contrast'),reduceMotion:document.getElementById('home-access-motion')};
  if(!fields||!status||!remember||!reset||!body||Object.values(options).some(v=>!v))return;
  const key='islamglobal.home.accessibility.v1';
  let storageAvailable=true;
  const report=(s)=>{status.textContent=s};
  function storage(operation){try{return operation(window.localStorage)}catch{storageAvailable=false;remember.checked=false;remember.disabled=true;report('Bu cihazda kayıt kullanılamıyor; ayarlar bu ziyaret için çalışır. / Device storage unavailable; settings work for this visit.');return null}}
  const saved=storage(s=>s.getItem(key));
  if(saved){
    try{
      const value=JSON.parse(saved);
      if(value&&typeof value==='object'&&!Array.isArray(value)&&Object.keys(value).length===3&&Object.keys(options).every(k=>Object.hasOwn(value,k)&&typeof value[k]==='boolean')){
        remember.checked=true;for(const k of Object.keys(options))options[k].checked=value[k];
      } else storage(s=>s.removeItem(key));
    }catch{storage(s=>s.removeItem(key))}
  }
  function apply(persist=true){
    const current={};
    for(const [k,control] of Object.entries(options)){current[k]=control.checked;body.dataset['ig'+k[0].toUpperCase()+k.slice(1)]=String(control.checked)}
    if(persist&&storageAvailable){
      if(remember.checked)storage(s=>s.setItem(key,JSON.stringify(current)));
      else storage(s=>s.removeItem(key));
    }
    if(storageAvailable)report(remember.checked?'Ayarlar yalnız bu cihazda saklanır. / Settings saved only on this device.':'Ayarlar yalnız bu ziyaret için geçerlidir. / Settings apply only to this visit.');
  }
  fields.disabled=false;
  for(const control of [...Object.values(options),remember])control.addEventListener('change',()=>apply());
  reset.addEventListener('click',()=>{for(const control of Object.values(options))control.checked=false;remember.checked=false;apply();if(storageAvailable)report('Varsayılan görünüm geri getirildi; kayıt silindi. / Default appearance restored; saved settings removed.')});
  apply(false);
})();
