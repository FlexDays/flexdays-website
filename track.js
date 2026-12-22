// FlexDays signup tracking (website only, never the portal).
// 1. Keeps the ad source (utm_*, gclid, fbclid) for 30 days and adds it, plus the page language
//    (lang=ar or lang=en), to every signup link,
//    so the portal can save where each company came from.
// 2. Tells Meta (Lead) and Google Ads (conversion) when someone clicks a signup link.
// 3. Tells Meta (custom event AppStoreClick) when someone clicks an App Store or Google Play
//    button, so ad visitors who choose the app instead of the web signup are counted too.
// 4. Before the first store visit, asks new visitors to create their company on the web first
//    (custom event StoreGateShown when the box opens).
// 5. When someone clicks a signup link, asks how many employees they have. Up to 10 go straight to
//    signup; 11 or more choose WhatsApp, a free setup call, or signing up by themselves.
//    Meta hides event parameters, so every step has its own event name:
//    TeamSizeShown, TeamSizeClosed, TeamSize1to10, TeamSize11to50, TeamSize51plus,
//    QualifiedLead (11 or more), BigTeamWhatsApp, BigTeamSetupCall, BigTeamSignup.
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
    // New tab or modifier key: open signup directly, without the team size box.
    if (a.target === '_blank' || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    // The link may sit inside the store box, which is about to close: give focus back to the page.
    openTeamSize(a.href, gate && gate.contains(a) ? lastFocus : a);
  });

  // Same tab: wait a moment so the events leave before the page changes.
  function goToSignup(href) {
    setAppOk();
    setTimeout(function () { location.href = href; }, 300);
  }

  // 4. Sign up on the web first. The iOS app cannot create a company (App Store rule), and a
  //    company created in an app keeps no ad source. So the first time someone taps an App Store
  //    or Google Play button, a small box asks new visitors to create their company here first;
  //    people with an account or an invite go on to the store. Once they chose the store, or
  //    went on to signup, store buttons open directly.
  var APP_OK_KEY = 'fd_app_ok';
  function appOk() { try { return localStorage.getItem(APP_OK_KEY) === '1'; } catch (e) { return false; } }
  function setAppOk() { try { localStorage.setItem(APP_OK_KEY, '1'); } catch (e) {} }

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
    '.fd-gate{position:fixed;inset:0;z-index:2147483001;display:flex;align-items:center;justify-content:center;padding:20px;background:rgba(20,22,30,.55)}' +
    '.fd-gate-card{position:relative;width:100%;max-width:420px;background:#fff;border-radius:18px;padding:28px 24px 22px;box-shadow:0 20px 60px rgba(0,0,0,.25);text-align:center;font-family:inherit;box-sizing:border-box;max-height:100%;overflow-y:auto}' +
    '.fd-gate-card h2{margin:0 0 10px;font-size:21px;line-height:1.3;color:#1E1E24}' +
    '.fd-gate-card p{margin:0 0 20px;font-size:16px;line-height:1.55;color:#4a4a55}' +
    '.fd-gate-card .btn{display:flex;width:100%;box-sizing:border-box;justify-content:center;text-align:center;white-space:normal}' +
    '.fd-gate-card .fd-gate-store{margin-top:12px;font-size:16px;line-height:1.35;padding:12px 16px}' +
    '.fd-gate-card .btn-primary{font-size:18px}' +
    '.fd-gate-x{position:absolute;top:10px;inset-inline-end:10px;width:36px;height:36px;border:0;border-radius:50%;background:transparent;color:#6B6B76;font-size:24px;line-height:1;cursor:pointer;display:flex;align-items:center;justify-content:center}' +
    '.fd-gate-x:hover{background:#f1f3f6}' +
    '.fd-gate-card h2:focus{outline:none}' +
    '.fd-size-opt{display:block;width:100%;box-sizing:border-box;margin-top:10px;padding:14px 16px;border:1.5px solid #D9DCE1;border-radius:12px;background:#fff;color:#1E1E24;font:inherit;font-size:17px;font-weight:700;line-height:1.35;text-align:center;text-decoration:none;cursor:pointer;transition:border-color .15s,background .15s}' +
    '.fd-size-opt:hover{border-color:#1679d7;background:#f0f7ff}' +
    '.fd-size-opt.main{border-color:#1679d7;background:#1679d7;color:#fff}' +
    '.fd-size-opt.main:hover{background:#0f5fae;border-color:#0f5fae}' +
    '.fd-size-self{display:inline-block;margin-top:14px;padding:8px 12px;border:0;background:transparent;cursor:pointer;color:#1679d7;font:inherit;font-size:16px;font-weight:600;text-decoration:underline;text-underline-offset:3px}' +
    '.fd-size-back{position:absolute;top:10px;inset-inline-start:10px;height:36px;padding:0 10px;border:0;border-radius:10px;background:transparent;color:#6B6B76;font:inherit;font-size:14px;font-weight:600;cursor:pointer}' +
    '.fd-size-back:hover{background:#f1f3f6}' +
    '.fd-size-opt:focus-visible,.fd-size-self:focus-visible,.fd-size-back:focus-visible,.fd-gate-x:focus-visible{outline:3px solid #93c5fd;outline-offset:2px}' +
    '.fd-gate-card.fd-size-card{padding-top:56px}' + // the title starts below the close button
    '@media (prefers-reduced-motion:reduce){.fd-size-opt{transition:none}}' +
    '@media (max-width:560px){.fd-gate{align-items:flex-end;padding:0}.fd-gate-card{max-width:none;border-radius:18px 18px 0 0;padding-bottom:calc(22px + env(safe-area-inset-bottom))}}';

  var gate = null;
  var lastFocus = null;
  var onDismiss = null; // runs only when the visitor closes a box without choosing

  function dismiss() {
    var f = onDismiss;
    closeGate();
    if (f) f();
  }

  function closeGate() {
    if (!gate) return;
    gate.remove();
    gate = null;
    onDismiss = null;
    document.documentElement.style.overflow = '';
    document.body.style.overflowX = '';
    document.removeEventListener('keydown', onKey, true);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  function onKey(e) {
    if (!gate) return;
    if (e.key === 'Escape') { e.preventDefault(); dismiss(); return; }
    if (e.key !== 'Tab') return;
    var items = gate.querySelectorAll('a, button');
    var first = items[0], last = items[items.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  }

  // Shows a box with a close button; returns its card so the caller can fill it.
  function openBox(returnFocusTo, cardClass, html) {
    closeGate();
    if (!document.getElementById('fd-gate-css')) {
      var st = document.createElement('style');
      st.id = 'fd-gate-css';
      st.textContent = CSS;
      document.head.appendChild(st);
    }
    lastFocus = returnFocusTo;
    gate = document.createElement('div');
    gate.className = 'fd-gate';
    gate.setAttribute('dir', AR ? 'rtl' : 'ltr');
    gate.innerHTML =
      '<div class="fd-gate-card ' + cardClass + '" role="dialog" aria-modal="true" aria-labelledby="fd-gate-title">' +
        '<button type="button" class="fd-gate-x">\u00d7</button>' + html +
      '</div>';
    var x = gate.querySelector('.fd-gate-x');
    x.setAttribute('aria-label', TEXT.close);
    x.addEventListener('click', dismiss);
    gate.addEventListener('click', function (e) { if (e.target === gate) dismiss(); });
    document.body.appendChild(gate);
    document.documentElement.style.overflow = 'hidden';
    // Some pages are a little wider than a phone screen, which would push the box off the edge.
    document.body.style.overflowX = 'clip';
    document.addEventListener('keydown', onKey, true);
    return gate.firstChild;
  }

  function openGate(storeLink, store) {
    openBox(storeLink, '',
      '<h2 id="fd-gate-title"></h2><p></p>' +
      '<a class="btn btn-primary fd-gate-signup"></a>' +
      '<a class="btn btn-outline fd-gate-store" target="_blank" rel="noopener"></a>');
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

    // The signup link is handled by the signup listener above (source, Lead, team size box).
    go.addEventListener('click', function () { setAppOk(); setTimeout(closeGate, 0); });

    signup.focus();
    track('StoreGateShown', { store: store, page_lang: PAGE_LANG || 'en' });
  }

  // 5. Team size box. Bigger companies get help from a person; small teams go straight to signup.
  var WHATSAPP = '201551542741'; // same number as contact.js and setup-call.js
  var SIZE_KEY = 'fd_team_size'; // read by setup-call.js to fill in the team size
  var SIZE_TEXT = AR ? {
    title: 'كم عدد الموظفين في شركتك؟',
    body: 'لنوضح لك أفضل طريقة للبدء.',
    small: 'من 1 إلى 10',
    mid: 'من 11 إلى 50',
    big: 'أكثر من 50',
    helpTitle: 'سنجهّز حساب شركتك معك، مجانًا',
    helpBody: 'فريقنا يساعدك في إضافة العطلات وأنواع الإجازات والموظفين.',
    whatsapp: 'راسلنا على واتساب',
    call: 'احجز مكالمة إعداد مجانية',
    self: 'سأنشئ الحساب بنفسي',
    back: 'رجوع',
    waMid: 'مرحبًا، لدينا من 11 إلى 50 موظفًا ونريد إعداد FlexDays لشركتنا.',
    waBig: 'مرحبًا، لدينا أكثر من 50 موظفًا ونريد إعداد FlexDays لشركتنا.'
  } : {
    title: 'How many employees do you have?',
    body: 'So we can show you the best way to start.',
    small: '1 to 10',
    mid: '11 to 50',
    big: 'More than 50',
    helpTitle: 'We’ll set it up with you, for free',
    helpBody: 'Our team will help you add your holidays, leave types and employees.',
    whatsapp: 'Chat on WhatsApp',
    call: 'Book a free setup call',
    self: 'I’ll create the account myself',
    back: 'Back',
    waMid: 'Hi, we have 11 to 50 employees and would like to set up FlexDays for our company.',
    waBig: 'Hi, we have more than 50 employees and would like to set up FlexDays for our company.'
  };

  // Counted once per visit, so one person tapping again does not look like several companies.
  function trackOnce(name) {
    try {
      if (sessionStorage.getItem('fd_ev_' + name)) return;
      if (window.fdConsent && window.fdConsent.allowed()) sessionStorage.setItem('fd_ev_' + name, '1');
    } catch (e) {}
    track(name, { page_lang: PAGE_LANG || 'en' });
  }

  function openTeamSize(href, focusBack) {
    var card = openBox(focusBack, 'fd-size-card',
      '<h2 id="fd-gate-title" tabindex="-1">' + SIZE_TEXT.title + '</h2><p>' + SIZE_TEXT.body + '</p>' +
      '<button type="button" class="fd-size-opt" data-size="small">' + SIZE_TEXT.small + '</button>' +
      '<button type="button" class="fd-size-opt" data-size="mid">' + SIZE_TEXT.mid + '</button>' +
      '<button type="button" class="fd-size-opt" data-size="big">' + SIZE_TEXT.big + '</button>');
    onDismiss = function () { trackOnce('TeamSizeClosed'); };
    var chosen = false;
    Array.prototype.forEach.call(card.querySelectorAll('.fd-size-opt'), function (b) {
      b.addEventListener('click', function () {
        if (chosen) return;
        chosen = true;
        var size = b.getAttribute('data-size');
        if (size === 'small') {
          trackOnce('TeamSize1to10');
          goToSignup(href);
          return;
        }
        trackOnce(size === 'mid' ? 'TeamSize11to50' : 'TeamSize51plus');
        trackOnce('QualifiedLead');
        openBigTeam(href, size, focusBack);
      });
    });
    card.querySelector('h2').focus();
    trackOnce('TeamSizeShown');
  }

  function openBigTeam(href, size, focusBack) {
    var wa = 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(size === 'mid' ? SIZE_TEXT.waMid : SIZE_TEXT.waBig);
    // Pages without the setup call form (setup-call.js) send people to the homepage, where it opens by itself.
    var hasForm = !!document.querySelector('script[src*="setup-call.js"]');
    var callHref = hasForm ? '#setup-call' : (AR ? '/ar/' : '/') + '#setup-call';
    // Same choices in both languages; WhatsApp leads in Arabic, the call leads in English.
    var waBtn = '<a class="fd-size-opt' + (AR ? ' main' : '') + '" data-go="wa" href="' + wa + '" target="_blank" rel="noopener">' + SIZE_TEXT.whatsapp + '</a>';
    var callBtn = '<a class="fd-size-opt' + (AR ? '' : ' main') + '" data-go="call" href="' + callHref + '">' + SIZE_TEXT.call + '</a>';
    var card = openBox(focusBack, 'fd-size-card',
      '<button type="button" class="fd-size-back">' + SIZE_TEXT.back + '</button>' +
      '<h2 id="fd-gate-title" tabindex="-1">' + SIZE_TEXT.helpTitle + '</h2><p>' + SIZE_TEXT.helpBody + '</p>' +
      (AR ? waBtn + callBtn : callBtn + waBtn) +
      '<button type="button" class="fd-size-self" data-go="self">' + SIZE_TEXT.self + '</button>');
    onDismiss = function () { trackOnce('TeamSizeClosed'); };

    card.querySelector('.fd-size-back').addEventListener('click', function () { openTeamSize(href, focusBack); });
    card.querySelector('[data-go="wa"]').addEventListener('click', function () {
      trackOnce('BigTeamWhatsApp');
      setTimeout(closeGate, 0);
    });
    card.querySelector('[data-go="call"]').addEventListener('click', function () {
      trackOnce('BigTeamSetupCall');
      try { sessionStorage.setItem(SIZE_KEY, size === 'mid' ? '11-50' : ''); } catch (e) {}
      // Close first, so the setup call form gives focus back to the page and keeps its own scroll lock.
      closeGate();
    });
    card.querySelector('[data-go="self"]').addEventListener('click', function () {
      trackOnce('BigTeamSignup');
      goToSignup(href);
    });
    card.querySelector('h2').focus();
  }

  // Coming back from signup with the browser's Back button: do not leave the box open.
  window.addEventListener('pageshow', function (e) { if (e.persisted) closeGate(); });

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
