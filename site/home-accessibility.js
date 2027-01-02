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
