/* RDI Luxury Interiors — the site's only script. Loaded with defer. */
(function () {
  'use strict';
  var d = document, root = d.documentElement;
  var CFG = window.RDI_CONFIG || {};
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var set = function (v) { return v && v.indexOf('{{') !== 0; };   // placeholder not filled yet

  /* Sticky header: shrink once the page scrolls. */
  var hdr = d.querySelector('.site-header');
  if (hdr) {
    var tick = false;
    var onScroll = function () {
      if (tick) return; tick = true;
      requestAnimationFrame(function () { hdr.classList.toggle('is-stuck', scrollY > 30); tick = false; });
    };
    addEventListener('scroll', onScroll, { passive: true }); onScroll();
  }

  /* Mobile menu + dropdowns. */
  var menuBtn = d.querySelector('.menu-btn'), nav = d.getElementById('nav');
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () {
      var open = menuBtn.getAttribute('aria-expanded') !== 'true';
      menuBtn.setAttribute('aria-expanded', String(open)); nav.classList.toggle('is-open', open);
    });
  }
  d.querySelectorAll('button.dd').forEach(function (b) {
    b.addEventListener('click', function () {
      var open = b.getAttribute('aria-expanded') !== 'true';
      d.querySelectorAll('button.dd').forEach(function (o) { if (o !== b) o.setAttribute('aria-expanded', 'false'); });
      b.setAttribute('aria-expanded', String(open));
    });
  });
  d.addEventListener('keydown', function (e) {
    if (e.key !== 'Escape') return;
    d.querySelectorAll('button.dd[aria-expanded=true]').forEach(function (b) { b.setAttribute('aria-expanded', 'false'); b.focus(); });
    if (menuBtn && menuBtn.getAttribute('aria-expanded') === 'true') { menuBtn.click(); menuBtn.focus(); }
  });
  d.addEventListener('click', function (e) {
    if (!e.target.closest('.has-dd')) d.querySelectorAll('button.dd').forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
  });

  /* Hero slideshow: first slide ships in the HTML; the rest load after the page. */
  var slides = d.querySelectorAll('.hero-media img');
  if (slides.length > 1 && !reduce) {
    addEventListener('load', function () {
      slides.forEach(function (img) {
        if (img.dataset.srcset) { img.srcset = img.dataset.srcset; img.src = img.dataset.src; }
      });
      var i = 0;
      setInterval(function () {
        slides[i].classList.remove('is-on');
        i = (i + 1) % slides.length;
        slides[i].classList.add('is-on');
      }, 6500);
    });
  }

  /* Fade up on scroll + animated counters. */
  var fades = d.querySelectorAll('.fade'), counters = d.querySelectorAll('[data-count]');
  if ('IntersectionObserver' in window && !reduce) {
    root.classList.add('fx');
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        en.target.classList.add('in'); io.unobserve(en.target);
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    fades.forEach(function (el) { io.observe(el); });
    var co = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target, end = parseInt(el.dataset.count, 10), t0 = null;
        co.unobserve(el);
        if (isNaN(end)) return;
        var step = function (t) {
          if (!t0) t0 = t;
          var p = Math.min((t - t0) / 1200, 1);
          el.textContent = Math.round(end * (1 - Math.pow(1 - p, 3))) + (el.dataset.suffix || '');
          if (p < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      });
    }, { threshold: .5 });
    counters.forEach(function (el) { co.observe(el); });
  } else {
    fades.forEach(function (el) { el.classList.add('in'); });
  }

  /* Filter chips (projects, testimonials). */
  d.querySelectorAll('[data-filters]').forEach(function (bar) {
    var scope = d.getElementById(bar.dataset.filters);
    bar.addEventListener('click', function (e) {
      var chip = e.target.closest('.chip'); if (!chip) return;
      bar.querySelectorAll('.chip').forEach(function (c) { c.setAttribute('aria-pressed', String(c === chip)); });
      var f = chip.dataset.filter;
      scope.querySelectorAll('[data-cat]').forEach(function (it) {
        it.classList.toggle('is-hidden', f !== 'all' && it.dataset.cat.split(' ').indexOf(f) < 0);
      });
    });
  });

  /* Videos: poster + play; the file only loads when someone presses play. */
  d.querySelectorAll('.vid button').forEach(function (b) {
    b.addEventListener('click', function () {
      var v = d.createElement('video');
      v.src = b.dataset.video; v.controls = true; v.playsInline = true; v.preload = 'auto';
      v.setAttribute('aria-label', b.getAttribute('aria-label'));
      b.replaceWith(v); v.play().catch(function () {});
    });
  });

  /* Google Maps profile: the iframe only loads when someone asks for it. */
  d.querySelectorAll('[data-gmap]').forEach(function (box) {
    var b = box.querySelector('button');
    if (b) b.addEventListener('click', function () {
      var f = d.createElement('iframe');
      f.src = box.dataset.gmap; f.title = 'RDI Luxury Interiors on Google Maps';
      f.loading = 'lazy'; f.referrerPolicy = 'no-referrer-when-downgrade';
      box.innerHTML = ''; box.appendChild(f); box.classList.add('is-on');
    });
  });

  /* Before/after slider: pointer drag + a real range input for keyboard users. */
  d.querySelectorAll('.ba').forEach(function (ba) {
    var range = ba.querySelector('input'), drag = false;
    var paint = function (p) { p = Math.max(0, Math.min(100, p)); ba.style.setProperty('--pos', p + '%'); range.value = Math.round(p); };
    var at = function (e) { var r = ba.getBoundingClientRect(); return (e.clientX - r.left) / r.width * 100; };
    ba.addEventListener('pointerdown', function (e) { drag = true; ba.setPointerCapture(e.pointerId); paint(at(e)); });
    ba.addEventListener('pointermove', function (e) { if (drag) { e.preventDefault(); paint(at(e)); } });
    ['pointerup', 'pointercancel'].forEach(function (t) { ba.addEventListener(t, function () { drag = false; }); });
    range.addEventListener('input', function () { paint(+range.value); });
  });

  /* Lead forms. JSON goes to the GoHighLevel inbound webhook with exactly the keys
     the CRM workflow maps. If that request fails (network, CORS, GHL down) the same
     lead is emailed through Web3Forms instead, so nothing is lost. */
  const GHL_WEBHOOK_URL = "https://services.leadconnectorhq.com/hooks/aj6Mi4Ag45D0Zg5vTbNC/webhook-trigger/f0c2fd8d-5d03-4205-8e3b-f8a342840e81";
  var EMAIL = /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i;
  function check(f) {
    var ok = true, first = null;
    f.querySelectorAll('[required]').forEach(function (el) {
      var v = (el.value || '').trim(), msg = '';
      if (!v) msg = 'Please fill this in.';
      else if (el.type === 'email' && !EMAIL.test(v)) msg = 'Please enter a valid email.';
      else if (el.type === 'tel' && v.replace(/\D/g, '').length < 10) msg = 'Please enter a 10-digit phone number.';
      var box = el.closest('.field'), err = box && box.querySelector('.err');
      if (box) { if (msg) box.setAttribute('data-bad', ''); else box.removeAttribute('data-bad'); }
      if (err) err.textContent = msg;
      el.setAttribute('aria-invalid', msg ? 'true' : 'false');
      if (msg) { ok = false; if (!first) first = el; }
    });
    if (first) first.focus();
    return ok;
  }
  function lead(name) {
    if (window.gtag) gtag('event', 'generate_lead', { form_name: name });
    if (window.fbq) fbq('track', 'Lead', { content_name: name });
  }
  d.querySelectorAll('form[data-lead]').forEach(function (f) {
    f.querySelectorAll('[required]').forEach(function (el) {
      el.addEventListener('blur', function () { if (el.value) check(f); });
    });
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var status = f.querySelector('.status'); if (status) status.innerHTML = '';
      if (!check(f)) return;
      if (f.elements.website && f.elements.website.value) { done(f); return; }      // honeypot
      var g = function (n) { var el = f.elements[n]; return el ? (el.value || '').trim() : ''; };
      var first = g('first_name'), last = g('last_name');
      if (!last && first.indexOf(' ') > 0) { last = first.slice(first.indexOf(' ') + 1); first = first.slice(0, first.indexOf(' ')); }
      var data = {
        first_name: first, last_name: last, phone: g('phone'), email: g('email'),
        project_type: g('project_type'), service_city: g('service_city'),
        project_timeline: g('project_timeline'), message: g('message'),
        sms_consent: f.elements.sms_consent && f.elements.sms_consent.checked ? 'yes' : 'no',
        sms_marketing_consent: f.elements.sms_marketing_consent && f.elements.sms_marketing_consent.checked ? 'yes' : 'no',
        source: 'website', page_url: location.href
      };
      var post = function (url, body) {
        return fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' }, body: JSON.stringify(body) })
          .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) {
            if (!r.ok || j.success === false) throw new Error(j.message || r.status);
          }); });
      };
      var backup = function () {
        return post('https://api.web3forms.com/submit', Object.assign({ access_key: CFG.WEB3FORMS_KEY,
          subject: 'New Website Inquiry: RDI Luxury Interiors', from_name: 'RDI Website', botcheck: '',
          name: (first + ' ' + last).trim() }, data));
      };
      var btn = f.querySelector('[type=submit]'); btn.disabled = true;
      post(GHL_WEBHOOK_URL, data).catch(backup)
        .then(function () { lead(f.dataset.lead); done(f, first); })
        .catch(function () {
          btn.disabled = false;
          if (status) status.innerHTML = '<p class="form-fail" role="alert">That did not go through. Call or text <a href="tel:+12175120502">(217) 512-0502</a> and we will get back to you today.</p>';
        });
    });
  });
  function done(f, name) {
    var box = d.createElement('div');
    box.className = 'form-done'; box.setAttribute('role', 'status'); box.tabIndex = -1;
    box.innerHTML = '<h3>Thanks' + (name ? ', ' + name.replace(/[<>&"]/g, '') : '') + '. We got it.</h3>' +
      '<p>Richard will call you back, usually the same day. Need us sooner? Call <a href="tel:+12175120502">(217) 512-0502</a>.</p>';
    f.replaceWith(box); box.focus();
  }

  /* /review/: 4-5 stars go to Google, 1-3 open a private note to Richard (emailed via Web3Forms). */
  var rc = d.querySelector('[data-review]');
  if (rc) {
    var rbtns = rc.querySelectorAll('.rstar');
    var paint = function (n) { rbtns.forEach(function (b) { b.classList.toggle('is-on', +b.dataset.rate <= n); }); };
    rbtns.forEach(function (b) {
      b.addEventListener('mouseenter', function () { paint(+b.dataset.rate); });
      b.addEventListener('mouseleave', function () { paint(+(rc.dataset.rated || 0)); });
      b.addEventListener('click', function () {
        var n = +b.dataset.rate; rc.dataset.rated = n; paint(n);
        rbtns.forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
        var high = n >= 4, step = rc.querySelector('[data-step=' + (high ? 'high' : 'low') + ']');
        rc.querySelectorAll('.rstep').forEach(function (s) { s.hidden = s !== step; });
        if (window.gtag) gtag('event', 'review_rating', { rating: n });
        if (high) setTimeout(function () { location.href = rc.dataset.review; }, 1400);
        else { rc.querySelector('[name=rating]').value = n; step.querySelector('textarea').focus(); }
      });
    });
    var fb = rc.querySelector('form[data-feedback]');
    fb.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!check(fb)) return;
      var v = function (n) { return (fb.elements[n].value || '').trim(); };
      if (v('website')) return;
      var btn = fb.querySelector('[type=submit]'), status = fb.querySelector('.status');
      btn.disabled = true; status.innerHTML = '';
      fetch('https://api.web3forms.com/submit', { method: 'POST', headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify({ access_key: CFG.WEB3FORMS_KEY, subject: 'Private feedback (' + v('rating') + ' stars): RDI Luxury Interiors',
          from_name: 'RDI Review Page', botcheck: '', rating: v('rating') + ' / 5', name: v('name') || 'Not given',
          contact: v('contact') || 'Not given', message: v('message'), page_url: location.href }) })
        .then(function (r) { return r.json().then(function (j) { if (!r.ok || j.success === false) throw 0; }); })
        .then(function () {
          var box = d.createElement('div'); box.className = 'form-done'; box.setAttribute('role', 'status'); box.tabIndex = -1;
          box.innerHTML = '<h3>Thank you. Richard has it.</h3><p>He takes this seriously and will reach out if you left a way to contact you.</p>';
          fb.replaceWith(box); box.focus();
        })
        .catch(function () {
          btn.disabled = false;
          status.innerHTML = '<p class="form-fail" role="alert">That did not send. Call or text Richard at <a href="tel:+12175120502">(217) 512-0502</a>.</p>';
        });
    });
  }

  /* Tracking: loads only once real IDs replace the placeholders, after the page settles. */
  function later(fn) { addEventListener('load', function () { setTimeout(function () { if (window.requestIdleCallback) requestIdleCallback(fn, { timeout: 3000 }); else fn(); }, 1500); }); }
  function script(src, attrs) { var s = d.createElement('script'); s.async = true; s.src = src; Object.keys(attrs || {}).forEach(function (k) { s.setAttribute(k, attrs[k]); }); d.head.appendChild(s); }
  if (set(CFG.GA4_ID)) {
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { dataLayer.push(arguments); };
    gtag('js', new Date()); gtag('config', CFG.GA4_ID);
    later(function () { script('https://www.googletagmanager.com/gtag/js?id=' + CFG.GA4_ID); });
  }
  if (set(CFG.META_PIXEL_ID)) {
    var n = window.fbq = function () { n.callMethod ? n.callMethod.apply(n, arguments) : n.queue.push(arguments); };
    n.push = n; n.loaded = true; n.version = '2.0'; n.queue = [];
    fbq('init', CFG.META_PIXEL_ID); fbq('track', 'PageView');
    later(function () { script('https://connect.facebook.net/en_US/fbevents.js'); });
  }
})();
