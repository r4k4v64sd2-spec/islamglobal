(()=> {
 const input=document.getElementById('research-search'),status=document.getElementById('research-count');
 if(!input||!status)return;
 const normalize=s=>s.toLocaleLowerCase('tr').normalize('NFKD').replace(/\p{M}/gu,'').replace(/ı/g,'i').replace(/[أإآ]/g,'ا').trim();
 const groups=[...document.querySelectorAll('[data-research-group]')].map(el=>({el,rows:[...el.querySelectorAll('[data-research-item]')].map(row=>({row,key:normalize(row.textContent)}))}));
 const total=groups.reduce((sum,g)=>sum+g.rows.length,0);
 function render(){
  const terms=normalize(input.value).split(/\s+/).filter(Boolean);let count=0;
  for(const g of groups){let groupCount=0;for(const {row,key} of g.rows){const match=terms.every(t=>key.includes(t));row.hidden=!match;if(match)groupCount++;}
   g.el.hidden=groupCount===0&&terms.length>0;count+=groupCount;}
  status.textContent=count+' / '+total+' konu veya kaynak kaydı'+(count===0?' — Eşleşme bulunamadı.':'');
 }
 input.addEventListener('input',render);input.disabled=false;render();
})();