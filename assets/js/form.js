/* RDI Luxury Interiors — lead capture.
 * Progressive enhancement: the form is a real <form> with native validation
 * attributes, so it still submits and still validates without this file. */
(function () {
  'use strict';

  /* Web3Forms delivery (https://web3forms.com). The access key identifies the
   * destination inbox; it is public by design — Web3Forms keys are meant to
   * ship in client-side code, spam is handled by the honeypot below. */
  var WEB3FORMS_ENDPOINT = 'https://api.web3forms.com/submit';
  var WEB3FORMS_ACCESS_KEY = '684e3b61-0d2d-46b9-aca1-7c875ced0965';
  var EMAIL_SUBJECT = 'New Website Inquiry: RDI Luxury Interiors';
  var EMAIL_FROM_NAME = 'RDI Website';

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

      // Honeypot: real visitors never fill this. A bot that does gets the
      // success screen locally AND is flagged to Web3Forms via botcheck.
      var trapped = !!(form.elements.company && form.elements.company.value);
      if (trapped) { succeed(); return; }

      say('');
      if (submit) { submit.setAttribute('aria-busy', 'true'); submit.disabled = true; }

      var v = {};
      fields.forEach(function (input) { v[input.name] = (input.value || '').trim(); });

      // Field names double as the labels in the delivered email, so every
      // answer reads clearly in the inbox.
      var payload = {
        access_key: WEB3FORMS_ACCESS_KEY,
        subject: EMAIL_SUBJECT,
        from_name: EMAIL_FROM_NAME,
        botcheck: '',
        name: (v.firstName + ' ' + v.lastName).trim(),
        email: v.email,
        'Phone': v.phone,
        'Project Type': v.projectType,
        'City': v.city,
        'Message': v.message,
        'Submitted From': window.location.href
      };

      fetch(WEB3FORMS_ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      })
        .then(function (res) { return res.json().catch(function () { return {}; }).then(
          function (data) {
            if (!res.ok || data.success === false) {
              throw new Error(data.message || ('HTTP ' + res.status));
            }
            succeed();
          }); })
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
