// Review only. Structural checks cannot establish Qur'an authenticity.
export const SURAH_COUNTS=Object.freeze([7,286,200,176,120,165,206,75,129,109,123,111,43,52,99,128,111,110,98,135,112,78,118,64,77,227,93,88,69,60,34,30,73,54,45,83,182,88,75,85,54,53,89,59,37,35,38,29,18,45,60,49,62,55,78,96,29,22,24,13,14,11,11,18,12,12,30,52,52,44,28,28,20,56,40,31,50,40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,4,5,6]);
export function inspectNumberedText(text){
 if(typeof text!=='string')throw Error('invalid text');
 // Inspect only. Do not rewrite the source bytes, newline sequence or Unicode.
 const lines=text.split(/\r?\n/);let surah=1,ayah=1,verses=0,phase='before',notice=[];
 for(let i=0;i<lines.length;i++){
  const line=lines[i];
  if(line===''||/^#[\x20\t]/.test(line)||line==='#'){
   if(phase==='verses')phase='after';
   if(line.startsWith('#'))notice.push(line);
   continue;
  }
  const m=/^(\d{1,3})\|(\d{1,3})\|([^|]+)$/.exec(line);
  if(!m||phase==='after')throw Error('invalid row or intervening comment at line '+(i+1));
  if(surah>114||m[1]!==String(surah)||m[2]!==String(ayah))throw Error('unexpected verse number at line '+(i+1));
  if(!/\p{Script=Arabic}/u.test(m[3])||!/^[\p{Script=Arabic}\p{Mark}\u200c\u200d\x20]+$/u.test(m[3]))throw Error('unexpected text characters at line '+(i+1));
  phase='verses';verses++;ayah++;
  if(ayah>SURAH_COUNTS[surah-1]){surah++;ayah=1;}
 }
 if(verses!==6236||surah!==115)throw Error('incomplete verse sequence');
 const n=notice.join('\n');
 if(!/Tanzil Quran Text/i.test(n)||!/(?:version\s*1\.1|v1\.1)\b/i.test(n)||!/Uthmani/i.test(n)||!/Copyright.*Tanzil Project/i.test(n)||!/Creative Commons Attribution 3\.0/i.test(n)||!/tanzil\.net/i.test(n)||!/(?:verbatim|changing it is not allowed)/i.test(n))throw Error('required publisher version/license notice missing');
 return {surahs:114,verses,format:'numbered_txt',version:'1.1',script:'Uthmani',structure:'pass',authenticity:'not_established',scholarly_review:'pending'};
}
