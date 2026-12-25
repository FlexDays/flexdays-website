// Visitors in Egypt see every FlexDays price in EGP (the $1 Egypt price); everyone else gets the static pages unchanged.
// Rough USD to EGP rate: update it by hand when the rate moves more than ~10%.
const EGP_PER_USD = 53;

// Every FlexDays amount the pages show at $2 per employee, and the same amount at $1.
const EGYPT_AMOUNTS = { 2: 1, 30: 15, 50: 25, 80: 40, 100: 50, 180: 90, 200: 100, 240: 120 };

const egp = (usd, arabic) => {
  const amount = (usd * EGP_PER_USD).toLocaleString('en-US');
  return arabic ? `${amount} ج.م` : `EGP ${amount}`;
};

// Under the Pro price: the EGP figures are approximate because the charge is 1 US dollar per employee.
const EGYPT_NOTE = {
  en: `About EGP ${EGP_PER_USD} per employee, charged as 1 US dollar, so the exact amount in pounds depends on your bank.`,
  ar: `حوالي ${EGP_PER_USD} ج.م لكل موظف، ويُحصَّل 1 دولار أمريكي، لذا يعتمد المبلغ الدقيق بالجنيه على بنكك.`,
};

function visitorCountry(request) {
  const url = new URL(request.url);
  const testHost = url.hostname === 'localhost' || url.hostname.endsWith('.workers.dev');
  const override = url.searchParams.get('country');
  if (testHost && override) return override.toUpperCase();
  return request.cf?.country;
}

function toEgyptPrices(html) {
  const bodyStart = html.indexOf('<body');
  if (bodyStart < 0) return html;
  const arabic = /<html[^>]*\blang="ar"/.test(html);
  // Comparison pages also list competitors' dollar prices, so only FlexDays' own amounts, wrapped as
  // <span class="fd-price" data-usd="30">$30</span> by scripts/fd_prices.py, are converted there (Egypt pays half).
  if (html.includes('class="fd-price"')) {
    return html.slice(0, bodyStart) + html.slice(bodyStart).replace(
      /<span class="fd-price" data-usd="(\d+)">\$\d+<\/span>/g,
      (match, usd) => `<span class="fd-price">${egp(Number(usd) / 2, arabic)}</span>`);
  }
  const calc = arabic ? 'data-prefix="" data-suffix=" ج.م"' : 'data-prefix="EGP " data-suffix=""';
  const body = html
    .slice(bodyStart)
    .replace(/\$(\d+)(?![\d.,])/g, (match, amount) => (amount in EGYPT_AMOUNTS ? egp(EGYPT_AMOUNTS[amount], arabic) : match))
    .replace(/(EGP [\d,]+) in US dollars/g, '$1, charged in US dollars')
    .replace('id="calc-n"', `id="calc-n" data-seat="${EGP_PER_USD}" ${calc}`)
    .replace(/<div class="plan-price plan-price-sm">[\s\S]*?<\/div>/g, price =>
      `${price}<div class="plan-desc" style="margin-bottom:12px">${arabic ? EGYPT_NOTE.ar : EGYPT_NOTE.en}</div>`);
  return html.slice(0, bodyStart) + body;
}

// ── Free setup call requests (POST /api/setup-call) ─────────────────────────────────
// The form in /setup-call.js posts here. The request is saved as a contact in a Brevo list
// (BREVO_SETUP_LIST_ID) and the team gets an email they can reply to directly.
// Needs the secret BREVO_API_KEY: npx wrangler secret put BREVO_API_KEY
const ALLOWED_ORIGINS = ['https://flexdays.app', 'https://www.flexdays.app', 'https://portal.flexdays.app'];
const TEAM_SIZES = ['1-10', '11-50', '51-200', '200+'];

const json = (status, body, origin) => {
  const headers = { 'Content-Type': 'application/json', 'Cache-Control': 'no-store' };
  if (origin) Object.assign(headers, { 'Access-Control-Allow-Origin': origin, Vary: 'Origin' });
  return new Response(JSON.stringify(body), { status, headers });
};

