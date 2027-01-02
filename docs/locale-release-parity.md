# IslamGlobal locale preview release check

The source-only `site/` archive from the flagship workflow is a test artifact,
not a drop-in replacement for the existing Cloudflare site. Do not promote it
directly to production.

Before moving a locale change forward:

1. Build a separate preview from the exact reviewed commit and an approved,
   pinned copy of the existing production assets and route configuration.
   Maintain the original locale guide URLs, including `/lang/zh-Hans` and
   `/lang/zh-Hant`. Do not remove the guides' `noindex` flags. A guide is not an
   approved full lesson or Qur'an translation.
2. Run `python3 scripts/check_legacy_locale_parity.py PREVIEW_DIRECTORY`.
   It rejects absent or fallback guide HTML, the wrong language/direction,
   and missing or invalid core assets. It deliberately fails against the
   current source-only `site/` tree. Verify exact source checksums separately.
3. Run `python3 scripts/release_dependencies.py --strict --root PREVIEW_DIRECTORY`.
   The compatibility page at `/curriculum-legacy` distinguishes the
   historical public snapshot from the current catalogue; both links must
   remain usable. The historical content is linked, not copied into the new
   site or labeled as newly reviewed.
   Verify existing Cloudflare routing and rollback backup separately.
4. Test the actual preview endpoint using
   `node scripts/check_http_routes.mjs PREVIEW_ORIGIN` and run the browser
   suite (set `TEST_BASE_URL` to the same preview). From the directory, open
   Spanish and Arabic and follow the Qur'an card, check language/direction,
   then enter a verse reference. Verify all 33 locale directory journeys,
   cross-language verse selection, RTL and unknown-locale fallback.
5. Recheck the 31 exact public guide paths and core asset MIME types over
   HTTP on the preview. Passing the local checks is not production approval
   or evidence of PWA, translation or editorial completion.

The draft Qur'an index interface has 33 source routes (all currently registered locales); confirm exact-head CI before accepting this count. Its
interface language does not select a translation edition on Quran.com.


## 2026-12-10 Manila — deployed preview observation

Read-only observation of `https://6134a66f.islamglobal.pages.dev` (Cloudflare preview deployment 6134a66f, metadata associates it with 1c628ef71d0a14d12a7461a55e78901cc2f459f406533d5c4b90216fc1e091ec). Canonical production deployment 3a7a3868 is separate and unchanged. The preview content extractor returned distinct guide titles and localized introductory text with `noindex,follow` for all 31 existing /lang/ routes:

am ar bn de es fa fil fr ha hi id it ja ko ms nl pa pl pt ru so sw ta te th uk ur uz vi zh-Hans zh-Hant.

The extractor normalizes both Chinese language metadata values to zh; their separate simplified/traditional bodies were observed. Raw HTML direction, original asset checksums, keyboard, browser viewport, and real audio playback were not verified by this observation. /curriculum-legacy returned the archive information page, /discover returned the distinct directory and production canonical, and /dinle returned the player interface (playback NOT RUN). Production /sitemap.xml, /llms.txt, /discover and /dinle.html returned the generic home content in the extractor. Production /dinle returned a player interface, not playback proof.

A trial change 8625340373ebd80a5f5fe3d53a1afde2424125a3b4e7c8645c42fd7413436f94 added direct local guide links to the source-only languages page, but exact-head CI failed (source dependency audit rejects absent local guide files; a new test assertion also failed). The source-only link and test edits are reverted in the following corrective commit. Keep the existing strict source/assembled-preview gates: do not weaken them to make CI green. The next implementation step is approved raw asset recovery with provenance, then direct guide links only once the exact candidate contains the corresponding files. Do not promote this observation or any CI result to production approval or full 33-language completion.

## 2026-12-16 — stronger HTTP release gate
The existing route contract script now includes the 181-target language page and JSON, checks count, unique identifiers and unverified translation status, and verifies the declared framing, base URI, MIME-sniffing, cross-domain and referrer policies on real Pages origins. Synthetic negative fixtures must fail. Local static tests do not imply edge-header enforcement. Actual preview and human approval remain required; no live deployment.


## 2026-12-17 — daily education and offline downloads on hosted preview
The existing HTTP release gate now includes four new routes: daily spiritual education, its offline document, offline library and the ilim-irfan document. It validates route identity, ordered theme IDs against source, standalone resources and exact SHA-256 of both served download files against the checked-out source revision. Same-origin .html canonicalization is allowed only to the matching clean path; unrelated redirects remain failures. Existing header, noindex and legacy gates remain. The source-only CI is not production acceptance: run this command on an assembled, exact-revision Pages preview, then review actual device, audio, licensing, qualified scholarly approval and rollback separately. The four real HTML source bodies and eight negative marker/count/resource cases passed in an isolated JS validator; full Node HTTP and hash tests await new CI. No production or preview changed.
