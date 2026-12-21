'use strict';
(async () => {
  const el=id=>document.getElementById(id);
  const make=(tag,text)=>{const item=document.createElement(tag);item.textContent=text;return item};
  const result=el('found'), query=el('lookup'), mode=el('view'), kind=el('kind'), more=el('more');
  const norm=s=>s.toLocaleLowerCase('tr').normalize('NFKD').replace(/\p{M}/gu,'')
    .replace(/ı/g,'i').replace(/[’'‘]/g,'').replace(/(\d+):(?=\d)/g,'$1/').trim();
  const node=(r,source)=>{
    const a=make('a',source?r.label:r.title);
    a.href=r.url;
    if(source)a.rel='noopener noreferrer';
    return a;
  };
  result.textContent='Dizin açılıyor…';
  try {
    const response=await fetch('/ders-katalogu.json',{credentials:'same-origin',referrerPolicy:'no-referrer'});
    if(!response.ok)throw Error();
    const {schema,sources,lessons}=await response.json();
    if(schema!==1||!Array.isArray(sources)||!Array.isArray(lessons)||!sources.length||!lessons.length)throw Error();
    const domains=new Set(['quran.com','sunnah.com','islamansiklopedisi.org.tr','namaz.diyanet.gov.tr',
      'dijital.diyanet.gov.tr','kuran.diyanet.gov.tr','www.deadseascrolls.org.il','www.codexsinaiticus.org']);
    const prepare=(r,i)=>{
      const url=new URL(r.url);
      if(url.protocol!=='https:'||url.username||url.password||!domains.has(url.host)||!r.label||!r.kind)throw Error();
      return {...r,index:i,text:norm(r.kind+' '+r.label+' '+url.pathname.replace(/^\/(\d+)\//,'$1/')),lessons:[]};
    };
    const refs=sources.map(prepare);
    for(const l of lessons){
      if(!/^\/[a-z0-9-]+(?:\.html)?#[a-z0-9-]+$/.test(l.url)||!l.title||!l.question||!l.refs.length)throw Error();
      l.text=norm([l.id,l.title,l.question].join(' '));
      l.refs=l.refs.map(i=>{if(!Number.isInteger(i)||!refs[i])throw Error();refs[i].lessons.push(l);return refs[i]});
    }
    for(const type of [...new Set(refs.map(r=>r.kind))])kind.append(new Option(type,type));
    const list=el('matches');
    let current=[],shown=0,reverse=false;
    function page(advance=false){
      const start=shown;
      for(const {record,related} of current.slice(shown,shown+12)){
        const card=document.createElement('article');
        const info=make('div',reverse?record.kind:record.id);
        info.className='label';
        const heading=document.createElement('h2');
        heading.append(node(record,reverse));
        card.append(info,heading);
        if(!reverse)card.append(make('p',record.question));
        const links=document.createElement('div');links.className='src';
        for(const item of related){
          const a=node(item,!reverse);
          if(reverse)a.textContent+=' · '+item.id;
          links.append(a);
        }
        card.append(make('h3',reverse?'Bu kaynağı kullanan dersler':'Dersin kaynakları'),links);
        list.append(card);shown++;
      }
      more.hidden=shown===current.length;
      result.textContent=current.length?current.length+(reverse?' kaynak':' ders')+' bulundu. '+shown+' kayıt gösteriliyor.':
        'Eşleşme bulunamadı. Bir kelimeyle ara veya kaynak türünü değiştir.';
      if(advance)list.children[start]?.querySelector('a')?.focus();
    }
    function render(){
      reverse=mode.value==='sources';
      const parts=norm(query.value).split(/\s+/).filter(Boolean);
      const ok=s=>parts.every(w=>w.match(/^\d+\/\d+$/)?s.split(/[^\d/]+/).some(t=>t.replace(/^\//,'')===w):s.includes(w));
      const allowed=r=>!kind.value||r.kind===kind.value;
      current=[];
      for(const record of reverse?refs:lessons){
        if(reverse&&!allowed(record))continue;
        const related=reverse?record.lessons:record.refs.filter(allowed);
        if(related.length&&(ok(record.text)||related.some(t=>ok(record.text+' '+t.text)))){
          current.push({record,related});
        }
      }
      list.replaceChildren();shown=0;page();
    }
    query.addEventListener('input',render);
    for(const filter of [kind,mode])filter.addEventListener('change',render);
    el('reset').onclick=()=>{query.value='';kind.value='';mode.value='lessons';render();query.focus()};
    more.onclick=()=>page(true);
    render();el('controls').hidden=false;
  }catch{
    el('matches').replaceChildren();el('controls').hidden=true;more.hidden=true;
    result.textContent='Dizin açılamadı. Temel dersler ve konu dizini üzerinden okumaya devam edebilirsin.';
  }
})();
