// Tell Bing (which powers ChatGPT search and Copilot), Yandex and other IndexNow engines
// that pages changed, so AI answers pick up new content quickly.
//
// Run AFTER the site is deployed (the key file must be live at https://www.flexdays.app/<key>.txt):
//   node scripts/indexnow.mjs                 -> submit every URL in sitemap.xml
//   node scripts/indexnow.mjs /blog/ /terms   -> submit only these paths
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const HOST = 'www.flexdays.app';
const KEY = 'af9a8be36b10e88da1053faef4c56b83';
const root = join(dirname(fileURLToPath(import.meta.url)), '..');

const args = process.argv.slice(2);
const urls = args.length
  ? args.map(p => `https://${HOST}${p.startsWith('/') ? p : '/' + p}`)
  : [...readFileSync(join(root, 'sitemap.xml'), 'utf8').matchAll(/<loc>([^<]+)<\/loc>/g)].map(m => m[1]);

const res = await fetch('https://api.indexnow.org/indexnow', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json; charset=utf-8' },
  body: JSON.stringify({ host: HOST, key: KEY, keyLocation: `https://${HOST}/${KEY}.txt`, urlList: urls }),
});
console.log(`IndexNow: ${res.status} ${res.statusText} for ${urls.length} URL(s)`);
if (!res.ok) { console.log(await res.text()); process.exit(1); }
