// Review only. Structural checks cannot establish Qur'an authenticity.
export const SURAH_COUNTS=Object.freeze([7,286,200,176,120,165,206,75,129,109,123,111,43,52,99,128,111,110,98,135,112,78,118,64,77,227,93,88,69,60,34,30,73,54,45,83,182,88,75,85,54,53,89,59,37,35,38,29,18,45,60,49,62,55,78,96,29,22,24,13,14,11,11,18,12,12,30,52,52,44,28,28,20,56,40,31,50,40,46,42,29,19,36,25,22,17,19,26,30,20,15,21,11,8,8,19,5,8,8,11,11,8,3,9,5,4,7,3,6,3,5,4,5,6]);

// This checks shape and required notice fields only. The original bytes stay intact.
const arabicText = /^(?:(?=\p{Script_Extensions=Arabic})[\p{Letter}\p{Mark}]|[\u06de\u06e9\u200c\u200d ])+$/u;
const hasLetter = /(?=\p{Script=Arabic})\p{Letter}/u;

function inspectNotice(comments) {
  const rows = comments.map(s => s.slice(1).trim());
  const titles = rows.filter(s => /^Tanzil Quran Text\b/i.test(s));
  const licenses = rows.filter(s => /^(?:License\s*:|Creative Commons\b)/i.test(s));
  // Keep the variant and version together. A reference somewhere else is insufficient.
  if (titles.length !== 1 ||
      !/^Tanzil Quran Text\s*\(\s*Uthmani\s*,\s*(?:Version\s+|v)1\.1\s*\)$/i.test(titles[0])) {
    throw Error('expected one Uthmani version 1.1 title');
  }
  if (licenses.length !== 1 ||
      !/^(?:License\s*:\s*)?Creative Commons Attribution 3\.0$/i.test(licenses[0])) {
    throw Error('missing or ambiguous license');
  }
  const notice = rows.join(' ');
  if (!rows.some(s => /^Copyright\s+(?:\(C\)|©)\s+(?:(?:\d{4})(?:[-–]\d{4})?\s+)?Tanzil Project$/i.test(s)) ||
      !/(?:^|\s)https?:\/\/(?:www\.)?tanzil\.net(?:\/(?:updates\/?)?)?(?=\s|$)/i.test(notice) ||
      !/\bverbatim copies\b/i.test(notice) ||
      !/\bchanging it is not allowed\b/i.test(notice)) {
    throw Error('missing publisher, source or use restrictions');
  }
}

export function inspectNumberedText(text) {
  if (typeof text !== 'string') throw Error('invalid text');
  const lines = text.split(/\r?\n/);
  let surah = 1, ayah = 1, verses = 0, phase = 'before';
  const notice = [];
  // The publisher's numbered export encloses its final copyright block with
  // two # + 68 '=' rules. Do not treat arbitrary # lines as comments.
  const rule = '#' + '='.repeat(68);
  const heading = '# PLEASE DO NOT REMOVE OR CHANGE THIS COPYRIGHT BLOCK';
  let opening = -1, closed = false;
  for (const [idx, line] of lines.entries()) {
    if (line === rule) {
      if (verses !== 6236 || closed) throw Error('unexpected copyright separator');
      if (opening === -1) {
        if (notice.length !== 1 || notice[0] !== heading || lines[idx - 1] !== heading) {
          throw Error('unexpected copyright heading');
        }
        opening = idx;
      } else {
        if (idx <= opening + 1) throw Error('empty copyright block');
        closed = true;
      }
      continue;
    }
    if (closed && line !== '') throw Error('data after copyright block');
    if (line === '' || /^#(?:[ \t]|$)/.test(line)) {
      if (phase === 'verses') phase = 'after';
      if (line.startsWith('#')) notice.push(line);
      continue;
    }
    const m = /^(\d{1,3})\|(\d{1,3})\|([^|]+)$/.exec(line);
    if (!m || phase === 'after') throw Error('invalid row or intervening comment at line ' + (idx+1));
    if (surah > 114 || m[1] !== String(surah) || m[2] !== String(ayah)) {
      throw Error('unexpected verse number at line ' + (idx+1));
    }
    if (!hasLetter.test(m[3]) || !arabicText.test(m[3])) throw Error('unexpected verse text at line ' + (idx+1));
    phase = 'verses';
    verses++;
    ayah++;
    if (ayah > SURAH_COUNTS[surah-1]) { surah++; ayah = 1; }
  }
  if (verses !== 6236 || surah !== 115) throw Error('incomplete verse sequence');
  if ((opening !== -1 || notice.includes(heading)) && !closed) throw Error('unclosed copyright block');
  inspectNotice(notice);
  return {surahs:114, verses, format:'numbered_txt', version:'1.1', script:'Uthmani',
          structure:'pass', authenticity:'not_established', scholarly_review:'pending'};
}
