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
   then enter a verse reference. For languages without a localized index,
   check that the Turkish destination is disclosed.
5. Recheck the 31 exact public guide paths and core asset MIME types over
   HTTP on the preview. Passing the local checks is not production approval
   or evidence of PWA, translation or editorial completion.

The Qur'an index in this change is localized in TR, EN, ES and AR. Its
interface language does not select a translation edition on Quran.com.
