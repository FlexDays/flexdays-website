// FlexDays cookie consent (website only).
// Loads the Google Ads tag and the Meta Pixel according to the visitor's choice:
//  - EU, EEA, UK and Switzerland (guessed from the browser time zone): nothing loads until "Accept".
//  - Everywhere else: tags load straight away and stop if the visitor clicks "Reject".
// The bar shows to every visitor until they choose. The choice is kept for 12 months.
// Google also gets a consent default of "denied" for EEA/UK/CH by IP, as a second safety net.
// window.fdConsent.open() shows the bar again (used by "Cookie settings" in the privacy policy).
(function () {
  var GOOGLE_ID = 'AW-18601177021';
  var META_ID = '3091025977769402';
  var STORE_KEY = 'fd_consent';
  var MAX_AGE_MS = 365 * 24 * 60 * 60 * 1000;
  var EEA = ['AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR', 'DE', 'GR', 'HU', 'IE', 'IT',
    'LV', 'LT', 'LU', 'MT', 'NL', 'PL', 'PT', 'RO', 'SK', 'SI', 'ES', 'SE', 'IS', 'LI', 'NO', 'GB', 'CH'];
  // Time zones outside "Europe/" that belong to EU countries (islands, Cyprus, overseas France).
  var EU_EXTRA_TZ = ['Atlantic/Canary', 'Atlantic/Madeira', 'Atlantic/Azores', 'Atlantic/Reykjavik',
    'Atlantic/Faroe', 'Arctic/Longyearbyen', 'Asia/Nicosia', 'Asia/Famagusta', 'Indian/Reunion',
    'Indian/Mayotte', 'America/Martinique', 'America/Guadeloupe', 'America/Cayenne',
    'America/St_Barthelemy', 'America/Marigot'];

  function isStrictRegion() {
    try {
      var tz = Intl.DateTimeFormat().resolvedOptions().timeZone || '';
      return tz.indexOf('Europe/') === 0 || EU_EXTRA_TZ.indexOf(tz) !== -1;
    } catch (e) {
      return true; // Unknown: be safe.
    }
  }

  function readChoice() {
    try {
      var saved = JSON.parse(localStorage.getItem(STORE_KEY) || 'null');
      if (saved && (saved.v === 'granted' || saved.v === 'denied') && Date.now() - saved.t < MAX_AGE_MS) return saved.v;
    } catch (e) {}
    return null;
  }

  function saveChoice(v) {
    try { localStorage.setItem(STORE_KEY, JSON.stringify({ v: v, t: Date.now() })); } catch (e) {}
  }

  var ALL = ['ad_storage', 'ad_user_data', 'ad_personalization', 'analytics_storage'];
  function consentState(value) {
    var o = {};
    ALL.forEach(function (k) { o[k] = value; });
    return o;
  }

  var loaded = false;
  var choice = readChoice();
  var strict = isStrictRegion();

  function loadTags(granted) {
    if (loaded) return;
    loaded = true;

    // Google Ads tag with Consent Mode v2.
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    var regionDefault = consentState('denied');
    regionDefault.region = EEA;
    window.gtag('consent', 'default', regionDefault);
    if (granted) window.gtag('consent', 'update', consentState('granted'));
    window.gtag('js', new Date());
    window.gtag('config', GOOGLE_ID);
    var g = document.createElement('script');
    g.async = true;
    g.src = 'https://www.googletagmanager.com/gtag/js?id=' + GOOGLE_ID;
    document.head.appendChild(g);

    // Meta Pixel.
    !function (f, b, e, v, n, t, s) {
      if (f.fbq) return; n = f.fbq = function () {
        n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments);
      };
      if (!f._fbq) f._fbq = n; n.push = n; n.loaded = !0; n.version = '2.0'; n.queue = [];
      t = b.createElement(e); t.async = !0; t.src = v;
      s = b.getElementsByTagName(e)[0]; s.parentNode.insertBefore(t, s);
    }(window, document, 'script', 'https://connect.facebook.net/en_US/fbevents.js');
    window.fbq('init', META_ID);
    window.fbq('track', 'PageView');
  }

  function accept() {
    choice = 'granted';
    saveChoice(choice);
    if (loaded) {
      window.gtag('consent', 'update', consentState('granted'));
      window.fbq('consent', 'grant');
    } else {
      loadTags(true);
    }
    hideBar();
  }

  function reject() {
    choice = 'denied';
    saveChoice(choice);
    if (loaded) {
      window.gtag('consent', 'update', consentState('denied'));
      window.fbq('consent', 'revoke');
    }
    hideBar();
  }

  // ---- Bar ----
  var bar = null;
  var isArabic = (document.documentElement.lang || '').toLowerCase().indexOf('ar') === 0;
  var TEXT = isArabic ? {
    label: 'ملفات تعريف الارتباط',
    body: 'نستخدم ملفات تعريف الارتباط من Google وMeta لقياس أداء إعلاناتنا. يمكنك قبولها أو رفضها.',
    link: 'سياسة الخصوصية',
    href: '/ar/privacy-policy#cookies',
    accept: 'قبول',
    reject: 'رفض'
  } : {
    label: 'Cookies',
    body: 'We use cookies from Google and Meta to measure how our ads perform. You can accept or reject them.',
    link: 'Privacy policy',
    href: '/privacy-policy#cookies',
    accept: 'Accept',
    reject: 'Reject'
  };

  var CSS = '' +
    '.fd-cc{position:fixed;left:16px;right:16px;bottom:16px;z-index:2147483000;max-width:720px;margin:0 auto;' +
    'background:#fff;color:#1E1E24;border:1px solid #D9DCE1;border-radius:12px;box-shadow:0 8px 32px rgba(0,0,0,.14);' +
    'padding:14px 16px;display:flex;align-items:center;gap:16px;font-size:14px;line-height:1.5}' +
    '.fd-cc p{margin:0;flex:1}' +
    '.fd-cc a{color:#1679d7;text-decoration:underline;white-space:nowrap}' +
    '.fd-cc-btns{display:flex;gap:8px;flex-shrink:0}' +
    '.fd-cc button{font:inherit;font-weight:600;font-size:14px;min-width:96px;padding:9px 16px;border-radius:8px;' +
    'border:1px solid #1E1E24;background:#fff;color:#1E1E24;cursor:pointer}' +
    '.fd-cc button:hover{background:#F5F7FA}' +
    '.fd-cc button:focus-visible{outline:2px solid #1679d7;outline-offset:2px}' +
    '@media (max-width:600px){.fd-cc{flex-direction:column;align-items:stretch;gap:12px}.fd-cc-btns{width:100%}.fd-cc button{flex:1}}' +
    '@media print{.fd-cc{display:none}}';

  function showBar() {
    if (bar) { bar.style.display = ''; return; }
    var style = document.createElement('style');
    style.textContent = CSS;
    document.head.appendChild(style);

    bar = document.createElement('div');
    bar.className = 'fd-cc';
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', TEXT.label);
    if (isArabic) bar.setAttribute('dir', 'rtl');

    var p = document.createElement('p');
    p.appendChild(document.createTextNode(TEXT.body + ' '));
    var a = document.createElement('a');
    a.href = TEXT.href;
    a.textContent = TEXT.link;
    p.appendChild(a);

    var btns = document.createElement('div');
    btns.className = 'fd-cc-btns';
    var acc = document.createElement('button');
    acc.type = 'button';
    acc.textContent = TEXT.accept;
    acc.addEventListener('click', accept);
    var rej = document.createElement('button');
    rej.type = 'button';
    rej.textContent = TEXT.reject;
    rej.addEventListener('click', reject);
    btns.appendChild(acc);
    btns.appendChild(rej);

    bar.appendChild(p);
    bar.appendChild(btns);
    document.body.appendChild(bar);
  }

  function hideBar() {
    if (bar) bar.style.display = 'none';
  }

  window.fdConsent = {
    open: showBar,
    // Used by track.js: true when the tags may send events.
    allowed: function () { return loaded && choice !== 'denied'; }
  };

  // ---- Start ----
  if (choice === 'granted') {
    loadTags(true);
  } else if (choice === null) {
    if (!strict) loadTags(false);
    if (document.body) showBar();
    else document.addEventListener('DOMContentLoaded', showBar);
  }
  // choice === 'denied': load nothing.
})();
