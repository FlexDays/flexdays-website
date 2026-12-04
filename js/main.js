/* ==========================================================================
   FlexDays: interaction & motion. Vanilla JS, no libraries. Pairs with /css/animations.css.
   Loaded with `defer` just before </body> on every page.

   Reusable hooks (see the bottom of this comment):
     data-reveal                 fade + slide up when it scrolls into view (once)
     data-reveal="stagger"       same for each direct child, one after another
     data-count="250"            count up to 250 when visible (keeps any text around the number)
     data-collapse="4"           clamp to 4 lines with a "Read more" toggle
     data-tabs                   children with data-tab-label="…" become tabs
     data-accordion="single"     only one <details> inside stays open at a time
   ========================================================================== */
(function () {
  'use strict';

  var root = document.documentElement;
  root.classList.add('js', 'fx');                     // CSS only hides things once these are set

  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var finePointer = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var phone = window.matchMedia('(max-width: 720px)');
  var drawerWidth = window.matchMedia('(max-width: 1024px)');
  var hasIO = 'IntersectionObserver' in window;
  var EASE = 'cubic-bezier(.2,.7,.2,1)';
  var isAr = /^ar/i.test(root.lang || '');

  var T = isAr ? {
    allFeatures: function (n) { return 'عرض كل المزايا (' + n + ')'; },
    fewer: 'عرض أقل',
    moreCards: function (n) { return 'عرض المزيد من المزايا (' + n + ')'; },
    readMore: 'اقرأ المزيد',
    readLess: 'عرض أقل',
    contents: 'المحتويات',
    onThisPage: 'في هذه الصفحة',
    top: 'العودة إلى الأعلى'
  } : {
    allFeatures: function (n) { return 'See all ' + n + ' features'; },
    fewer: 'Show fewer',
    moreCards: function (n) { return 'Show ' + n + ' more features'; },
    readMore: 'Read more',
    readLess: 'Read less',
    contents: 'Contents',
    onThisPage: 'On this page',
    top: 'Back to top'
  };

  // ── Helpers ──────────────────────────────────────────────────────────────
  function $$(sel, ctx) { return Array.prototype.slice.call((ctx || document).querySelectorAll(sel)); }

  function onceInView(els, fn, opts) {
    if (!els.length) return;
    if (reduce || !hasIO) { els.forEach(fn); return; }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { io.unobserve(e.target); fn(e.target); }
      });
    }, opts || { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    els.forEach(function (el) { io.observe(el); });
  }

  // Animate an element's height between two states; `change` switches the state.
  function morph(el, change, done) {
    var from = el.offsetHeight;
    change();
    var to = el.offsetHeight;
    if (reduce || !el.animate || from === to) { if (done) done(); return; }
    el.style.overflow = 'hidden';
    var a = el.animate({ height: [from + 'px', to + 'px'] }, { duration: 320, easing: EASE });
    a.finished.then(function () { el.style.overflow = ''; if (done) done(); }, function () {});
  }

  function makeBtn(cls, text) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = cls; b.textContent = text;
    return b;
  }

  // One rAF-throttled scroll loop for everything scroll-driven in JS
  var scrollHandlers = [];
  var ticking = false;
  function onScroll(fn) { scrollHandlers.push(fn); }
  function runScroll() {
    var y = window.scrollY;
    scrollHandlers.forEach(function (fn) { fn(y); });
    ticking = false;
  }
  window.addEventListener('scroll', function () {
    if (!ticking) { ticking = true; requestAnimationFrame(runScroll); }
  }, { passive: true });
  window.addEventListener('resize', function () { requestAnimationFrame(runScroll); });

  // ── 1. Scroll reveal ─────────────────────────────────────────────────────
  // a) explicit hooks
  $$('[data-reveal="stagger"]').forEach(function (group) {
    group.removeAttribute('data-reveal');
    Array.prototype.forEach.call(group.children, function (child, i) {
      child.setAttribute('data-reveal', '');
      child.style.setProperty('--i', i);
    });
  });
  // b) pages without their own reveal system: tag main content blocks automatically
  if (!document.querySelector('.reveal, [data-reveal]')) {
    var picked = [];
    $$('header.hero .container > *, header.hero .narrow > *, header.hero .hero-grid > *, ' +
       'section .container > *, .narrow > *, .policy > *, .posts > *, .stats > *').forEach(function (el) {
      if (el.closest('nav, footer') || el.matches('script, style') || el.offsetParent === null) return;
      for (var k = 0; k < picked.length; k++) if (picked[k].contains(el) || el.contains(picked[k])) return;
      picked.push(el);
    });
    // The first screen (the hero) enters in order on load: headline, text, button…
    var vh = window.innerHeight, n = 0;
    picked.forEach(function (el) {
      el.setAttribute('data-reveal', '');
      if (el.getBoundingClientRect().top < vh) el.style.setProperty('--i', n++);
    });
  }
  onceInView($$('[data-reveal]'), function (el) { el.classList.add('is-in'); }, { threshold: 0.08, rootMargin: '0px 0px -40px 0px' });

  // ── 2. Scroll progress bar ───────────────────────────────────────────────
  if (!reduce) {
    var bar = document.createElement('div');
    bar.className = 'scroll-progress';
    bar.setAttribute('aria-hidden', 'true');
    document.body.appendChild(bar);
    onScroll(function (y) {
      var max = root.scrollHeight - window.innerHeight;
      bar.style.setProperty('--p', max > 0 ? Math.min(y / max, 1) : 0);
    });
  }

  // ── 3. Header: blur/shadow after 50px, hide on scroll down, show on scroll up ─
  var nav = document.querySelector('nav[aria-label="Primary"]') || document.querySelector('body > nav, nav');
  if (nav) {
    var lastY = window.scrollY;
    onScroll(function (y) {
      nav.classList.toggle('fx-scrolled', y > 50);
      var keep = y <= 120 || nav.classList.contains('menu-open') || nav.contains(document.activeElement);
      if (keep || lastY - y > 6) nav.classList.remove('fx-nav-hide');
      else if (y - lastY > 6) nav.classList.add('fx-nav-hide');
      lastY = y;
    });
  }

  // ── 4. Active nav link for the section in view ───────────────────────────
  var navLinks = nav ? $$('a[href^="#"]', nav).filter(function (a) { return a.getAttribute('href').length > 1; }) : [];
  if (navLinks.length && hasIO) {
    var navIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        navLinks.forEach(function (a) {
          var on = a.getAttribute('href') === '#' + e.target.id;
          a.classList.toggle('active', on);
          if (on) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    navLinks.forEach(function (a) {
      var t = document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));
      if (t) navIO.observe(t);
    });
  }

  // ── 5. Phone menu: slide-in drawer, backdrop, scroll lock, focus handling ─
  // Pages with a .nav-toggle already open/close the menu (and handle Escape and
  // link clicks); this adds the drawer behaviour around that.
  var toggle = nav && nav.querySelector('.nav-toggle');
  var menu = nav && nav.querySelector('.nav-menu');
  if (toggle && menu) {
    var backdrop = document.createElement('div');
    backdrop.className = 'fx-backdrop';
    backdrop.setAttribute('aria-hidden', 'true');
    document.body.appendChild(backdrop);
    var wasOpen = false;
    var sync = function () {
      var open = nav.classList.contains('menu-open') && drawerWidth.matches;
      if (open === wasOpen) return;
      wasOpen = open;
      backdrop.classList.toggle('show', open);
      root.classList.toggle('fx-lock', open);
      if (open) {
        nav.style.setProperty('--fx-nav-h', nav.offsetHeight + 'px');
        nav.classList.remove('fx-nav-hide');
        var first = menu.querySelector('a, button');
        if (first) first.focus({ preventScroll: true });
      } else if (menu.contains(document.activeElement)) {
        toggle.focus({ preventScroll: true });
      }
    };
    new MutationObserver(sync).observe(nav, { attributes: true, attributeFilter: ['class'] });
    var close = function () { if (nav.classList.contains('menu-open')) toggle.click(); };
    backdrop.addEventListener('click', close);
    // Tabbing out of the open drawer closes it
    nav.addEventListener('focusout', function (e) {
      if (wasOpen && e.relatedTarget && !nav.contains(e.relatedTarget)) close();
    });
    drawerWidth.addEventListener('change', function () { if (!drawerWidth.matches) close(); sync(); });
  }

  // ── 6. Lazy images fade in once loaded ───────────────────────────────────
  $$('img[loading="lazy"]').forEach(function (img) {
    if (img.complete) return;                         // already there: never hide it
    img.classList.add('fx-img-wait');
    var done = function () { img.classList.add('fx-img-done'); img.classList.remove('fx-img-wait'); };
    img.addEventListener('load', done, { once: true });
    img.addEventListener('error', done, { once: true });
  });

  // ── 7. Count-up: [data-count] and plain-number stats ─────────────────────
  $$('.stat b').forEach(function (b) {
    var t = b.textContent.trim();
    if (/^\d{1,5}$/.test(t) && !b.hasAttribute('data-count')) b.setAttribute('data-count', t);
  });
  var counters = $$('[data-count]');
  if (counters.length && !reduce && hasIO) {
    counters.forEach(function (el) {
      el.dataset.fxText = el.textContent;             // "250+" stays "250+" at the end
      el.textContent = el.dataset.fxText.replace(/\d[\d,.]*/, '0');
    });
    onceInView(counters, function (el) {
      var target = parseFloat(el.dataset.count) || 0, t0 = performance.now(), D = parseInt(el.dataset.countMs, 10) || 400;
      (function step(now) {
        var p = Math.min((now - t0) / D, 1);
        var v = Math.round(target * (1 - Math.pow(1 - p, 3)));
        el.textContent = p < 1 ? el.dataset.fxText.replace(/\d[\d,.]*/, v.toLocaleString('en-US')) : el.dataset.fxText;
        if (p < 1) requestAnimationFrame(step);
      })(t0);
    }, { threshold: 0.6 });
  }

  // ── 8. Accordions: smooth <details>, optional single-open groups ─────────
  function setupDetails(d) {
    var summary = d.querySelector(':scope > summary');
    if (!summary || d.closest('nav, footer')) return;
    d.classList.add('fx-acc');
    if (d.open) d.classList.add('is-open');
    var anim = null;

    function open() {
      var start = d.offsetHeight;
      if (anim) anim.cancel();
      d.style.overflow = 'hidden';
      d.classList.remove('is-closing');
      d.classList.add('is-open', 'is-opening-start');
      d.open = true;
      var end = d.offsetHeight;                       // flushes styles so the text fades in
      d.classList.remove('is-opening-start');
      summary.setAttribute('aria-expanded', 'true');
      var a = anim = d.animate({ height: [start + 'px', end + 'px'] }, { duration: 360, easing: EASE });
      a.finished.then(function () { if (anim === a) { anim = null; d.style.overflow = ''; } }, function () {});
      var group = d.closest('[data-accordion="single"]');
      if (group) $$('details.is-open', group).forEach(function (o) { if (o !== d && o._fxClose) o._fxClose(); });
    }
    function close() {
      var start = d.offsetHeight;
      if (anim) anim.cancel();
      d.style.overflow = 'hidden';
      d.classList.remove('is-open');
      d.classList.add('is-closing');
      summary.setAttribute('aria-expanded', 'false');
      var cs = getComputedStyle(d);
      var closedH = summary.offsetHeight + parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom) +
        parseFloat(cs.borderTopWidth) + parseFloat(cs.borderBottomWidth);
      var a = anim = d.animate({ height: [start + 'px', closedH + 'px'] }, { duration: 300, easing: EASE });
      a.finished.then(function () {
        if (anim !== a) return;
        anim = null; d.open = false; d.classList.remove('is-closing'); d.style.overflow = '';
      }, function () {});
    }
    d._fxClose = function () { if (reduce || !d.animate) { d.open = false; d.classList.remove('is-open'); } else close(); };

    summary.addEventListener('click', function (e) {
      if (reduce || !d.animate) {
        var willOpen = !d.open;
        d.classList.toggle('is-open', willOpen);
        if (willOpen) {
          var group = d.closest('[data-accordion="single"]');
          if (group) $$('details[open]', group).forEach(function (o) { if (o !== d) { o.open = false; o.classList.remove('is-open'); } });
        }
        return;
      }
      e.preventDefault();
      if (!d.open || d.classList.contains('is-closing')) open(); else close();
    });
  }
  $$('details').forEach(setupDetails);

  // ── 9. Collapsers ────────────────────────────────────────────────────────
  // a) long plan feature lists: first 5, "See all N features"
  $$('.plan-features').forEach(function (ul) {
    var items = ul.querySelectorAll(':scope > li');
    if (items.length <= 7) return;
    for (var i = 5; i < items.length; i++) items[i].classList.add('fx-x');
    ul.classList.add('fx-collapsed');
    ul.id = ul.id || 'fx-pf-' + Math.random().toString(36).slice(2, 7);
    var btn = makeBtn('fx-more', T.allFeatures(items.length));
    btn.setAttribute('aria-expanded', 'false');
    btn.setAttribute('aria-controls', ul.id);
    ul.after(btn);
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      btn.textContent = open ? T.allFeatures(items.length) : T.fewer;
      morph(ul, function () { ul.classList.toggle('fx-collapsed', open); });
    });
  });

  // b) long feature grids on phones: 6 cards, "Show N more"
  $$('.features-grid').forEach(function (grid) {
    var cards = Array.prototype.filter.call(grid.children, function (c) { return c.classList.contains('feat-card'); });
    if (cards.length <= 7) return;
    cards.slice(6).forEach(function (c) { c.classList.add('fx-x'); });
    grid.classList.add('fx-clip');
    var btn = makeBtn('fx-more fx-more-grid', T.moreCards(cards.length - 6));
    grid.after(btn);
    btn.addEventListener('click', function () {
      morph(grid, function () { grid.classList.remove('fx-clip'); });
      cards[6].setAttribute('tabindex', '-1');        // keyboard users continue from the first new card
      cards[6].focus({ preventScroll: true });
      btn.remove();
    });
  });

  // c) data-collapse="N": clamp to N lines with "Read more"
  $$('[data-collapse]').forEach(function (el, i) {
    var lines = parseInt(el.getAttribute('data-collapse'), 10) || 4;
    var lh = parseFloat(getComputedStyle(el).lineHeight) || 24;
    var maxH = Math.round(lines * lh);
    if (el.scrollHeight <= maxH + 4) return;          // short enough already
    el.id = el.id || 'fx-rm-' + i;
    el.style.setProperty('--fx-clamp-h', maxH + 'px');
    el.classList.add('fx-clamped');
    var btn = makeBtn('fx-more', T.readMore);
    btn.setAttribute('aria-expanded', 'false');
    btn.setAttribute('aria-controls', el.id);
    el.after(btn);
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') === 'true';
      btn.setAttribute('aria-expanded', String(!open));
      btn.textContent = open ? T.readMore : T.readLess;
      morph(el, function () { el.classList.toggle('fx-clamped', open); });
    });
  });

  // d) footer columns become dropdowns on phones
  $$('footer .footer-col').forEach(function (col, i) {
    var head = col.querySelector('.footer-heading');
    var list = col.querySelector('.footer-links');
    if (!head || !list) return;
    list.id = list.id || 'fx-fl-' + i;
    var btn = makeBtn('fx-fh', head.textContent.trim());
    btn.setAttribute('aria-controls', list.id);
    btn.setAttribute('aria-expanded', 'false');
    head.textContent = '';
    head.appendChild(btn);
    col.classList.add('fx-fcol');
    btn.addEventListener('click', function () {
      if (!phone.matches) return;
      var open = !col.classList.contains('open');
      btn.setAttribute('aria-expanded', String(open));
      morph(col, function () { col.classList.toggle('open', open); });
    });
  });

  // e) table of contents: collapsible on phones + floating "On this page" menu
  $$('.toc').forEach(function (toc) {
    var title = toc.querySelector(':scope > strong');
    var list = toc.querySelector('ol, ul');
    if (!title || !list) return;
    list.id = list.id || 'fx-toc-list';
    var tbtn = makeBtn('fx-toc-btn', title.textContent.trim() || T.contents);
    tbtn.setAttribute('aria-controls', list.id);
    title.replaceWith(tbtn);
    toc.classList.add('fx-toc');
    var setOpen = function (open) { tbtn.setAttribute('aria-expanded', String(open)); toc.classList.toggle('closed', !open); };
    setOpen(!phone.matches);
    tbtn.addEventListener('click', function () {
      var open = toc.classList.contains('closed');
      morph(toc, function () { setOpen(open); });
    });

    var links = $$('a[href^="#"]', list);
    if (!links.length) return;
    var wrap = document.createElement('div');
    wrap.className = 'fx-otp';
    var pill = makeBtn('fx-otp-pill', T.onThisPage);
    var panel = document.createElement('div');
    panel.className = 'fx-otp-panel';
    panel.id = 'fx-otp-panel';
    pill.setAttribute('aria-expanded', 'false');
    pill.setAttribute('aria-controls', panel.id);
    var closePanel = function () { wrap.classList.remove('open'); pill.setAttribute('aria-expanded', 'false'); };
    links.forEach(function (a) {
      var c = a.cloneNode(true);
      c.addEventListener('click', closePanel);
      panel.appendChild(c);
    });
    wrap.appendChild(panel);
    wrap.appendChild(pill);
    document.body.appendChild(wrap);
    pill.addEventListener('click', function () {
      var open = !wrap.classList.contains('open');
      wrap.classList.toggle('open', open);
      pill.setAttribute('aria-expanded', String(open));
    });
    document.addEventListener('click', function (e) { if (!wrap.contains(e.target)) closePanel(); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && wrap.classList.contains('open')) { closePanel(); pill.focus(); }
    });
    if (hasIO) {
      new IntersectionObserver(function (en) {
        wrap.classList.toggle('show', !en[0].isIntersecting && en[0].boundingClientRect.top < 0);
        if (!wrap.classList.contains('show')) closePanel();
      }).observe(toc);
      var panelLinks = $$('a', panel);
      var secIO = new IntersectionObserver(function (en) {
        en.forEach(function (e) {
          if (!e.isIntersecting) return;
          panelLinks.forEach(function (a) { a.classList.toggle('active', a.getAttribute('href') === '#' + e.target.id); });
        });
      }, { rootMargin: '-20% 0px -70% 0px' });
      links.forEach(function (a) {
        var t = document.getElementById(decodeURIComponent(a.getAttribute('href').slice(1)));
        if (t) secIO.observe(t);
      });
    }
  });

  // ── 10. data-tabs ────────────────────────────────────────────────────────
  $$('[data-tabs]').forEach(function (box, b) {
    var panels = Array.prototype.filter.call(box.children, function (c) { return c.hasAttribute('data-tab-label'); });
    if (panels.length < 2) return;
    var list = document.createElement('div');
    list.className = 'fx-tablist';
    list.setAttribute('role', 'tablist');
    var tabs = panels.map(function (p, i) {
      var id = 'fx-tab-' + b + '-' + i;
      p.id = p.id || id + '-panel';
      p.classList.add('fx-tabpanel');
      p.setAttribute('role', 'tabpanel');
      p.setAttribute('aria-labelledby', id);
      p.setAttribute('tabindex', '0');
      var t = makeBtn('fx-tab', p.getAttribute('data-tab-label'));
      t.id = id;
      t.setAttribute('role', 'tab');
      t.setAttribute('aria-controls', p.id);
      list.appendChild(t);
      return t;
    });
    box.insertBefore(list, panels[0]);
    function select(i, focus) {
      tabs.forEach(function (t, k) {
        var on = k === i;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        panels[k].hidden = !on;
      });
      if (focus) tabs[i].focus();
    }
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { select(i); });
      t.addEventListener('keydown', function (e) {
        var rtl = getComputedStyle(box).direction === 'rtl';
        var next = { ArrowRight: rtl ? -1 : 1, ArrowLeft: rtl ? 1 : -1 }[e.key];
        if (next) { e.preventDefault(); select((i + next + tabs.length) % tabs.length, true); }
        else if (e.key === 'Home') { e.preventDefault(); select(0, true); }
        else if (e.key === 'End') { e.preventDefault(); select(tabs.length - 1, true); }
      });
    });
    select(0);
  });

  // ── 11. Pricing-card tilt + spotlight (mouse only) ───────────────────────
  if (!reduce && finePointer) {
    $$('.plan-card').forEach(function (card) {
      card.classList.add('tilt');
      var spot = document.createElement('span');
      spot.className = 'tilt-spot';
      spot.setAttribute('aria-hidden', 'true');
      card.appendChild(spot);
      var frame = 0;
      card.addEventListener('pointermove', function (ev) {
        cancelAnimationFrame(frame);
        frame = requestAnimationFrame(function () {
          var r = card.getBoundingClientRect();
          var x = (ev.clientX - r.left) / r.width, y = (ev.clientY - r.top) / r.height;
          var max = r.width > 520 ? 3 : 6;
          card.style.setProperty('--ry', ((x - 0.5) * 2 * max).toFixed(2) + 'deg');
          card.style.setProperty('--rx', ((0.5 - y) * 2 * max).toFixed(2) + 'deg');
          card.style.setProperty('--mx', (x * 100).toFixed(1) + '%');
          card.style.setProperty('--my', (y * 100).toFixed(1) + '%');
          card.classList.add('tilting');
        });
      });
      card.addEventListener('pointerleave', function () { cancelAnimationFrame(frame); card.classList.remove('tilting'); });
    });
  }

  // ── 12. Back to top (after 600px) ────────────────────────────────────────
  var topBtn = makeBtn('fx-top', '');
  topBtn.setAttribute('aria-label', T.top);
  topBtn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 19V5M5 12l7-7 7 7"/></svg>';
  document.body.appendChild(topBtn);
  topBtn.addEventListener('click', function () {
    window.scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' });
    var target = document.querySelector('main, h1') || document.body;   // move focus back to the top too
    if (target && target.focus) { if (!target.hasAttribute('tabindex')) target.setAttribute('tabindex', '-1'); target.focus({ preventScroll: true }); }
  });
  // Stack above the chat button (contact.js, same corner) so neither hides the other.
  // The chat button moves up when the phone CTA bar shows, so follow it.
  function placeTop() {
    var chat = document.querySelector('.fdc-btn');
    if (!chat) { topBtn.style.bottom = topBtn.style.insetInlineEnd = ''; return; }
    var r = chat.getBoundingClientRect();
    if (!r.height) return;
    var rtl = getComputedStyle(document.documentElement).direction === 'rtl';
    var end = rtl ? r.left : window.innerWidth - r.right;
    topBtn.style.bottom = Math.round(window.innerHeight - r.top + 12) + 'px';
    topBtn.style.insetInlineEnd = Math.round(end + Math.max(0, (Math.min(r.width, 56) - 44) / 2)) + 'px';
  }
  onScroll(function (y) { topBtn.classList.toggle('show', y > 600); if (y > 600) placeTop(); });
  window.addEventListener('resize', placeTop);
  document.addEventListener('transitionend', function (e) { if (e.target.classList && e.target.classList.contains('fdc')) placeTop(); });

  // ── 13. Scroll steps: the phone shows the step you're on ──────────────
  // <div class="phone-screen" data-steps="a.webp, b.webp, …"> next to N .ts-point steps.
  // Wide screens: the whole block pins in place and each step holds for a stretch
  // of scrolling before the next one takes over; then the page moves on.
  // Narrow or short screens: the normal stacked layout, and the step crossing
  // the middle of the screen becomes current.
  $$('[data-steps]').forEach(function (screen) {
    var wrap = screen.closest('.onb-inner');
    var steps = wrap ? $$('.ts-point', wrap) : [];
    var srcs = screen.getAttribute('data-steps').split(',').map(function (s) { return s.trim(); }).filter(Boolean);
    if (!steps.length || srcs.length !== steps.length || !('IntersectionObserver' in window)) return;
    var first = screen.querySelector('img');
    var alt = first ? first.getAttribute('alt') : '';
    var shots = srcs.map(function (src, i) {
      var img = document.createElement('img');
      img.className = 'fx-step-shot'; img.src = src; img.alt = i ? '' : alt;
      img.decoding = 'async';
      if (i) img.setAttribute('aria-hidden', 'true');
      screen.appendChild(img);
      return img;
    });
    wrap.classList.add('fx-steps');
    var track = document.createElement('div');
    track.className = 'fx-steps-track';
    track.style.setProperty('--fx-n', steps.length);
    wrap.parentNode.insertBefore(track, wrap);
    track.appendChild(wrap);

    var pinMQ = window.matchMedia('(min-width: 901px) and (min-height: 700px)');
    var pinTop = 0;
    function pinned() { return pinMQ.matches; }
    function setTop() {
      pinTop = Math.max(72, Math.round((window.innerHeight - wrap.offsetHeight) / 2));
      track.style.setProperty('--fx-pin-top', pinTop + 'px');
      track.style.setProperty('--fx-block-h', wrap.offsetHeight + 'px');
    }
    function applyMode() { track.classList.toggle('fx-pin', pinned()); if (pinned()) setTop(); }
    applyMode();
    if (pinMQ.addEventListener) pinMQ.addEventListener('change', applyMode); else pinMQ.addListener(applyMode);
    window.addEventListener('resize', function () { if (pinned()) setTop(); });
    function pinRange() { return track.offsetHeight - wrap.offsetHeight; }

    // pinned: how far you've scrolled through the track picks the step
    onScroll(function () {
      if (!pinned()) return;
      var dist = pinRange();
      if (dist <= 0) return;
      var p = (pinTop - track.getBoundingClientRect().top) / dist;
      show(Math.max(0, Math.min(steps.length - 1, Math.floor(p * steps.length))));
    });
    // pinned: clicking a step scrolls to the middle of its stretch
    steps.forEach(function (s, j) {
      s.addEventListener('click', function () {
        if (!pinned()) return;
        var y = window.scrollY + track.getBoundingClientRect().top - pinTop + pinRange() * (j + 0.5) / steps.length;
        window.scrollTo({ top: y, behavior: reduce ? 'auto' : 'smooth' });
      });
    });

    var current = -1;
    function show(i) {
      if (i === current) return;
      current = i;
      steps.forEach(function (s, j) { s.classList.toggle('is-current', j === i); s.classList.toggle('is-done', j < i); });
      shots.forEach(function (img, j) { img.classList.toggle('is-on', j === i); });
    }
    show(0);
    // stacked: the step crossing the middle of the screen
    var io = new IntersectionObserver(function (entries) {
      if (pinned()) return;
      entries.forEach(function (e) { if (e.isIntersecting) show(steps.indexOf(e.target)); });
    }, { rootMargin: '-50% 0px -50% 0px' });
    steps.forEach(function (s) { io.observe(s); });
  });

  // ── 14. Hero: live cards follow the mouse a little (parallax) ────────────
  var shot = document.querySelector('.hero-shot');
  if (shot && finePointer && !reduce && shot.querySelector('.hx-chip')) {
    var hero = shot.closest('section') || shot, hf = 0;
    hero.addEventListener('pointermove', function (ev) {
      cancelAnimationFrame(hf);
      hf = requestAnimationFrame(function () {
        var r = hero.getBoundingClientRect();
        shot.style.setProperty('--hx', ((ev.clientX - r.left) / r.width * 2 - 1).toFixed(3));
        shot.style.setProperty('--hy', ((ev.clientY - r.top) / r.height * 2 - 1).toFixed(3));
      });
    });
    hero.addEventListener('pointerleave', function () {
      cancelAnimationFrame(hf);
      shot.style.setProperty('--hx', 0); shot.style.setProperty('--hy', 0);
    });
  }

  // ── 15. data-marquee: one gliding row that loops forever ─────────────────
  if (!reduce) {
    $$('[data-marquee]').forEach(function (box) {
      var items = Array.prototype.slice.call(box.children);
      if (!items.length) return;
      // the strip moves as a whole; per-item scroll reveals would leave clones hidden
      items.forEach(function (el) {
        el.classList.remove('reveal'); el.removeAttribute('data-reveal');
        el.style.removeProperty('--d'); el.style.removeProperty('--i');
      });
      var track = document.createElement('div');
      track.className = 'fx-mq-track';
      items.forEach(function (el) { track.appendChild(el); });
      box.appendChild(track);
      box.classList.add('fx-mq');
      function cloneSet() {
        items.forEach(function (el) {
          var c = el.cloneNode(true);
          c.setAttribute('aria-hidden', 'true');
          c.classList.add('fx-mq-clone');
          if (c.matches('a, button')) c.tabIndex = -1;
          $$('a, button', c).forEach(function (x) { x.tabIndex = -1; });
          track.appendChild(c);
        });
      }
      // repeat until half the track is wider than the box, then double it
      var guard = 0;
      while (track.scrollWidth < box.clientWidth && guard++ < 6) cloneSet();
      var half = track.children.length;
      for (var k = 0; k < half; k++) {
        var c = track.children[k].cloneNode(true);
        c.setAttribute('aria-hidden', 'true');
        if (c.matches('a, button')) c.tabIndex = -1;
        track.appendChild(c);
      }
      // constant speed whatever the content width (~45px per second)
      track.style.setProperty('--mq-dur', Math.max(20, track.scrollWidth / 2 / 45) + 's');
    });
  }

  // ── 16. Headings: split into words that blur in one after another ────────
  if (!reduce && hasIO) {
    var heads = $$('.section-title, .mods-head h2, [data-words]').filter(function (h) {
      return !h.closest('nav, footer, .hero') && h.textContent.trim().length;
    });
    heads.forEach(function (h) {
      var n = 0;
      (function walk(node) {
        Array.prototype.slice.call(node.childNodes).forEach(function (ch) {
          if (ch.nodeType === 3) {
            var frag = document.createDocumentFragment();
            ch.textContent.split(/(\s+)/).forEach(function (part) {
              if (!part) return;
              if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
              var s = document.createElement('span');
              s.className = 'fx-w'; s.textContent = part; s.style.setProperty('--w', n++);
              frag.appendChild(s);
            });
            ch.replaceWith(frag);
          } else if (ch.nodeType === 1 && !/^(BR|SVG)$/i.test(ch.tagName)) {
            walk(ch);
          }
        });
      })(h);
      h.classList.add('fx-words');
    });
    onceInView(heads, function (h) { h.classList.add('is-in'); }, { threshold: 0.3 });
  }

  // ── 17. Cards: light that follows the cursor ─────────────────────────────
  if (finePointer && !reduce) {
    $$('.mod, .mtile, .tsf-step, [data-glow]').forEach(function (card) {
      card.classList.add('fx-glow');
      var edge = document.createElement('span');
      edge.className = 'fx-glow-edge'; edge.setAttribute('aria-hidden', 'true');
      card.appendChild(edge);
      var gf = 0;
      card.addEventListener('pointermove', function (ev) {
        cancelAnimationFrame(gf);
        gf = requestAnimationFrame(function () {
          var r = card.getBoundingClientRect();
          card.style.setProperty('--gx', (ev.clientX - r.left) + 'px');
          card.style.setProperty('--gy', (ev.clientY - r.top) + 'px');
          card.classList.add('is-lit');
        });
      });
      card.addEventListener('pointerleave', function () { cancelAnimationFrame(gf); card.classList.remove('is-lit'); });
    });
  }

  // ── 18. Buttons: ripple from the click point ─────────────────────────────
  if (!reduce) {
    document.addEventListener('pointerdown', function (ev) {
      var b = ev.target.closest && ev.target.closest('.btn');
      if (!b) return;
      var r = b.getBoundingClientRect();
      var dot = document.createElement('span');
      dot.className = 'fx-ripple'; dot.setAttribute('aria-hidden', 'true');
      dot.style.left = (ev.clientX - r.left) + 'px';
      dot.style.top = (ev.clientY - r.top) + 'px';
      dot.style.setProperty('--rs', (Math.hypot(r.width, r.height) * 2.2 / 12).toFixed(1));
      b.appendChild(dot);
      setTimeout(function () { dot.remove(); }, 700);
    });
  }

  // ── 19. Hero: typed word that rotates (.hx-type data-words="a|b|c") ──────
  $$('.hx-type[data-words]').forEach(function (el) {
    var words = el.getAttribute('data-words').split('|');
    if (reduce || words.length < 2) return;
    var caret = document.createElement('span');
    caret.className = 'hx-caret';
    el.after(caret);
    var w = 0, chars = Array.from(words[0]), n = chars.length;
    function tick() {
      if (document.hidden) { setTimeout(tick, 600); return; }
      if (n >= chars.length && el.dataset.phase !== 'del') {
        el.dataset.phase = 'del'; setTimeout(tick, 1900); return;  // hold the full word
      }
      if (el.dataset.phase === 'del') {
        n--; el.textContent = chars.slice(0, n).join('');
        if (n <= 0) { el.dataset.phase = 'type'; w = (w + 1) % words.length; chars = Array.from(words[w]); setTimeout(tick, 280); }
        else setTimeout(tick, 32);
        return;
      }
      n++; el.textContent = chars.slice(0, n).join('');
      if (n >= chars.length) el.dataset.phase = 'hold';
      setTimeout(tick, n >= chars.length ? 0 : 65 + Math.random() * 45);
    }
    setTimeout(tick, 1500);
  });

  // ── 20. Magnetic buttons: lean toward a nearby cursor ────────────────────
  if (finePointer && !reduce) {
    var magnets = $$('.waitlist .btn-primary, .hero-actions .btn-primary, .tour-play, [data-magnetic]');
    magnets.forEach(function (m) { m.classList.add('fx-magnet'); });
    var mf = 0, mx = 0, my = 0;
    if (magnets.length) window.addEventListener('pointermove', function (ev) {
      mx = ev.clientX; my = ev.clientY;
      if (mf) return;
      mf = requestAnimationFrame(function () {
        mf = 0;
        magnets.forEach(function (m) {
          var r = m.getBoundingClientRect();
          var cx = r.left + r.width / 2, cy = r.top + r.height / 2, dx = mx - cx, dy = my - cy;
          var reach = Math.max(r.width, r.height) / 2 + 60;
          var near = Math.abs(dx) < reach && Math.abs(dy) < reach;
          m.classList.toggle('is-near', near);
          m.style.setProperty('--mgx', near ? Math.max(-12, Math.min(12, dx * 0.22)).toFixed(1) + 'px' : '0px');
          m.style.setProperty('--mgy', near ? Math.max(-10, Math.min(10, dy * 0.3)).toFixed(1) + 'px' : '0px');
        });
      });
    }, { passive: true });
  }

  // ── 21. Trio: the four cards act out one leave request, on a loop ────────
  var trio = document.querySelector('.tsf-steps');
  var tSteps = trio ? $$(':scope > .tsf-step', trio) : [];
  if (trio && tSteps.length === 4 && !reduce && hasIO) (function () {
    var s1 = tSteps[0], s2 = tSteps[1], s3 = tSteps[2], s4 = tSteps[3];
    var q = function (el, sel) { return el.querySelector(sel); };
    var cells2 = $$('.tsf-week .leave', s2), label2 = q(s2, '.tsf-label b');
    var expB = q(s2, '.tsf-sum > div:first-child b'), leaveB = q(s2, '.tsf-sum .is-leave b'), dueB = q(s2, '.tsf-sum .is-due b');
    var balB = q(s3, '.tsf-bal strong'), balEm = q(s3, '.tsf-bal em'), bar = q(s3, '.tsf-bar'), live = q(s3, '.tsf-live');
    var row4 = q(s4, '.tsf-row .tsf-week'), cells4 = row4 ? $$('.leave', row4) : [];
    if (!cells2.length || !label2 || !leaveB || !dueB || !balB || !bar) return;

    var num = function (el) { return parseInt((el.textContent.match(/\d+/) || ['0'])[0], 10); };
    var orig = { leave: leaveB.textContent, due: dueB.textContent, bal: balB.textContent };
    var exp = expB ? num(expB) : 40, leaveN = num(leaveB), dueN = num(dueB), balN = num(balB);
    var balFrom = parseFloat(bar.style.getPropertyValue('--from')) || balN + 2;
    var setNum = function (el, tpl, v) { el.textContent = tpl.replace(/\d+/, v); };
    function count(el, tpl, a, b, ms) {
      var t0 = performance.now();
      (function step(now) {
        var p = Math.min((now - t0) / ms, 1), e = 1 - Math.pow(1 - p, 3);
        setNum(el, tpl, Math.round(a + (b - a) * e));
        if (p < 1 && running) requestAnimationFrame(step); else if (p >= 1) el.textContent = el === leaveB ? orig.leave : el === dueB ? orig.due : orig.bal;
      })(t0);
    }

    var cursor = document.createElement('div');
    cursor.className = 'fx-cursor'; cursor.setAttribute('aria-hidden', 'true');
    cursor.innerHTML = '<svg viewBox="0 0 24 24"><path d="M4 2.5 19.5 12l-6.8 1.6 3.9 7.2-2.9 1.5-3.8-7.3L4.8 19.6z" fill="#0d253f" stroke="#fff" stroke-width="1.4" stroke-linejoin="round"/></svg>';
    trio.appendChild(cursor);
    trio.classList.add('tsf-story');

    function point(el) {
      var a = el.getBoundingClientRect(), b = trio.getBoundingClientRect();
      return { x: a.left - b.left + a.width / 2, y: a.top - b.top + a.height / 2 };
    }
    function moveTo(el) { var p = point(el); cursor.style.setProperty('--cx', (p.x - 4) + 'px'); cursor.style.setProperty('--cy', (p.y - 3) + 'px'); }
    function tap(el) {
      var p = point(el), d = document.createElement('span');
      d.className = 'fx-tap'; d.style.left = p.x + 'px'; d.style.top = p.y + 'px';
      trio.appendChild(d); setTimeout(function () { d.remove(); }, 700);
      cursor.classList.remove('tap'); void cursor.offsetWidth; cursor.classList.add('tap');
    }
    function flip(cell) { cell.classList.remove('fx-cell-off'); cell.classList.remove('fx-flip'); void cell.offsetWidth; cell.classList.add('fx-flip'); }
    function focus(step) { tSteps.forEach(function (s) { s.classList.toggle('fx-on', s === step); }); }

    function before() {                                  // the "not yet approved" state
      cells2.concat(cells4).forEach(function (c) { c.classList.add('fx-cell-off'); c.classList.remove('fx-flip'); });
      label2.classList.add('fx-hide');
      setNum(leaveB, orig.leave, 0); setNum(dueB, orig.due, exp);
      setNum(balB, orig.bal, balFrom);
      if (balEm) balEm.classList.add('fx-hide');
      if (live) live.classList.add('fx-hide');
      s3.classList.add('fx-bar-full');
    }
    function after() {                                   // the page's static state
      cells2.concat(cells4).forEach(function (c) { c.classList.remove('fx-cell-off', 'fx-flip'); });
      label2.classList.remove('fx-hide');
      leaveB.textContent = orig.leave; dueB.textContent = orig.due; balB.textContent = orig.bal;
      if (balEm) balEm.classList.remove('fx-hide');
      if (live) live.classList.remove('fx-hide');
      s3.classList.remove('fx-bar-full');
      focus(null); cursor.classList.remove('show');
    }

    var timers = [], running = false;
    function at(ms, fn) { timers.push(setTimeout(function () { if (running) fn(); }, ms)); }
    function play() {
      timers.forEach(clearTimeout); timers = [];
      before();
      focus(s1);
      moveTo(q(s1, '.tsf-week') || s1);
      at(150, function () { cursor.classList.add('show'); });
      at(1300, function () { focus(s2); moveTo(cells2[0]); });
      at(2300, function () { tap(cells2[0]); flip(cells2[0]); });
      if (cells2[1]) {
        at(2700, function () { moveTo(cells2[1]); });
        at(3400, function () { tap(cells2[1]); flip(cells2[1]); });
      }
      at(3900, function () {
        label2.classList.remove('fx-hide');
        count(leaveB, orig.leave, 0, leaveN, 700); count(dueB, orig.due, exp, dueN, 700);
      });
      at(4900, function () { focus(s3); moveTo(bar); });
      at(5900, function () {
        s3.classList.remove('fx-bar-full');
        count(balB, orig.bal, balFrom, balN, 800);
        if (balEm) balEm.classList.remove('fx-hide');
        if (live) live.classList.remove('fx-hide');
      });
      at(7200, function () { focus(s4); if (cells4[0]) moveTo(cells4[0]); });
      cells4.forEach(function (c, i) { at(8200 + i * 220, function () { if (i === 0) tap(c); flip(c); }); });
      at(9400, function () { cursor.classList.remove('show'); });
      at(10400, function () { focus(null); });
      at(12400, play);
    }
    // Only when the cards sit side by side: on phones they are stacked, so the
    // story would play on cards that are off screen. Phones keep the static cards.
    var sideBySide = window.matchMedia('(min-width: 641px)');
    function start() { if (running || !sideBySide.matches) return; running = true; play(); }
    function stop() { if (!running) return; running = false; timers.forEach(clearTimeout); timers = []; after(); }

    var visible = false;
    new IntersectionObserver(function (en) {
      visible = en[0].isIntersecting;
      if (visible && !document.hidden) setTimeout(function () { if (visible) start(); }, 700);
      else stop();
    }, { threshold: 0.45 }).observe(trio);
    document.addEventListener('visibilitychange', function () { if (document.hidden) stop(); else if (visible) start(); });
    sideBySide.addEventListener('change', function () { if (!sideBySide.matches) stop(); else if (visible) start(); });
  })();

  runScroll();
})();
