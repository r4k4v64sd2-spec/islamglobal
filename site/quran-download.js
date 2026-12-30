'use strict';
const input=document.getElementById('qdc-search'), status=document.getElementById('qdc-status'), rows=[...document.querySelectorAll('.language')], count=document.getElementById('qdc-count'), empty=document.getElementById('qdc-empty');
const normalize=s=>s.toLocaleLowerCase('tr').normalize('NFKD').replace(/\p{M}/gu,'').replace(/ı/g,'i');
function filter(){const q=normalize(input.value.trim());let n=0;for(const row of rows){const match=normalize(row.dataset.search).includes(q)&&(status.value==='all'||status.value===(row.dataset.archiveState??row.dataset.ready));row.hidden=!match;if(match)n++;}count.textContent=n+' / '+rows.length+' '+(count.dataset.unit||'dil');empty.hidden=n!==0;}
input.addEventListener('input',filter);status.addEventListener('change',filter);
document.getElementById('qdc-reset').addEventListener('click',()=>{input.value='';status.value='all';filter();input.focus();});
