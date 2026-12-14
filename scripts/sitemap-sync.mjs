// Keeps sitemap.xml in step with the pages, so search engines know what is new or changed.
// Runs on its own from the pre-commit hook (.githooks/pre-commit); you never need to run it by hand.
//
//   node scripts/sitemap-sync.mjs --staged          -> pages staged for this commit: set <lastmod> to today, add new pages
//   node scripts/sitemap-sync.mjs a.html ar/b.html  -> the same for the files given
//   node scripts/sitemap-sync.mjs --urls a.html ... -> only print the public paths of those files (used by the GitHub Action)
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HOST = 'https://www.flexdays.app';
const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const SKIP = /^(404|checkout|google[0-9a-f]+)\.html$/;

/** sitemap path of an .html file, or null if it is not a public page */
export function pathOf(file) {
  if (!file.endsWith('.html')) return null;
  const name = file.split('/').pop();
  if (SKIP.test(name)) return null;
  const full = join(root, file);
  if (!existsSync(full)) return null;                      // deleted in this change
  if (/<meta[^>]+name="robots"[^>]+noindex/i.test(readFileSync(full, 'utf8'))) return null;
  const path = '/' + file.replace(/(^|\/)index\.html$/, '$1').replace(/\.html$/, '');
  return path;
}

let args = process.argv.slice(2);
const urlsOnly = args[0] === '--urls';
if (urlsOnly) args = args.slice(1);
if (args[0] === '--staged') {
  args = execFileSync('git', ['diff', '--cached', '--name-only', '--diff-filter=ACMR'], { cwd: root, encoding: 'utf8' })
    .split('\n').filter(Boolean);
}
const paths = [...new Set(args.map(pathOf).filter(Boolean))];

if (urlsOnly) {
  if (paths.length) console.log(paths.join(' '));
  process.exit(0);
}
if (!paths.length) process.exit(0);

const sitemapFile = join(root, 'sitemap.xml');
let xml = readFileSync(sitemapFile, 'utf8');
const today = new Date().toISOString().slice(0, 10);
const updated = [], added = [];

for (const path of paths) {
  const loc = `<loc>${HOST}${path}</loc>`;
  const at = xml.indexOf(loc);
  if (at === -1) {
    const priority = path.includes('/blog/') ? '0.6' : '0.8';
    xml = xml.replace('</urlset>',
      `  <url>\n    ${loc}\n    <lastmod>${today}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>${priority}</priority>\n  </url>\n</urlset>`);
    added.push(path);
    continue;
  }
  const end = xml.indexOf('</url>', at);
  const entry = xml.slice(at, end);
  const next = entry.replace(/<lastmod>[^<]*<\/lastmod>/, `<lastmod>${today}</lastmod>`);
  if (next !== entry) { xml = xml.slice(0, at) + next + xml.slice(end); updated.push(path); }
}

if (updated.length || added.length) {
  writeFileSync(sitemapFile, xml);
  if (added.length) console.log(`sitemap: added ${added.join(', ')}`);
  if (updated.length) console.log(`sitemap: dated ${today} for ${updated.length} page(s)`);
}
