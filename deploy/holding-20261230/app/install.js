'use strict';
(()=>{const button=document.getElementById('install-button'),state=document.getElementById('install-state');let installPrompt=null;
window.addEventListener('beforeinstallprompt',e=>{e.preventDefault();installPrompt=e;button.hidden=false;state.textContent='Tarayıcı kurulum seçeneği sunuyor; karar sizin.'});
button.addEventListener('click',async()=>{if(!installPrompt)return;const prompt=installPrompt;installPrompt=null;button.hidden=true;try{await prompt.prompt();const result=await prompt.userChoice;state.textContent=result.outcome==='accepted'?'Kurulum tarayıcı tarafından kabul edildi.':'Kurulum iptal edildi.'}catch{state.textContent='Kurulum başarısız; tarayıcı menüsünden tekrar deneyin.'}});
window.addEventListener('appinstalled',()=>{button.hidden=true;state.textContent='Tarayıcı web uygulamasının kurulduğunu bildirdi.'});
if('serviceWorker' in navigator&&location.protocol==='https:'){navigator.serviceWorker.register('./sw.js',{scope:'./'}).then(()=>navigator.serviceWorker.ready).then(()=>{if(!installPrompt)state.textContent='Çevrimdışı hazırlık ekranı tarayıcıda kaydedildi. Kurulum cihaz desteğine bağlıdır.'}).catch(()=>{state.textContent='Çevrimdışı hazırlık kaydı başarısız; ZIP kullanabilirsiniz.'})}
})();