const clean = (value, max) => String(value ?? '').replace(/[\u0000-\u001f\u007f]/g, ' ').trim().slice(0, max);
const escapeHtml = (s) => s.replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

function allowedOrigin(request) {
  const origin = request.headers.get('Origin');
  if (!origin) return null;
  const host = new URL(request.url).hostname;
  const local = host === 'localhost' || host === '127.0.0.1' || host.endsWith('.workers.dev');
  if (ALLOWED_ORIGINS.includes(origin) || (local && new URL(origin).hostname === host)) return origin;
  return null;
}

async function brevo(env, path, body) {
  return fetch(`https://api.brevo.com/v3${path}`, {
    method: 'POST',
    headers: { 'api-key': env.BREVO_API_KEY, 'Content-Type': 'application/json', Accept: 'application/json' },
    body: JSON.stringify(body),
  });
}

async function handleSetupCall(request, env) {
  const origin = allowedOrigin(request);
  if (request.method === 'OPTIONS') {
    if (!origin) return new Response(null, { status: 403 });
    return new Response(null, {
      status: 204,
      headers: {
        'Access-Control-Allow-Origin': origin,
        'Access-Control-Allow-Methods': 'POST',
        'Access-Control-Allow-Headers': 'Content-Type',
        'Access-Control-Max-Age': '86400',
        Vary: 'Origin',
      },
    });
  }
  if (request.method !== 'POST') return json(405, { ok: false }, origin);
  if (!origin) return json(403, { ok: false }, null);
  if (!env.BREVO_API_KEY || !env.BREVO_SETUP_LIST_ID) return json(503, { ok: false, error: 'not_configured' }, origin);

  let data;
  try {
    data = await request.json();
  } catch {
    return json(400, { ok: false, error: 'invalid' }, origin);
  }
  // Honeypot: real people never fill the hidden "website" field. Answer as if it worked.
  if (clean(data.website, 200)) return json(200, { ok: true }, origin);

  const name = clean(data.name, 80);
  const email = clean(data.email, 120).toLowerCase();
  const company = clean(data.company, 120);
  const teamSize = TEAM_SIZES.includes(data.teamSize) ? data.teamSize : '';
  const phone = clean(data.phone, 30);
  const language = data.language === 'ar' ? 'Arabic' : 'English';
  const hasAccount = data.hasAccount === true;
  const notes = clean(data.notes, 600);
  const source = clean(data.source, 200);
  const timezone = clean(data.timezone, 60);
  if (!name || !company || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) return json(400, { ok: false, error: 'invalid' }, origin);

  const [firstName, ...rest] = name.split(/\s+/);
  const attributes = {
    FIRSTNAME: firstName,
    LASTNAME: rest.join(' '),
    COMPANY: company,
    TEAM_SIZE: teamSize,
    PHONE_WHATSAPP: phone,
    PREFERRED_LANGUAGE: language,
    HAS_ACCOUNT: hasAccount ? 'Yes' : 'No',
    SETUP_NOTES: notes,
  };
  const contact = { email, attributes, listIds: [Number(env.BREVO_SETUP_LIST_ID)], updateEnabled: true };

  let saved = await brevo(env, '/contacts', contact);
  // A custom attribute missing in Brevo fails the whole call: save the contact with the names only
  // rather than lose the request (the team email below still carries every detail).
  if (saved.status === 400) {
    saved = await brevo(env, '/contacts', { ...contact, attributes: { FIRSTNAME: firstName, LASTNAME: rest.join(' ') } });
  }
  const savedOk = saved.ok || saved.status === 204;

  const rows = [
    ['Name', name],
    ['Email', email],
    ['Company', company],
    ['Team size', teamSize || 'Not given'],
    ['WhatsApp / phone', phone || 'Not given'],
    ['Call language', language],
    ['Already has an account', hasAccount ? 'Yes' : 'No'],
    ['Time zone', timezone || 'Unknown'],
    ['Needs help with', notes || 'Not given'],
    ['Sent from', source || 'Unknown'],
    ['Saved to Brevo list', savedOk ? 'Yes' : `No (status ${saved.status})`],
  ];
  const mailed = await brevo(env, '/smtp/email', {
    sender: { email: env.SENDER_EMAIL, name: 'FlexDays website' },
    to: [{ email: env.NOTIFY_EMAIL }],
    replyTo: { email, name },
    subject: `Setup call request: ${company} (${teamSize || 'size not given'})`,
    htmlContent:
      '<p>A new free setup call request came in. Reply to this email to answer them directly.</p><table cellpadding="6" style="border-collapse:collapse">' +
      rows.map(([k, v]) => `<tr><td style="color:#6B6B76">${k}</td><td><b>${escapeHtml(v)}</b></td></tr>`).join('') +
      '</table>',
  }).catch(() => null);

  if (!savedOk && !(mailed && mailed.ok)) return json(502, { ok: false, error: 'upstream' }, origin);
  return json(200, { ok: true }, origin);
}

