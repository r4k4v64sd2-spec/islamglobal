// Isolated opt-in adapter, not wired into public UI. On-device Chrome Translator only.
// Source: https://developer.chrome.com/docs/ai/translator-api (2026-12-02).
export function deviceTranslation(engine, registry, api) {
  const routes=Object.freeze({...registry.map});
  const okStatus=new Set(['available','downloadable','downloading']);
  const options=(from,to)=>{
    if(!Object.hasOwn(routes,from)||!Object.hasOwn(routes,to)||from===to)return null;
    if(!engine.languages.has(from)||!engine.languages.has(to))return null;
    return {sourceLanguage:routes[from],targetLanguage:routes[to]};
  };
  async function availability(from,to){
    const opt=options(from,to);
    if(!opt||!api||typeof api.availability!=='function'||typeof api.create!=='function')return 'unavailable';
    try{const s=await api.availability({...opt});return okStatus.has(s)?s:'unavailable';}
    catch{return 'unavailable';}
  }
  async function translate(message,target,{consent=false,downloadConsent=false,userActivated=false}={}){
    const original={mode:'pending',text:message.text,lang:message.source};
    // Revalidate at the adapter boundary, including source marker and sensitive patterns.
    let checked;
    try{checked=engine.create(message.text,message.source,message.kind);engine.read(checked,target);}
    catch{return {...original,reason:'invalid_or_sensitive'};}
    if(checked.source===target)return {mode:'original',text:checked.text,lang:target};
    if(checked.kind!=='chat')return {...original,mode:'source_pending',reason:'approved_source_required'};
    if(!consent||!userActivated)return {...original,reason:'explicit_consent_required'};
    const opt=options(checked.source,target);
    if(!opt)return {...original,reason:'language_unavailable'};
    const state=await availability(checked.source,target);
    if(state==='unavailable')return {...original,reason:'device_or_pair_unavailable'};
    if(state!=='available'&&!downloadConsent)return {...original,reason:'model_download_consent_required'};
    let session;
    try{
      session=await api.create({...opt});
      if(!session||typeof session.translate!=='function')return {...original,reason:'unsupported'};
      if(typeof session.measureInputUsage==='function'&&Number.isFinite(session.inputQuota)){
        const usage=await session.measureInputUsage(checked.text);
        if(!Number.isFinite(usage)||usage>session.inputQuota)return {...original,reason:'device_quota'};
      }
      const translated=await session.translate(checked.text);
      if(typeof translated!=='string'||!translated.trim()||Array.from(translated).length>3000)return {...original,reason:'invalid_result'};
      return {mode:'machine_draft',text:translated,lang:target,original:checked.text,source:checked.source,reviewed:false};
    }catch(e){return {...original,reason:e?.name==='QuotaExceededError'?'device_quota':'translation_unavailable'};}
    finally{try{session?.destroy?.();}catch{/* cleanup must not change result */}}
  }
  return Object.freeze({availability,translate});
}
