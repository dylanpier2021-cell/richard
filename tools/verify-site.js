// Browser feature checks for the generated site.
// Run with the dev server up:  python3 tools/dev_server.py &  then  node tools/verify-site.js
// Web3Forms is mocked (its host is unreachable from CI/cloud sessions): never remove the mock.
const { chromium } = require('playwright');
const fs = require('fs');

const BASE = process.env.BASE || 'http://localhost:8099';
const exe = ['/opt/pw-browsers/chromium-1243/chrome-linux64/chrome']
  .concat(fs.existsSync('/opt/pw-browsers') ? fs.readdirSync('/opt/pw-browsers').map(d => `/opt/pw-browsers/${d}/chrome-linux64/chrome`) : [])
  .find(p => fs.existsSync(p));

const results = [];
const check = (name, ok, info = '') => { results.push({ name, ok: !!ok }); console.log(`${ok ? 'PASS' : 'FAIL'}  ${name}${info ? '  — ' + info : ''}`); };

(async () => {
  const browser = await chromium.launch(exe ? { executablePath: exe } : {});
  const errors = [];
  const watch = (page, label) => {
    page.on('pageerror', e => errors.push(`${label}: ${e.message}`));
    page.on('console', m => { if (m.type() === 'error' && !/web3forms|leadconnector|ERR_|Failed to load resource/.test(m.text())) errors.push(`${label}: ${m.text()}`); });
  };

  // ---------- Desktop ----------
  const desk = await browser.newContext({ viewport: { width: 1366, height: 860 } });
  // GHL inbound webhook (primary) and Web3Forms (backup) are both mocked: no real lead is created.
  let posted = null, backup = null, ghlDown = false;
  await desk.route('https://services.leadconnectorhq.com/hooks/**', async route => {
    if (ghlDown) return route.abort();
    posted = JSON.parse(route.request().postData() || '{}');
    await route.fulfill({ status: 200, contentType: 'application/json', body: '{"status":"Success: request received"}' });
  });
  await desk.route('https://api.web3forms.com/**', async route => {
    backup = JSON.parse(route.request().postData() || '{}');
    await route.fulfill({ status: 200, contentType: 'application/json', body: '{"success":true,"message":"ok"}' });
  });
  const p = await desk.newPage(); watch(p, 'home-desktop');
  await p.goto(BASE + '/', { waitUntil: 'load' });

  check('home: exactly one h1', (await p.locator('h1').count()) === 1);
  check('home: hero headline + both CTAs visible',
    await p.locator('.hero a.btn', { hasText: /free consultation/i }).first().isVisible() &&
    await p.locator('.hero a[href^="tel:"]').first().isVisible());
  check('home: desktop hero form visible', await p.locator('form[data-lead="hero-quick"]').isVisible());

  const slides = await p.locator('.hero-media img').count();
  const first = await p.locator('.hero-media img.is-on').getAttribute('src');
  await p.waitForTimeout(7200);
  const next = await p.locator('.hero-media img.is-on').getAttribute('src');
  check('home: slideshow advances', slides > 1 && first !== next, `${slides} slides`);

  await p.mouse.wheel(0, 600); await p.waitForTimeout(400);
  check('header shrinks on scroll', await p.locator('.site-header.is-stuck').count() === 1);
  await p.mouse.wheel(0, -2000); await p.waitForTimeout(300);

  const dd = p.locator('button.dd').first();
  await dd.click();
  check('nav dropdown opens', (await dd.getAttribute('aria-expanded')) === 'true');
  await p.keyboard.press('Escape');
  check('nav dropdown closes on Escape', (await dd.getAttribute('aria-expanded')) === 'false');

  // home video slots show "coming soon" until their files land, so test playback on /testimonials/
  const vp = await desk.newPage();
  await vp.goto(BASE + '/testimonials/', { waitUntil: 'domcontentloaded' });
  const vid = vp.locator('.vid button').first();
  await vid.scrollIntoViewIfNeeded(); await vid.click();
  check('video: click swaps poster for <video>', await vp.locator('.vid video').count() === 1);
  await vp.close();

  // full form: validation, then mocked submit with CRM field names
  const f = p.locator('form[data-lead]').last();
  await f.scrollIntoViewIfNeeded();
  await f.locator('[type=submit]').click();
  check('form: empty submit shows errors', await f.locator('[data-bad]').count() >= 3);
  await f.locator('[name=first_name]').fill('Test');
  await f.locator('[name=last_name]').fill('Lead');
  await f.locator('[name=phone]').fill('2175550100');
  await f.locator('[name=email]').fill('test@example.com');
  await f.locator('[name=project_type]').selectOption({ index: 1 });
  await f.locator('[name=service_city]').selectOption({ index: 1 });
  await f.locator('[name=project_timeline]').selectOption({ index: 1 });
  await f.locator('[name=message]').fill('Automated test submission.');
  await f.locator('[type=submit]').click();
  await p.waitForSelector('.form-done', { timeout: 5000 }).catch(() => {});
  const keys = ['first_name', 'last_name', 'phone', 'email', 'project_type', 'service_city', 'project_timeline', 'message', 'sms_consent', 'sms_marketing_consent', 'source', 'page_url'];
  const got = posted ? Object.keys(posted).sort().join(',') : 'no request';
  check('form: GHL webhook gets exactly the 12 CRM keys', got === [...keys].sort().join(','), got);
  check('form: source=website, values filled', posted && posted.source === 'website' && posted.message && posted.project_timeline && posted.last_name === 'Lead');
  check('form: both SMS opt-ins unchecked by default', posted && posted.sms_consent === 'no' && posted.sms_marketing_consent === 'no');
  check('form: thank-you shown', await p.locator('.form-done').count() === 1);
  check('form: no backup email when GHL succeeds', backup === null);

  // GHL unreachable -> same lead goes to Web3Forms email, user still sees thanks
  ghlDown = true;
  const p2 = await desk.newPage(); watch(p2, 'contact-fallback');
  await p2.goto(BASE + '/contact/', { waitUntil: 'load' });
  const f2 = p2.locator('form[data-lead]').last();
  await f2.locator('[name=first_name]').fill('Backup'); await f2.locator('[name=last_name]').fill('Test');
  await f2.locator('[name=phone]').fill('2175550101');
  await f2.locator('[name=project_type]').selectOption({ index: 2 }); await f2.locator('[name=service_city]').selectOption('Urbana');
  await f2.locator('[type=submit]').scrollIntoViewIfNeeded(); await p2.waitForTimeout(900);  // let the fade-in settle
  await f2.locator('[type=submit]').click();
  await p2.waitForSelector('.form-done', { timeout: 5000 }).catch(() => {});
  check('form: falls back to Web3Forms if GHL fails', backup && backup.access_key && backup.service_city === 'Urbana' && await p2.locator('.form-done').count() === 1);
  ghlDown = false;

  // projects filter
  const pr = await desk.newPage(); watch(pr, 'projects');
  await pr.goto(BASE + '/projects/', { waitUntil: 'load' });
  const total = await pr.locator('[data-cat]').count();
  await pr.locator('.chip', { hasText: /^Residential$/ }).click();
  const shownRes = await pr.locator('[data-cat]:not(.is-hidden)').count();
  await pr.locator('.chip', { hasText: /^All$/ }).click();
  check('projects: filter chips work', total > shownRes && shownRes > 0 && await pr.locator('[data-cat]:not(.is-hidden)').count() === total, `${shownRes}/${total} residential`);

  // before/after slider
  const bp = await desk.newPage(); watch(bp, 'bradford');
  await bp.goto(BASE + '/projectposts/bradford/', { waitUntil: 'load' });
  const ba = bp.locator('.ba').first();
  await ba.scrollIntoViewIfNeeded();
  const box = await ba.boundingBox();
  await bp.mouse.move(box.x + box.width * 0.5, box.y + box.height / 2);
  await bp.mouse.down(); await bp.mouse.move(box.x + box.width * 0.2, box.y + box.height / 2); await bp.mouse.up();
  const pos = await ba.evaluate(el => parseFloat(el.style.getPropertyValue('--pos')));
  check('before/after slider drags', pos > 10 && pos < 30, `pos ${pos}%`);

  // testimonials filter
  const tp = await desk.newPage(); watch(tp, 'testimonials');
  await tp.goto(BASE + '/testimonials/', { waitUntil: 'load' });
  const allR = await tp.locator('[data-cat]').count();
  await tp.locator('.chip').nth(1).click();
  const someR = await tp.locator('[data-cat]:not(.is-hidden)').count();
  check('testimonials: 15 reviews + filter', allR === 15 && someR > 0 && someR < 15, `${someR}/${allR}`);

  check('404 page served for unknown URL', (await (await desk.newPage()).goto(BASE + '/nope-xyz/')).status() === 404);

  // ---------- Mobile ----------
  const mob = await browser.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  for (const path of ['/', '/kitchen-remodeling-champaign-il/', '/home-remodeling-champaign-il/', '/projectposts/bradford/', '/testimonials/', '/contact/']) {
    const m = await mob.newPage(); watch(m, 'mobile' + path);
    await m.goto(BASE + path, { waitUntil: 'load' });
    const over = await m.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    check(`mobile ${path}: no horizontal overflow`, over <= 0, `${over}px`);
    if (path === '/') {
      check('mobile: sticky bottom bar (Call / Free Estimate)', await m.locator('.mobile-bar').isVisible() &&
        await m.locator('.mobile-bar a[href^="tel:"]').count() === 1);
      check('mobile: hero form hidden', !(await m.locator('form[data-lead="hero-quick"]').isVisible()));
      await m.locator('.menu-btn').click(); await m.waitForTimeout(500);
      check('mobile: menu opens', await m.locator('#nav.is-open').isVisible() && await m.locator('#nav a[href="/contact/"]').first().isVisible());
      const small = await m.evaluate(() => [...document.querySelectorAll('.mobile-bar a, .menu-btn, .btn')]
        .filter(e => e.offsetParent).filter(e => { const r = e.getBoundingClientRect(); return r.height < 44; }).length);
      check('mobile: tap targets >= 44px', small === 0, `${small} small`);
    }
  }

  // reduced motion: content visible without animation
  const rm = await browser.newContext({ viewport: { width: 1366, height: 860 }, reducedMotion: 'reduce' });
  const r = await rm.newPage(); watch(r, 'reduced-motion');
  await r.goto(BASE + '/', { waitUntil: 'load' });
  const op = await r.evaluate(() => { const el = [...document.querySelectorAll('.fade')].pop(); return el ? getComputedStyle(el).opacity : '1'; });
  check('reduced motion: faded content still visible', op === '1');

  check('no JavaScript errors', errors.length === 0, errors.slice(0, 3).join(' | '));
  await browser.close();
  const passed = results.filter(x => x.ok).length;
  console.log(`\n${passed}/${results.length} checks passed`);
  process.exit(passed === results.length ? 0 : 1);
})();
