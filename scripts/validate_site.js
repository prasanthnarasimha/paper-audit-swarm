#!/usr/bin/env node
'use strict';

/**
 * Zero-dependency QA validator for the static GitHub Pages walkthrough site.
 * Checks:
 *   1. `docs/assets/app.js` loads cleanly & every `ready` page exists on disk.
 *   2. `app.stashProtected` leaves 0 leftover `$`/fence tokens, 0 odd backticks,
 *      and balanced `<details>` / `</details>` tags across all ready `docs/*.md`.
 *   3. Every relative `.md` link and `#anchor` across `docs/*.md` + `README.md` resolves.
 *   4. Hygiene: no `file://` URLs, no `\amalg`/`\Sha`, no common OCR garble.
 *   5. Optional `--strict-templates`: checks canonical headings on debates,
 *      failure analyses, and formal audits.
 */

const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');
const DOCS = path.join(ROOT, 'docs');
const STRICT = process.argv.includes('--strict-templates');

const errors = [];
function fail(msg) { errors.push(msg); }

const appPath = path.join(DOCS, 'assets', 'app.js');
if (!fs.existsSync(appPath)) {
  console.error('Missing docs/assets/app.js');
  process.exit(1);
}
const app = require(appPath);
const readyPages = app.PAGES.filter((p) => p.status === 'ready');
const pageByFile = new Map(app.PAGES.map((p) => [path.basename(p.file), p]));

let totalTokens = 0;
let totalLinks = 0;
const anchorsByFile = new Map();

function collectAnchors(md) {
  const slugify = app.makeSlugger();
  const anchors = new Set();
  const stashed = app.stashProtected(md);
  for (const line of stashed.text.split('\n')) {
    const m = line.match(/^#{1,6}\s+(.*)$/);
    if (m) anchors.add(slugify(m[1].replace(/<[^>]+>/g, '').trim()));
  }
  return anchors;
}

// 1 & 2. Check all ready pages
for (const page of readyPages) {
  const filePath = path.join(DOCS, page.file.replace(/^\.\//, ''));
  if (!fs.existsSync(filePath)) {
    fail(`Missing ready page file: ${page.file}`);
    continue;
  }
  const md = fs.readFileSync(filePath, 'utf8');
  const stashed = app.stashProtected(md);
  totalTokens += stashed.tokens.length;

  // Check leftover standalone $ or fences outside code/math tokens
  const stripped = stashed.text.replace(/\\\$/g, '');
  if (/```|~~~/.test(stripped)) fail(`Unclosed code fence in ${page.file}`);
  if (/`/.test(stripped)) fail(`Odd/unclosed inline backtick in ${page.file}`);
  const openDetails = (md.match(/<details\b/gi) || []).length;
  const closeDetails = (md.match(/<\/details>/gi) || []).length;
  if (openDetails !== closeDetails) {
    fail(`Unbalanced <details> (${openDetails} open vs ${closeDetails} close) in ${page.file}`);
  }

  // Hygiene
  const fileUrlCount = (md.match(/file:\/\//g) || []).length;
  if (fileUrlCount > 0) {
    const nonPolicy = md.split('\n').filter((l) => l.includes('file://') && !/policy|protocol|Zero `file:\/\/`/i.test(l));
    if (nonPolicy.length > 0) fail(`Unexpected file:// URL(s) in ${page.file} (${nonPolicy.length})`);
  }
  if (/\\amalg\b|\\Sha\b/.test(md)) fail(`Unsupported macro (\\amalg or \\Sha) in ${page.file}`);
  if (/[ĄĆ♣Ű]/.test(md)) fail(`Likely OCR artifact character in ${page.file}`);

  anchorsByFile.set(path.basename(filePath), collectAnchors(md));

  // Optional strict template checks
  if (STRICT) {
    const base = path.basename(filePath);
    if (/^phase-\d+-debate\.md$/.test(base)) {
      for (const h of ['## 1.', '## 2.', '## 3.', '## 4.', '## 5.']) {
        if (!md.includes(h)) fail(`Template missing "${h}" in ${base}`);
      }
    } else if (/^phase-\d+-failure-analysis\.md$/.test(base)) {
      for (const h of ['## Part A', '## Part B', '## Part C', '## Part D']) {
        if (!md.includes(h)) fail(`Template missing "${h}" in ${base}`);
      }
    } else if (/^formal-audit-.*\.md$/.test(base)) {
      for (const h of ['## Executive Summary', '## Part I', '## Part II', '## Part III', '## Part IV']) {
        if (!md.includes(h)) fail(`Template missing "${h}" in ${base}`);
      }
    }
  }
}

// 3. Validate relative Markdown links in all ready docs + README.md
const filesToScan = readyPages.map((p) => path.join(DOCS, p.file.replace(/^\.\//, '')));
const readmePath = path.join(ROOT, 'README.md');
if (fs.existsSync(readmePath)) filesToScan.push(readmePath);

const linkRe = /\[[^\]]*\]\(([^)]+)\)/g;
for (const filePath of filesToScan) {
  if (!fs.existsSync(filePath)) continue;
  const md = fs.readFileSync(filePath, 'utf8');
  const stashed = app.stashProtected(md);
  let m;
  while ((m = linkRe.exec(stashed.text)) !== null) {
    const href = m[1].trim();
    if (/^(?:https?:|mailto:|tel:|data:|#\/)/i.test(href)) continue;
    const [targetRaw, anchor] = href.split('#');
    if (targetRaw && !/\.md$/i.test(targetRaw)) continue;
    totalLinks += 1;

    const targetPath = targetRaw
      ? path.resolve(path.dirname(filePath), targetRaw)
      : filePath;
    if (!fs.existsSync(targetPath)) {
      fail(`Broken link "${href}" in ${path.relative(ROOT, filePath)}`);
      continue;
    }
    const base = path.basename(targetPath);
    if (path.dirname(targetPath) === DOCS) {
      const pageEntry = pageByFile.get(base);
      if (!pageEntry) fail(`Unrouted docs link "${href}" in ${path.relative(ROOT, filePath)}`);
      else if (pageEntry.status !== 'ready') fail(`Link to non-ready page "${href}" in ${path.relative(ROOT, filePath)}`);
    }
    if (anchor) {
      const anchors = anchorsByFile.get(base) || collectAnchors(fs.readFileSync(targetPath, 'utf8'));
      if (!anchors.has(anchor) && !anchors.has(app.makeSlugger()(anchor))) {
        fail(`Broken anchor "${href}" in ${path.relative(ROOT, filePath)}`);
      }
    }
  }
}

console.log(`PAGES: ${app.PAGES.length} total | ${readyPages.length} ready | ${app.PAGES.length - readyPages.length} planned`);
console.log(`stashProtected: ${totalTokens} tokens`);
console.log(`Links checked: ${totalLinks}`);
console.log(`Errors: ${errors.length}`);
if (errors.length > 0) {
  for (const e of errors) console.error('  -', e);
  process.exit(1);
}
