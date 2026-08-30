/* Welcome modal (first visit only) + testimonial video lightbox.
 * Shared focus-trap/dialog plumbing, no dependencies. */
(function () {
  'use strict';

  var STORAGE_KEY = 'rdi:welcome-seen:v1';
  var FOCUSABLE = 'a[href], button:not([disabled]), input, select, textarea, video[controls], [tabindex]:not([tabindex="-1"])';

  /* Private browsing and blocked site data both throw on access. */
  function storage(action, value) {
    try {
      if (action === 'get') return window.localStorage.getItem(STORAGE_KEY);
      if (action === 'set') window.localStorage.setItem(STORAGE_KEY, value);
    } catch (e) { /* no persistence available — treat as a fresh visitor */ }
    return null;
  }

  function Dialog(el) {
    this.el = el;
    this.video = el.querySelector('video');
    this.lastFocus = null;
    this.onKeydown = this.onKeydown.bind(this);

    var self = this;
    el.addEventListener('click', function (e) {
      if (e.target === el || e.target.closest('[data-close]')) self.close();
    });
  }

  Dialog.prototype.open = function () {
    this.lastFocus = document.activeElement;
    this.el.setAttribute('data-open', 'true');
    this.el.removeAttribute('aria-hidden');
    this.el.removeAttribute('inert');
    document.body.classList.add('is-locked');
    document.addEventListener('keydown', this.onKeydown);

    var target = this.el.querySelector('[data-autofocus]') || this.el.querySelector(FOCUSABLE);
    if (target) target.focus();

    if (this.video) {
      var p = this.video.play();
      if (p && p.catch) p.catch(function () { /* autoplay blocked — controls are visible */ });
    }
  };

  Dialog.prototype.close = function () {
    this.el.setAttribute('data-open', 'false');
    this.el.setAttribute('aria-hidden', 'true');
    // `inert` keeps the closed dialog's buttons and video controls out of the
    // focus order and the accessibility tree.
    this.el.setAttribute('inert', '');
    document.body.classList.remove('is-locked');
    document.removeEventListener('keydown', this.onKeydown);

    if (this.video) {
      this.video.pause();
      this.video.currentTime = 0;
    }
    if (this.lastFocus && this.lastFocus.focus) this.lastFocus.focus();
  };

  Dialog.prototype.onKeydown = function (e) {
    if (e.key === 'Escape') { e.preventDefault(); this.close(); return; }
    if (e.key !== 'Tab') return;

    var items = Array.prototype.filter.call(
      this.el.querySelectorAll(FOCUSABLE),
      function (n) { return n.offsetParent !== null || n === document.activeElement; }
    );
    if (!items.length) return;

    var first = items[0];
    var last = items[items.length - 1];
    if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
  };

  /* ------------------------------------------------------- welcome modal */
  var welcomeEl = document.getElementById('welcome-modal');
  if (welcomeEl) {
    var welcome = new Dialog(welcomeEl);

    // Mark as seen the moment we auto-open, so a visitor who closes the tab
    // mid-video is not greeted again on their next visit.
    if (!storage('get')) {
      storage('set', new Date().toISOString());
      window.setTimeout(function () { welcome.open(); }, 900);
    }

    document.querySelectorAll('[data-open-welcome]').forEach(function (btn) {
      btn.addEventListener('click', function (e) {
        e.preventDefault();
        welcome.open();
      });
    });
  }

  /* ---------------------------------------------------- video lightbox */
  var lightboxEl = document.getElementById('video-lightbox');
  if (!lightboxEl) return;

  var lightbox = new Dialog(lightboxEl);
  var source = lightboxEl.querySelector('source');
  var titleEl = lightboxEl.querySelector('[data-lightbox-title]');
  var metaEl = lightboxEl.querySelector('[data-lightbox-meta]');

  document.querySelectorAll('[data-video]').forEach(function (card) {
    card.addEventListener('click', function () {
      var src = card.getAttribute('data-video');
      var poster = card.getAttribute('data-poster') || '';
      var name = card.getAttribute('data-name') || '';
      var place = card.getAttribute('data-place') || '';

      if (titleEl) titleEl.textContent = name;
      if (metaEl) metaEl.textContent = place;

      if (lightbox.video) {
        lightbox.video.pause();
        if (poster) lightbox.video.setAttribute('poster', poster);
        if (source) source.setAttribute('src', src);
        // Required after swapping <source>: load() re-reads the child sources.
        lightbox.video.load();
      }
      lightbox.open();
    });
  });
})();
