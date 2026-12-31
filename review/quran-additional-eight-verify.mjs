export function verify(data,baseline,prior){
 const need=(x,s)=>{if(!x)throw Error(s)};
 need(data.count_change===0&&data.baseline.targets===181&&data.baseline.publisher_options===87&&data.baseline.missing===94,'unexpected publication counts');
 const missing=new Set(baseline.rows.filter(x=>x.download_publisher_source_status==='not_recorded').map(x=>x.iso6393));
 need(data.rows.length===8&&new Set(data.rows.map(r=>r.iso6393)).size===8,'eight exact identities');
 for(const r of data.rows){need(missing.has(r.iso6393)&&!prior.includes(r.iso6393),'not a new missing identity');need(r.full_translation_verified===false&&r.rights_verified===false&&r.independent_review===false&&r.public_download_allowed===false,'unearned approval');need(r.sources.length>=2&&r.sources.every(s=>typeof s==='string'&&s.startsWith('https://')),'sources');}
 const p=data.rows.filter(r=>r.classification.startsWith('publisher_partial'));
 need(p.length===5&&p.every(r=>Number.isInteger(r.pages)&&r.pages>0),'partial file evidence');
 const f=data.rows.find(r=>r.iso6393==='ful');need(f.target_script==='Adlam'&&f.observed_script.startsWith('Latin'),'script must not substitute');
 need(data.rows.find(r=>r.iso6393==='syr').classification==='historical_quotation_not_meal','polemical excerpt not meal');
 return {reviewed:8,partial_publisher_pdf:5,full_approved:0,count_change:0};
}
