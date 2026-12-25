// Builds llms-full.txt: the main text of the key English pages in one Markdown file,
// so AI assistants can read the whole site in a single fetch.
// Re-run after changing page content:  node scripts/build-llms-full.mjs
import { readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join } from 'node:path';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const BASE = 'https://www.flexdays.app';

const pages = [
  '', 'leave-management-software', 'timesheet-software', 'time-tracking-software', 'announcements-and-events', 'tutorials',
  'free-hr-software-for-small-teams', 'hr-software-growing-companies', 'hr-software-mena', 'hr-software-southeast-asia', 'leave-management-software-saudi-arabia',
  'best-free-leave-management-apps', 'best-hr-software-small-business', 'best-time-tracking-software', 'best-free-time-tracking-apps', 'best-timesheet-software', 'best-time-and-attendance-software', 'best-free-pto-tracker', 'flexdays-vs-connecteam', 'flexdays-vs-zoho-people', 'flexdays-vs-timetastic', 'flexdays-vs-vacation-tracker', 'flexdays-vs-bamboohr', 'flexdays-vs-clockify',
  'flexdays-vs-jisr', 'flexdays-vs-zenhr', 'flexdays-vs-bayzat', 'flexdays-vs-daftra',
  'bamboohr-alternatives', 'clockify-alternatives', 'connecteam-alternatives', 'keka-alternatives', 'harvest-alternatives',
  'toggl-alternatives', 'homebase-alternatives', 'when-i-work-alternatives', 'zenhr-alternatives', 'bayzat-alternatives', 'jisr-alternatives', 'gusto-alternatives',
  'free-leave-tracker', 'pto-tracker', 'staff-holiday-tracker', 'pto-accrual-calculator', 'holiday-entitlement-calculator', 'hr-software-europe',
  'attendance-tracking-software', 'hr-software-uae', 'attendance-system-egypt', 'attendance-system-saudi-arabia', 'gratuity-calculator-uae', 'germany-working-time-recording', 'spain-working-time-register', 'security', 'refund-policy',
  'blog/us-federal-holidays-2027', 'blog/uk-bank-holidays-2027', 'blog/germany-public-holidays-2027', 'blog/france-public-holidays-2027', 'blog/netherlands-public-holidays-2027', 'blog/ireland-public-holidays-2027', 'blog/uae-public-holidays-2027', 'blog/saudi-arabia-public-holidays-2027',
  'blog/egypt-public-holidays-2027', 'blog/qatar-public-holidays-2027', 'blog/kuwait-public-holidays-2027',
  'blog/malaysia-public-holidays-2027', 'blog/singapore-public-holidays-2027', 'blog/philippines-holidays-2027',
  'blog/indonesia-public-holidays-2027', 'blog/india-public-holidays-2027', 'blog/vietnam-public-holidays-2027',
  'blog/china-public-holidays-2027',
];

const ENT = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'", nbsp: ' ', middot: '·', rarr: '→', larr: '←',
  mdash: '—', ndash: '–', hellip: '…', times: '×', check: '✓', rsquo: '’', lsquo: '‘', rdquo: '”', ldquo: '“', minus: '−' };
const decode = s => s.replace(/&(#x?[0-9a-f]+|\w+);/gi, (m, e) =>
  e[0] === '#' ? String.fromCodePoint(e[1].toLowerCase() === 'x' ? parseInt(e.slice(2), 16) : +e.slice(1)) : (ENT[e] ?? m));

function toMarkdown(html) {
  let s = (html.match(/<main[\s\S]*?<\/main>/i) || [html])[0];
  // drop blocks marked <!-- llms:skip --> ... <!-- /llms:skip --> (decorative demo mock-ups)
  s = s.replace(/<!--\s*llms:skip\s*-->[\s\S]*?<!--\s*\/llms:skip\s*-->/g, '');
  // drop non-content
  s = s.replace(/<(script|style|svg|noscript|form|button|video|template|nav|dialog)\b[\s\S]*?<\/\1>/gi, '');
  s = s.replace(/<[^>]+(aria-hidden="true"|class="[^"]*\b(sr-only|visually-hidden)\b[^"]*")[^>]*>[\s\S]*?<\/(span|div)>/gi, '');
  s = s.replace(/<!--[\s\S]*?-->/g, '');
  // structure
  s = s.replace(/<h([1-4])[^>]*>([\s\S]*?)<\/h\1>/gi, (m, n, t) => `\n\n${'#'.repeat(+n + 1)} ${t}\n\n`);
  s = s.replace(/<summary[^>]*>([\s\S]*?)<\/summary>/gi, '\n\n**$1**\n\n');
  s = s.replace(/<li[^>]*>/gi, '\n- ').replace(/<\/li>/gi, '');
  s = s.replace(/<tr[^>]*>/gi, '\n|').replace(/<\/t[dh]>/gi, ' |').replace(/<t[dh][^>]*>/gi, ' ');
  s = s.replace(/<\/tr>/gi, '').replace(/<\/?(table|thead|tbody)[^>]*>/gi, '\n');
  s = s.replace(/<br\s*\/?>/gi, '\n').replace(/<\/(p|div|section|article|details|ul|ol|figure|blockquote)>/gi, '\n\n');
  s = s.replace(/<(strong|b)>([\s\S]*?)<\/\1>/gi, '**$2**');
  s = s.replace(/<\/(span|small|em|i|a|label)>/gi, ' ');
  s = s.replace(/<[^>]+>/g, '');
  s = decode(s);
  s = s.replace(/[ \t]+([.,;:!?)])/g, '$1');
  // tidy
  s = s.split('\n').map(l => l.replace(/[ \t]+/g, ' ').trim()).join('\n');
  s = s.replace(/^\*\*\s*\*\*$/gm, '').replace(/^-\s*$/gm, '').replace(/^\|\s*\|?$/gm, '');
  s = s.replace(/\n{3,}/g, '\n\n').trim();
  // keep table rows and list items contiguous
  s = s.replace(/(\|)\n\n(?=\|)/g, '$1\n').replace(/(\n- [^\n]*)\n\n(?=- )/g, '$1\n').replace(/(\n- [^\n]*)\n\n(?=- )/g, '$1\n');
  // add a markdown header separator after the first row of each table
  s = s.replace(/(^|\n\n)(\|[^\n]*\|)\n(\|)/g, (m, pre, first, next) =>
    `${pre}${first}\n|${' --- |'.repeat((first.match(/\|/g).length - 1))}\n${next}`);
  return s;
}

const llms = readFileSync(join(root, 'llms.txt'), 'utf8');
const intro = llms.split('\n## Main pages')[0].replace(/^Facts on this page.*\r?\n?/m, '').trim();
const today = new Date().toISOString().slice(0, 10);

let out = `${intro}\n\nThis file holds the full text of the main FlexDays pages (English). The short index is at ${BASE}/llms.txt. Generated ${today}.\n`;
for (const p of pages) {
  const html = readFileSync(join(root, p ? `${p}.html` : 'index.html'), 'utf8');
  const title = decode(html.match(/<title>([^<]*)<\/title>/)[1]);
  const mod = (html.match(/"dateModified":\s*"([^"]+)"/) || [])[1];
  out += `\n\n---\n\n# ${title}\n\nSource: ${BASE}/${p}${mod ? `\nLast updated: ${mod}` : ''}\n\n${toMarkdown(html)}\n`;
}
writeFileSync(join(root, 'llms-full.txt'), out);
console.log(`llms-full.txt: ${pages.length} pages, ${(out.length / 1024).toFixed(0)} KB`);
