#!/usr/bin/env node
/**
 * Q1 OPTIONAL browser checks (review/qwen-q1/browser).
 * Uses an EXISTING Playwright install only; never installs anything, never
 * requires network beyond the configured LOCAL target. Without config or
 * without Playwright it writes a BLOCKED report and exits 0 (never breaks CI).
 * ARIA/keyboard checks are proxies, NOT screen-reader tests; TV arrow-key
 * checks are heuristics, NOT physical remote tests. License: MIT.
 *
 * Run: node browser/q1-browser.mjs browser/config.sample.json [out/report.browser.json]
 */
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, resolve } from "node:path";

const PASS = "PASS", FAIL = "FAIL", NOT_RUN = "NOT RUN", BLOCKED = "BLOCKED";
const VIEWPORTS = [
  { id: "pwa320", width: 320, height: 568, tv: false },
  { id: "pwa375", width: 375, height: 667, tv: false },
  { id: "pwa768", width: 768, height: 1024, tv: false },
  { id: "pwa1440", width: 1440, height: 900, tv: false },
  { id: "tv720", width: 1280, height: 720, tv: true },
  { id: "tv1080", width: 1920, height: 1080, tv: true },
  { id: "tv4k", width: 3840, height: 2160, tv: true }
];
const checks = [];
const add = (id, status, details, category) =>
  checks.push({ id, status, details, ...(category ? { category } : {}) });

function finish(outPath, code) {
  const summary = { [PASS]: 0, [FAIL]: 0, [NOT_RUN]: 0, [BLOCKED]: 0 };
  for (const c of checks) summary[c.status] += 1;
  mkdirSync(dirname(resolve(outPath)), { recursive: true });
  writeFileSync(outPath, JSON.stringify({
    kit: "qwen-q1-browser", generated_at_utc: new Date().toISOString(),
    note: "Proxies only. Screen reader / physical TV remote / physical device remain NOT RUN manual scenarios.",
    summary, checks
  }, null, 2) + "\n");
  for (const c of checks) console.log(`${c.status.padEnd(8)} ${c.id}  ${c.details}`);
  console.log("SUMMARY " + Object.entries(summary).map(([k, v]) => `${k}=${v}`).join("  "));
  console.log("report: " + outPath);
  process.exit(code);
}

function blockAll(reason) {
  for (const vp of VIEWPORTS) {
    add(`browser.overflow.${vp.id}`, BLOCKED, reason);
    add(`browser.keyboard.${vp.id}`, BLOCKED, reason);
    if (vp.tv) add(`browser.tv_arrows.${vp.id}`, BLOCKED, reason);
  }
  for (const id of ["browser.lang_dir", "browser.a11y_names", "browser.landmarks",
                    "browser.live_region", "browser.offline", "browser.loading",
                    "browser.longword"]) add(id, BLOCKED, reason);
}

const cfgPath = process.argv[2];
const outPath = process.argv[3] || "out/report.browser.json";
if (!cfgPath || !existsSync(cfgPath)) {
  blockAll("config_not_provided: pass a config JSON pointing at a LOCAL preview URL");
  finish(outPath, 0);
}
let cfg;
try { cfg = JSON.parse(readFileSync(cfgPath, "utf8")); }
catch (err) { blockAll("config_invalid_json: " + err.message); finish(outPath, 0); }


const localHosts = new Set(["localhost", "127.0.0.1", "[::1]", "::1"]);
const permitted = u => { try { const x = new URL(u); return ["http:", "https:"].includes(x.protocol) && localHosts.has(x.hostname) && !x.username && !x.password; } catch { return false; } };
if (!permitted(cfg.target_url) || (cfg.locales || []).some(x => !permitted(x.url || cfg.target_url))) {
  blockAll("target_rejected: only local targets allowed (no production probing)");
  finish(outPath, 0);
}

let chromium = null;
for (const mod of ["playwright", "playwright-core"]) {
  try { chromium = (await import(mod)).chromium; break; } catch { /* try next */ }
}
if (!chromium) {
  blockAll("playwright_not_installed: use the repo's existing Playwright if present; nothing was installed");
  finish(outPath, 0);
}

