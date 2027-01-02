(()=>{
  const button=document.getElementById('learning-export'),status=document.getElementById('learning-export-status');
  if(!button||!status)return;
  const goalKey='islamglobal-learning-goal-v1';
  const goalValues=new Set([5,10,15,20,30,45,60]);
  function readGoal(storage){
    const raw=storage.getItem(goalKey);
    if(raw===null)return null;
    const value=JSON.parse(raw);
    if(!goalValues.has(value))throw Error('Invalid local goal');
    return value;
  }
  function snapshot(storage){
    const read=(key,valid)=>{
      const raw=storage.getItem(key);
      if(raw===null)return [];
      const data=JSON.parse(raw);
      if(!Array.isArray(data)||!data.every(valid))throw Error('Invalid local record');
      return [...new Set(data)];
    };
    const days=read('islamglobal-quran365-v1',x=>Number.isInteger(x)&&x>=1&&x<=365).sort((a,b)=>a-b);
    const sources=read('islamglobal-library-saved-v1',x=>typeof x==='string');
    const data={format:'islamglobal-local-learning-v1',readingDays:days,librarySources:sources};
    const goal=readGoal(storage);
    if(goal!==null)data.dailyGoalMinutes=goal;
    const journalRaw=storage.getItem('islamglobal-book-journal-v1');
    if(journalRaw!==null){
      if(!globalThis.IGReaderJournal)throw Error('Book journal unavailable');
      data.bookJournal=globalThis.IGReaderJournal.snapshot(storage);
    }
    return data;
  }
  button.addEventListener('click',()=>{
    let url,anchor;
    try{
      const data=snapshot(localStorage);
      const blob=new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json'});
      url=URL.createObjectURL(blob);
      anchor=document.createElement('a');
      anchor.href=url;
      anchor.download='islamglobal-learning.json';
      document.body.append(anchor);
      anchor.click();
      status.textContent='İndirme isteği oluşturuldu. Dosyanızı cihazınızda kontrol edin.';
    }catch{
      status.textContent='Veriler okunamadı veya indirilemedi. Mevcut kayıtlar değiştirilmedi.';
    }finally{
      if(anchor)anchor.remove();
      if(url)setTimeout(()=>URL.revokeObjectURL(url),1000);
    }
  });
  const controls=document.getElementById('learning-goal-controls'),select=document.getElementById('learning-goal'),save=document.getElementById('learning-goal-save'),clear=document.getElementById('learning-goal-clear'),goalStatus=document.getElementById('learning-goal-status');
  if(controls&&select&&save&&clear&&goalStatus){
    function renderGoal(){
      try{
        const goal=readGoal(localStorage);
        select.value=goal===null?'':String(goal);
        goalStatus.textContent=goal===null?'Henüz hedef belirlenmedi.':'Bu cihazdaki hedef: '+goal+' dakika/gün.';
      }catch{
        select.value='';
        goalStatus.textContent='Hedef okunamadı. Mevcut kayıt korunuyor; isterseniz yeni hedef seçin veya açıkça silin.';
      }
    }
    save.addEventListener('click',()=>{
      const value=Number(select.value);
      if(!goalValues.has(value)){goalStatus.textContent='Geçerli bir hedef seçin.';return}
      try{
        localStorage.setItem(goalKey,JSON.stringify(value));
        renderGoal();
      }catch{goalStatus.textContent='Hedef kaydedilemedi.'}
    });
    clear.addEventListener('click',()=>{
      try{localStorage.removeItem(goalKey);renderGoal()}catch{goalStatus.textContent='Hedef silinemedi.'}
    });
    window.addEventListener('storage',e=>{if(e.key===null||e.key===goalKey)renderGoal()});
    // A normal pageshow can fire after a learner has already picked a value.
    // Only a document restored from the back/forward cache needs a fresh snapshot.
    window.addEventListener('pageshow',event=>{if(event.persisted)renderGoal()});
    renderGoal();
    controls.hidden=false;
  }
  const erase=document.getElementById('learning-erase'),eraseStatus=document.getElementById('learning-erase-status');
  if(erase&&eraseStatus){
    const keys=['islamglobal-quran365-v1','islamglobal-library-saved-v1','islamglobal-book-journal-v1',goalKey];
    erase.addEventListener('click',()=>{
      if(!window.confirm('Bu cihazdaki okuma işaretleri, kütüphane listesi, kitap defteri ve günlük hedef silinsin mi? Bu işlem geri alınamaz.')){
        eraseStatus.textContent='İşlem iptal edildi; kayıtlar değiştirilmedi.';return;
      }
      let failures=0;
      for(const key of keys){
        try{
          localStorage.removeItem(key);
          if(localStorage.getItem(key)!==null)failures++;
        }catch{failures++}
      }
      if(controls&&select&&goalStatus){
        try{
          const goal=readGoal(localStorage);
          select.value=goal===null?'':String(goal);
          goalStatus.textContent=goal===null?'Henüz hedef belirlenmedi.':'Bu cihazdaki hedef: '+goal+' dakika/gün.';
        }catch{goalStatus.textContent='Hedef durumu doğrulanamadı.'}
      }
      eraseStatus.textContent=failures?'Bazı kayıtların silindiği doğrulanamadı; tüm kayıtlar silinmiş sayılmaz. Tekrar kontrol edin.':'Bu tarayıcıdaki üç öğrenme kaydı temizlendi. Diğer cihazlar, indirilen dosyalar ve diğer site tercihleri etkilenmedi.';
    });
    erase.hidden=false;
  }
  button.hidden=false;
})();
