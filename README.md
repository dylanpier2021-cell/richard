# RDI Luxury Interiors — static site

Plain HTML5 / CSS / vanilla JS. No framework, no build step required to serve it —
the `.html` files in this repo are the deployable artefact. Upload the repo root
to any static host (Netlify, Cloudflare Pages, S3 + CloudFront, or plain nginx).

> **Tagline:** Timeless Elegance, Crafted for You. · **Voice:** intentional luxury.

---

## ⚠️ Replace before launch

Four things are placeholders. Everything else is production-ready.

### 1. GoHighLevel webhook URL — *required for the lead form to capture anything*

`assets/js/form.js`, line ~19:

```js
var GHL_WEBHOOK_URL = 'https://services.leadconnectorhq.com/hooks/REPLACE_ME/webhook-trigger/REPLACE_ME';
```

In GHL: **Automation → Workflows → Inbound Webhook trigger**, copy the generated
POST URL, and paste it in. Until then the form validates, shows the success
state, and logs the payload to the browser console — so it demos safely but
**captures nothing**. The posted JSON is:

```json
{ "firstName","lastName","phone","email","projectType","city","message",
  "fullName","source","pageUrl","pageTitle","submittedAt" }
```

### 2. Welcome video — `assets/videos/welcome.mp4`

Currently a 12-second branded placeholder card. Drop Richard's real welcome
video in at the same path (H.264 MP4, `+faststart`, ideally under 15 MB) and it
works immediately — no code change. To compress it:

```bash
ffmpeg -i richard-welcome-master.mov -vf "scale='min(1920,iw)':-2,format=yuv420p" \
  -c:v libx264 -preset slow -crf 26 -c:a aac -b:a 128k \
  -movflags +faststart assets/videos/welcome.mp4
```

The modal's poster is `assets/images/hero-detail-brass.jpg` — swap that for a
still from the real video.

### 3. Project photography — `assets/images/`

**The live-site crawl could not be run from the build environment:
`rdiluxuryinteriors.com` is blocked by that environment's network egress policy
(HTTP 403 on CONNECT).** The crawler is written and ready; run it from any
machine with normal internet access:

```bash
python3 tools/fetch-live-assets.py      # crawls + downloads wp-content/uploads
./tools/optimize-images.sh              # WebP + JPG, responsive, <200KB
python3 tools/build_site.py             # re-render the HTML
```

Until then every photo is an on-brand placeholder, each visibly stamped
`PLACEHOLDER` so none can be mistaken for real project work.
`tools/image-manifest.json` is the single source of truth: each entry's `slug`
is the filename the HTML expects, and `alt` is the alt text that ships. Either
rename downloads to match the slugs, or point the manifest at the real filenames.

### 4. Real "before" photos + Google review text

- **Before photos.** The before/after sliders use desaturated placeholder pairs
  (`ba-*-before` / `ba-*-after`). Drop in real pre-renovation shots under those
  names and re-run `./tools/optimize-images.sh`.
- **Google reviews.** The five review cards in `tools/build_site.py` (`REVIEWS`)
  are written to the themes you asked for — attention to detail, on time and on
  budget, communication — and attributed to the filmed-interview clients. **They
  are not verbatim Google reviews.** Before launch, paste the real review text
  and set `REVIEW_COUNT` to the true published total, then rebuild. The same
  values feed the `Review` / `AggregateRating` JSON-LD, so shipping invented
  wording there would be misrepresenting review data to search engines.

---

## Structure

