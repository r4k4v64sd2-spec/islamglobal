import {acceptFormat} from "./book-format-gate.mjs";
const SHA=/^[a-f0-9]{64}$/;
const nonempty=x=>typeof x==="string"&&x.trim().length>0;
export function canPublishBookMode(record, language, mode, p, matrix) {
 if (!record || record.kind === "directory_or_research" || !p || !matrix?.target_languages?.some(x=>x.iso6393===language)) return false;
 if (!matrix.record_candidates.some(x=>x.id===record.id) || !matrix.modes.includes(mode) || p.iso6393!==language || p.record_id!==record.id || p.mode!==mode) return false;
 if (!SHA.test(p.original_edition_sha256||"") || !SHA.test(p.translated_text_sha256||"") || p.reviewed_text_sha256!==p.translated_text_sha256 || p.format_text_sha256!==p.translated_text_sha256) return false;
 if(p.source_unchanged!==true||p.edition_complete!==true||p.translation_rights_verified!==true||!nonempty(p.translation_rights_evidence)||p.translation_review_verified!==true||!nonempty(p.native_review_evidence)||!nonempty(p.scholarship_evidence)||p.native_and_scholarly_independent!==true) return false;
 if(p.fallback_used===true||p.critical_errors!==0||p.original_source_bound!==true) return false;
 if(mode!=="audio") return acceptFormat(record,mode,p);
 if(p.audio_rights_verified!==true||!nonempty(p.audio_rights_evidence)||p.rights_scope?.audio!==true||p.audio_sha256!==p.test_sha256||!SHA.test(p.audio_sha256||"")||p.audio_text_sha256!==p.translated_text_sha256||p.complete_audio_coverage!==true||p.audio_opened!==true||p.audio_sync_verified!==true||p.native_listening_verified!==true||!nonempty(p.listening_review_evidence))return false;
 if(record.id==="catalogue-034"){if(p.content_kind==="original_quran_recitation"){if(language!=="ara"||p.audio_kind!=="human"||p.qari_review_verified!==true||!nonempty(p.qari_review_evidence))return false;}else if(p.content_kind!=="translated_meaning"||language==="ara"||p.meal_audio_disclosed!==true||p.meal_edition_review_verified!==true)return false;}
 if(p.audio_kind==="human")return p.narrator_permission_verified===true&&nonempty(p.narrator_permission_evidence);
 if(p.audio_kind!=="synthetic"||p.is_arabic_quran_recitation===true||p.synthetic_disclosed!==true||p.voice_license_verified!==true||!nonempty(p.voice_license_evidence)||p.no_unconsented_impersonation!==true||p.exact_model_language_verified!==true)return false;
 return true;
}
export function validateMatrix(m) {
 const errs=[];
 if(m.target_languages.length!==181||new Set(m.target_languages.map(x=>x.iso6393)).size!==181)errs.push("language identities");
 if(new Set(m.record_candidates.map(x=>x.id)).size!==m.record_candidates.length||m.record_candidates.some(x=>x.kind==="directory_or_research"))errs.push("record identities");
 if(m.modes.join(",")!=="read,download,print,audio"||m.default_cells_state!=="open"||m.overrides.length!==0||m.counts.approved_cells!==0)errs.push("false coverage");
 if(m.counts.planning_rows!==m.record_candidates.length*181||m.counts.planning_cells!==m.counts.planning_rows*4)errs.push("counts");
 if(m.tts_model_list.rows.length!==181||m.tts_model_list.rows.some(x=>x.approved)||m.tts_model_list.exact_listed+m.tts_model_list.variant_candidate_only+m.tts_model_list.not_exact_or_variant!==181)errs.push("speech evidence");
 return errs;
}
