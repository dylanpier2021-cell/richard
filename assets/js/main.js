/* RDI Luxury Interiors — site chrome: nav, scroll state, reveals, quote slider.
   No dependencies. Loaded with `defer`, so the DOM is ready. */
(function () {
  'use strict';

  var reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------------------------------------------------------- mobile nav */
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('primary-nav');

  if (toggle && nav) {
    var setNav = function (open) {
      toggle.setAttribute('aria-expanded', String(open));
      nav.setAttribute('data-open', String(open));
      document.body.classList.toggle('is-locked', open && window.innerWidth <= 960);
    };

    toggle.addEventListener('click', function () {
      setNav(toggle.getAttribute('aria-expanded') !== 'true');
    });

    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) setNav(false);
    });

    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
        setNav(false);
        toggle.focus();
      }
    });

    // Leaving the mobile breakpoint must clear the scroll lock and inline state.
    var mq = window.matchMedia('(min-width: 60.0625rem)');
    var onChange = function () { if (mq.matches) setNav(false); };
    mq.addEventListener ? mq.addEventListener('change', onChange) : mq.addListener(onChange);
  }

  /* ------------------------------------------------------- sticky header */
  var header = document.querySelector('.site-header');
  if (header) {
    var ticking = false;
    var onScroll = function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        header.classList.toggle('is-stuck', window.scrollY > 24);
        ticking = false;
      });
    };
    onScroll();
    window.addEventListener('scroll', onScroll, { passive: true });
  }

  /* -------------------------------------------------------- scroll reveal */
  var revealables = document.querySelectorAll('.reveal');
  if (revealables.length) {
    if (reduceMotion.matches || !('IntersectionObserver' in window)) {
      revealables.forEach(function (el) { el.classList.add('is-in'); });
    } else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
          if (!entry.isIntersecting) return;
          entry.target.classList.add('is-in');
          io.unobserve(entry.target);
        });
      }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
      revealables.forEach(function (el) { io.observe(el); });
    }
  }

  /* --------------------------------------------------------- quote slider */
  document.querySelectorAll('[data-quotes]').forEach(function (root) {
    var slides = Array.prototype.slice.call(root.querySelectorAll('.quote'));
    if (slides.length < 2) return;

    var dotWrap = root.querySelector('.quotes__dots');
    var live = root.querySelector('.quotes__viewport');
    var index = 0;
    var timer = null;
    var DELAY = 7000;

    var dots = slides.map(function (_, i) {
      var b = document.createElement('button');
      b.type = 'button';
      b.className = 'quotes__dot';
      b.setAttribute('role', 'tab');
      b.setAttribute('aria-label', 'Testimonial ' + (i + 1) + ' of ' + slides.length);
      b.addEventListener('click', function () { go(i); restart(); });
      if (dotWrap) dotWrap.appendChild(b);
      return b;
    });

    function go(next) {
      index = (next + slides.length) % slides.length;
      slides.forEach(function (s, i) {
        var on = i === index;
        s.setAttribute('data-active', String(on));
        s.setAttribute('aria-hidden', String(!on));
      });
      dots.forEach(function (d, i) { d.setAttribute('aria-selected', String(i === index)); });
    }

    function start() {
      if (reduceMotion.matches) return;
      timer = window.setInterval(function () { go(index + 1); }, DELAY);
    }
    function stop() { window.clearInterval(timer); timer = null; }
    function restart() { stop(); start(); }

    root.querySelectorAll('[data-quotes-prev]').forEach(function (b) {
      b.addEventListener('click', function () { go(index - 1); restart(); });
    });
    root.querySelectorAll('[data-quotes-next]').forEach(function (b) {
      b.addEventListener('click', function () { go(index + 1); restart(); });
    });

    // Pause while the visitor is reading or tabbing through.
    root.addEventListener('mouseenter', stop);
    root.addEventListener('mouseleave', start);
    root.addEventListener('focusin', stop);
    root.addEventListener('focusout', start);
    document.addEventListener('visibilitychange', function () {
      document.hidden ? stop() : restart();
    });

    if (live) live.setAttribute('aria-live', 'polite');
    go(0);
    start();
  });

  /* ------------------------------------------------- footer year fallback */
  document.querySelectorAll('[data-year]').forEach(function (el) {
    el.textContent = String(Math.max(2026, new Date().getFullYear()));
  });
})();