```
index.html  about.html  testimonials.html  contact.html  404.html
projects/index.html  projects/{sushiritto,bronze-owl,veggie-grill,ongi-broadway}.html
sitemap.xml  robots.txt  site.webmanifest  favicon.ico

assets/css/main.css          design system + all components
assets/js/main.js            nav, sticky header, scroll reveal, quote slider
assets/js/form.js            lead capture + GHL webhook  ← TODO lives here
assets/js/before-after.js    reusable comparison slider
assets/js/video.js           welcome modal + video lightbox
assets/images/               photography, responsive WebP + JPG
assets/videos/welcome.mp4    placeholder
assets/videos/interviews/    5 client interviews + posters

tools/build_site.py          renders every .html (run after content edits)
tools/image-manifest.json    image slugs + alt text — single source of truth
tools/fetch-live-assets.py   WordPress crawler (see §3)
tools/optimize-images.sh     WebP + responsive sizes, <200KB budget
tools/make-placeholders.py   fills any manifest slot with a branded placeholder
tools/encode-interviews.sh   video compression + poster frames
tools/poster-timestamps.env  the exact poster frames chosen per interview
tools/verify-site.js         30 browser checks (needs `npm i playwright`)
```

**Content lives in `tools/build_site.py`**, not in the HTML. Edit copy there and
re-run `python3 tools/build_site.py`, or the next rebuild will overwrite you.

## Local development

```bash
python3 -m http.server 8099          # then open http://127.0.0.1:8099
python3 tools/build_site.py          # re-render after editing content
npm install playwright && node tools/verify-site.js   # 30 feature checks
```

## Interview videos

The five masters arrived already web-sized (720×1280 portrait, H.264/AAC,
7.6–13.7 MB). Re-encoding them at CRF 28 made every file *larger* while losing a
generation of quality, so `tools/encode-interviews.sh` builds both a CRF-28
encode and a stream-copy remux and keeps whichever is smaller — here, the remux,
which still adds the `+faststart` moov atom needed for progressive playback. A
genuine 200–400 MB 1080p master would take the CRF-28 path and be scaled to fit.

| Clip | Size | Duration |
|---|---|---|
| sarah.mp4 | 9.8 MB | 2:42 |
| jay.mp4 | 7.6 MB | 1:27 |
| david.mp4 | 9.0 MB | 2:38 |
| laura.mp4 | 12.5 MB | 2:06 |
| shankar.mp4 | 13.7 MB | 2:31 |

The source clips have **burnt-in captions** throughout, so some poster frames
still catch caption words. `tools/poster-timestamps.env` pins the chosen frame
per clip — adjust a number and re-run the encode script to pick a cleaner one.

## Deployment notes

- **Cache headers.** Lighthouse flags `cache-insight` because `python3 -m
  http.server` sends none. In production, serve `/assets/**` with
  `Cache-Control: public, max-age=31536000, immutable` and HTML with
  `max-age=0, must-revalidate`.
- **Fonts.** Cormorant Garamond + Jost load from Google Fonts, non-render-blocking
  (`media="print"` + `onload`). Self-hosting them under `assets/fonts/` would
  remove the third-party connection and shave ~100 ms — worth doing, and it could
  not be done in the build environment because `fonts.gstatic.com` is also
  egress-blocked there.
- **404.** Point your host's not-found handler at `/404.html`.
- **Canonicals** are absolute to `https://rdiluxuryinteriors.com`. If you deploy
  to a staging domain first, either accept them or change `SITE` in
  `tools/build_site.py` and rebuild.

## Lighthouse

Measured locally against the mobile preset (the stricter one):

| Page | Perf | A11y | Best practices | SEO |
|---|---|---|---|---|
| index | 99 | 100 | 96 | 100 |
| testimonials | 99 | 100 | 96 | 100 |
| projects/sushiritto | 100 | 100 | 96 | 100 |

Best-practices sits at 96 solely because Google Fonts is blocked in the build
environment and logs a console error; it should reach 100 on a normal network.

## Accessibility

Semantic landmarks, one `h1` per page and no heading-level skips, visible focus
rings, a skip link, `prefers-reduced-motion` honoured throughout (autoplay,
pulses and reveals all stop). The before/after slider is a real
`<input type="range">` under the drag surface, so it works with a keyboard and a
screen reader. Closed dialogs carry `inert`, keeping their controls out of the
focus order. Every image has descriptive alt text plus `width`/`height` to
prevent layout shift.
