(()=> {
const $=id=>document.getElementById(id),q=$('world-query'),type=$('world-type'),list=$('world-results'),status=$('world-status'),prev=$('world-prev'),next=$('world-next');
if(!q||!type||!list||!status||!prev||!next)return;
const norm=s=>String(s).toLowerCase().normalize('NFKD').replace(/\p{M}/gu,'').replace(/ı/g,'i');
const labels={living:'Yaşayan / Living',historical:'Tarihî / Historical',ancient:'Antik / Ancient',extinct:'Nesli tükenmiş / Extinct',constructed:'Yapay / Constructed',special:'Özel kod / Special'};
fetch('/locales/world-catalog.json').then(r=>{if(!r.ok)throw Error('catalog unavailable');return r.json()}).then(d=>{
let page=0;const size=50;const rows=d.rows.map(row=>({row,key:norm([row[0],row[1],row[4]||'',...(d.publishedNavigation[row[0]]||[])].join(' '))}));
function render(){
 const terms=norm(q.value).trim().split(/\s+/).filter(Boolean);
 const hits=rows.filter(x=>(type.value==='all'||x.row[2]===type.value)&&terms.every(t=>x.key.includes(t)));
 const max=Math.max(0,Math.ceil(hits.length/size)-1);page=Math.max(0,Math.min(page,max));list.replaceChildren();list.start=page*size+1;
 for(const {row:r} of hits.slice(page*size,(page+1)*size)){
 const li=document.createElement('li'),b=document.createElement('strong');b.textContent=r[1]+' ('+r[0]+')';li.append(b,document.createTextNode(' — '+labels[r[2]]+' · '+r[3]+' · '));
 const codes=d.publishedNavigation[r[0]]||[];
 if(!codes.length)li.append(document.createTextNode('Çeviri bekliyor / Translation pending'));
 for(const code of codes){const a=document.createElement('a');a.href=code==='tr'?'/':code==='en'?'/en':'/locale?lang='+encodeURIComponent(code);a.textContent=code+' — mevcut rehber / existing guide';li.append(a,document.createTextNode(' '));}
 list.append(li);}
 status.textContent=hits.length+' / '+rows.length+' kod / codes · '+(hits.length?'Sayfa / Page '+(page+1)+' / '+(max+1):'Sonuç yok / No results');
 prev.disabled=page===0;next.disabled=page===max;
}
q.disabled=false;type.disabled=false;q.addEventListener('input',()=>{page=0;render()});type.addEventListener('change',()=>{page=0;render()});prev.addEventListener('click',()=>{page--;render()});next.addEventListener('click',()=>{page++;render()});render();
}).catch(()=>{status.textContent='Katalog yüklenemedi. JSON bağlantısını deneyin. / Catalog unavailable. Try the JSON link.'});
})();