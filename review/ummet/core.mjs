export function engine(data) {
  const ids = new Set(data.languages.map(l=>l.id));
  if(ids.size!==181 || data.languages.length!==181) throw Error('Dil envanteri hatası');
  const languages = new Map(data.languages.map(l=>[l.id,l]));
  const check = id=>{if(!ids.has(id))throw Error('Bilinmeyen dil');};
  const normalize=t=>t.normalize('NFC').trim();
  const sourceText=t=>{if(typeof t!=='string'||!t.trim()||Array.from(t).length>500)throw Error('1–500 karakter arası yazın');return t;};
  const scripture=t=>/(?:kur['’]?an|qur['’]?an|hadis|hadith|ayet|آية|حديث|القرآن|\b\d{1,3}:\d{1,3}\b)/iu.test(t);
  const privacy=t=>/(?:[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}|\b[A-Z]{2}\d{2}(?:\s?[A-Z0-9]){12,30}\b|(?:\+?\d[\s().-]*){9,})/iu.test(t);
  function create(text,source,kind='chat'){
    check(source);sourceText(text);
    if(!['chat','source'].includes(kind))throw Error('Geçersiz tür');
    if(privacy(text))throw Error('Kişisel veri veya ödeme bilgisi algılandı; paylaşmayın.');
    let classification=kind==='source'||scripture(text)?'source':'chat';
    return Object.freeze({text,source,kind:classification});
  }
  function read(message,target){
    check(message.source);check(target);sourceText(message.text);
    if(message.source===target)return {mode:'original',text:message.text,lang:target};
    if(message.kind!=='chat'||scripture(message.text))return {mode:'source_pending',text:message.text,lang:message.source};
    // Exact selected source match only. No automatic guessing or semantic substitution.
    for(const phrase of Object.values(data.phrases)){
      if(Object.hasOwn(phrase,message.source)&&normalize(phrase[message.source])===normalize(message.text)&&Object.hasOwn(phrase,target))
        return {mode:'draft_phrase',text:phrase[target],lang:target};
    }
    return {mode:'pending',text:message.text,lang:message.source};
  }
  return Object.freeze({languages,create,read});
}
