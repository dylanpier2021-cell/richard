/* RDI Luxury Interiors — lead capture.
 * Progressive enhancement: the form is a real <form> with native validation
 * attributes, so it still submits and still validates without this file. */
(function () {
  'use strict';

  /* =====================================================================
   * TODO — REPLACE BEFORE LAUNCH
   * Paste the GoHighLevel inbound webhook URL here.
   * GHL: Automation > Workflows > add an "Inbound Webhook" trigger, then copy
   * the generated POST URL. It will look like:
   *   https://services.leadconnectorhq.com/hooks/<location-id>/webhook-trigger/<uuid>
   * Until this is a real URL, submissions are logged to the console and the
   * visitor still sees the success state (so the page can be demoed safely).
   * ===================================================================== */
  var GHL_WEBHOOK_URL = 'https://services.leadconnectorhq.com/hooks/REPLACE_ME/webhook-trigger/REPLACE_ME';

  var IS_PLACEHOLDER = GHL_WEBHOOK_URL.indexOf('REPLACE_ME') !== -1;

  var MESSAGES = {
    firstName: 'Please enter your first name.',
    lastName: 'Please enter your last name.',
    phone: 'Please enter a phone number we can reach you on.',
    email: 'Please enter a valid email address.',
    projectType: 'Please choose the type of project.',
    city: 'Please choose your city.',
    message: 'Tell us a little about your space.'
  };

  var EMAIL_RE = /^[^\s@]+@[^\s@]+\.[a-z]{2,}$/i;

  function fieldOf(input) { return input.closest('.field'); }

  function setError(input, msg) {
    var field = fieldOf(input);
    if (!field) return;
    var slot = field.querySelector('.error');
    field.setAttribute('data-invalid', msg ? 'true' : 'false');
    input.setAttribute('aria-invalid', msg ? 'true' : 'false');
    if (slot) slot.textContent = msg || '';
  }

  function validate(input) {
    var name = input.name;
    var value = (input.value || '').trim();

    if (!value) {
      // Only required fields complain when empty.
      if (input.required) { setError(input, MESSAGES[name] || 'This field is required.'); return false; }
      setError(input, ''); return true;
    }
    if (name === 'email' && !EMAIL_RE.test(value)) {
      setError(input, 'Please enter a valid email address.'); return false;
    }
    if (name === 'phone') {
      var digits = value.replace(/\D/g, '');
      if (digits.length < 10) { setError(input, 'Please enter a full phone number, including area code.'); return false; }
    }
    setError(input, '');
    return true;
  }

  function initForm(form) {
    var fields = Array.prototype.slice.call(form.querySelectorAll('input, select, textarea'))
      .filter(function (el) { return el.type !== 'hidden' && el.name; });
    var submit = form.querySelector('[type="submit"]');
    var status = form.querySelector('.form-status');

    fields.forEach(function (input) {
      // Validate on blur, then live-correct once the visitor has been told.
      input.addEventListener('blur', function () { validate(input); });
      input.addEventListener('input', function () {
        var field = fieldOf(input);
        if (field && field.getAttribute('data-invalid') === 'true') validate(input);
      });
      if (input.tagName === 'SELECT') {
        input.addEventListener('change', function () { validate(input); });
      }
    });

    function say(html) { if (status) status.innerHTML = html; }

    function succeed() {
      var name = (form.elements.firstName && form.elements.firstName.value.trim()) || 'there';
      var panel = document.createElement('div');
      panel.className = 'form-success';
      panel.setAttribute('role', 'status');
      panel.innerHTML =
        '<span class="form-success__mark" aria-hidden="true">' +
          '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">' +
          '<path d="M20 6 9 17l-5-5"/></svg></span>' +
        '<h3>Thank you, ' + escapeHtml(name) + '.</h3>' +
        '<p>Your enquiry is with Richard. We reply personally within one business day &mdash; ' +
        'usually much sooner.</p>' +
        '<p class="muted">Prefer to talk now? Call <a href="tel:+12175120502">(217) 512-0502</a>.</p>';

      form.replaceWith(panel);
      panel.setAttribute('tabindex', '-1');
      panel.focus();
    }

    form.addEventListener('submit', function (e) {
      e.preventDefault();

      var ok = true;
      var firstBad = null;
      fields.forEach(function (input) {
        if (!validate(input)) { ok = false; if (!firstBad) firstBad = input; }
      });

      if (!ok) {
        say('<p class="form-error" role="alert">Please correct the highlighted fields.</p>');
        if (firstBad) firstBad.focus();
        return;
      }

      // Honeypot: real visitors never fill this.
      if (form.elements.company && form.elements.company.value) { succeed(); return; }

      say('');
      if (submit) { submit.setAttribute('aria-busy', 'true'); submit.disabled = true; }

      var payload = {};
      fields.forEach(function (input) { payload[input.name] = (input.value || '').trim(); });
      payload.fullName = (payload.firstName + ' ' + payload.lastName).trim();
      payload.source = 'rdiluxuryinteriors.com';
      payload.pageUrl = window.location.href;
      payload.pageTitle = document.title;
      payload.submittedAt = new Date().toISOString();

      if (IS_PLACEHOLDER) {
        // No webhook wired yet — surface the payload for the developer and
        // still show the visitor-facing success state.
        console.info('[RDI lead form] GHL_WEBHOOK_URL is still a placeholder. Payload:', payload);
        window.setTimeout(succeed, 500);
        return;
      }

      fetch(GHL_WEBHOOK_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
        .then(function (res) {
          if (!res.ok) throw new Error('HTTP ' + res.status);
          succeed();
        })
        .catch(function (err) {
          console.error('[RDI lead form]', err);
          if (submit) { submit.removeAttribute('aria-busy'); submit.disabled = false; }
          say('<p class="form-error" role="alert">We could not send that just now. ' +
              'Please call <a href="tel:+12175120502">(217) 512-0502</a> or email ' +
              '<a href="mailto:info@rdiluxuryinteriors.com">info@rdiluxuryinteriors.com</a>.</p>');
        });
    });
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  document.querySelectorAll('[data-lead-form]').forEach(initForm);
})();