// ── Videos in parts (*.mp4) ─────────────────────────────────────────────────────────
// Browsers ask for a video in parts ("Range: bytes=..."), but static files are always sent whole. Without parts
// nobody can skip ahead, and Safari on iPhone may not play the video at all.
async function handleVideo(request, env, ctx) {
  const range = /^bytes=(\d*)-(\d*)$/.exec(request.headers.get('Range') || '');
  const asset = (method) => env.ASSETS.fetch(new Request(request.url, { method }));
  if (request.method !== 'GET' || !range || (!range[1] && !range[2])) return env.ASSETS.fetch(request);

  const info = await asset('HEAD');
  if (info.status !== 200) return env.ASSETS.fetch(request);
  // The ETag is part of the key, so a replaced video is never mixed with its old copy.
  const key = new URL(request.url);
  key.searchParams.set('etag', info.headers.get('ETag') || '');
  const cache = caches.default;
  // The cache cuts the part out of the stored video by itself.
  const hit = await cache.match(new Request(key, { headers: { Range: request.headers.get('Range') } }));
  if (hit) return hit;

  const full = await asset('GET');
  const headers = new Headers(full.headers);
  const file = await full.arrayBuffer();
  const size = file.byteLength;
  headers.set('Accept-Ranges', 'bytes');
  headers.set('Content-Length', String(size));
  ctx.waitUntil(cache.put(new Request(key), new Response(file, { headers })).catch(() => {}));

  const start = range[1] ? Number(range[1]) : Math.max(size - Number(range[2]), 0);
  const end = range[1] && range[2] ? Math.min(Number(range[2]), size - 1) : size - 1;
  if (start > end) {
    return new Response(null, { status: 416, headers: { 'Content-Range': `bytes */${size}` } });
  }
  headers.set('Content-Range', `bytes ${start}-${end}/${size}`);
  headers.set('Content-Length', String(end - start + 1));
  return new Response(new Uint8Array(file, start, end - start + 1), { status: 206, headers });
}

// Only /api/setup-call, videos and the price pages listed under run_worker_first in wrangler.jsonc reach this Worker;
// every other file is served directly.
export default {
  async fetch(request, env, ctx) {
    const { pathname } = new URL(request.url);
    if (pathname === '/api/setup-call') return handleSetupCall(request, env);
    // If anything goes wrong the video is sent whole, as before.
    if (pathname.endsWith('.mp4')) return handleVideo(request, env, ctx).catch(() => env.ASSETS.fetch(request));
    if (visitorCountry(request) !== 'EG') return env.ASSETS.fetch(request);

    const headers = new Headers(request.headers);
    headers.delete('If-None-Match');
    headers.delete('If-Modified-Since');
    const response = await env.ASSETS.fetch(new Request(request, { headers }));
    if (response.status !== 200 || !(response.headers.get('Content-Type') || '').includes('text/html')) return response;

    const out = new Response(toEgyptPrices(await response.text()), response);
    out.headers.delete('Content-Length');
    out.headers.delete('ETag');
    out.headers.set('Cache-Control', 'private, no-cache');
    return out;
  },
};
