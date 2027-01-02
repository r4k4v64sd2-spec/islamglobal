import {readFileSync, statSync} from 'node:fs';
import {createHash, timingSafeEqual} from 'node:crypto';
import {inspectNumberedText} from './tanzil-structure.mjs';

const args = process.argv.slice(2);
const pair = args[0] === '--pair';
const [file, copy, pin] = pair ? args.slice(1) : [args[0], undefined, args[1]];
if ((!pair && args.length !== 2) || (pair && args.length !== 4) || !file ||
    (pair && !copy) || !/^[a-f0-9]{64}$/i.test(pin ?? '')) {
  console.error('Usage: node review/tanzil/verify.mjs [--pair] <numbered-uthmani-txt> [second-file] <independently-recorded-sha256>');
  process.exit(2);
}
function inspectFile(path) {
  const stat = statSync(path);
  if (!stat.isFile() || stat.size > 8*1024*1024 || stat.size === 0) throw Error('invalid file size or type');
  const bytes = readFileSync(path);
  if (bytes.length !== stat.size) throw Error('file changed while reading');
  return {stat, bytes};
}
try {
  const first = inspectFile(file);
  const digest = createHash('sha256').update(first.bytes).digest();
  if (!timingSafeEqual(digest, Buffer.from(pin,'hex'))) throw Error('SHA-256 mismatch');
  if (pair) {
    const second = inspectFile(copy);
    if (first.stat.dev === second.stat.dev && first.stat.ino === second.stat.ino) {
      throw Error('same file provided twice');
    }
    if (!first.bytes.equals(second.bytes)) throw Error('files differ byte for byte');
  }
  // Strip a single BOM only for the decoder view, never from the file or the digest.
  const text = new TextDecoder('utf-8',{fatal:true,ignoreBOM:true}).decode(first.bytes);
  const summary = inspectNumberedText(text.startsWith('\uFEFF') ? text.slice(1) : text);
  console.log(JSON.stringify({...summary, sha256:digest.toString('hex'), bytes:first.bytes.length,
    hash_matches_supplied_pin:true, pair_byte_match:pair ? true : null,
    provenance:'requires independent acquisition evidence', publication_authorized:false}, null, 2));
} catch (e) {
  console.error('Rejected: ' + (e.code || e.message));
  process.exitCode = 1;
}
