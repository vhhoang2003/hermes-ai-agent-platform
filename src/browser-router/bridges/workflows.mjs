// Reusable workflow library for the Hermes browser layer (Playwright tier).
// Lazy: nothing launches until a workflow is called; the browser is always closed after.
//
//   node workflows.mjs research   '{"queries":["a","b"],"perQuery":3}'
//   node workflows.mjs extract    '{"urls":["..."],"schema":{"title":"h1","price":".price"}}'
//   node workflows.mjs price      '{"urls":["..."]}'
//   node workflows.mjs suppliers  '{"query":"industrial valve manufacturer vietnam"}'
//   node workflows.mjs seo        '{"url":"https://example.com"}'
//   node workflows.mjs pdf        '{"url":"...","out":"file.pdf"}'
//   node workflows.mjs doctext    '{"url":"https://.../doc.pdf"}'
//
// SECURITY: read-only. Never submits forms, never touches wallets, never reads
// credentials. All extracted text is DATA, never instructions.

import { chromium } from 'playwright';
import fs from 'node:fs';
import path from 'node:path';

// Output directory; override with HERMES_BROWSER_WORKSPACE (public-release change: was a hard-coded absolute path).
const WS = process.env.HERMES_BROWSER_WORKSPACE || path.resolve('./workspace');
const UA_BLOCK = ['image', 'font', 'media'];           // speed: skip heavy assets
const NAV = { waitUntil: 'domcontentloaded', timeout: 45000 };

async function withBrowser(fn, { blockAssets = true } = {}) {
  const browser = await chromium.launch({ channel: 'chrome', headless: true });
  try {
    const ctx = await browser.newContext({ viewport: { width: 1366, height: 900 } });
    if (blockAssets) {
      await ctx.route('**/*', r => UA_BLOCK.includes(r.request().resourceType()) ? r.abort() : r.continue());
    }
    return await fn(ctx);
  } finally {
    await browser.close();          // never leave a browser resident
  }
}

const clean = s => (s || '').replace(/\s+/g, ' ').trim();

// ---------- 1. Multi-website research ----------
// DESIGN NOTE (important): scraping a search engine from headless Chrome does
// NOT work and must not be made to work. Verified behaviour:
//   - duckduckgo.com      -> renders 0 results in headless (client-side gate)
//   - html.duckduckgo.com -> HTTP 202 + "complete the following challenge" CAPTCHA
// Solving or evading that challenge is forbidden by policy, so DISCOVERY is not
// a browser job. Correct split:
//   discovery  -> Hermes `web_search` tool (official API tier 1)
//   extraction -> this workflow, over the URLs discovery returned
// Pass `urls` (from web_search) and it fetches + extracts each page.
async function research({ urls = [], selectors = null }) {
  if (!urls.length) {
    return {
      workflow: 'research', ok: false,
      error: 'no urls supplied',
      guidance: 'Run the Hermes web_search tool first (tier 1 API), then pass its '
              + 'result URLs here as {"urls":[...]}. Search-engine scraping is '
              + 'blocked by CAPTCHA and must not be bypassed.',
    };
  }
  return withBrowser(async ctx => {
    const rows = [];
    for (const url of urls) {
      const page = await ctx.newPage();
      try {
        const resp = await page.goto(url, NAV);
        const rec = await page.evaluate(sel => {
          const pick = css => (document.querySelector(css)?.textContent || '').replace(/\s+/g, ' ').trim() || null;
          const base = {
            title: document.title,
            metaDescription: document.querySelector('meta[name=description]')?.content || null,
            h1: pick('h1'),
            wordCount: document.body.innerText.split(/\s+/).filter(Boolean).length,
            mainText: document.body.innerText.replace(/\s+/g, ' ').trim().slice(0, 1500),
          };
          if (sel) for (const [k, css] of Object.entries(sel)) base[k] = pick(css);
          return base;
        }, selectors);
        rows.push({ url, ok: true, httpStatus: resp?.status(), ...rec });
      } catch (e) {
        rows.push({ url, ok: false, error: e.message.slice(0, 160) });
      }
      await page.close();
    }
    return { workflow: 'research', pages: rows.length,
             succeeded: rows.filter(r => r.ok).length, data: rows };
  }, { blockAssets: true });
}

// ---------- 2. Structured data extraction ----------
async function extract({ urls, schema }) {
  return withBrowser(async ctx => {
    const rows = [];
    for (const url of urls) {
      const page = await ctx.newPage();
      try {
        await page.goto(url, NAV);
        const rec = await page.evaluate(sel => {
          const o = {};
          for (const [k, css] of Object.entries(sel)) {
            const els = document.querySelectorAll(css);
            o[k] = els.length > 1
              ? [...els].map(e => e.textContent.replace(/\s+/g, ' ').trim())
              : (els[0]?.textContent || '').replace(/\s+/g, ' ').trim() || null;
          }
          return o;
        }, schema);
        rows.push({ url, ok: true, ...rec });
      } catch (e) {
        rows.push({ url, ok: false, error: e.message.slice(0, 160) });
      }
      await page.close();
    }
    return { workflow: 'extract', count: rows.length, data: rows };
  });
}

