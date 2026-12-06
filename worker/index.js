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

// Only the price pages listed under run_worker_first in wrangler.jsonc reach this Worker; every other file is served directly.
export default {
  async fetch(request, env) {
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
