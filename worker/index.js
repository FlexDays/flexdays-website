// Visitors in Egypt see the Egypt price ($1 per employee); everyone else gets the static pages unchanged.
// Rough USD to EGP rate for the "about EGP X" note: update it by hand when the rate moves more than ~10%.
const EGP_PER_USD = 53;

// Every FlexDays amount the pages show at $2 per employee, and the same amount at $1.
const EGYPT_AMOUNTS = { 2: 1, 30: 15, 50: 25, 80: 40, 100: 50, 180: 90, 200: 100, 240: 120 };

const EGYPT_NOTE = {
  en: `For companies based in Egypt: about EGP ${EGP_PER_USD} per employee, charged in US dollars, so your bank sets the final amount in pounds. Companies outside Egypt pay <bdi>$2</bdi>.`,
  ar: `للشركات التي مقرها مصر: حوالي ${EGP_PER_USD} جنيهًا لكل موظف، وتُحصَّل بالدولار الأمريكي، لذا يحدد بنكك المبلغ النهائي بالجنيه. الشركات خارج مصر تدفع <bdi>$2</bdi>.`,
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
  const body = html
    .slice(bodyStart)
    .replace(/\$(\d+)(?![\d.,])/g, (match, amount) => (amount in EGYPT_AMOUNTS ? '$' + EGYPT_AMOUNTS[amount] : match))
    .replace('id="calc-n"', 'id="calc-n" data-seat="1"')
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
