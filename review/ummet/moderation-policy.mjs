// Review-only server-side policy model. No authentication, database or network is provided.
// actor must come from a trusted server session, NEVER from a submitted client payload.
// CAS must be enforced atomically in persistent storage before production use.
const codes = new Set(['abuse','spam','privacy','religious_misrepresentation','other']);
const actions = new Set(['retain','hide']);
const roles = new Set(['member','moderator']);
const id = x => typeof x==='string' && /^[A-Za-z0-9_-]{1,80}$/.test(x);
const safe = (condition, reason) => { if(!condition) throw new Error(reason); };
const freeze = x => { if(x && typeof x==='object' && !Object.isFrozen(x)){Object.values(x).forEach(freeze);Object.freeze(x);} return x; };
export function policy(languageIds) {
  const langs = new Set(languageIds);
  safe(langs.size===181 && [...langs].every(x=>/^[a-z]{3}$/.test(x)),'language inventory');
  function actor(a){safe(a && id(a.id) && roles.has(a.role),'trusted actor required');return a;}
  function make(a, message) {
    actor(a);
    safe(id(message.id) && langs.has(message.lang) && Number.isSafeInteger(message.revision) && message.revision>=1,'message metadata');
    // No message content, IP, email or contact data copied into this workflow.
    return freeze({messageId:message.id, authorId:a.id, lang:message.lang, messageRevision:message.revision,
      revision:0, reports:[], decision:null, appeal:null, resolution:null, visibility:'visible'});
  }
  function apply(state,a,cmd) {
    actor(a);
    safe(cmd && cmd.expectedRevision===state.revision && Number.isSafeInteger(state.revision),'stale revision');
    const next={...state,revision:state.revision+1};
    if(cmd.type==='report'){
      safe(a.id!==state.authorId && codes.has(cmd.reason),'invalid report');
      safe(!state.decision && !state.reports.some(r=>r.by===a.id),'report already recorded or closed');
      next.reports=[...state.reports,{by:a.id,reason:cmd.reason}];
      // Reports do not change visibility or imply guilt.
    } else if(cmd.type==='decide'){
      safe(a.role==='moderator' && a.id!==state.authorId && !state.reports.some(r=>r.by===a.id),'independent moderator required');
      safe(state.reports.length>0 && !state.decision && actions.has(cmd.action) && codes.has(cmd.reason),'invalid decision');
      next.decision={by:a.id,action:cmd.action,reason:cmd.reason};
      next.visibility=cmd.action==='hide'?'hidden':'visible';
    } else if(cmd.type==='appeal'){
      safe(a.id===state.authorId && state.decision?.action==='hide' && !state.appeal,'appeal unavailable');
      next.appeal={by:a.id,status:'pending'};
    } else if(cmd.type==='resolve'){
      safe(a.role==='moderator' && a.id!==state.authorId && a.id!==state.decision?.by && !state.reports.some(r=>r.by===a.id),'separate reviewer required');
      safe(state.appeal?.status==='pending' && !state.resolution && actions.has(cmd.action) && codes.has(cmd.reason),'invalid appeal resolution');
      next.resolution={by:a.id,action:cmd.action,reason:cmd.reason};
      next.appeal={...state.appeal,status:'resolved'};
      next.visibility=cmd.action==='hide'?'hidden':'visible';
    } else { throw new Error('unsupported action'); }
    return freeze(next);
  }
  // Edits are new revisions, never silently inheriting an approval or erasing a moderation hold.
  function newRevision(state,a,newRevision) {
    actor(a);
    safe(a.id===state.authorId && Number.isSafeInteger(newRevision) && newRevision===state.messageRevision+1,'invalid edit');
    safe(state.visibility==='visible' && state.reports.length===0,'review open or history retained; edit requires separate server review');
    return freeze({...make(a,{id:state.messageId,lang:state.lang,revision:newRevision}),revision:state.revision+1});
  }
  // Public read excludes actor identifiers and internal records.
  function publicStatus(state){return freeze({visibility:state.visibility, revision:state.messageRevision});}
  return Object.freeze({make,apply,newRevision,publicStatus});
}
