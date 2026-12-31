import {engine} from './core.mjs';
const $=id=>document.getElementById(id);
const data=await fetch('./data.json',{cache:'no-store'}).then(r=>{if(!r.ok)throw Error('Dil listesi yüklenemedi');return r.json();});
const e=engine(data);
const labels={original:'Orijinal metin',draft_phrase:'Sözlük taslağı · uzman onayı bekliyor',pending:'Çeviri bekleniyor · orijinal gösteriliyor',source_pending:'Onaylı kaynak çevirisi gerekiyor · orijinal gösteriliyor'};
for(const id of ['write','read']){
 const sel=$(id);
 for(const l of data.languages){const o=document.createElement('option');o.value=l.id;o.textContent=l.native+' · '+l.name+' ('+l.id+')';sel.append(o);}
 sel.value=id==='write'?'tur':'eng';
}
$('count').textContent=data.languages.length;
$('phrases').textContent=new Set(Object.values(data.phrases).flatMap(Object.keys)).size;
let msg=null;
function render(){
 const box=$('messagebox');box.replaceChildren();
 const p=document.createElement('p');p.dir='auto';
 if(!msg){p.textContent='Henüz deneme mesajı yok.';box.append(p);return;}
 const r=e.read(msg,$('read').value);
 const state=document.createElement('strong');state.textContent=labels[r.mode];box.append(state);
 p.textContent=r.text;p.lang=r.lang;box.append(p);
 if(r.mode==='draft_phrase'){const details=document.createElement('details');const summary=document.createElement('summary');summary.textContent='Orijinal metni göster';const orig=document.createElement('p');orig.textContent=msg.text;orig.dir='auto';orig.lang=msg.source;details.append(summary,orig);box.append(details);}
}
$('send').addEventListener('click',()=>{try{msg=e.create($('message').value,$('write').value,$('kind').value);$('error').textContent='';render();}catch(err){$('error').textContent=err.message;}});
$('read').addEventListener('change',render);
$('clear').addEventListener('click',()=>{msg=null;$('message').value='';$('error').textContent='';render();});
