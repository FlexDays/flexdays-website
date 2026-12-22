// FlexDays "Free setup call" (website only).
// A slim bar above the nav offers an optional 15-minute call where we set up the company with the
// visitor. It never replaces sign-up: FlexDays stays self-serve, this is help for anyone who wants it.
// Opens from the bar, from any [data-setup-call] element or a link to #setup-call, and when a page
// loads with #setup-call in the address (use flexdays.app/#setup-call in emails and the portal).
// Requests go to /api/setup-call (worker/index.js), which saves them to a Brevo list and emails the team.
(function () {
  var WHATSAPP = '201551542741';
  // Fill this in after creating a "Setup call" conversion in Google Ads, e.g. 'AW-18601177021/AbCdEf'.
  var GOOGLE_ADS_SETUP_CALL_SEND_TO = '';
  var HIDE_KEY = 'fd-setup-bar-hidden';
  var HIDE_DAYS = 14;

  var ar = (document.documentElement.lang || '').slice(0, 2).toLowerCase() === 'ar';
  var T = ar ? {
    barLong: 'جديد على FlexDays؟ سنجهّز حساب شركتك معك في مكالمة مجانية مدتها 15 دقيقة.',
    barShort: 'مكالمة إعداد مجانية مع فريقنا',
    barCta: 'احجز مكالمة إعداد مجانية',
    hideBar: 'إخفاء',
    title: 'احجز مكالمة إعداد مجانية',
    sub: 'لا تحتاج إلى عرض توضيحي لتبدأ مع FlexDays. لكن إن أردت مساعدة، سنجهّز شركتك معك في 15 دقيقة: العطلات وأنواع الإجازات والموظفين.',
    name: 'الاسم الكامل', email: 'البريد الإلكتروني للعمل', company: 'اسم الشركة',
    size: 'عدد الموظفين', sizePick: 'اختر', phone: 'رقم واتساب', optional: '(اختياري)',
    lang: 'لغة المكالمة', en: 'الإنجليزية', arabic: 'العربية',
    hasAccount: 'لدي حساب FlexDays بالفعل',
    notes: 'بماذا تريد المساعدة؟',
    notesPh: 'مثلًا: استيراد الموظفين، أو إعداد أنواع الإجازات',
    submit: 'اطلب مكالمة الإعداد', sending: 'جارٍ الإرسال…',
    fine: 'سنراسلك عبر البريد لنتفق على وقت يناسبك. بدون عروض بيع.',
    okTitle: 'تم استلام طلبك',
    ok: 'شكرًا {name}، سنراسلك قريبًا عبر البريد لنتفق على وقت المكالمة.',
    hurry: 'مستعجل؟ راسلنا على واتساب',
    done: 'تم',
    bad: 'يرجى إدخال الاسم والبريد الإلكتروني واسم الشركة.',
    err: 'حدث خطأ. حاول مرة أخرى، أو راسلنا على واتساب.',
    close: 'إغلاق',
    wa: 'مرحبًا، أود حجز مكالمة إعداد مجانية لـ FlexDays.'
  } : {
    barLong: 'New to FlexDays? We’ll set up your company with you on a free 15-minute call.',
    barShort: 'Free 15-min setup call with our team',
    barCta: 'Book a free setup call',
    hideBar: 'Hide',
    title: 'Book a free setup call',
    sub: 'You don’t need a demo to start with FlexDays. But if you’d like a hand, we’ll set up your company with you in 15 minutes: holidays, leave types and your employees.',
    name: 'Full name', email: 'Work email', company: 'Company name',
    size: 'Number of employees', sizePick: 'Select', phone: 'WhatsApp number', optional: '(optional)',
    lang: 'Call language', en: 'English', arabic: 'Arabic',
    hasAccount: 'I already have a FlexDays account',
    notes: 'What would you like help with?',
    notesPh: 'For example: importing employees, or setting up leave types',
    submit: 'Request my setup call', sending: 'Sending…',
    fine: 'We’ll email you to pick a time that suits you. No sales pitch.',
    okTitle: 'Request received',
    ok: 'Thanks {name}, we’ll email you shortly to pick a time for your call.',
    hurry: 'In a hurry? Message us on WhatsApp',
    done: 'Done',
    bad: 'Please enter your name, email and company.',
    err: 'Something went wrong. Please try again, or message us on WhatsApp.',
    close: 'Close',
    wa: 'Hi, I’d like to book a free FlexDays setup call.'
  };

  var ICON_CAL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4.5" width="18" height="16" rx="3"/><path d="M3 9.5h18M8 2.75v3.5M16 2.75v3.5M8.5 14.5l2.25 2.25L15.5 12"/></svg>';
  var ICON_ARROW = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>';
  var ICON_X = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';

  var CSS =
    '.fdsb{position:sticky;top:0;z-index:101;background:linear-gradient(90deg,#0f5fae,#1679d7 45%,#0aa9b8);color:#fff;font-family:inherit}' +
    '.fdsb-in{max-width:1200px;margin:0 auto;padding:9px 48px;display:flex;align-items:center;justify-content:center;gap:14px;font-size:14px;line-height:1.4;text-align:center}' +
    '.fdsb-ic{display:flex;width:20px;height:20px;flex-shrink:0}.fdsb-ic svg{width:20px;height:20px}' +
    '.fdsb-short{display:none}' +
    '.fdsb-cta{display:inline-flex;align-items:center;gap:6px;flex-shrink:0;padding:6px 14px;border:none;border-radius:999px;background:#fff;color:#0f5fae;font:inherit;font-size:13.5px;font-weight:700;cursor:pointer;white-space:nowrap;transition:transform .15s ease,box-shadow .15s ease}' +
    '.fdsb-cta:hover{transform:translateY(-1px);box-shadow:0 6px 14px -6px rgba(0,0,0,.35)}' +
    '.fdsb-cta svg{width:15px;height:15px}' +
    '[dir="rtl"] .fdsb-cta svg{transform:scaleX(-1)}' +
    '.fdsb-cta:focus-visible,.fdsb-x:focus-visible{outline:3px solid #bfdbfe;outline-offset:2px}' +
    '.fdsb-x{position:absolute;top:50%;inset-inline-end:10px;transform:translateY(-50%);display:flex;align-items:center;justify-content:center;width:30px;height:30px;padding:0;border:none;border-radius:8px;background:transparent;color:rgba(255,255,255,.85);cursor:pointer}' +
    '.fdsb-x:hover{background:rgba(255,255,255,.16);color:#fff}.fdsb-x svg{width:16px;height:16px}' +
    '@media (max-width:760px){.fdsb-in{padding:8px 44px 8px 14px;gap:10px;justify-content:flex-start;text-align:start}.fdsb-long{display:none}.fdsb-short{display:inline;font-weight:600}.fdsb-ic{display:none}.fdsb-cta{display:none}.fdsb-in{cursor:pointer}.fdsb-short::after{content:" →"}[dir="rtl"] .fdsb-short::after{content:" ←"}}' +
    '.fdsc{position:fixed;inset:0;z-index:2147483001;display:none;align-items:center;justify-content:center;padding:16px;background:rgba(13,37,63,.55);font-family:inherit}' +
    '.fdsc.open{display:flex}' +
    '.fdsc-box{position:relative;width:520px;max-width:100%;max-height:calc(100vh - 32px);overflow-y:auto;background:#fff;border-radius:20px;box-shadow:0 30px 60px -20px rgba(13,37,63,.45);padding:28px}' +
    '.fdsc-x{position:absolute;top:14px;inset-inline-end:14px;display:flex;align-items:center;justify-content:center;width:36px;height:36px;border:none;border-radius:10px;background:#f3f5f8;color:#1E1E24;cursor:pointer}' +
    '.fdsc-x svg{width:18px;height:18px}.fdsc-x:hover{background:#e7ebf0}' +
    '.fdsc-badge{display:inline-flex;align-items:center;gap:6px;padding:5px 10px;border-radius:999px;background:#ecfbfa;color:#06857b;font-size:12.5px;font-weight:700;margin-bottom:10px}' +
    '.fdsc-badge svg{width:15px;height:15px}' +
    '.fdsc h2{margin:0 0 6px;font-size:22px;line-height:1.3;color:#1E1E24;padding-inline-end:40px}' +
    '.fdsc-sub{margin:0 0 18px;font-size:14.5px;line-height:1.6;color:#6B6B76}' +
    '.fdsc-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px}' +
    '.fdsc-f{display:flex;flex-direction:column;gap:5px}.fdsc-f.wide{grid-column:1/-1}' +
    '.fdsc-f label{font-size:13px;font-weight:600;color:#1E1E24}.fdsc-f label small{font-weight:500;color:#8a8a94}' +
    '.fdsc input[type=text],.fdsc input[type=email],.fdsc input[type=tel],.fdsc select,.fdsc textarea{width:100%;box-sizing:border-box;padding:10px 12px;border:1px solid #D9DCE1;border-radius:10px;font:inherit;font-size:14.5px;color:#1E1E24;background:#fff}' +
    '.fdsc textarea{resize:vertical;min-height:64px}' +
    '.fdsc input:focus,.fdsc select:focus,.fdsc textarea:focus{outline:none;border-color:#1679d7;box-shadow:0 0 0 3px rgba(22,121,215,.18)}' +
    '.fdsc-seg{display:flex;gap:6px}.fdsc-seg label{flex:1;display:flex;align-items:center;justify-content:center;gap:6px;padding:9px 10px;border:1px solid #D9DCE1;border-radius:10px;cursor:pointer;font-size:14px;font-weight:600}' +
    '.fdsc-seg input{position:absolute;opacity:0;pointer-events:none}.fdsc-seg label:has(input:checked){border-color:#1679d7;background:#f0f7ff;color:#0f5fae}' +
    '.fdsc-seg label:has(input:focus-visible){box-shadow:0 0 0 3px rgba(22,121,215,.25)}' +
    '.fdsc-check{display:flex;align-items:center;gap:8px;font-size:14px;color:#1E1E24;cursor:pointer}.fdsc-check input{width:17px;height:17px;accent-color:#1679d7}' +
    '.fdsc-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}' +
    '.fdsc-msg{margin:12px 0 0;font-size:13.5px;color:#c0392b}' +
    '.fdsc-submit{margin-top:16px;width:100%;padding:13px 18px;border:none;border-radius:12px;background:linear-gradient(135deg,#1679d7,#09bccc);color:#fff;font:inherit;font-size:15.5px;font-weight:700;cursor:pointer;box-shadow:0 10px 24px -10px rgba(22,121,215,.6)}' +
    '.fdsc-submit:disabled{opacity:.7;cursor:default}' +
    '.fdsc-fine{margin:10px 0 0;text-align:center;font-size:12.5px;color:#8a8a94}' +
    '.fdsc-ok{text-align:center;padding:12px 4px 4px}.fdsc-ok-ic{display:inline-flex;width:56px;height:56px;border-radius:50%;align-items:center;justify-content:center;background:#ecfbfa;color:#06a296;margin-bottom:12px}' +
    '.fdsc-ok-ic svg{width:28px;height:28px}.fdsc-ok h2{padding:0}.fdsc-ok p{margin:0 0 16px;color:#6B6B76;line-height:1.6}' +
    '.fdsc-ok a{color:#1679d7;font-weight:600}' +
    '.fdsc-done{margin-top:18px;padding:11px 28px;border:1px solid #D9DCE1;border-radius:12px;background:#fff;font:inherit;font-weight:700;color:#1E1E24;cursor:pointer}' +
    '@media (max-width:560px){.fdsc{align-items:flex-end;padding:0}.fdsc-box{border-radius:20px 20px 0 0;max-height:92vh;padding:22px 18px calc(18px + env(safe-area-inset-bottom))}.fdsc-grid{grid-template-columns:1fr}}' +
    '@media print{.fdsb,.fdsc{display:none!important}}';

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }

  function report() {
    if (!window.fdConsent || !window.fdConsent.allowed()) return;
    if (window.fbq) window.fbq('track', 'Schedule', { content_name: 'Free setup call' });
    if (window.gtag) {
      window.gtag('event', 'generate_lead', { method: 'setup_call' });
      if (GOOGLE_ADS_SETUP_CALL_SEND_TO) window.gtag('event', 'conversion', { send_to: GOOGLE_ADS_SETUP_CALL_SEND_TO });
    }
  }

  function barHidden() {
    try { var t = +localStorage.getItem(HIDE_KEY); return t && Date.now() - t < HIDE_DAYS * 864e5; } catch (_) { return false; }
  }

  var modal, form, lastFocus;
  var waHref = 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(T.wa);

  function formHtml() {
    var sizes = ['1-10', '11-50', '51-200', '200+'].map(function (s) { return '<option value="' + s + '">' + s + '</option>'; }).join('');
    return '<span class="fdsc-badge">' + ICON_CAL + (ar ? 'مجانًا · 15 دقيقة' : 'Free · 15 minutes') + '</span>' +
      '<h2 id="fdsc-title">' + T.title + '</h2><p class="fdsc-sub">' + T.sub + '</p>' +
      '<form novalidate><div class="fdsc-grid">' +
        '<div class="fdsc-f"><label for="fdsc-name">' + T.name + '</label><input id="fdsc-name" name="name" type="text" autocomplete="name" maxlength="80" required></div>' +
        '<div class="fdsc-f"><label for="fdsc-email">' + T.email + '</label><input id="fdsc-email" name="email" type="email" autocomplete="email" maxlength="120" required dir="ltr"></div>' +
        '<div class="fdsc-f"><label for="fdsc-company">' + T.company + '</label><input id="fdsc-company" name="company" type="text" autocomplete="organization" maxlength="120" required></div>' +
        '<div class="fdsc-f"><label for="fdsc-size">' + T.size + '</label><select id="fdsc-size" name="teamSize"><option value="">' + T.sizePick + '</option>' + sizes + '</select></div>' +
        '<div class="fdsc-f"><label for="fdsc-phone">' + T.phone + ' <small>' + T.optional + '</small></label><input id="fdsc-phone" name="phone" type="tel" autocomplete="tel" maxlength="30" dir="ltr" placeholder="+971 50 123 4567"></div>' +
        '<div class="fdsc-f"><span style="font-size:13px;font-weight:600;color:#1E1E24">' + T.lang + '</span><div class="fdsc-seg" role="radiogroup" aria-label="' + T.lang + '">' +
          '<label><input type="radio" name="language" value="en"' + (ar ? '' : ' checked') + '>' + T.en + '</label>' +
          '<label><input type="radio" name="language" value="ar"' + (ar ? ' checked' : '') + '>' + T.arabic + '</label></div></div>' +
        '<div class="fdsc-f wide"><label for="fdsc-notes">' + T.notes + ' <small>' + T.optional + '</small></label><textarea id="fdsc-notes" name="notes" maxlength="600" rows="2" placeholder="' + T.notesPh + '"></textarea></div>' +
        '<label class="fdsc-check fdsc-f wide" style="flex-direction:row"><input type="checkbox" name="hasAccount">' + T.hasAccount + '</label>' +
      '</div>' +
      '<div class="fdsc-hp" aria-hidden="true"><label>Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>' +
      '<p class="fdsc-msg" role="alert" hidden></p>' +
      '<button class="fdsc-submit" type="submit">' + T.submit + '</button>' +
      '<p class="fdsc-fine">' + T.fine + '</p></form>';
  }

  function buildModal() {
    modal = document.createElement('div');
    modal.className = 'fdsc';
    if (ar) modal.setAttribute('dir', 'rtl');
    modal.innerHTML = '<div class="fdsc-box" role="dialog" aria-modal="true" aria-labelledby="fdsc-title">' +
      '<button class="fdsc-x" type="button" aria-label="' + T.close + '">' + ICON_X + '</button><div class="fdsc-body"></div></div>';
    document.body.appendChild(modal);
    modal.querySelector('.fdsc-x').addEventListener('click', close);
    modal.addEventListener('mousedown', function (e) { if (e.target === modal) close(); });
    modal.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { close(); return; }
      if (e.key !== 'Tab') return;
      var f = modal.querySelectorAll('button, input:not([tabindex="-1"]), select, textarea, a[href]');
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    });
  }

  function renderForm() {
    var body = modal.querySelector('.fdsc-body');
    body.innerHTML = formHtml();
    form = body.querySelector('form');
    form.addEventListener('submit', submit);
  }

  function open() {
    if (!modal) buildModal();
    if (!form || !modal.contains(form)) renderForm();
    // The team size box on signup links (track.js) already asked how many employees they have.
    try {
      var size = sessionStorage.getItem('fd_team_size');
      if (size) form.elements.teamSize.value = size;
      sessionStorage.removeItem('fd_team_size');
    } catch (_) {}
    lastFocus = document.activeElement;
    modal.classList.add('open');
    document.documentElement.style.overflow = 'hidden';
    setTimeout(function () { var n = modal.querySelector('#fdsc-name') || modal.querySelector('.fdsc-done'); if (n) n.focus(); }, 30);
  }

  function close() {
    if (!modal) return;
    modal.classList.remove('open');
    document.documentElement.style.overflow = '';
    if (location.hash === '#setup-call') history.replaceState(null, '', location.pathname + location.search);
    if (lastFocus && lastFocus.focus) lastFocus.focus();
  }

  function submit(e) {
    e.preventDefault();
    var msg = form.querySelector('.fdsc-msg'), btn = form.querySelector('.fdsc-submit');
    var v = function (n) { return (form.elements[n].value || '').trim(); };
    var data = {
      name: v('name'), email: v('email'), company: v('company'), teamSize: v('teamSize'), phone: v('phone'),
      language: (form.querySelector('input[name=language]:checked') || {}).value || 'en',
      hasAccount: form.elements.hasAccount.checked, notes: v('notes'), website: v('website'),
      source: (location.pathname + location.search).slice(0, 200),
      timezone: (function () { try { return Intl.DateTimeFormat().resolvedOptions().timeZone; } catch (_) { return ''; } })()
    };
    if (!data.name || !data.company || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email)) {
      msg.textContent = T.bad; msg.hidden = false;
      (form.elements[!data.name ? 'name' : !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email) ? 'email' : 'company']).focus();
      return;
    }
    msg.hidden = true; btn.disabled = true; btn.textContent = T.sending;
    fetch('/api/setup-call', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data) })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(r.status); })
      .then(function (res) {
        if (!res || !res.ok) throw new Error('failed');
        report();
        var first = data.name.split(/\s+/)[0];
        modal.querySelector('.fdsc-body').innerHTML = '<div class="fdsc-ok"><span class="fdsc-ok-ic">' + ICON_CAL + '</span>' +
          '<h2 id="fdsc-title">' + T.okTitle + '</h2><p>' + esc(T.ok.replace('{name}', first)) + '</p>' +
          '<a href="' + waHref + '" target="_blank" rel="noopener">' + T.hurry + '</a><br>' +
          '<button class="fdsc-done" type="button">' + T.done + '</button></div>';
        form = null;
        modal.querySelector('.fdsc-done').addEventListener('click', close);
        modal.querySelector('.fdsc-done').focus();
      })
      .catch(function () {
        msg.innerHTML = esc(T.err) + ' <a href="' + waHref + '" target="_blank" rel="noopener">WhatsApp</a>';
        msg.hidden = false;
        btn.disabled = false; btn.textContent = T.submit;
      });
  }

  function buildBar() {
    if (barHidden()) return;
    var bar = document.createElement('div');
    bar.className = 'fdsb';
    if (ar) bar.setAttribute('dir', 'rtl');
    bar.setAttribute('role', 'region');
    bar.setAttribute('aria-label', T.barCta);
    bar.innerHTML = '<div class="fdsb-in"><span class="fdsb-ic">' + ICON_CAL + '</span>' +
      '<span class="fdsb-long">' + T.barLong + '</span><span class="fdsb-short">' + T.barShort + '</span>' +
      '<button class="fdsb-cta" type="button">' + T.barCta + ICON_ARROW + '</button></div>' +
      '<button class="fdsb-x" type="button" aria-label="' + T.hideBar + '">' + ICON_X + '</button>';
    var nav = document.querySelector('nav[aria-label="Primary"]') || document.querySelector('body > nav');
    if (nav && nav.parentNode) nav.parentNode.insertBefore(bar, nav);
    else document.body.insertBefore(bar, document.body.firstChild);
    // The bar stays pinned at the top while scrolling; the sticky nav sits just below it.
    // When main.js slides the nav away on scroll down, it tucks behind the bar.
    function pinNav() { if (nav) nav.style.top = bar.offsetHeight + 'px'; }
    pinNav();
    if (window.ResizeObserver) new ResizeObserver(pinNav).observe(bar);
    else window.addEventListener('resize', pinNav);
    // On phones the whole bar is the button (the pill is hidden to keep it to one line).
    bar.querySelector('.fdsb-in').addEventListener('click', open);
    bar.querySelector('.fdsb-x').addEventListener('click', function (e) {
      e.stopPropagation();
      try { localStorage.setItem(HIDE_KEY, String(Date.now())); } catch (_) {}
      bar.remove();
      if (nav) nav.style.top = '';
    });
  }

  function init() {
    var style = document.createElement('style');
    style.textContent = CSS;
    document.head.appendChild(style);
    buildBar();
    document.addEventListener('click', function (e) {
      var t = e.target.closest && e.target.closest('[data-setup-call], a[href="#setup-call"]');
      if (!t) return;
      e.preventDefault();
      open();
    });
    if (location.hash === '#setup-call') open();
    window.addEventListener('hashchange', function () { if (location.hash === '#setup-call') open(); });
  }

  if (document.body) init();
  else document.addEventListener('DOMContentLoaded', init);
})();