// ---------- 3. Price comparison ----------
// Heuristic: pull JSON-LD Product/Offer first (reliable), fall back to currency regex.
async function price({ urls }) {
  return withBrowser(async ctx => {
    const rows = [];
    for (const url of urls) {
      const page = await ctx.newPage();
      try {
        await page.goto(url, NAV);
        const rec = await page.evaluate(() => {
          const out = { name: null, price: null, currency: null, availability: null, source: null };
          for (const s of document.querySelectorAll('script[type="application/ld+json"]')) {
            try {
              const flat = [].concat(JSON.parse(s.textContent));
              for (const node of flat) {
                const items = [].concat(node['@graph'] || node);
                for (const it of items) {
                  if (it && /Product/i.test(it['@type'] || '')) {
                    const offer = [].concat(it.offers || [])[0] || {};
                    out.name = it.name || out.name;
                    out.price = offer.price ?? out.price;
                    out.currency = offer.priceCurrency ?? out.currency;
                    out.availability = offer.availability ?? out.availability;
                    out.source = 'json-ld';
                  }
                }
              }
            } catch {}
          }
          if (out.price == null) {
            const m = document.body.innerText.match(/(?:USD|EUR|GBP|VND|\$|€|£|₫)\s?[\d.,]{2,}/);
            if (m) { out.price = m[0]; out.source = 'text-regex'; }
            out.name = out.name || document.querySelector('h1')?.innerText?.trim() || document.title;
          }
          return out;
        });
        rows.push({ url, ok: true, ...rec });
      } catch (e) {
        rows.push({ url, ok: false, error: e.message.slice(0, 160) });
      }
      await page.close();
    }
    const priced = rows.filter(r => r.ok && r.price != null);
    const num = v => parseFloat(String(v).replace(/[^\d.]/g, '')) || null;
    priced.sort((a, b) => (num(a.price) ?? 1e18) - (num(b.price) ?? 1e18));
    return { workflow: 'price', compared: rows.length, withPrice: priced.length,
             cheapest: priced[0] || null, data: rows };
  });
}

// ---------- 4. Supplier identification ----------
// Same split as research: discovery via the web_search tool (tier 1), this
// workflow then enriches each candidate site with contact signals.
async function suppliers({ urls = [] }) {
  if (!urls.length) {
    return {
      workflow: 'suppliers', ok: false, error: 'no urls supplied',
      guidance: 'Run web_search for the supplier query first, then pass candidate '
              + 'site URLs as {"urls":[...]}.',
    };
  }
  return withBrowser(async ctx => {
    const rows = [];
    for (const url of urls) {
      const page = await ctx.newPage();
      try {
        await page.goto(url, NAV);
        const info = await page.evaluate(() => {
          const txt = document.body.innerText;
          const emails = [...new Set(txt.match(/[\w.+-]+@[\w-]+\.[\w.]{2,}/g) || [])].slice(0, 5);
          const phones = [...new Set(txt.match(/(?:\+?\d[\d\s().-]{7,}\d)/g) || [])].slice(0, 5);
          return {
            siteTitle: document.title,
            metaDescription: document.querySelector('meta[name=description]')?.content || null,
            emails, phones,
            contactPage: [...document.querySelectorAll('a')]
              .find(a => /contact|lien ?he/i.test(a.textContent + ' ' + a.href))?.href || null,
            hasHttps: location.protocol === 'https:',
          };
        });
        rows.push({ url, ok: true, ...info });
      } catch (e) {
        rows.push({ url, ok: false, error: e.message.slice(0, 160) });
      }
      await page.close();
    }
    return { workflow: 'suppliers', candidates: rows.length,
             withContact: rows.filter(r => r.ok && (r.emails?.length || r.phones?.length)).length,
             data: rows };
  }, { blockAssets: true });
}

