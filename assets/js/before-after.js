/* Reusable before/after comparison slider.
 *
 * Markup contract (see any project page):
 *   <div class="ba" data-ba>
 *     <img class="ba__before" ...>
 *     <img class="ba__after" ...>
 *     <span class="ba__label ba__label--before">Before</span>
 *     <span class="ba__label ba__label--after">After</span>
 *     <div class="ba__handle"><span class="ba__grip">…</span></div>
 *     <input class="ba__range" type="range" ...>
 *   </div>
 *
 * The visible drag is driven by pointer events (so one code path covers mouse,
 * touch and pen), while a real <input type="range"> sits transparently on top
 * to give keyboard and assistive-tech users a genuine slider.
 */
(function () {
  'use strict';

  function init(root) {
    var after = root.querySelector('.ba__after');
    var range = root.querySelector('.ba__range');
    if (!after) return;

    var dragging = false;

    function paint(pct) {
      var clamped = Math.max(0, Math.min(100, pct));
      root.style.setProperty('--pos', clamped + '%');
      if (range && Number(range.value) !== Math.round(clamped)) {
        range.value = String(Math.round(clamped));
      }
    }

    function pctFromEvent(e) {
      var rect = root.getBoundingClientRect();
      if (!rect.width) return 50;
      return ((e.clientX - rect.left) / rect.width) * 100;
    }

    // --- pointer drag -------------------------------------------------
    root.addEventListener('pointerdown', function (e) {
      // Let the range input handle its own keyboard focus without fighting it.
      dragging = true;
      root.setPointerCapture(e.pointerId);
      paint(pctFromEvent(e));
    });

    root.addEventListener('pointermove', function (e) {
      if (!dragging) return;
      // Once the drag is live we own the gesture; stop the page from panning.
      e.preventDefault();
      paint(pctFromEvent(e));
    });

    var end = function (e) {
      if (!dragging) return;
      dragging = false;
      if (root.hasPointerCapture && root.hasPointerCapture(e.pointerId)) {
        root.releasePointerCapture(e.pointerId);
      }
    };
    root.addEventListener('pointerup', end);
    root.addEventListener('pointercancel', end);

    // --- keyboard / AT via the native range ---------------------------
    if (range) {
      range.addEventListener('input', function () { paint(Number(range.value)); });
    }

    paint(range ? Number(range.value) : 50);
  }

  document.querySelectorAll('[data-ba]').forEach(init);
})();
