'use strict';
(async () => {
  const el=id=>document.getElementById(id);
  const make=(tag,text)=>{const item=document.createElement(tag);item.textContent=text;return item};
  const result=el('found'), query=el('lookup'), mode=el('view'), kind=el('kind'), more=el('more');
  const norm=s=>s.toLocaleLowerCase('tr').normalize('NFKD').replace(/\p{M}/gu,'')
    .replace(/[٠-٩۰-۹]/g,d=>String(d.charCodeAt(0)&15)).replace(/ـ/g,'').replace(/ٱ/g,'ا').replace(/ى/g,'ي')
    .replace(/ı/g,'i').replace(/[’'‘]/g,'').replace(/(\d+):(?=\d)/g,'$1/').trim();
  const collections=new Map([
    ['buhari','bukhari'],['bukhari','bukhari'],['البخاري','bukhari'],['muslim','muslim'],['مسلم','muslim'],
    ['ebu davud','abudawud'],['ebu davut','abudawud'],['abudawud','abudawud'],['ابو داود','abudawud'],
    ['tirmizi','tirmidhi'],['tirmidhi','tirmidhi'],['الترمذي','tirmidhi'],['nesai','nasai'],['nasai','nasai'],['النسائي','nasai'],
    ['ibn mace','ibnmajah'],['ibnmajah','ibnmajah'],['ابن ماجه','ibnmajah'],['ahmed b. hanbel','ahmad'],['ahmed','ahmad'],
    ['ahmad','ahmad'],['musned','ahmad'],['احمد','ahmad'],['muvatta','malik'],['malik','malik'],['الموطا','malik']
  ].map(([name,key])=>[norm(name),key]));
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
    if(schema!==2||!Array.isArray(sources)||!Array.isArray(lessons)||!sources.length||!lessons.length)throw Error();
    const domains=new Set(['quran.com','sunnah.com','islamansiklopedisi.org.tr','namaz.diyanet.gov.tr',
      'hacumre.diyanet.gov.tr','www.moh.gov.sa','dijital.diyanet.gov.tr','kuran.diyanet.gov.tr','www.deadseascrolls.org.il','www.codexsinaiticus.org']);
    const cases=new Map([
  [
    "https://iifa-aifi.org/en/1698.html",
    "cases:organ"
  ],
  [
    "https://iifa-aifi.org/en/1661.html",
    "cases:ivf"
  ],
  [
    "https://iifa-aifi.org/en/33637.html",
    "cases:urgent"
  ],
  [
    "https://iifa-aifi.org/en/1789.html",
    "cases:work"
  ],
  [
    "https://www.dar-alifta.org/en/fatwa/details/22363/acquiring-the-citizenship-of-a-non-muslim-country",
    "cases:minority"
  ],
  [
    "https://diykapi.diyanet.gov.tr/api/Files/ReadFile/0193c42d-d187-7b28-5d62-d6f9e37013e7#page=53",
    "cases:online"
  ],
  [
    "https://iifa-aifi.org/en/33403.html",
    "cases:deposits"
  ],
  [
    "https://www.kvkk.gov.tr/SharedFolderServer/CMSFiles/14a17049-71da-4417-a07b-961f75a0070e.PDF#page=26",
    "cases:kvkk"
  ],
  [
    "https://iifa-aifi.org/en/33591.html",
    "cases:ifta"
  ]
]);
    const life=new Map([
  [
    "https://www.who.int/publications/i/item/9789240045989",
    "life:newborn"
  ],
  [
    "https://cdn.who.int/media/docs/default-source/mca-documents/child/early-child-development/executive-summary-guideline-improving-early-childhood-development.pdf#page=5",
    "life:early"
  ],
  [
    "https://www.who.int/initiatives/global-accelerated-action-for-the-health-of-adolescent/aa-ha%21-guidance-2d-edition/chapter-5/section-5-2",
    "life:young"
  ],
  [
    "https://www.who.int/news-room/questions-and-answers/item/ageing-ageism",
    "life:ageism"
  ],
  [
    "https://cdn.who.int/media/docs/default-source/mca-documents/ageing/icope-training-programme/module-15/who-icope_m15_caregiver-support_fg.pdf#page=15",
    "life:care"
  ],
  [
    "https://www.nhs.uk/nhs-services/gps/what-to-ask-your-doctor/",
    "life:doctor"
  ],
  [
    "https://www.nhs.uk/mental-health/feelings-symptoms-behaviours/feelings-and-symptoms/grief-bereavement-loss/",
    "life:grief"
  ],
  [
    "https://www.who.int/tools/your-life-your-health/life-phase/later-adulthood/being-social-in-later-adulthood",
    "life:social"
  ]
]);
    const digital=new Map([
  [
    "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf#page=10",
    "digital:ai"
  ],
  [
    "https://developer.mozilla.org/en-US/docs/Learn_web_development/Getting_started/Web_standards/How_the_web_works",
    "digital:net"
  ],
  [
    "https://www.cisa.gov/sites/default/files/2024-09/Secure-Our-World-4-Easy-Ways-Stay-Safe-Online-Tip-Sheet.pdf#page=1",
    "digital:sec"
  ],
  [
    "https://csrc.nist.gov/pubs/ir/8202/final",
    "digital:chain"
  ],
  [
    "https://www.ftc.gov/news-events/news/press-releases/2021/10/ftc-ramp-enforcement-against-illegal-dark-patterns-trick-or-trap-consumers-subscriptions",
    "digital:sale"
  ],
  [
    "https://www.who.int/news-room/questions-and-answers/item/addictive-behaviours-gaming-disorder",
    "digital:game"
  ],
  [
    "https://commission.europa.eu/law/law-topic/data-protection/information-business-and-organisations/principles-gdpr_en",
    "digital:priv"
  ],
  [
    "https://www.unesco.org/ethics-ai/en/recommendation",
    "digital:ethai"
  ],
  [
    "https://plato.stanford.edu/entries/epistemology/",
    "digital:know"
  ],
  [
    "https://plato.stanford.edu/entries/ethics-virtue/",
    "digital:eth"
  ],
  [
    "https://plato.stanford.edu/archives/spr2024/entries/logic-ontology/index.html",
    "digital:being"
  ],
  [
    "https://plato.stanford.edu/archives/spr2024/entries/fallacies/",
    "digital:fall"
  ],
  [
    "https://plato.stanford.edu/entries/arabic-islamic-metaphysics/",
    "digital:isl"
  ],
  [
    "https://plato.stanford.edu/entries/testimony-episprob/",
    "digital:testimony"
  ],
  [
    "https://www.unesco.org/sites/default/files/f._jfnd_handbook_module_2.pdf#page=1",
    "digital:news"
  ],
  [
    "https://encyclopedia.ushmm.org/content/en/article/nazi-propaganda-and-censorship",
    "digital:prop"
  ],
  [
    "https://cor.inquirygroup.org/curriculum/lessons/intro-to-lateral-reading/",
    "digital:lateral"
  ]
]);
    const science=new Map([
  [
    "https://science.nasa.gov/universe/overview/",
    "science:nas1"
  ],
  [
    "https://science.nasa.gov/universe/stars/",
    "science:nas2"
  ],
  [
    "https://science.nasa.gov/helio-and-you-seasons-on-earth-mars-and-beyond/",
    "science:nas3"
  ],
  [
    "https://science.nasa.gov/solar-system/planets/",
    "science:nas4"
  ],
  [
    "https://science.nasa.gov/universe/galaxies/",
    "science:nas5"
  ],
  [
    "https://science.nasa.gov/svs/the-andromeda-galaxy/",
    "science:light"
  ],
  [
    "https://science.nasa.gov/solar-system/10-things-einstein-got-right/",
    "science:rel"
  ],
  [
    "https://plato.stanford.edu/entries/scientific-method/",
    "science:method"
  ],
  [
    "https://plato.stanford.edu/entries/metaphysics/",
    "science:met"
  ],
  [
    "https://www.abs.gov.au/statistics/understanding-statistics/statistical-terms-and-concepts/correlation-and-causation",
    "science:stats"
  ],
  [
    "https://catalogofbias.org/biases/confirmation-bias/",
    "science:bias"
  ],
  [
    "https://www.cochrane.org/evidence/what-are-systematic-reviews",
    "science:evid"
  ],
  [
    "https://plato.stanford.edu/entries/logic-classical/",
    "science:formal"
  ],
  [
    "https://www.acs.org/content/dam/acsorg/education/k-8/inquiry-in-action/fifth-grade/g5-l4.1-bkgd.pdf#page=1",
    "science:chem"
  ],
  [
    "https://openstax.org/books/prealgebra-2e/pages/6-2-solve-general-applications-of-percent",
    "science:math"
  ],
  [
    "https://openstax.org/books/physics/pages/2-key-equations",
    "science:phys"
  ],
  [
    "https://openstax.org/books/biology-2e/pages/8-1-overview-of-photosynthesis",
    "science:biology"
  ],
  [
    "https://assets.science.nasa.gov/content/dam/science/psd/solar/2023/09/v/voyagescalemodelss.pdf#page=15",
    "science:sciMod"
  ],
  [
    "https://imagine.gsfc.nasa.gov/features/yba/M31_velocity/lightcurve/more.html",
    "science:lightlaw"
  ]
]);
    const fields=new Map([
  [
    "https://rpl.hds.harvard.edu/resource/core-principles",
    "field:harv"
  ],
  [
    "https://www.sefaria.org/Deuteronomy.6.4",
    "field:torah"
  ],
  [
    "https://www.vatican.va/archive/ENG0015/__P17.HTM",
    "field:church"
  ],
  [
    "https://www.dhammatalks.org/suttas/SN/SN56_11.html",
    "field:sutta"
  ],
  [
    "https://plato.stanford.edu/entries/atheism-agnosticism/",
    "field:atheist"
  ],
  [
    "https://www.cbd.int/convention/articles/default.shtml?a=cbd-02",
    "field:bio"
  ],
  [
    "https://www.usgs.gov/special-topics/water-science-school/science/water-cycle",
    "field:water"
  ],
  [
    "https://www.genome.gov/genetics-glossary/Gene",
    "field:gene"
  ],
  [
    "https://www.woah.org/en/what-we-do/animal-health-and-welfare/animal-welfare/",
    "field:animal"
  ],
  [
    "https://www.fao.org/pollination/en/",
    "field:bee"
  ],
  [
    "https://openknowledge.fao.org/3/i5199e/i5199e.pdf#page=64",
    "field:soil"
  ],
  [
    "https://science.nasa.gov/climate-change/faq/whats-the-difference-between-weather-and-climate/",
    "field:climate"
  ]
]);
    const laws=new Map([
  [
    "https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6098.pdf",
    "law:tbk"
  ],
  [
    "https://mevzuat.gov.tr/mevzuatmetin/1.5.4721.htm",
    "law:tmk"
  ],
  [
    "https://www.mevzuat.gov.tr/MevzuatMetin/1.5.6325.pdf",
    "law:arabul"
  ],
  [
    "https://www.mevzuat.gov.tr/MevzuatMetin/1.5.2709.pdf",
    "law:anayasa"
  ],
  [
    "https://aile.gov.tr/media/12073/engellilerin_haklarina_iliskin_sozlesme.pdf#page=6",
    "law:eris"
  ],
  [
    "https://www.w3.org/TR/WCAG22/",
    "law:klavye"
  ],
  [
    "https://india.un.org/sites/default/files/2023-11/UDHR%202017%20text%20English_print%20%281%29.pdf#page=11",
    "law:bildirge"
  ]
]);
    const study=new Map([
  [
    "https://educationendowmentfoundation.org.uk/education-evidence/teaching-learning-toolkit/metacognition-and-self-regulation",
    "study:self"
  ],
  [
    "https://cor.inquirygroup.org/blog/lateral-reading-current-events/",
    "study:crit"
  ],
  [
    "https://www.coe.int/en/web/common-european-framework-reference-languages/table-2-cefr-3.3-common-reference-levels-self-assessment-grid",
    "study:lang"
  ],
  [
    "https://learnenglish.britishcouncil.org/english-levels/improve-your-english-level/five-tips-busy-learners-listening-speaking",
    "study:lang2"
  ],
  [
    "https://www.uil.unesco.org/en/unesco-institute/mandate/lifelong-learning",
    "study:life"
  ],
  [
    "https://www.open.edu/openlearn/mod/oucontent/view.php?id=8553&section=1.1",
    "study:choice"
  ],
  [
    "https://www.learningscientists.org/blog/2016/6/23-1",
    "study:recall"
  ],
  [
    "https://learningcenter.unc.edu/tips-and-tools/using-planners/",
    "study:time"
  ],
  [
    "https://onlinelibrary.wiley.com/doi/pdfdirect/10.1002/ejsp.674",
    "study:habit2"
  ],
  [
    "https://cancercontrol.cancer.gov/sites/default/files/2020-06/goal_intent_attain.pdf#page=1",
    "study:goals"
  ],
  [
    "https://www.ilo.org/resource/ilos-2016-general-principles-and-operational-guidelines-fair-recruitment",
    "study:wages2"
  ],
  [
    "https://www.investor.gov/introduction-investing/investing-basics/what-risk",
    "study:risk"
  ],
  [
    "https://www.investor.gov/introduction-investing/getting-started/understanding-fees",
    "study:fees"
  ],
  [
    "https://www.investor.gov/protect-your-investments/fraud/protect-your-money",
    "study:fund"
  ],
  [
    "https://www.sc.com.my/development/icm/shariah-compliant-securities",
    "study:sharia"
  ],
  [
    "https://iifa-aifi.org/en/33163.html",
    "study:coins"
  ],
  [
    "https://www.sc.com.my/api/documentms/download.ashx?id=19e924bb-3d3f-405f-9fc2-0008f02fdd2a#page=4",
    "study:coins2"
  ],
  [
    "https://iifa-aifi.org/en/54164.html",
    "study:debt"
  ],
  [
    "https://iifa-aifi.org/en/32844.html",
    "study:profit"
  ],
  [
    "https://iifa-aifi.org/en/32332.html",
    "study:mur"
  ]
]);
    const records=new Map([
  [
    "https://iifa-aifi.org/en/33421.html",
    "record:iifa"
  ],
  [
    "https://iifa-aifi.org/en/56077.html",
    "record:iifa2"
  ],
  [
    "https://www.muis.gov.sg/halal/for-consumers/",
    "record:muis"
  ],
  [
    "https://halal.muis.gov.sg/verify",
    "record:validate"
  ]
]);
    const learning=new Map([
  [
    "https://www.nhlbi.nih.gov/health/heart",
    "education:hx"
  ],
  [
    "https://www.nhlbi.nih.gov/health/heart/blood-flow",
    "education:flow"
  ],
  [
    "https://www.nhlbi.nih.gov/health/lungs",
    "education:lung"
  ],
  [
    "https://www.nhlbi.nih.gov/health/lungs/breathing-benefits",
    "education:resp"
  ],
  [
    "https://www.cdc.gov/sleep/about/index.html",
    "education:sleep"
  ],
  [
    "https://www.nhlbi.nih.gov/health/sleep-deprivation/healthy-sleep-habits",
    "education:sleep2"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/physical-activity",
    "education:activity"
  ],
  [
    "https://www.cdc.gov/physical-activity-basics/adding-adults/index.html",
    "education:move"
  ],
  [
    "https://www.who.int/news-room/feature-stories/detail/how-do-vaccines-work",
    "education:immune"
  ],
  [
    "https://www.who.int/news-room/questions-and-answers/item/vaccines-and-immunization-what-is-vaccination",
    "education:vac"
  ],
  [
    "https://www.who.int/europe/publications/i/item/9789289054782",
    "education:screen"
  ],
  [
    "https://www.cdc.gov/chronic-disease/prevention/index.html",
    "education:prevention"
  ],
  [
    "https://www.redcross.org/take-a-class/first-aid/performing-first-aid/first-aid-steps",
    "education:aid"
  ],
  [
    "https://www.resus.org.uk/professional-library/2025-resuscitation-guidelines/adult-basic-life-support-guidelines",
    "education:ems"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/noncommunicable-diseases",
    "education:chronic"
  ],
  [
    "https://www.who.int/publications/i/item/WHO-HIS-SDS-2019.4",
    "education:prescribe"
  ],
  [
    "https://www.who.int/initiatives/medication-without-harm",
    "education:meds"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/disability-and-health",
    "education:access"
  ],
  [
    "https://www.ada.gov/resources/effective-communication/",
    "education:awards"
  ],
  [
    "https://www.who.int/publications/i/item/9789240093249",
    "education:patient"
  ],
  [
    "https://www.nhs.uk/tests-and-treatments/consent-to-treatment/",
    "education:consent"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/ageing-and-health",
    "education:age"
  ],
  [
    "https://www.who.int/news-room/questions-and-answers/item/healthy-ageing-and-functional-ability",
    "education:healthy"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/healthy-diet",
    "education:food"
  ],
  [
    "https://www.fda.gov/food/nutrition-facts-label/how-understand-and-use-nutrition-facts-label",
    "education:labels"
  ],
  [
    "https://www.who.int/publications/i/item/9789241594639",
    "education:safe"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/food-safety",
    "education:food2"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/food-additives",
    "education:add"
  ],
  [
    "https://www.efsa.europa.eu/en/topics/topic/food-additives",
    "education:addf"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/alcohol",
    "education:alcohol"
  ],
  [
    "https://www.fao.org/newsroom/story/15-quick-tips-for-reducing-food-waste-and-becoming-a-Food-hero/en",
    "education:tips"
  ],
  [
    "https://medlineplus.gov/evaluatinghealthinformation.html",
    "education:healthinfo"
  ]
,
  [
    "https://www.unicef.org/child-rights-convention/convention-text",
    "education:rights"
  ],
  [
    "https://www.unicef.org/asia-pacific/blog/power-playful-parenting",
    "education:play"
  ],
  [
    "https://www.unicef.org/parenting/child-care/keep-your-child-safe-online",
    "education:online"
  ],
  [
    "https://www.nspcc.org.uk/media/pilh5ucp/pants-parents-guide.pdf#page=7",
    "education:pants"
  ],
  [
    "https://learning.nspcc.org.uk/research-resources/2019/let-children-know-you-re-listening",
    "education:listen"
  ],
  [
    "https://www.nhs.uk/conditions/early-or-delayed-puberty/",
    "education:puberty"
  ],
  [
    "https://www.nimh.nih.gov/health/publications/the-teen-brain-7-things-to-know",
    "education:teen"
  ],
  [
    "https://www.nichd.nih.gov/health/topics/neuro/conditioninfo/parts",
    "education:nerves"
  ],
  [
    "https://developingchild.harvard.edu/wp-content/uploads/2024/10/Enhancing-and-Practicing-Executive-Function-Skills-with-Children-from-Infancy-to-Adolescence-1.pdf#page=2",
    "education:focus"
  ],
  [
    "https://ies.ed.gov/ncee/WWC/PracticeGuide/1/Published",
    "education:memory"
  ],
  [
    "https://www.nimh.nih.gov/health/topics/caring-for-your-mental-health",
    "education:care"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/adolescent-mental-health",
    "education:adolescent"
  ],
  [
    "https://www.nhs.uk/every-mind-matters/mental-wellbeing-tips/self-help-cbt-techniques/reframing-unhelpful-thoughts/",
    "education:reframe"
  ],
  [
    "https://www.nimh.nih.gov/health/topics/obsessive-compulsive-disorder-ocd",
    "education:ocd"
  ],
  [
    "https://www.nimh.nih.gov/health/publications/obsessive-compulsive-disorder-when-unwanted-thoughts-or-repetitive-behaviors-take-over",
    "education:ocdguide"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/anxiety-disorders",
    "education:anxiety"
  ],
  [
    "https://www.who.int/news-room/questions-and-answers/item/stress",
    "education:stress"
  ],
  [
    "https://www.who.int/news-room/fact-sheets/detail/depression",
    "education:depression"
  ],
  [
    "https://www.nimh.nih.gov/health/publications/teen-depression",
    "education:teendep"
  ],
  [
    "https://www.who.int/news-room/questions-and-answers/item/suicide",
    "education:urgent"
  ],
  [
    "https://www.apa.org/topics/resilience/building-your-resilience",
    "education:resilience"
  ],
  [
    "https://www.nimh.nih.gov/health/topics/psychotherapies",
    "education:therapy"
  ]
]);
    const guides=new Map([
  [
    "https://www.aile.gov.tr/ksgm/siddete-maruz-kalindiginda/",
    "guide:tr-help"
  ],
  [
    "https://iacvawc.gov.ph/national-directory-for-vaw-services/",
    "guide:ph-help"
  ],
  [
    "https://www.aile.gov.tr/sss/kadinin-statusu-genel-mudurlugu/q-00030/",
    "guide:tr-protection"
  ],
  [
    "https://higm.adalet.gov.tr/Home/SSSorularDetay/17",
    "guide:tr-legal"
  ],
  [
    "https://carecouragechange.euro.who.int/lives",
    "guide:who-support"
  ]
]);
    const prepare=(r,i)=>{
      const url=new URL(r.url);
      const article=r.kind==='Makale'&&r.id==='dergipark:karataysad:807069'&&r.url==='https://dergipark.org.tr/tr/pub/karataysad/article/807069';
      const guide=r.kind==='Resmî rehber'&&guides.has(r.url)&&guides.get(r.url)===r.id;
      const edu=r.kind==='Eğitim ve sağlık'&&learning.has(r.url)&&learning.get(r.url)===r.id;
      const doc=r.kind==='Kurul ve belge'&&records.get(r.url)===r.id&&records.has(r.url);
      const research=r.kind==='Araştırma ve ekonomi'&&study.has(r.url)&&study.get(r.url)===r.id;
      const law=r.kind==='Hukuk ve haklar'&&laws.has(r.url)&&laws.get(r.url)===r.id;
      const field=r.kind==='Dinler ve doğa'&&fields.has(r.url)&&fields.get(r.url)===r.id;
      const scientific=r.kind==='Bilim ve yöntem'&&science.has(r.url)&&science.get(r.url)===r.id;
      const isDigital=r.kind==='Dijital dünya ve felsefe'&&digital.has(r.url)&&digital.get(r.url)===r.id;
      const isLife=r.kind==='Yaşam ve bakım'&&life.has(r.url)&&life.get(r.url)===r.id;
      const isCase=r.kind==='Güncel meseleler'&&cases.has(r.url)&&cases.get(r.url)===r.id;
      if(url.protocol!=='https:'||url.username||url.password||(!domains.has(url.host)&&!article&&!guide&&!edu&&!doc&&!research&&!law&&!field&&!scientific&&!isDigital&&!isLife&&!isCase)||!r.label||!r.kind)throw Error();
      return {...r,index:i,text:norm((r.concordance||'')+' '+r.id+' '+r.kind+' '+r.label+' '+url.pathname.replace(/^\/(\d+)\//,'$1/')),lessons:[]};
    };
    const refs=sources.map(prepare);
    const ids=new Set(refs.map(r=>r.id)), aliases=new Map();
    for(const item of refs){
      for(const number of item.also_numbered||[]){
        const prefix=item.id.match(/^(hadith:[a-z]+:)\d+[a-z]?$/);
        if(!prefix||typeof number!=='string'||!/^[1-9][0-9]*[a-z]?$/.test(number))throw Error();
        const alias=prefix[1]+number;
        if(ids.has(alias)||aliases.has(alias))throw Error();
        aliases.set(alias,item.id);
      }
    }
    for(const l of lessons){
      if(!/^\/[a-z0-9-]+(?:\.html)?#[a-z0-9-]+$/.test(l.url)||!l.title||!l.question||!l.refs.length)throw Error();
      l.text=norm([l.id,l.title,l.question,l.term?.ar||'',l.term?.tr||''].join(' '));
      l.refs=l.refs.map(i=>{if(!Number.isInteger(i)||!refs[i])throw Error();refs[i].lessons.push(l);return refs[i]});
    }
    for(const type of [...new Set(refs.map(r=>r.kind))])kind.append(new Option(type,type));
    const list=el('matches'), wide=el('wide');
    let full=null;
    wide.onchange=async()=>{
      if(wide.checked&&!full){
        wide.disabled=true;
        result.textContent='Ders metinleri açılıyor…';
        try{
          const r=await fetch('/ders-metinleri.json',{credentials:'same-origin',referrerPolicy:'no-referrer'});
          if(!r.ok)throw Error();
          const text=await r.json();
          const next=new Map();
          for(const l of lessons){
            if(typeof text[l.id]!=='string'||!text[l.id].includes(l.question))throw Error();
            next.set(l.id,norm(text[l.id]));
          }
          full=next;
        }catch{
          wide.checked=false;render();
          result.textContent='Tam metin açılamadı. Başlık ve kaynak araması kullanılabilir.';
          return;
        }finally{wide.disabled=false}
      }
      render();
    };
    let current=[],shown=0,reverse=false;
    function page(advance=false){
      const start=shown;
      for(const {record,related} of current.slice(shown,shown+12)){
        const card=document.createElement('article');
        const info=make('div',reverse?record.kind+' · '+record.id:record.id);
        info.className='label';
        const heading=document.createElement('h2');
        heading.append(node(record,reverse));
        card.append(info,heading);
        if(!reverse)card.append(make('p',record.question));
        if(reverse&&record.assessments){
          const grade=make('div','');grade.className='ig-grade';
          grade.append(make('strong','Bağlantılı kayıttaki değerlendirme'));
          for(const [who,what] of record.assessments)grade.append(make('p',who+' · '+what));
          card.append(grade);
        }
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
      const term=norm(query.value);
      const parts=term.split(/\s+/).filter(Boolean);
      // A precise citation selects that source, never a neighbouring citation in the same lesson.
      const verse=term.match(/^(?:q:)?(\d+)\/(\d+(?:-\d+)?)$/);
      const report=term.match(/^(?:hadith:|sahih-i\s+)?(.+?)(?::\s*|\s+)([0-9]+(?:\/[0-9]+|[a-z])?)$/);
      const work=report&&collections.get(report[1]);
      const named=term.match(/^([a-z ]+)\s+(\d+)$/);
      const namedVerse=named&&refs.find(r=>r.id.startsWith('q:')&&
        norm(r.label).replace(/\s+\d+\//,' ')===term);
      const direct=refs.find(r=>norm(r.id)===term);
      const requested=verse?'q:'+verse[1]+':'+verse[2]:work?
        'hadith:'+work+':'+report[2]:
        (direct||namedVerse)?.id;
      const exact=aliases.get(requested)||requested;
      const ok=s=>parts.every(w=>w.match(/^\d+\/\d+$/)?s.split(/[^\d/]+/).some(t=>t.replace(/^\//,'')===w):s.includes(w));
      const byCollection=collections.get(term);
      const concordance=term==='niyet hadisi';
      // An exact verse normally selects the text only. An explicit commentary filter
      // selects all indexed editions on that verse without mixing other passages.
      const matchesExact=r=>{
        if(!exact)return true;
        if(kind.value==='Tefsir'&&exact.startsWith('q:')){
          const grouped={'q:23:100':'tafsir:91:23:99','q:84:8':'tafsir:16:84:7','q:72:27':'tafsir:16:72:26'};
          return r.kind==='Tefsir'&&(r.id===grouped[exact]||r.id.split(':').slice(2).join(':')===exact.slice(2));
        }
        return r.id===exact;
      };
      const allowed=r=>(!byCollection||r.id.startsWith('hadith:'+byCollection+':'))&&
        (!concordance||r.concordance==='Niyet hadisi')&&(!kind.value||r.kind===kind.value)&&matchesExact(r);
      const hay=r=>r.text+(wide.checked&&full&&full.has(r.id)?' '+full.get(r.id):'');
      current=[];
      for(const record of reverse?refs:lessons){
        if(reverse&&!allowed(record))continue;
        const related=reverse?record.lessons:record.refs.filter(allowed);
        if(related.length&&(exact||byCollection||concordance||ok(hay(record))||related.some(t=>ok(hay(record)+' '+hay(t))))){
          current.push({record,related});
        }
      }
      list.replaceChildren();shown=0;page();
    }
    query.addEventListener('input',render);
    for(const filter of [kind,mode])filter.addEventListener('change',render);
    el('reset').onclick=()=>{query.value='';kind.value='';mode.value='lessons';wide.checked=false;render();query.focus()};
    more.onclick=()=>page(true);
    for(const shortcut of el('controls').querySelectorAll('[data-find]')){
      shortcut.onclick=()=>{
        mode.value='sources';kind.value='Hadis';query.value=shortcut.dataset.find;
        render();query.focus();
      };
    }
    render();el('controls').hidden=false;
  }catch{
    el('matches').replaceChildren();el('controls').hidden=true;more.hidden=true;
    result.textContent='Dizin açılamadı. Temel dersler ve konu dizini üzerinden okumaya devam edebilirsin.';
  }
})();