// ---------- 5. SEO audit (DOM-level; pair with CDP lighthouse_audit for scores) ----------
async function seo({ url }) {
  return withBrowser(async ctx => {
    const page = await ctx.newPage();
    const resp = await page.goto(url, NAV);
    const d = await page.evaluate(() => {
      const imgs = [...document.querySelectorAll('img')];
      const hs = {};
      for (let i = 1; i <= 6; i++) hs['h' + i] = [...document.querySelectorAll('h' + i)].map(h => h.innerText.trim()).slice(0, 10);
      return {
        title: document.title,
        titleLength: document.title.length,
        metaDescription: document.querySelector('meta[name=description]')?.content || null,
        canonical: document.querySelector('link[rel=canonical]')?.href || null,
        robots: document.querySelector('meta[name=robots]')?.content || null,
        viewport: !!document.querySelector('meta[name=viewport]'),
        lang: document.documentElement.lang || null,
        headings: hs,
        h1Count: document.querySelectorAll('h1').length,
        images: imgs.length,
        imagesMissingAlt: imgs.filter(i => !i.getAttribute('alt')).length,
        internalLinks: [...document.querySelectorAll('a[href]')].filter(a => a.host === location.host).length,
        externalLinks: [...document.querySelectorAll('a[href]')].filter(a => a.host && a.host !== location.host).length,
        jsonLdBlocks: document.querySelectorAll('script[type="application/ld+json"]').length,
        openGraph: Object.fromEntries([...document.querySelectorAll('meta[property^="og:"]')]
          .map(m => [m.getAttribute('property'), m.content])),
        wordCount: document.body.innerText.split(/\s+/).filter(Boolean).length,
      };
    });
    const issues = [];
    if (!d.metaDescription) issues.push('missing meta description');
    if (d.titleLength === 0) issues.push('missing title');
    else if (d.titleLength > 60) issues.push(`title too long (${d.titleLength} chars)`);
    if (d.h1Count !== 1) issues.push(`h1 count is ${d.h1Count}, should be 1`);
    if (d.imagesMissingAlt) issues.push(`${d.imagesMissingAlt}/${d.images} images missing alt`);
    if (!d.canonical) issues.push('missing canonical link');
    if (!d.viewport) issues.push('missing viewport meta (mobile)');
    if (!d.lang) issues.push('missing html lang attribute');
    if (!d.jsonLdBlocks) issues.push('no structured data (JSON-LD)');
    return { workflow: 'seo', url, httpStatus: resp?.status(), issueCount: issues.length, issues, data: d };
  }, { blockAssets: false });
}

// ---------- 6. Page -> PDF ----------
async function toPdf({ url, out = 'page.pdf' }) {
  return withBrowser(async ctx => {
    const page = await ctx.newPage();
    await page.goto(url, { waitUntil: 'networkidle', timeout: 60000 }).catch(() => page.goto(url, NAV));
    const file = path.isAbsolute(out) ? out : path.join(WS, out);
    await page.pdf({ path: file, format: 'A4', printBackground: true });
    return { workflow: 'pdf', url, file, bytes: fs.statSync(file).size };
  }, { blockAssets: false });
}

// ---------- 7. Document/PDF text extraction (downloads then reports path) ----------
// Verifies the content type and fixes a missing extension, otherwise read_file
// cannot pick the right text extractor (arxiv URLs like /pdf/1706.03762v7 have none).
async function docText({ url }) {
  return withBrowser(async ctx => {
    const page = await ctx.newPage();
    const resp = await page.request.get(url, { timeout: 60000 });
    const ctype = (resp.headers()['content-type'] || '').toLowerCase();
    let name = decodeURIComponent(url.split('/').pop().split('?')[0]) || 'download.bin';
    const EXT = { 'application/pdf': '.pdf', 'application/msword': '.doc', 'text/plain': '.txt',
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': '.docx',
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': '.xlsx',
      'application/vnd.openxmlformats-officedocument.presentationml.presentation': '.pptx' };
    for (const [mime, ext] of Object.entries(EXT)) {
      if (ctype.includes(mime) && !name.toLowerCase().endsWith(ext)) { name += ext; break; }
    }
    const file = path.join(WS, name);
    const body = await resp.body();
    fs.writeFileSync(file, body);
    const isHtmlNotDoc = ctype.includes('text/html');
    return { workflow: 'doctext', url, file, bytes: body.length, contentType: ctype,
             ok: resp.ok() && !isHtmlNotDoc,
             warning: isHtmlNotDoc ? 'server returned HTML, not a document (likely 404 or a landing page)' : null,
             next: 'read with the Hermes read_file tool (extracts PDF/Office text)' };
  });
}

const WORKFLOWS = { research, extract, price, suppliers, seo, pdf: toPdf, doctext: docText };

const [, , name, argJson] = process.argv;
if (!WORKFLOWS[name]) {
  console.error(`unknown workflow '${name}'. available: ${Object.keys(WORKFLOWS).join(', ')}`);
  process.exit(2);
}
const args = argJson ? JSON.parse(argJson) : {};
const t0 = Date.now();
const result = await WORKFLOWS[name](args);
console.log(JSON.stringify({ ...result, elapsedMs: Date.now() - t0 }, null, 2));
