'use strict';
(function(root){
 const labels=Object.freeze({fajr:['Sabah namazı','Fajr prayer'],dhuhr:['Öğle namazı','Dhuhr prayer'],asr:['İkindi namazı','Asr prayer'],maghrib:['Akşam namazı','Maghrib prayer'],isha:['Yatsı namazı','Isha prayer'],quran:['Kur’an okuma','Quran reading'],dua:['Dua','Supplication'],dhikr:['Zikir','Remembrance']});
 const limit=150, day=86400000;
 const utc=t=>new Date(t).toISOString().replace(/[-:]/g,'').replace(/\.\d{3}Z$/,'Z');
 function parseTime(value){
  const m=/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})(Z|[+-]\d{2}:\d{2})$/.exec(value);
  if(!m)throw Error('Tarih, saat ve UTC farkı zorunlu.');
  const [y,mo,d,h,min]=m.slice(1,6).map(Number), zone=m[6];
  if(y<2020||y>2099||h>23||min>59)throw Error('Geçersiz tarih veya saat.');
  const wall=Date.UTC(y,mo-1,d,h,min), check=new Date(wall);
  if(check.getUTCFullYear()!==y||check.getUTCMonth()!==mo-1||check.getUTCDate()!==d)throw Error('Takvim tarihi geçersiz.');
  let offset=0;
  if(zone!=='Z'){const hours=+zone.slice(1,3),minutes=+zone.slice(4,6);if(hours>14||minutes>59||(hours===14&&minutes)||zone==='-00:00')throw Error('UTC farkı geçersiz.');offset=(hours*60+minutes)*(zone[0]==='-'?-1:1)}
  return wall-offset*60000;
 }
 function parse(text,now=Date.now()){
  if(typeof text!=='string'||text.length>25000||!Number.isFinite(now))throw Error('Girdi geçersiz.');
  const lines=text.split(/\r?\n/).map(s=>s.trim()).filter(Boolean);
  if(lines.length<1||lines.length>limit)throw Error('1–150 satır girin.');
  const events=[],seen=new Set();
  for(const line of lines){
   const parts=line.split('|').map(s=>s.trim());if(parts.length!==2||!Object.prototype.hasOwnProperty.call(labels,parts[1]))throw Error('Tarih | tür kodu biçimi zorunlu.');
   const [time,kind]=parts,at=parseTime(time);if(at<=now||at>now+90*day)throw Error('Yalnız önümüzdeki 90 gün.');
   const id=kind+'-'+utc(at);if(seen.has(id))throw Error('Tekrarlanan hatırlatma.');
   seen.add(id);events.push({id,kind,at,time});
  }
  return events.sort((a,b)=>a.at-b.at||a.kind.localeCompare(b.kind));
 }
 function opaqueUid(){
  if(!root.crypto || typeof root.crypto.getRandomValues!=='function')throw Error('Güvenli benzersiz kimlik üretilemiyor.');
  const bytes=root.crypto.getRandomValues(new Uint8Array(16));
  return Array.from(bytes,b=>b.toString(16).padStart(2,'0')).join('')+'@islamglobal.pages.dev';
 }
 function calendar(text,{confirmed=false,privateLabel=true,language='tr',now=Date.now()}={}){
  if(confirmed!==true)throw Error('Kullanıcı onayı zorunlu.');
  if(!['tr','en'].includes(language)||typeof privateLabel!=='boolean')throw Error('Dil veya görünürlük geçersiz.');
  const entries=parse(text,now),tr=language==='tr',str=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//ISLAMGLOBAL//Opt-in reminders review//EN','CALSCALE:GREGORIAN','METHOD:PUBLISH'];
  for(const e of entries){
   const title=privateLabel?(tr?'ISLAMGLOBAL hatırlatma':'ISLAMGLOBAL reminder'):'ISLAMGLOBAL · '+labels[e.kind][tr?0:1];
   str.push('BEGIN:VEVENT','UID:'+opaqueUid(),'DTSTAMP:'+utc(now),'DTSTART:'+utc(e.at),'DTEND:'+utc(e.at+60000),'SUMMARY:'+title,'CLASS:PRIVATE','TRANSP:TRANSPARENT','BEGIN:VALARM','ACTION:DISPLAY','TRIGGER:PT0M','DESCRIPTION:'+title,'END:VALARM','END:VEVENT');
  }
  str.push('END:VCALENDAR');return str.join('\r\n')+'\r\n';
 }
 root.IGWatchReminder=Object.freeze({labels,parseTime,parse,calendar});
 if(!root.document)return;
 const $=id=>document.getElementById(id);const form=$('reminder-form'),input=$('times'),info=$('reminder-status');
 form.addEventListener('submit',e=>{e.preventDefault();try{
  const data=calendar(input.value,{confirmed:$('confirm-times').checked,privateLabel:$('private-label').checked,language:$('language').value});
  const count=parse(input.value).length;const url=URL.createObjectURL(new Blob([data],{type:'text/calendar;charset=utf-8'}));const a=document.createElement('a');a.href=url;a.download='ISLAMGLOBAL-hatirlatmalar.ics';document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(url),1000);info.textContent=count+' hatırlatma dosyada. Telefon takvimine kendiniz ekleyin ve saat bildirimini sınayın. Yeniden içe aktarmadan önce eski kayıtları silin; cihazda teslim henüz doğrulanmadı.';
 }catch(err){info.textContent=err.message}});
 input.addEventListener('input',()=>{$('confirm-times').checked=false;info.textContent='Saatler değişti; yeniden kontrol edin.'});
})(globalThis);
