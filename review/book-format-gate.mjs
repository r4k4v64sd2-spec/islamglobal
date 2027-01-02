export function acceptFormat(record, mode, proof) {
  const modes = new Set(["read","download","print"]);
  if (!modes.has(mode) || !record || record.kind === "directory_or_research" || !proof) return false;
  if (proof.record_id !== record.id || proof.mode !== mode || typeof proof.edition !== "string" || !proof.edition.trim()) return false;
  if (proof.source_binding_verified !== true || proof.source_url !== record.source || !/^[a-f0-9]{64}$/.test(proof.sha256 || "")) return false;
  if (proof.rights_verified !== true || proof.rights_scope?.[mode] !== true || typeof proof.rights_evidence !== "string" || !proof.rights_evidence.trim()) return false;
  if (proof.scholarship_verified !== true || typeof proof.scholarship_evidence !== "string" || !proof.scholarship_evidence.trim()) return false;
  if (!/^[a-z]{3}$/.test(proof.iso6393 || "") || proof.language_review_verified !== true || !proof.language_review_evidence) return false;
  if (proof.edition_complete !== true || proof.test_sha256 !== proof.sha256) return false;
  if (mode === "read") return proof.reader_verified === true && proof.accessibility_verified === true && proof.rtl_if_applicable_verified === true && proof.offline_behavior_verified === true;
  if (mode === "download") return proof.file_opened === true && proof.integrity_verified === true;
  return proof.print_preview_passed === true && proof.resolution_layout_verified === true && proof.fonts_or_original_scan_verified === true && proof.no_fake_upscale === true;
}
export function validateManifest(m) {
  const errors = [];
  if (m.language_target !== 181) errors.push("language target");
  if (new Set(m.records.map(r=>r.id)).size !== m.records.length) errors.push("duplicate id");
  if(m.records.some(r=>!r.title || !r.source.startsWith("https://"))) errors.push("missing source");
  for(const r of m.records) {
    if(r.kind==="directory_or_research" ? r.formats!==null : !["read","download","print"].every(k=>r.formats?.[k]?.status==="pending")) errors.push(r.id+" mode");
    if(r.rights!=="pending"||r.scholarly_review!=="pending") errors.push(r.id+" false approval");
  }
  for(const s of m.source_series) for(const v of s.volumes) {
    if(v.public_download_approved || v.print_quality_verified) errors.push("false volume approval");
    if(v.download_file_verified && (!v.private_intake || !/^[a-f0-9]{64}$/.test(v.private_intake.sha256 || "") || !Number.isInteger(v.private_intake.pages) || v.private_intake.pages <= 0 || v.private_intake.all_page_dimensions_positive !== true)) errors.push("unverified private volume");
  }
  return errors;
}
