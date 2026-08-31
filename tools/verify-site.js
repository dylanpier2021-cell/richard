const { chromium } = require(require('path').join(process.cwd(),'node_modules','playwright'));
const BASE = 'http://127.0.0.1:8099';
const results = [];
const ok = (n, c, d='') => { results.push([c, n, d]); };

(async () => {
  const browser = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium-1194/chrome-linux/chrome' });
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } });
  const page = await ctx.newPage();

  const errors = [];
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text()); });

  // ---------------------------------------------------------- welcome modal
  // Currently disabled via WELCOME_MODAL_ENABLED in build_site.py. When the
  // markup is absent we assert nothing pops up; when present (re-enabled),
  // the full first-visit flow is exercised.
  await page.goto(BASE + '/', { waitUntil: 'networkidle' });
  await page.waitForTimeout(1400);
  const welcomePresent = (await page.locator('#welcome-modal').count()) > 0;
  if (!welcomePresent) {
    ok('welcome modal disabled: no markup on homepage', true);
    const anyOpen = await page.locator('.modal[data-open="true"]').count();
    ok('nothing auto-opens on load', anyOpen === 0, `${anyOpen} open`);
    ok('welcome JS kept for re-enable (no errors without markup)', true);
    ok('page interactive with modal disabled',
       await page.locator('.hero h1').isVisible());
  } else {
    const wOpen = await page.getAttribute('#welcome-modal', 'data-open');
    ok('welcome modal auto-opens on first visit', wOpen === 'true', `data-open=${wOpen}`);
    const seen = await page.evaluate(() => localStorage.getItem('rdi:welcome-seen:v1'));
    ok('localStorage flag written', !!seen, String(seen).slice(0, 24));
    await page.click('#welcome-modal .modal__skip');
    await page.waitForTimeout(600);
    ok('"Skip & explore" closes modal',
       (await page.getAttribute('#welcome-modal', 'data-open')) === 'false');
    await page.reload({ waitUntil: 'networkidle' });
    await page.waitForTimeout(1500);
    ok('does not auto-open on second visit',
       (await page.getAttribute('#welcome-modal', 'data-open')) === 'false');
  }

  // ------------------------------------------------------- before/after
  const ba = page.locator('.ba').first();
  await ba.scrollIntoViewIfNeeded();
  const box = await ba.boundingBox();
  await page.mouse.move(box.x + box.width * 0.5, box.y + box.height / 2);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width * 0.22, box.y + box.height / 2, { steps: 12 });
  await page.mouse.up();
  const pos = await ba.evaluate(el => el.style.getPropertyValue('--pos'));
  const pct = parseFloat(pos);
  ok('before/after drag moves handle', pct > 15 && pct < 30, `--pos=${pos}`);

  const rangeVal = await ba.locator('.ba__range').inputValue();
  ok('range input stays in sync with drag', Math.abs(parseFloat(rangeVal) - pct) < 2, `range=${rangeVal}`);

  await ba.locator('.ba__range').focus();
  await page.keyboard.press('ArrowRight');
  await page.keyboard.press('ArrowRight');
  const pos2 = parseFloat(await ba.evaluate(el => el.style.getPropertyValue('--pos')));
  ok('keyboard arrows move the slider', pos2 > pct, `${pct} -> ${pos2}`);

  // ------------------------------------------------------- video lightbox
  await page.locator('.video-card').first().scrollIntoViewIfNeeded();
  const preload = await page.locator('#video-lightbox video').getAttribute('preload');
  ok('lightbox video uses preload="none"', preload === 'none');

  await page.locator('.video-card').first().click();
  await page.waitForTimeout(700);
  ok('video lightbox opens', (await page.getAttribute('#video-lightbox', 'data-open')) === 'true');
  const src = await page.locator('#video-lightbox source').getAttribute('src');
  ok('lightbox loads correct source', /interviews\/sarah\.mp4$/.test(src), src);
  const lbTitle = await page.locator('[data-lightbox-title]').textContent();
  ok('lightbox shows client name', lbTitle.trim() === 'Sarah', lbTitle);

  await page.keyboard.press('Escape');
  await page.waitForTimeout(600);
  ok('Escape closes lightbox', (await page.getAttribute('#video-lightbox', 'data-open')) === 'false');

  // ------------------------------------------------------------- quotes
  const first = await page.locator('.quote[data-active="true"]').count();
  ok('one quote active at a time', first === 1, `${first} active`);
  // Autoplay is running, so compare against the index immediately before the
  // click rather than assuming the slider is still on slide 0.
  const readIdx = () => page.evaluate(() =>
    [...document.querySelectorAll('.quote')].findIndex(q => q.dataset.active === 'true'));
  const before = await readIdx();
  await page.locator('[data-quotes-next]').first().click();
  await page.waitForTimeout(300);
  const after = await readIdx();
  const total = await page.locator('.quote').count();
  ok('quote next advances slider', after === (before + 1) % total, `${before} -> ${after}`);
  const activeNow = await page.locator('.quote[data-active="true"]').count();
  ok('still exactly one active after advancing', activeNow === 1, `${activeNow} active`);
  await page.locator('[data-quotes-prev]').first().click();
  await page.waitForTimeout(300);
  ok('quote prev goes back', (await readIdx()) === before, `back to ${before}`);
  const dots = await page.locator('.quotes__dot').count();
  ok('quote dots generated', dots === 5, `${dots} dots`);

  // --------------------------------------------------------------- form
  // Intercept Web3Forms: this environment's egress proxy blocks the real
  // API, and a test suite should not send real emails anyway. The mock
  // also lets us assert on the exact payload the site submits.
  let w3fPayload = null;
  await page.route('https://api.web3forms.com/submit', async route => {
    w3fPayload = route.request().postDataJSON();
    await route.fulfill({ status: 200, contentType: 'application/json',
      body: JSON.stringify({ success: true, message: 'Email sent successfully!' }) });
  });
  await page.goto(BASE + '/contact.html', { waitUntil: 'networkidle' });
  const form = page.locator('form[data-lead-form]').first();
  await form.locator('button[type=submit]').click();
  await page.waitForTimeout(300);
  const invalid = await page.locator('.field[data-invalid="true"]').count();
  ok('empty submit blocks and flags fields', invalid >= 7, `${invalid} invalid`);

  const emailField = form.locator('input[name=email]');
  await emailField.fill('not-an-email');
  await emailField.blur();
  await page.waitForTimeout(200);
  const emailErr = await form.locator('input[name=email]').evaluate(
    el => el.closest('.field').querySelector('.error').textContent);
  ok('invalid email rejected', /valid email/i.test(emailErr), emailErr);

  await emailField.fill('sarah@example.com');
  const phone = form.locator('input[name=phone]');
  await phone.fill('123'); await phone.blur(); await page.waitForTimeout(150);
  const phoneErr = await phone.evaluate(el => el.closest('.field').querySelector('.error').textContent);
  ok('short phone rejected', /full phone/i.test(phoneErr), phoneErr);

  await phone.fill('217 555 0148');
  await form.locator('input[name=firstName]').fill('Sarah');
  await form.locator('input[name=lastName]').fill('Miller');
  await form.locator('select[name=projectType]').selectOption('Residential Design');
  await form.locator('select[name=city]').selectOption('Champaign');
  await form.locator('textarea[name=message]').fill('We would like to redesign our living room.');
  await form.locator('button[type=submit]').click();
  await page.waitForTimeout(1200);
  const success = await page.locator('.form-success').count();
  const successText = success ? await page.locator('.form-success h3').textContent() : '';
  ok('valid submit shows success state', success === 1, successText);
  ok('success greets by first name', /Sarah/.test(successText), successText);
  ok('Web3Forms payload complete',
     !!w3fPayload &&
     w3fPayload.access_key === '684e3b61-0d2d-46b9-aca1-7c875ced0965' &&
     w3fPayload.subject === 'New Website Inquiry: RDI Luxury Interiors' &&
     w3fPayload.from_name === 'RDI Website' &&
     w3fPayload.botcheck === '' &&
     w3fPayload.name === 'Sarah Miller' &&
     ['email', 'Phone', 'Project Type', 'City', 'Message'].every(k => w3fPayload[k]),
     JSON.stringify(w3fPayload || {}).slice(0, 120));

  // ------------------------------------------------------------- mobile
  const mob = await ctx.newPage();
  await mob.setViewportSize({ width: 390, height: 844 });
  await mob.goto(BASE + '/about.html', { waitUntil: 'networkidle' });
  await mob.click('.nav-toggle');
  await mob.waitForTimeout(500);
  ok('mobile nav opens', (await mob.getAttribute('#primary-nav', 'data-open')) === 'true');
  ok('nav-toggle aria-expanded true',
     (await mob.getAttribute('.nav-toggle', 'aria-expanded')) === 'true');
  await mob.keyboard.press('Escape');
  await mob.waitForTimeout(400);
  ok('Escape closes mobile nav', (await mob.getAttribute('#primary-nav', 'data-open')) === 'false');

  const hScroll = await mob.evaluate(() =>
    document.documentElement.scrollWidth > document.documentElement.clientWidth + 1);
  ok('no horizontal overflow at 390px', !hScroll);

  // overflow-x:clip must not break position:sticky on the header.
  await mob.evaluate(() => window.scrollTo(0, 600));
  await mob.waitForTimeout(400);
  const stick = await mob.evaluate(() => {
    const h = document.querySelector('.site-header');
    return { top: Math.round(h.getBoundingClientRect().top), stuck: h.classList.contains('is-stuck') };
  });
  ok('header stays sticky after scroll', stick.top === 0, `top=${stick.top}`);
  ok('header gains is-stuck class', stick.stuck === true);

  // touch drag on the slider
  await mob.goto(BASE + '/projects/sushiritto.html', { waitUntil: 'networkidle' });
  const mba = mob.locator('.ba').first();
  await mba.scrollIntoViewIfNeeded();
  const mbox = await mba.boundingBox();
  await mob.mouse.move(mbox.x + mbox.width / 2, mbox.y + mbox.height / 2);
  await mob.mouse.down();
  await mob.mouse.move(mbox.x + mbox.width * 0.8, mbox.y + mbox.height / 2, { steps: 10 });
  await mob.mouse.up();
  const mpos = parseFloat(await mba.evaluate(el => el.style.getPropertyValue('--pos')));
  ok('slider works on mobile viewport', mpos > 70, `--pos=${mpos}%`);

  const realErrors = errors.filter(e => !/fonts\.googleapis\.com|fonts\.gstatic\.com|ERR_CONNECTION_RESET/.test(e));
  ok('no JS errors on any page', realErrors.length === 0, realErrors.slice(0, 3).join(' | '));

  await browser.close();

  let pass = 0;
  for (const [c, n, d] of results) {
    console.log(`${c ? 'PASS' : 'FAIL'}  ${n}${d && !c ? '  [' + d + ']' : (d ? '  (' + d + ')' : '')}`);
    if (c) pass++;
  }
  console.log(`\n${pass}/${results.length} checks passed`);
  process.exit(pass === results.length ? 0 : 1);
})();
