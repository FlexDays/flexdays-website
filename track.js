// FlexDays signup tracking (website only, never the portal).
// 1. Keeps the ad source (utm_*, gclid, fbclid) for 30 days and adds it, plus the page language
//    (lang=ar or lang=en), to every signup link,
//    so the portal can save where each company came from.
// 2. Tells Meta (Lead) and Google Ads (conversion) when someone clicks a signup link.
// 3. Tells Meta (custom event AppStoreClick) when someone clicks an App Store or Google Play
//    button, so ad visitors who choose the app instead of the web signup are counted too.
// 4. Before the first store visit, asks new visitors to create their company on the web first
//    (custom event StoreGateShown when the box opens).
(function () {
  // Fill this in after creating the Google Ads conversion, e.g. 'AW-123456789/AbC-dEfGhIjK'.
  var GOOGLE_ADS_SEND_TO = 'AW-18601177021/ZnJfCJecpsEdEL3f3aVF';

  var KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid'];
  var STORE_KEY = 'fd_src';
  var MAX_AGE_MS = 30 * 24 * 60 * 60 * 1000;
  var SIGNUP = 'portal.flexdays.app/register';

  function load() {
    try {
      var saved = JSON.parse(localStorage.getItem(STORE_KEY) || 'null');
      if (saved && Date.now() - saved.t < MAX_AGE_MS) return saved.p;
    } catch (e) {}
    return {};
  }

  function save(p) {
    try { localStorage.setItem(STORE_KEY, JSON.stringify({ t: Date.now(), p: p })); } catch (e) {}
  }

  // A new ad click replaces the old source (last touch wins).
  var query = new URLSearchParams(location.search);
  var fresh = {};
  var hasFresh = false;
  KEYS.forEach(function (k) {
    var v = query.get(k);
    if (v) { fresh[k] = v.slice(0, 200); hasFresh = true; }
  });
  if (hasFresh) save(fresh);
  var source = hasFresh ? fresh : load();

  // The portal picks its language from the phone unless told. Many Arabic readers have
  // phones set to English, so pass the page's language to the signup form.
  var PAGE_LANG = (document.documentElement.lang || '').slice(0, 2).toLowerCase();

  function addSource(a) {
    try {
      var u = new URL(a.href);
      Object.keys(source).forEach(function (k) {
        if (!u.searchParams.has(k)) u.searchParams.set(k, source[k]);
      });
      if ((PAGE_LANG === 'ar' || PAGE_LANG === 'en') && !u.searchParams.has('lang')) {
        u.searchParams.set('lang', PAGE_LANG);
      }
      a.href = u.toString();
    } catch (e) {}
  }

  function signupLinks() {
    return document.querySelectorAll('a[href*="' + SIGNUP + '"]');
  }

  Array.prototype.forEach.call(signupLinks(), addSource);

  function reportSignupClick() {
    // consent.js decides whether the Google and Meta tags may send anything.
    if (!window.fdConsent || !window.fdConsent.allowed()) return;
    if (window.fbq) window.fbq('track', 'Lead');
    if (window.gtag && GOOGLE_ADS_SEND_TO) window.gtag('event', 'conversion', { send_to: GOOGLE_ADS_SEND_TO });
  }

  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a[href*="' + SIGNUP + '"]') : null;
    if (!a) return;
    addSource(a);
    reportSignupClick();
    // New tab or modifier key: the page stays open, so the events send normally.
    if (a.target === '_blank' || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    // Same tab: wait a moment so the events leave before the page changes.
    e.preventDefault();
    setTimeout(function () { location.href = a.href; }, 300);
  });

  // 4. Sign up on the web first. The iOS app cannot create a company (App Store rule), and a
  //    company created in an app keeps no ad source. So the first time someone taps an App Store
  //    or Google Play button, a small box asks new visitors to create their company here first;
  //    people with an account or an invite go on to the store. Once they chose the store, or
  //    clicked a signup link, store buttons open directly.
  var APP_OK_KEY = 'fd_app_ok';
  function appOk() { try { return localStorage.getItem(APP_OK_KEY) === '1'; } catch (e) { return false; } }
  function setAppOk() { try { localStorage.setItem(APP_OK_KEY, '1'); } catch (e) {} }

  document.addEventListener('click', function (e) {
    if (e.target.closest && e.target.closest('a[href*="' + SIGNUP + '"]')) setAppOk();
  });

  function track(name, params) {
    if (!window.fdConsent || !window.fdConsent.allowed()) return;
    if (window.fbq) window.fbq('trackCustom', name, params);
  }

  var AR = PAGE_LANG === 'ar';
  var TEXT = AR ? {
    title: 'جديد على FlexDays؟',
    body: 'أنشئ حساب شركتك من الموقع أولًا، مجانًا وخلال دقيقة. بعدها سجّل الدخول من التطبيق بنفس البريد.',
    signup: 'أنشئ حساب شركتي',
    store: { app_store: 'عندي حساب أو دعوة، افتح App Store', google_play: 'عندي حساب أو دعوة، افتح Google Play' },
    close: 'إغلاق'
  } : {
    title: 'New to FlexDays?',
    body: 'Create your company on the website first. It is free and takes a minute. Then sign in on the app with the same email.',
    signup: 'Create my company',
    store: { app_store: 'I have an account or an invite, open the App Store', google_play: 'I have an account or an invite, open Google Play' },
    close: 'Close'
  };

  var CSS =
    '.fd-gate{position:fixed;inset:0;z-index:10000;display:flex;align-items:center;justify-content:center;padding:20px;background:rgba(20,22,30,.55)}' +
    '.fd-gate-card{position:relative;width:100%;max-width:420px;background:#fff;border-radius:18px;padding:28px 24px 22px;box-shadow:0 20px 60px rgba(0,0,0,.25);text-align:center;font-family:inherit}' +
    '.fd-gate-card h2{margin:0 0 10px;font-size:21px;line-height:1.3;color:#1E1E24}' +
    '.fd-gate-card p{margin:0 0 20px;font-size:16px;line-height:1.55;color:#4a4a55}' +
    '.fd-gate-card .btn{display:flex;width:100%;box-sizing:border-box;justify-content:center;text-align:center;white-space:normal}' +
    '.fd-gate-card .fd-gate-store{margin-top:12px;font-size:16px;line-height:1.35;padding:12px 16px}' +
    '.fd-gate-card .btn-primary{font-size:18px}' +
    '.fd-gate-x{position:absolute;top:10px;inset-inline-end:10px;width:36px;height:36px;border:0;border-radius:50%;background:transparent;color:#6B6B76;font-size:24px;line-height:1;cursor:pointer;display:flex;align-items:center;justify-content:center}' +
    '.fd-gate-x:hover{background:#f1f3f6}' +
    '@media (max-width:560px){.fd-gate{align-items:flex-end;padding:0}.fd-gate-card{max-width:none;border-radius:18px 18px 0 0;padding-bottom:calc(22px + env(safe-area-inset-bottom))}}';

  var gate = null;
  var lastFocus = null;

  function closeGate() {
    if (!gate) return;
    gate.remove();
    gate = null;
    document.removeEventListener('keydown', onKey, true);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  function onKey(e) {
    if (!gate) return;
    if (e.key === 'Escape') { e.preventDefault(); closeGate(); return; }
    if (e.key !== 'Tab') return;
    var items = gate.querySelectorAll('a, button');
    var first = items[0], last = items[items.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }

  function openGate(storeLink, store) {
    if (!document.getElementById('fd-gate-css')) {
      var st = document.createElement('style');
      st.id = 'fd-gate-css';
      st.textContent = CSS;
      document.head.appendChild(st);
    }
    lastFocus = storeLink;
    gate = document.createElement('div');
    gate.className = 'fd-gate';
    gate.setAttribute('dir', AR ? 'rtl' : 'ltr');
    gate.innerHTML =
      '<div class="fd-gate-card" role="dialog" aria-modal="true" aria-labelledby="fd-gate-title">' +
        '<button type="button" class="fd-gate-x"></button>' +
        '<h2 id="fd-gate-title"></h2><p></p>' +
        '<a class="btn btn-primary fd-gate-signup"></a>' +
        '<a class="btn btn-outline fd-gate-store" target="_blank" rel="noopener"></a>' +
      '</div>';
    var x = gate.querySelector('.fd-gate-x');
    x.setAttribute('aria-label', TEXT.close);
    x.textContent = '\u00d7';
    gate.querySelector('h2').textContent = TEXT.title;
    gate.querySelector('p').textContent = TEXT.body;
    var signup = gate.querySelector('.fd-gate-signup');
    signup.href = 'https://' + SIGNUP;
    signup.textContent = TEXT.signup;
    addSource(signup);
    var go = gate.querySelector('.fd-gate-store');
    go.href = storeLink.href;
    go.textContent = TEXT.store[store];
    go.setAttribute('data-fd-direct', '');

    x.addEventListener('click', closeGate);
    gate.addEventListener('click', function (e) { if (e.target === gate) closeGate(); });
    // The signup link is handled by the signup listener above (source, Lead, same-tab navigation).
    go.addEventListener('click', function () { setAppOk(); setTimeout(closeGate, 0); });

    document.body.appendChild(gate);
    document.addEventListener('keydown', onKey, true);
    signup.focus();
    track('StoreGateShown', { store: store, page_lang: PAGE_LANG || 'en' });
  }

  // App store buttons open in a new tab, so the page stays open and the event sends normally.
  var STORE_LINKS = 'a[href*="apps.apple.com"], a[href*="play.google.com"]';
  document.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest(STORE_LINKS) : null;
    if (!a) return;
    var store = a.href.indexOf('apps.apple.com') !== -1 ? 'app_store' : 'google_play';
    var plain = e.button === 0 && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey;
    if (plain && !a.hasAttribute('data-fd-direct') && !appOk()) {
      e.preventDefault();
      openGate(a, store);
      return;
    }
    track('AppStoreClick', { store: store, page_lang: PAGE_LANG || 'en' });
  });
})();
