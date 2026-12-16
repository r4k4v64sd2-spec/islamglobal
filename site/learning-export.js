(()=>{
  const button=document.getElementById('learning-export'),status=document.getElementById('learning-export-status');
  if(!button||!status)return;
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
    return {format:'islamglobal-local-learning-v1',readingDays:days,librarySources:sources};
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
  button.hidden=false;
})();
