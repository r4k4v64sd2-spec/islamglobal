(()=> {
 const list=document.getElementById('library-catalog'),controls=document.getElementById('library-controls'),query=document.getElementById('library-query'),clear=document.getElementById('library-clear'),count=document.getElementById('library-count');
 if(!list||!controls||!query||!clear||!count)return;
 const normalize=s=>s.toLocaleLowerCase('tr').normalize('NFKD').replace(/\p{M}/gu,'').replace(/[ı]/g,'i').replace(/[أإآ]/g,'ا').trim();
 const rows=Array.from(list.querySelectorAll('li'),el=>({el,key:normalize(el.textContent)}));
 function apply(){const terms=normalize(query.value).split(/\s+/).filter(Boolean);let n=0;for(const row of rows){const match=terms.every(term=>row.key.includes(term));row.el.hidden=!match;if(match)n++;}count.textContent=n+' / '+rows.length+' kayıt'+(n===0?' — Eşleşme bulunamadı.':'');}
 query.addEventListener('input',apply);clear.addEventListener('click',()=>{query.value='';apply();query.focus()});apply();controls.hidden=false;
})();
