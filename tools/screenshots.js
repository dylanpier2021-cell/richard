// Screenshots of key pages for review. Needs tools/dev_server.py on :8099.
const { chromium } = require(require('path').join(process.cwd(), 'node_modules', 'playwright'));
const B = 'http://127.0.0.1:8099';
const EXE = process.env.CHROME || '/opt/pw-browsers/chromium-1243/chrome-linux64/chrome';
(async () => {
  const b = await chromium.launch({ executablePath: EXE });
  const shot = async (url, name, vw, vh, full) => {
    const p = await b.newPage({ viewport: { width: vw, height: vh } });
    await p.goto(B + url, { waitUntil: 'networkidle' });
    const H = await p.evaluate(() => document.body.scrollHeight); for (let y = 0; y < H; y += 500) { await p.mouse.wheel(0, 500); await p.waitForTimeout(60); } await p.evaluate(() => scrollTo(0, 0));
    await p.waitForTimeout(700);
    await p.screenshot({ path: `shots/${name}.png`, fullPage: !!full });
    await p.close();
  };
  await shot('/', 'home-desktop', 1440, 900);
  await shot('/', 'home-full', 1440, 900, true);
  await shot('/', 'home-mobile', 390, 844);
  await shot('/kitchen-remodeling-champaign-il/', 'service-full', 1440, 900, true);
  await shot('/projectposts/bradford/', 'project-full', 1440, 900, true);
  await b.close(); console.log('ok');
})();
