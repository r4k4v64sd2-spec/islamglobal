/* Read-only publication comparison. Never upload, store or parse the reader's file. */
(()=>{
 'use strict';
 const $=id=>document.getElementById(id);
 let version=0;
 const say=(id,text,state='')=>{$(id).textContent=text;$(id).dataset.state=state};
 const hex=data=>Array.from(new Uint8Array(data),n=>n.toString(16).padStart(2,'0')).join('');
 async function readBytes(file){
  try{return await file.arrayBuffer()}
  catch{
   return new Promise((resolve,reject)=>{
    const reader=new FileReader();
    reader.onload=()=>resolve(reader.result);
    reader.onerror=()=>reject(reader.error);
    reader.onabort=()=>reject(new Error('cancelled'));
    reader.readAsArrayBuffer(file);
   });
  }
 }
 const records=Array.from($('ref').options);
 function reset(){
  ++version;
  $('disk').value='';$('actual').textContent='—';
  $('known').textContent=records[$('ref').selectedIndex].value;
  say('verdict','Henüz dosya seçilmedi.');
 }
 $('ref').onchange=reset;
 $('reset').onclick=()=>{reset();$('disk').focus()};
 $('disk').onchange=async()=>{
  const f=$('disk').files[0],n=++version;
  $('actual').textContent='—';
  if(!f)return reset();
  if(!f.size||f.size>8*1024*1024)return say('verdict','Boş veya 8 MiB sınırını aşan dosya karşılaştırılamaz.','bad');
  if(!globalThis.crypto?.subtle)return say('verdict','Bu tarayıcıda güvenli dosya denetimi kullanılamıyor. HTTPS üzerinden açmayı dene.','bad');
  const expected=$('ref').value;
  say('verdict','Özet hesaplanıyor…');
  try{
   const bytes=await readBytes(f);
   if(n!==version)return;
   if(bytes.byteLength!==f.size)throw Error('incomplete');
   const found=hex(await crypto.subtle.digest('SHA-256',bytes));
   if(n!==version)return;
   $('actual').textContent=found;
   if(found===expected)say('verdict','Dosya eşleşti. Bu sürüm inceleme aşamasında.','ok');
   else say('verdict','Dosya eşleşmedi. Seçtiğin kaydı ve dosya sürümünü kontrol et.','bad');
  }catch{if(n===version)say('verdict','Dosya okunamadı. Yeniden seç.','bad')}
 };
 reset();
 const button=$('chain');
 const tx='0xb36fa0868db8541b441448b4dd427f4c4b2be4001e725c433074d7b00f96ad3b';
 const address='0x4d1529cdc58640405048061e42ea87bb42045121';
 button.onclick=async()=>{
  if(button.disabled)return;
  button.disabled=true;
  say('result','Örnek işlem okunuyor…');
  const ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),9500);
  try{
   const r=await fetch('https://eth.blockscout.com/api/v2/transactions/'+tx,{credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',cache:'no-store',signal:ctrl.signal});
   if(!r.ok||!r.headers.get('content-type')?.toLowerCase().includes('application/json'))throw Error();
   const value=await r.json();
   const ok=value?.hash?.toLowerCase()===tx&&value?.to?.hash?.toLowerCase()===address&&value.status==='ok'
      &&Number.isSafeInteger(value.block_number)&&value.block_number>0
      &&Number.isSafeInteger(value.confirmations)&&value.confirmations>=12;
   if(!ok)return say('result','İşlem, hedef sözleşme veya onay sayısı doğrulanamadı.','bad');
   say('result','Blockscout örnek işlemi ve sözleşmeyi eşleştirdi. Blok '+value.block_number+' · '+value.confirmations+' onay. Bu işlem ISLAMGLOBAL’a ait değildir.','ok');
  }catch{
   say('result','Ağ kaydı okunamadı. Dosya karşılaştırması çevrimdışı çalışır. İşlemi yukarıdaki bağlantıdan inceleyebilirsin.','bad');
  }finally{clearTimeout(timer);button.disabled=false}
 };
})();
