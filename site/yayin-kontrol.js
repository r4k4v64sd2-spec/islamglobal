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
 // Request only three fixed, read-only mainnet methods. No file information enters the body.
 const body=JSON.stringify(['eth_chainId','eth_getTransactionReceipt','eth_blockNumber'].map((method,i)=>({
   jsonrpc:'2.0',method,params:i===1?[tx]:[],id:i+1
 })));
 function review(rows) {
  if(!Array.isArray(rows)||rows.length!==3)return null;
  const m=new Map();
  for(const row of rows){
   if(row?.jsonrpc!=='2.0'||![1,2,3].includes(row.id)||m.has(row.id)||row.error)return null;
   m.set(row.id,row.result);
  }
  const receipt=m.get(2),tip=m.get(3);
  const block=v=>typeof v==='string'&&/^0x[1-9a-f][0-9a-f]{0,11}$/i.test(v);
  if(m.get(1)!=='0x1'||receipt?.status!=='0x1'||typeof receipt.transactionHash!=='string'||
   receipt.transactionHash.toLowerCase()!==tx||typeof receipt.to!=='string'||receipt.to.toLowerCase()!==address||
   !/^0x[0-9a-f]{64}$/i.test(receipt.blockHash)||!block(receipt.blockNumber)||!block(tip))return null;
  const height=Number(receipt.blockNumber),confirmations=Number(tip)-height+1;
  return confirmations>=12?{height,confirmations}:null;
 }
 function showRecord(rows,local){
  const v=review(rows);
  if(!v)return say('result','Ağ, işlem, sözleşme, sonuç veya onay sayısı doğrulanamadı.','bad');
  say('result',(local?'Seçilen yanıt örnek işlemle eşleşti. Dosyanın kaynağını ayrıca doğrula.':'PublicNode yanıtı örnek işlemle eşleşti.')+' Blok '+v.height+' · '+v.confirmations+' onay. Bu işlem ISLAMGLOBAL’a ait değildir.',local?'local':'ok');
 }
 const input=$('receipt-file');
 let run=0;
 input.onchange=async()=>{
  const f=input.files[0],k=++run;
  if(!f)return say('result','Yanıt seçilmedi.');
  if(!f.size||f.size>1048576)return say('result','Yanıt dosyası 1 MiB sınırı içinde olmalı.','bad');
  try{
   const data=JSON.parse(await f.text());
   if(run===k)showRecord(data,true);
  }catch{if(run===k)say('result','Geçerli bir JSON yanıtı seç.','bad')}
 };
 $('receipt-code').textContent=body;
 button.onclick=async()=>{
  if(button.disabled)return;
  const k=++run;
  button.disabled=true;input.disabled=true;input.value='';
  say('result','Örnek işlem okunuyor…');
  const ctrl=new AbortController(),timer=setTimeout(()=>ctrl.abort(),9500);
  try{
   const r=await fetch('https://ethereum-rpc.publicnode.com/',{method:'POST',headers:{'Content-Type':'application/json'},body,credentials:'omit',referrerPolicy:'no-referrer',redirect:'error',cache:'no-store',signal:ctrl.signal});
   if(!r.ok||!r.headers.get('content-type')?.toLowerCase().includes('application/json'))throw Error();
   const data=await r.json();if(run===k)showRecord(data,false);
  }catch{
   if(k===run)say('result','Ağ yanıtı alınamadı. Etherscan bağlantısını açabilir veya kayıtlı yanıtı cihazında karşılaştırabilirsin.','bad');
  }finally{clearTimeout(timer);button.disabled=false;input.disabled=false}
 };
})();