const sel = cfg.selectors || {};
const timeout = cfg.timeout_ms || 15000;
const locales = Array.isArray(cfg.locales) && cfg.locales.length
  ? cfg.locales : [{ tag: "en", dir: "ltr", url: cfg.target_url }];
const stress = (cfg.stress_strings && cfg.stress_strings[0]) ||
  "Donaudampfschifffahrtsgesellschaftskapitänsmützenabzeichen";
const browser = await chromium.launch();

async function openPage(vp, url) {
  const context = await browser.newContext({
    viewport: { width: vp.width, height: vp.height }, deviceScaleFactor: 1
  });
  await context.route("**/*", route => permitted(route.request().url()) ? route.continue() : route.abort());
  const page = await context.newPage();
  await page.goto(url, { waitUntil: "domcontentloaded", timeout });
  return { context, page };
}

for (const vp of VIEWPORTS) {
  let context = null;
  try {
    const opened = await openPage(vp, locales[0].url || cfg.target_url);
    context = opened.context;
    const page = opened.page;
    try {
      const over = await page.evaluate(() =>
        document.documentElement.scrollWidth - document.documentElement.clientWidth);
      add(`browser.overflow.${vp.id}`, over > 1 ? FAIL : PASS,
        `horizontal overflow ${over}px at ${vp.width}px`, over > 1 ? "INCONSISTENT" : undefined);
    } catch (err) { add(`browser.overflow.${vp.id}`, FAIL, String(err)); }
    try {
      let focused = 0, ring = 0;
      for (let i = 0; i < 40; i++) {
        await page.keyboard.press("Tab");
        const info = await page.evaluate(() => {
          const el = document.activeElement;
          if (!el || el === document.body) return null;
          const cs = getComputedStyle(el);
          const visible = (cs.outlineStyle !== "none" && parseFloat(cs.outlineWidth) > 0)
            || cs.boxShadow !== "none";
          return { tag: el.tagName, visible };
        });
        if (info) { focused += 1; if (info.visible) ring += 1; }
      }
      add(`browser.keyboard.${vp.id}`, focused > 0 && ring > 0 ? PASS : FAIL,
        `tab sweep: ${focused} focus stops, ${ring} with visible ring (proxy)`);
    } catch (err) { add(`browser.keyboard.${vp.id}`, FAIL, String(err)); }
    if (vp.tv) {
      try {
        let moves = 0, prev = "";
        for (const key of ["ArrowRight", "ArrowDown", "ArrowLeft", "ArrowUp",
                           "ArrowRight", "Enter", "Escape"]) {
          await page.keyboard.press(key);
          const cur = await page.evaluate(() => {
            const el = document.activeElement;
            return el ? el.tagName + ":" + (el.textContent || "").slice(0, 24) : "";
          });
          if (cur && cur !== prev) moves += 1;
          prev = cur;
        }
        add(`browser.tv_arrows.${vp.id}`, moves > 0 ? PASS : FAIL,
          `arrow/enter heuristic: ${moves} focus changes (not a physical remote test)`);
      } catch (err) { add(`browser.tv_arrows.${vp.id}`, FAIL, String(err)); }
    }
    if (vp.id === "pwa375") {
      for (const loc of locales) {
        try {
          await page.goto(loc.url || cfg.target_url, { waitUntil: "domcontentloaded", timeout });
          const attrs = await page.evaluate(() => ({
            lang: document.documentElement.getAttribute("lang") || "",
            dir: document.documentElement.getAttribute("dir") || "ltr"
          }));
          const ok = attrs.lang.toLowerCase().startsWith(loc.tag.toLowerCase().split("-")[0])
            && attrs.dir === loc.dir;
          add(`browser.lang_dir.${loc.tag}`, ok ? PASS : FAIL,
            `html lang="${attrs.lang}" dir="${attrs.dir}" expected ${loc.tag}/${loc.dir}`);
        } catch (err) { add(`browser.lang_dir.${loc.tag}`, FAIL, String(err)); }
      }
      try {
        await page.goto(locales[0].url || cfg.target_url, { waitUntil: "domcontentloaded", timeout });
        const unnamed = await page.evaluate(() => {
          const els = [...document.querySelectorAll("a,button,[role=button]")];
          return els.filter(el => !(el.getAttribute("aria-label")
            || (el.textContent || "").trim() || el.getAttribute("title"))).length;
        });
        add("browser.a11y_names", unnamed === 0 ? PASS : FAIL,
          `${unnamed} interactive elements without accessible name (proxy)`);
        const landmarks = await page.evaluate(() =>
          document.querySelectorAll("main,nav,header,[role=main],[role=navigation]").length);
        add("browser.landmarks", landmarks > 0 ? PASS : FAIL, `${landmarks} landmarks (proxy)`);
        if (sel.live_region) {
          const live = await page.evaluate(s => document.querySelectorAll(s).length, sel.live_region);
          add("browser.live_region", live > 0 ? PASS : FAIL, `${live} live regions (proxy)`);
        } else add("browser.live_region", NOT_RUN, "selector_not_configured");
      } catch (err) {
        add("browser.a11y_names", FAIL, String(err));
        add("browser.landmarks", FAIL, String(err));
        add("browser.live_region", FAIL, String(err));
      }
      if (sel.offline_banner) {
        try {
          await context.setOffline(true);
          try { await page.reload({ waitUntil: "domcontentloaded", timeout }); } catch { /* expected */ }
          const visible = await page.evaluate(s => {
            const el = document.querySelector(s);
            return !!el && el.getBoundingClientRect().height > 0;
          }, sel.offline_banner);
          add("browser.offline", visible ? PASS : FAIL, "offline banner visible=" + visible);
          await context.setOffline(false);
        } catch (err) { add("browser.offline", FAIL, String(err)); await context.setOffline(false); }
      } else add("browser.offline", NOT_RUN, "selector_not_configured");
      if (sel.loading) {
        try {
          await page.route("**/*", async route => {
            if (!permitted(route.request().url())) { await route.abort(); return; }
            if (route.request().resourceType() === "document") { await route.continue(); return; }
            await new Promise(r => setTimeout(r, 1200));
            await route.continue();
          });
          const nav = page.goto(locales[0].url || cfg.target_url, { waitUntil: "commit", timeout });
          await page.waitForTimeout(400);
          const loading = await page.evaluate(s => {
            const el = document.querySelector(s);
            return !!el && el.getBoundingClientRect().height > 0;
          }, sel.loading);
          await nav;
          await page.unroute("**/*");
          add("browser.loading", loading ? PASS : FAIL, "loading indicator during delayed load=" + loading);
        } catch (err) { add("browser.loading", FAIL, String(err)); }
      } else add("browser.loading", NOT_RUN, "selector_not_configured");
      if (sel.longword_target) {
        try {
          const over = await page.evaluate(({ s, text }) => {
            const el = document.querySelector(s);
            if (!el) return null;
            el.textContent = text;
            return el.scrollWidth - el.clientWidth;
          }, { s: sel.longword_target, text: stress });
          if (over === null) add("browser.longword", FAIL, "longword_target not found");
          else add("browser.longword", over > 1 ? FAIL : PASS,
            `stress word overflow ${over}px (visual judgement stays manual)`);
        } catch (err) { add("browser.longword", FAIL, String(err)); }
      } else add("browser.longword", NOT_RUN, "selector_not_configured");
    }
    await context.close();
  } catch (err) {
    add(`browser.overflow.${vp.id}`, BLOCKED, "goto failed: " + String(err));
    add(`browser.keyboard.${vp.id}`, BLOCKED, "goto failed");
    if (vp.tv) add(`browser.tv_arrows.${vp.id}`, BLOCKED, "goto failed");
    if (context) await context.close().catch(() => {});
  }
}
await browser.close();
finish(outPath, checks.some(c => c.status === FAIL) ? 1 : 0);
