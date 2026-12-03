// FlexDays "Chat with us" button (website only).
// A floating button that opens WhatsApp or Messenger. Plain links: no third-party chat script,
// nothing new for the cookie banner. Each tap is reported to Meta (Contact) and Google Ads,
// but only when consent.js allows the tags to send.
(function () {
  var WHATSAPP = '201551542741';            // international format, digits only
  var MESSENGER = '61594627290898';         // Facebook Page id (m.me/<id>)
  // Fill this in after creating a "Contact" conversion in Google Ads, e.g. 'AW-18601177021/AbCdEf'.
  var GOOGLE_ADS_CONTACT_SEND_TO = '';

  var ar = (document.documentElement.lang || '').slice(0, 2).toLowerCase() === 'ar';
  var T = ar ? {
    open: 'راسلنا', close: 'إغلاق', title: 'لديك سؤال؟ راسلنا.',
    sub: 'نرد على رسائلك بالعربية أو الإنجليزية.',
    wa: 'واتساب', waSub: 'راسلنا على واتساب', ms: 'ماسنجر', msSub: 'راسلنا على فيسبوك ماسنجر',
    msg: 'مرحبًا، أود معرفة المزيد عن FlexDays.'
  } : {
    open: 'Chat with us', close: 'Close', title: 'Questions? Message us.',
    sub: 'We reply in English or Arabic.',
    wa: 'WhatsApp', waSub: 'Message us on WhatsApp', ms: 'Messenger', msSub: 'Message us on Facebook Messenger',
    msg: "Hi, I'd like to know more about FlexDays."
  };

  var ICON_CHAT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z"/><path d="M9.5 12h.01M13 12h.01M16.5 12h.01" stroke-width="2.6"/></svg>';
  var ICON_X = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg>';
  // Official brand marks (shapes from Simple Icons, CC0) in each brand's own colours.
  var ICON_WA = '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#25D366" d="M17.472 14.382c-.297-.149-1.758-.867-2.03-.967-.273-.099-.471-.148-.67.15-.197.297-.767.966-.94 1.164-.173.199-.347.223-.644.075-.297-.15-1.255-.463-2.39-1.475-.883-.788-1.48-1.761-1.653-2.059-.173-.297-.018-.458.13-.606.134-.133.298-.347.446-.52.149-.174.198-.298.298-.497.099-.198.05-.371-.025-.52-.075-.149-.669-1.612-.916-2.207-.242-.579-.487-.5-.669-.51-.173-.008-.371-.01-.57-.01-.198 0-.52.074-.792.372-.272.297-1.04 1.016-1.04 2.479 0 1.462 1.065 2.875 1.213 3.074.149.198 2.096 3.2 5.077 4.487.709.306 1.262.489 1.694.625.712.227 1.36.195 1.871.118.571-.085 1.758-.719 2.006-1.413.248-.694.248-1.289.173-1.413-.074-.124-.272-.198-.57-.347m-5.421 7.403h-.004a9.87 9.87 0 01-5.031-1.378l-.361-.214-3.741.982.998-3.648-.235-.374a9.86 9.86 0 01-1.51-5.26c.001-5.45 4.436-9.884 9.888-9.884 2.64 0 5.122 1.03 6.988 2.898a9.825 9.825 0 012.893 6.994c-.003 5.45-4.437 9.884-9.885 9.884m8.413-18.297A11.815 11.815 0 0012.05 0C5.495 0 .16 5.335.157 11.892c0 2.096.547 4.142 1.588 5.945L.057 24l6.305-1.654a11.882 11.882 0 005.683 1.448h.005c6.554 0 11.89-5.335 11.893-11.893a11.821 11.821 0 00-3.48-8.413Z"/></svg>';
  var ICON_MS = '<svg viewBox="0 0 24 24" aria-hidden="true"><defs><radialGradient id="fdc-ms" cx="0.19" cy="0.99" r="1.09"><stop offset="0" stop-color="#0099FF"/><stop offset="0.6" stop-color="#A033FF"/><stop offset="0.9" stop-color="#FF5280"/><stop offset="1" stop-color="#FF7061"/></radialGradient></defs><path fill="url(#fdc-ms)" d="M.001 11.639C.001 4.949 5.241 0 12.001 0S24 4.95 24 11.639c0 6.689-5.24 11.638-12 11.638-1.21 0-2.38-.16-3.47-.46a.96.96 0 00-.64.05l-2.39 1.05a.96.96 0 01-1.35-.85l-.07-2.14a.97.97 0 00-.32-.68A11.39 11.389 0 01.002 11.64zm8.32-2.19l-3.52 5.6c-.35.53.32 1.139.82.75l3.79-2.87c.26-.2.6-.2.87 0l2.8 2.1c.84.63 2.04.4 2.6-.48l3.52-5.6c.35-.53-.32-1.13-.82-.75l-3.79 2.87c-.25.2-.6.2-.86 0l-2.8-2.1a1.8 1.8 0 00-2.61.48z"/></svg>';

  var CSS =
    '.fdc{position:fixed;bottom:20px;inset-inline-end:20px;z-index:1000;font-family:inherit;transition:bottom .2s ease}' +
    '.fdc-btn{display:flex;align-items:center;gap:8px;height:52px;padding:0 20px 0 16px;border:none;border-radius:999px;cursor:pointer;' +
      'background:linear-gradient(135deg,#1679d7,#09bccc);color:#fff;font:inherit;font-size:15px;font-weight:700;' +
      'box-shadow:0 10px 24px -8px rgba(22,121,215,.55),0 2px 6px rgba(13,37,63,.15)}' +
    '.fdc-btn svg{display:block;width:24px;height:24px;flex-shrink:0}' +
    '.fdc-btn:focus-visible{outline:3px solid #93c5fd;outline-offset:3px}' +
    '.fdc-btn .fdc-x{display:none}' +
    '.fdc-chat{display:contents}' +
    '.fdc.open .fdc-btn .fdc-chat{display:none}.fdc.open .fdc-btn .fdc-x{display:flex;align-items:center;justify-content:center}' +
    '.fdc.open .fdc-btn{width:auto;aspect-ratio:1/1;padding:0;justify-content:center}' +
    '.fdc-panel{position:absolute;bottom:64px;inset-inline-end:0;width:290px;max-width:calc(100vw - 32px);background:#fff;' +
      'border:1px solid #D9DCE1;border-radius:16px;box-shadow:0 18px 40px -12px rgba(13,37,63,.28);padding:16px;display:none}' +
    '.fdc.open .fdc-panel{display:block}' +
    '.fdc-panel b{display:block;font-size:16px;color:#1E1E24;margin-bottom:2px}' +
    '.fdc-panel p{margin:0 0 12px;font-size:13px;color:#6B6B76;line-height:1.5}' +
    '.fdc-opt{display:flex;align-items:center;gap:12px;padding:10px 12px;border:1px solid #eef0f3;border-radius:12px;text-decoration:none;color:#1E1E24;transition:border-color .2s,background .2s}' +
    '.fdc-opt+.fdc-opt{margin-top:8px}' +
    '.fdc-opt:hover,.fdc-opt:focus-visible{border-color:#b3d4f5;background:#f5f9ff}' +
    '.fdc-opt svg{width:36px;height:36px;flex-shrink:0}' +
    '.fdc-opt span{display:flex;flex-direction:column;font-size:15px;font-weight:700;line-height:1.3}' +
    '.fdc-opt small{font-size:12.5px;font-weight:500;color:#6B6B76}' +
    '@media (max-width:600px){.fdc{bottom:16px;inset-inline-end:16px}.fdc-btn{width:56px;height:56px;padding:0;justify-content:center}.fdc-label{display:none}}' +
    '@media print{.fdc{display:none}}';

  function report(channel) {
    if (!window.fdConsent || !window.fdConsent.allowed()) return;
    if (window.fbq) window.fbq('track', 'Contact', { content_name: channel });
    if (window.gtag) {
      window.gtag('event', 'contact', { method: channel });
      if (GOOGLE_ADS_CONTACT_SEND_TO) window.gtag('event', 'conversion', { send_to: GOOGLE_ADS_CONTACT_SEND_TO });
    }
  }

  function build() {
    var style = document.createElement('style');
    style.textContent = CSS;
    document.head.appendChild(style);

    var root = document.createElement('div');
    root.className = 'fdc';
    if (ar) root.setAttribute('dir', 'rtl');
    var wa = 'https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(T.msg);
    var ms = 'https://m.me/' + MESSENGER;
    root.innerHTML =
      '<div class="fdc-panel" id="fdc-panel" role="dialog" aria-label="' + T.title + '">' +
        '<b>' + T.title + '</b><p>' + T.sub + '</p>' +
        '<a class="fdc-opt" data-ch="whatsapp" href="' + wa + '" target="_blank" rel="noopener">' + ICON_WA +
          '<span>' + T.wa + '<small>' + T.waSub + '</small></span></a>' +
        '<a class="fdc-opt" data-ch="messenger" href="' + ms + '" target="_blank" rel="noopener">' + ICON_MS +
          '<span>' + T.ms + '<small>' + T.msSub + '</small></span></a>' +
      '</div>' +
      '<button class="fdc-btn" type="button" aria-expanded="false" aria-controls="fdc-panel" aria-label="' + T.open + '">' +
        '<span class="fdc-chat">' + ICON_CHAT + '<span class="fdc-label">' + T.open + '</span></span>' +
        '<span class="fdc-x">' + ICON_X + '</span>' +
      '</button>';
    document.body.appendChild(root);

    var btn = root.querySelector('.fdc-btn');
    function set(open) {
      root.classList.toggle('open', open);
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
      btn.setAttribute('aria-label', open ? T.close : T.open);
    }
    btn.addEventListener('click', function () { set(!root.classList.contains('open')); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') set(false); });
    document.addEventListener('click', function (e) { if (!root.contains(e.target)) set(false); });
    Array.prototype.forEach.call(root.querySelectorAll('.fdc-opt'), function (a) {
      a.addEventListener('click', function () { report(a.getAttribute('data-ch')); set(false); });
    });

    // Sit above the cookie banner and the homepage's phone CTA bar while they show.
    function place() {
      var lift = 0;
      var bar = document.querySelector('.fd-cc');
      if (bar && bar.style.display !== 'none' && bar.offsetHeight > 0) lift = bar.getBoundingClientRect().height + 28;
      var cta = document.querySelector('.m-cta.show');
      // measured from its resting place: it is still sliding in when the class changes
      if (cta && cta.offsetHeight > 0) lift = Math.max(lift, (parseFloat(getComputedStyle(cta).bottom) || 0) + cta.offsetHeight + 12);
      root.style.bottom = lift ? lift + 'px' : '';
    }
    var cta = document.querySelector('.m-cta');
    if (cta) new MutationObserver(place).observe(cta, { attributes: true, attributeFilter: ['class'] });
    var watched = null, barObs = new MutationObserver(place);
    function watchBar() {
      var bar = document.querySelector('.fd-cc');
      if (bar && bar !== watched) { watched = bar; barObs.observe(bar, { attributes: true, attributeFilter: ['style'] }); }
      place();
    }
    watchBar();
    new MutationObserver(watchBar).observe(document.body, { childList: true }); // the banner is added to <body>
    window.addEventListener('resize', place);
  }

  if (document.body) build();
  else document.addEventListener('DOMContentLoaded', build);
})();
