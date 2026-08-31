#!/usr/bin/env python3
"""Render the RDI Luxury Interiors static site.

Emits plain HTML5 files (no runtime framework, no build step for the visitor).
The generator exists only so the header, footer, lead form, map and schema stay
identical across all pages. Run:  python3 tools/build_site.py
"""
import json, pathlib, html, datetime, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFEST = json.loads((ROOT / "tools" / "image-manifest.json").read_text())
IMG = {i["slug"]: i for i in MANIFEST["images"]}
BA = {b["slug"]: b for b in MANIFEST["before_after"]}

# Real photography, ingested by tools/ingest-projects.py. Keys are image slugs
# ({project}-{nn}); values carry true dimensions and reviewed alt text. When
# empty (photos not yet ingested) the site builds from the manifest art alone.
_reg_path = ROOT / "tools" / "photo-registry.json"
REGISTRY = json.loads(_reg_path.read_text()) if _reg_path.exists() else {}
_inv_path = ROOT / "tools" / "photo-inventory.json"
INVENTORY = json.loads(_inv_path.read_text()) if _inv_path.exists() else {}

SITE = "https://rdiluxuryinteriors.com"
PHONE_DISPLAY = "(217) 512-0502"
PHONE_E164 = "+12175120502"
EMAIL = "info@rdiluxuryinteriors.com"
CITIES = ["Champaign", "Bloomington", "Decatur", "Mattoon", "Danville", "Kankakee"]
TAGLINE = "Timeless Elegance, Crafted for You."
# Welcome video modal: disabled until Richard's real welcome video is ready.
# Flip to True and rebuild — the markup, JS and localStorage logic all remain.
WELCOME_MODAL_ENABLED = False
YEAR = 2026

SOCIALS = [
    ("Facebook", "https://facebook.com/RDILuxuryInterior",
     "M14 9h3V6h-3c-2.2 0-4 1.8-4 4v2H8v3h2v7h3v-7h3l1-3h-4v-2c0-.6.4-1 1-1z"),
    ("Instagram", "https://instagram.com/rdiluxuryinteriors", None),
    ("TikTok", "https://tiktok.com/@rdi.luxury.interiors", None),
]

# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def e(s):
    return html.escape(str(s), quote=True)


def rel(depth, path):
    """Resolve a root-relative asset path for a page nested `depth` levels down."""
    return ("../" * depth) + path.lstrip("/") if depth else path.lstrip("/")


def picture(slug, cls="", sizes="100vw", lazy=True, width=1600, ratio="3:2", depth=0, alt=None):
    """<picture> with WebP + JPG fallback, responsive srcset and explicit
    intrinsic size so nothing shifts while loading. Serves both manifest art
    and registry photos — a registry entry carries the photo's true pixel
    dimensions and its reviewed alt text, which win over the ratio guess."""
    reg = REGISTRY.get(slug)
    spec = IMG.get(slug) or {}
    alt_text = alt if alt is not None else (
        reg["alt"] if reg else spec.get("alt", ""))
    if reg:
        width = min(width, reg["width"])
        h = round(reg["height"] * width / reg["width"])
        widths = [w for w in MANIFEST["widths"] if w <= reg["width"]]
    else:
        rw, rh = {"16:9": (16, 9), "3:2": (3, 2), "4:5": (4, 5), "1:1": (1, 1)}[
            spec.get("ratio", ratio)]
        h = round(width * rh / rw)
        widths = [w for w in MANIFEST["widths"] if w <= width]

    def srcset(ext):
        parts = []
        for w in widths:
            suffix = "" if w == max(MANIFEST["widths"]) else f"-{w}"
            parts.append(f"{rel(depth, 'assets/images/')}{slug}{suffix}.{ext} {w}w")
        if reg and reg["width"] < max(MANIFEST["widths"]) and ext == "jpg":
            # The un-suffixed master is the largest JPG for a sub-1600 photo.
            parts.append(f"{rel(depth, 'assets/images/')}{slug}.jpg {reg['width']}w")
        return ", ".join(parts)

    loading = 'loading="lazy" decoding="async"' if lazy else 'decoding="async" fetchpriority="high"'
    return f'''<picture>
        <source type="image/webp" srcset="{srcset('webp')}" sizes="{e(sizes)}">
        <img src="{rel(depth, 'assets/images/')}{slug}.jpg" srcset="{srcset('jpg')}" sizes="{e(sizes)}"
             width="{width}" height="{h}" alt="{e(alt_text)}"{' class="' + cls + '"' if cls else ''} {loading}>
      </picture>'''


STAR = ('<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
        '<path d="m12 2 2.9 6.3 6.9.8-5.1 4.7 1.4 6.8L12 17.3 5.9 20.6l1.4-6.8L2.2 9.1l6.9-.8z"/></svg>')


def stars(n=5, label="Rated 5 out of 5"):
    return (f'<span class="stars" role="img" aria-label="{e(label)}">' + STAR * n + "</span>")


LOGO_SVG = '''<svg viewBox="0 0 64 64" role="img" aria-label="RDI Luxury Interiors monogram" focusable="false">
      <circle cx="32" cy="32" r="30.5" fill="none" stroke="#b9945a" stroke-width="1"/>
      <circle cx="32" cy="32" r="25.5" fill="none" stroke="#b9945a" stroke-width="0.5" opacity="0.5"/>
      <text x="32" y="40.5" text-anchor="middle" font-family="Cormorant Garamond, Georgia, serif"
            font-size="21" letter-spacing="1.2" fill="#f4efe6">RDI</text>
    </svg>'''


NAV = [
    ("index.html", "Home"),
    ("about.html", "About"),
    ("projects/index.html", "Projects"),
    ("testimonials.html", "Testimonials"),
    ("contact.html", "Contact"),
]


def header(current, depth):
    items = []
    for href, label in NAV:
        cur = ' aria-current="page"' if href == current else ""
        items.append(f'<li><a class="nav__link" href="{rel(depth, href)}"{cur}>{label}</a></li>')
    return f'''<a class="skip-link" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap--wide site-header__inner">
    <a class="brand" href="{rel(depth, 'index.html')}" aria-label="RDI Luxury Interiors — home">
      {LOGO_SVG}
      <span class="brand__text">
        <span class="brand__name">RDI Luxury Interiors</span>
        <span class="brand__tag">Champaign, Illinois</span>
      </span>
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false"
            aria-controls="primary-nav" aria-label="Open menu">
      <span></span><span></span><span></span>
    </button>
    <nav class="nav" id="primary-nav" aria-label="Primary">
      <ul class="nav__list">
        {"".join(items)}
        <li><a class="btn btn--solid nav__cta" href="{rel(depth, 'contact.html')}#enquire">Book a Consultation</a></li>
      </ul>
    </nav>
  </div>
</header>'''


def footer(depth):
    city_links = "".join(
        f'<li><a href="{rel(depth, "contact.html")}#enquire">Interior Design in {c}, IL</a></li>'
        for c in CITIES)
    return f'''<footer class="site-footer">
  <div class="wrap--wide">
    <div class="site-footer__grid">
      <div class="footer-brand">
        <a class="brand" href="{rel(depth, 'index.html')}" aria-label="RDI Luxury Interiors — home">
          {LOGO_SVG}
          <span class="brand__text">
            <span class="brand__name">RDI Luxury Interiors</span>
            <span class="brand__tag">Est. Champaign, IL</span>
          </span>
        </a>
        <p>{TAGLINE} A family-owned studio practising intentional luxury across Central Illinois.</p>
        <div class="socials">
          <a href="https://facebook.com/RDILuxuryInterior" rel="noopener noreferrer me" target="_blank" aria-label="RDI Luxury Interiors on Facebook">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-8h2.7l.4-3h-3.1V8.1c0-.9.3-1.5 1.5-1.5H17V3.9c-.3 0-1.3-.1-2.4-.1-2.4 0-4.1 1.5-4.1 4.2V10H7.8v3h2.7v8z"/></svg>
          </a>
          <a href="https://instagram.com/rdiluxuryinteriors" rel="noopener noreferrer me" target="_blank" aria-label="RDI Luxury Interiors on Instagram">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1.1" fill="currentColor" stroke="none"/></svg>
          </a>
          <a href="https://tiktok.com/@rdi.luxury.interiors" rel="noopener noreferrer me" target="_blank" aria-label="RDI Luxury Interiors on TikTok">
            <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.5 3c.3 2 1.5 3.4 3.5 3.6v2.6c-1.3.1-2.5-.3-3.6-1v5.6c0 4-2.8 6.4-6 6.2-2.8-.2-5-2.5-5-5.4 0-3.2 2.7-5.7 6-5.2v2.8c-1.7-.5-3.2.6-3.2 2.3 0 1.4 1.1 2.5 2.5 2.5 1.5 0 2.5-1.1 2.5-3V3z"/></svg>
          </a>
        </div>
      </div>

      <div>
        <h2>Studio</h2>
        <ul>
          <li><a href="tel:{PHONE_E164}">{PHONE_DISPLAY}</a></li>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
          <li class="muted">By appointment, Champaign, Illinois</li>
          <li class="muted">Mon&ndash;Fri, 9am&ndash;5pm CT</li>
        </ul>
      </div>

      <div>
        <h2>Explore</h2>
        <ul>
          <li><a href="{rel(depth, 'about.html')}">About Richard</a></li>
          <li><a href="{rel(depth, 'projects/index.html')}">Projects</a></li>
          <li><a href="{rel(depth, 'testimonials.html')}">Client Stories</a></li>
          <li><a href="{rel(depth, 'contact.html')}">Contact</a></li>
        </ul>
      </div>

      <div>
        <h2>Service Area</h2>
        <ul>{city_links}</ul>
      </div>
    </div>

    <div class="site-footer__bar">
      <p style="margin:0">&copy; <span data-year>{YEAR}</span> RDI Luxury Interiors. All rights reserved.</p>
      <p style="margin:0">{TAGLINE}</p>
    </div>
  </div>
</footer>'''


# --------------------------------------------------------------------------
# lead form — appears on every page
# --------------------------------------------------------------------------
PROJECT_TYPES = ["Residential Design", "Commercial & Hospitality",
                 "Renovation Consulting", "Custom Furniture"]
FORM_CITIES = CITIES + ["Other"]


def lead_form(depth, form_id="lead-form", heading=None, intro=None, alt=False, level=2):
    heading = heading or "Begin with a conversation"
    intro = intro or ("Tell us about your space and how you want it to feel. Richard reviews every "
                      "enquiry personally and replies within one business day.")
    h = f"h{level}"
    opts = "".join(f'<option value="{e(t)}">{e(t)}</option>' for t in PROJECT_TYPES)
    cities = "".join(f'<option value="{e(c)}">{e(c)}</option>' for c in FORM_CITIES)
    uid = form_id

    return f'''<section class="{'section--alt' if alt else ''}" id="enquire" aria-labelledby="{uid}-heading">
  <div class="wrap">
    <div class="center stack reveal" style="max-width:44rem">
      <p class="eyebrow">Enquire</p>
      <{h} id="{uid}-heading">{e(heading)}</{h}>
      <p class="muted">{intro}</p>
    </div>

    <div class="lead reveal" style="margin-top:clamp(2rem,5vw,3.5rem)">
      <form data-lead-form id="{uid}" novalidate>
        <div class="form-grid">
          <div class="field">
            <label for="{uid}-first">First name <span class="req" aria-hidden="true">*</span></label>
            <input id="{uid}-first" name="firstName" type="text" autocomplete="given-name"
                   required aria-describedby="{uid}-first-err">
            <span class="error" id="{uid}-first-err" aria-live="polite"></span>
          </div>
          <div class="field">
            <label for="{uid}-last">Last name <span class="req" aria-hidden="true">*</span></label>
            <input id="{uid}-last" name="lastName" type="text" autocomplete="family-name"
                   required aria-describedby="{uid}-last-err">
            <span class="error" id="{uid}-last-err" aria-live="polite"></span>
          </div>
          <div class="field">
            <label for="{uid}-phone">Phone <span class="req" aria-hidden="true">*</span></label>
            <input id="{uid}-phone" name="phone" type="tel" autocomplete="tel"
                   inputmode="tel" placeholder="(217) 000-0000"
                   required aria-describedby="{uid}-phone-err">
            <span class="error" id="{uid}-phone-err" aria-live="polite"></span>
          </div>
          <div class="field">
            <label for="{uid}-email">Email <span class="req" aria-hidden="true">*</span></label>
            <input id="{uid}-email" name="email" type="email" autocomplete="email"
                   inputmode="email" placeholder="you@example.com"
                   required aria-describedby="{uid}-email-err">
            <span class="error" id="{uid}-email-err" aria-live="polite"></span>
          </div>
          <div class="field">
            <label for="{uid}-type">Project type <span class="req" aria-hidden="true">*</span></label>
            <select id="{uid}-type" name="projectType" required aria-describedby="{uid}-type-err">
              <option value="">Please select&hellip;</option>
              {opts}
            </select>
            <span class="error" id="{uid}-type-err" aria-live="polite"></span>
          </div>
          <div class="field">
            <label for="{uid}-city">City <span class="req" aria-hidden="true">*</span></label>
            <select id="{uid}-city" name="city" required aria-describedby="{uid}-city-err">
              <option value="">Please select&hellip;</option>
              {cities}
            </select>
            <span class="error" id="{uid}-city-err" aria-live="polite"></span>
          </div>
          <div class="field field--full">
            <label for="{uid}-message">Your project <span class="req" aria-hidden="true">*</span></label>
            <textarea id="{uid}-message" name="message" rows="5" required
                      placeholder="Rooms, timeline, and the feeling you are after."
                      aria-describedby="{uid}-message-err"></textarea>
            <span class="error" id="{uid}-message-err" aria-live="polite"></span>
          </div>
        </div>

        <div class="field visually-hidden" aria-hidden="true">
          <label for="{uid}-company">Company (leave blank)</label>
          <input id="{uid}-company" name="company" type="text" tabindex="-1" autocomplete="off">
        </div>

        <div class="form-foot">
          <button class="btn btn--solid" type="submit">Request Your Consultation</button>
          <p class="fine">No obligation. Your details stay with our studio &mdash; we never share them.</p>
        </div>
        <div class="form-status" role="status" aria-live="polite"></div>
      </form>
    </div>
  </div>
</section>'''


# --------------------------------------------------------------------------
# service area map — bespoke SVG, no third-party embed
# --------------------------------------------------------------------------
# City positions are a real equirectangular projection about Champaign
# (40.1164 N, -88.2434 W) at ~3.1px per mile, so the geometry is honest rather
# than decorative. `miles` is approximate driving distance.
MAP_CITIES = [
    {"name": "Kankakee",    "x": 513, "y": 95,  "miles": 75, "anchor": "start", "dx": 16, "dy": 4},
    {"name": "Bloomington", "x": 327, "y": 231, "miles": 52, "anchor": "end",   "dx": -16, "dy": 4},
    {"name": "Danville",    "x": 550, "y": 308, "miles": 35, "anchor": "start", "dx": 16, "dy": 4},
    {"name": "Decatur",     "x": 334, "y": 369, "miles": 47, "anchor": "end",   "dx": -16, "dy": 4},
    {"name": "Mattoon",     "x": 429, "y": 445, "miles": 45, "anchor": "middle", "dx": 0, "dy": 32},
]
HQ = (450, 310)


def service_map(depth, level=2, alt=False):
    cx, cy = HQ
    rings = "".join(
        f'<circle class="map__ring" cx="{cx}" cy="{cy}" r="{r}"/>'
        for r in (77.5, 155, 232.5))
    ring_labels = "".join(
        f'<text class="map__ring-label" x="{cx - r}" y="{cy - 9}" text-anchor="middle">{mi} mi</text>'
        for r, mi in ((77.5, 25), (155, 50), (232.5, 75)))

    spokes, dots, labels = [], [], []
    for c in MAP_CITIES:
        spokes.append(f'<line class="map__spoke" x1="{cx}" y1="{cy}" x2="{c["x"]}" y2="{c["y"]}"/>')
        dots.append(f'<circle class="map__city" cx="{c["x"]}" cy="{c["y"]}" r="5"/>')
        tx, ty = c["x"] + c["dx"], c["y"] + c["dy"]
        labels.append(
            f'<text class="map__city-label" x="{tx}" y="{ty}" text-anchor="{c["anchor"]}">{c["name"]}</text>'
            f'<text class="map__city-miles" x="{tx}" y="{ty + 18}" text-anchor="{c["anchor"]}">'
            f'{c["miles"]} miles &middot; Illinois</text>')

    legend = "".join(f"<li>{c}, IL</li>" for c in CITIES)
    h = f"h{level}"

    return f'''<section class="{'section--alt' if alt else ''}" aria-labelledby="map-heading">
  <div class="wrap">
    <div class="center stack reveal" style="max-width:42rem">
      <p class="eyebrow">Service Area</p>
      <{h} id="map-heading">Rooted in Champaign, at home across Central Illinois</{h}>
      <p class="muted">Our studio is in Champaign, and we design throughout the surrounding
      counties &mdash; from Kankakee down to Mattoon. If you are just outside the ring,
      ask us anyway.</p>
    </div>

    <figure class="map-figure reveal" style="margin-top:clamp(2rem,5vw,3.5rem)">
      <svg viewBox="0 0 900 620" role="img" aria-labelledby="map-svg-title map-svg-desc"
           preserveAspectRatio="xMidYMid meet">
        <title id="map-svg-title">RDI Luxury Interiors service area map</title>
        <desc id="map-svg-desc">Champaign, Illinois sits at the centre. Lines radiate to
        Kankakee 75 miles north, Bloomington 52 miles north-west, Danville 35 miles east,
        Decatur 47 miles west and Mattoon 45 miles south. Dashed rings mark 25, 50 and 75 miles.</desc>

        {rings}
        {ring_labels}
        {"".join(spokes)}
        {"".join(dots)}
        {"".join(labels)}

        <circle class="map__hq-pulse" cx="{cx}" cy="{cy}" r="7"/>
        <circle class="map__hq-pulse map__hq-pulse--delay" cx="{cx}" cy="{cy}" r="7"/>
        <circle class="map__hq-core" cx="{cx}" cy="{cy}" r="7"/>
        <circle cx="{cx}" cy="{cy}" r="14" fill="none" stroke="#b9945a" stroke-width="1" opacity="0.6"/>
        <text class="map__hq-label" x="{cx}" y="{cy - 34}" text-anchor="middle">Champaign</text>
        <text class="map__hq-sub" x="{cx}" y="{cy + 42}" text-anchor="middle">The Studio</text>
      </svg>
      <figcaption class="visually-hidden">Service area centred on Champaign, Illinois.</figcaption>
    </figure>

    <ul class="map-legend">{legend}</ul>
  </div>
</section>'''


# --------------------------------------------------------------------------
# testimonial videos
# --------------------------------------------------------------------------
INTERVIEWS = [
    {"slug": "sarah",   "name": "Sarah",   "place": "Champaign, IL",
     "blurb": "A whole-home refresh, room by room."},
    {"slug": "jay",     "name": "Jay",     "place": "Congerville, IL",
     "blurb": "A country property reimagined."},
    {"slug": "david",   "name": "David",   "place": "Gridley, IL",
     "blurb": "A family home, built to last."},
    {"slug": "laura",   "name": "Laura",   "place": "Champaign, IL",
     "blurb": "Kitchen and living, opened up."},
    {"slug": "shankar", "name": "Shankar", "place": "Central Illinois",
     "blurb": "A calm, considered primary suite."},
]


def video_grid(depth):
    cards = []
    for v in INTERVIEWS:
        base = rel(depth, "assets/videos/interviews/")
        # Keep this joined by a plain space: axe requires the button's visible
        # text ("Sarah" + "Champaign, IL") to appear contiguously in its
        # accessible name (label-content-name-mismatch).
        label = f'{v["name"]} {v["place"]}'.strip()
        cards.append(f'''<button class="video-card" type="button"
        data-video="{base}{v['slug']}.mp4"
        data-poster="{base}{v['slug']}-poster.jpg"
        data-name="{e(v['name'])}" data-place="{e(v['place'])}"
        aria-label="Play the client interview with {e(label)}">
        <span class="video-card__media">
          <picture>
            <source type="image/webp" srcset="{base}{v['slug']}-poster.webp">
            <img src="{base}{v['slug']}-poster.jpg" width="720" height="1280" loading="lazy" decoding="async"
                 alt="{e(v['name'])}, an RDI Luxury Interiors client from {e(v['place'])}, during their filmed interview">
          </picture>
          <span class="video-card__play" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="currentColor"><path d="M8 5v14l11-7z"/></svg>
          </span>
        </span>
        <span class="video-card__body">
          <span class="video-card__name">{e(v['name'])}</span>
          <span class="video-card__place">{e(v['place'])}</span>
        </span>
      </button>''')
    return f'<div class="video-grid reveal">{"".join(cards)}</div>'


VIDEO_LIGHTBOX = '''<div class="modal" id="video-lightbox" role="dialog" aria-modal="true"
     aria-labelledby="lightbox-title" aria-hidden="true" data-open="false" inert>
  <div class="modal__dialog modal__dialog--portrait">
    <button class="modal__close" type="button" data-close aria-label="Close video">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
        <path d="M18 6 6 18M6 6l12 12"/></svg>
    </button>
    <video class="modal__video" controls playsinline preload="none" data-autofocus>
      <source src="" type="video/mp4">
      Your browser does not support embedded video.
      <a href="assets/videos/interviews/sarah.mp4">Download the interview instead.</a>
    </video>
    <div class="modal__body">
      <h2 id="lightbox-title" data-lightbox-title>Client interview</h2>
      <p class="muted" style="margin:0" data-lightbox-meta></p>
    </div>
  </div>
</div>'''


# --------------------------------------------------------------------------
# reviews + written quotes
# --------------------------------------------------------------------------
# Verbatim excerpts from RDI Luxury Interiors' Google reviews (all 5-star),
# supplied by the owner on 2026-08-31. Do not paraphrase — excerpting (with
# ellipses) is fine, rewording is not, because this text feeds the
# Review/AggregateRating structured data.
REVIEW_COUNT = 17
REVIEWS = [
    {"author": "Vikram Patel", "place": "Google review",
     "text": "They carefully removed all the baseboards and reinstalled and stained them to "
             "match the new flooring — something you don't often see these days. Everything "
             "was done with care and attention to detail."},
    {"author": "Brett Treacy", "place": "Google review",
     "text": "He took my vision and elevated it to something even better than I had imagined. "
             "The quality of the work is top-notch, and the finish was flawless. He delivered "
             "the project on time, within budget."},
    {"author": "Aleida Perez", "place": "Google review",
     "text": "They have transformed my home exactly as I envisioned, exceeding all my "
             "expectations. Richard's passion, responsibility, patience, and keen attention "
             "to detail set him apart."},
    {"author": "Kody Haas", "place": "Google review",
     "text": "They stayed late to work on nights they did not have to in order to help me get "
             "my basement back to functional use as quickly as possible. They left my home "
             "clean and picked up."},
    {"author": "Sarah M.", "place": "Google review",
     "text": "The craftsmanship that they put into that work was well thought out and made. "
             "They had excellent communication and kept in mind what I wanted with every "
             "step that they took."},
    {"author": "Terra — Eat Better Food", "place": "Google review",
     "text": "His expertise and dedication made the construction of our first restaurant "
             "location a seamless experience. His communication throughout the process was "
             "top-notch."},
]

QUOTES = [
    {"text": "My room looks brand new because of RDI Luxury Interiors.",
     "author": "Gaby Zakrzewski", "meta": "Google review"},
    {"text": "Richard and Richardo (Dad) team is who you want to build your next dream home.",
     "author": "Alan Cheung", "meta": "Google review"},
    {"text": "Communication was effortless, and he made the whole process stress-free.",
     "author": "Alex Plaza &mdash; Euro Home Design Corp", "meta": "Google review"},
    {"text": "The job site was super clean and the prep prior to starting was great to see.",
     "author": "Lee Bun", "meta": "Google review"},
    {"text": "You can tell that they take pride in their work. I would highly recommend you to trust them in your home.",
     "author": "Jacie Miller", "meta": "Google review"},
]


def reviews_section(depth, level=2, alt=True):
    cards = "".join(f'''<article class="card review reveal">
        {stars()}
        <p class="review__text">&ldquo;{r['text']}&rdquo;</p>
        <p class="review__author">{e(r['author'])}<br><span class="review__source">{e(r['place'])}</span></p>
      </article>''' for r in REVIEWS)
    h = f"h{level}"
    return f'''<section class="{'section--alt' if alt else ''}" aria-labelledby="reviews-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:42rem">
      <p class="eyebrow">Google Reviews</p>
      <{h} id="reviews-heading">Rated 5.0 by the families we design for</{h}>
      <div class="rating-summary">
        <span class="rating-summary__score">5.0</span>
        {stars()}
        <span class="rating-summary__meta">{REVIEW_COUNT} Google reviews</span>
      </div>
    </div>
    <div class="grid--balanced" style="margin-top:clamp(2rem,5vw,3.5rem)">{cards}</div>
  </div>
</section>'''


def quotes_section(depth, level=2, alt=False):
    slides = "".join(f'''<figure class="quote" data-active="{str(i == 0).lower()}" aria-hidden="{str(i != 0).lower()}">
        <blockquote>&ldquo;{q['text']}&rdquo;</blockquote>
        <figcaption>
          <span class="quote__author">{e(q['author'])}</span>
          <span class="quote__meta">{q['meta']}</span>
        </figcaption>
      </figure>''' for i, q in enumerate(QUOTES))
    h = f"h{level}"
    return f'''<section class="{'section--alt' if alt else ''}" aria-labelledby="quotes-heading">
  <div class="wrap">
    <div class="center stack reveal" style="max-width:40rem">
      <p class="eyebrow">In Their Words</p>
      <{h} id="quotes-heading">What clients say</{h}>
    </div>
    <div class="quotes reveal" data-quotes style="margin-top:clamp(2rem,5vw,3rem)">
      <div class="quotes__viewport">{slides}</div>
      <div class="quotes__nav">
        <button class="quotes__arrow" type="button" data-quotes-prev aria-label="Previous testimonial">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M15 5l-7 7 7 7"/></svg>
        </button>
        <div class="quotes__dots" role="tablist" aria-label="Choose a testimonial"></div>
        <button class="quotes__arrow" type="button" data-quotes-next aria-label="Next testimonial">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true"><path d="M9 5l7 7-7 7"/></svg>
        </button>
      </div>
    </div>
  </div>
</section>'''


# --------------------------------------------------------------------------
# before / after slider component
# --------------------------------------------------------------------------
def before_after(slug, depth, caption=None, sizes="(min-width:60rem) 60rem, 100vw"):
    spec = BA[slug]
    b, a = f"{slug}-before", f"{slug}-after"
    img_dir = rel(depth, "assets/images/")

    def srcset(name, ext):
        return ", ".join(
            f"{img_dir}{name}{'' if w == 1600 else f'-{w}'}.{ext} {w}w"
            for w in MANIFEST["widths"])

    return f'''<div class="ba" data-ba style="--pos:50%">
    <picture>
      <source type="image/webp" srcset="{srcset(b, 'webp')}" sizes="{sizes}">
      <img class="ba__before" src="{img_dir}{b}.jpg" srcset="{srcset(b, 'jpg')}" sizes="{sizes}"
           width="1600" height="1067" loading="lazy" decoding="async" alt="{e(spec['before_alt'])}">
    </picture>
    <picture>
      <source type="image/webp" srcset="{srcset(a, 'webp')}" sizes="{sizes}">
      <img class="ba__after" src="{img_dir}{a}.jpg" srcset="{srcset(a, 'jpg')}" sizes="{sizes}"
           width="1600" height="1067" loading="lazy" decoding="async" alt="{e(spec['after_alt'])}">
    </picture>
    <span class="ba__label ba__label--before">Before</span>
    <span class="ba__label ba__label--after">After</span>
    <div class="ba__handle">
      <span class="ba__grip" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M9 6l-5 6 5 6M15 6l5 6-5 6"/></svg>
      </span>
    </div>
    <input class="ba__range" type="range" min="0" max="100" value="50" step="1"
           aria-label="Reveal the {e(spec['label'])} before and after comparison"
           title="Drag to compare before and after">
  </div>
  {f'<p class="ba__caption">{caption}</p>' if caption else ''}'''


def real_before_after(pair, depth, sizes="(min-width:60rem) 60rem, 100vw"):
    '''Before/after slider built from two real registry photos.'''
    img_dir = rel(depth, "assets/images/")

    def half(slug, cls):
        r = REGISTRY[slug]
        widths = [w for w in MANIFEST["widths"] if w <= r["width"]]
        def srcset(ext):
            parts = [f"{img_dir}{slug}{'' if w == max(MANIFEST['widths']) else f'-{w}'}.{ext} {w}w"
                     for w in widths]
            if r["width"] < max(MANIFEST["widths"]) and ext == "jpg":
                parts.append(f"{img_dir}{slug}.jpg {r['width']}w")
            return ", ".join(parts)
        return f'''<picture>
      <source type="image/webp" srcset="{srcset('webp')}" sizes="{sizes}">
      <img class="{cls}" src="{img_dir}{slug}.jpg" srcset="{srcset('jpg')}" sizes="{sizes}"
           width="{r['width']}" height="{r['height']}" loading="lazy" decoding="async" alt="{e(r['alt'])}">
    </picture>'''

    return f'''<div class="ba" data-ba style="--pos:50%">
    {half(pair['before'], 'ba__before')}
    {half(pair['after'], 'ba__after')}
    <span class="ba__label ba__label--before">Before</span>
    <span class="ba__label ba__label--after">After</span>
    <div class="ba__handle">
      <span class="ba__grip" aria-hidden="true">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
          <path d="M9 6l-5 6 5 6M15 6l5 6-5 6"/></svg>
      </span>
    </div>
    <input class="ba__range" type="range" min="0" max="100" value="50" step="1"
           aria-label="Reveal the before and after comparison"
           title="Drag to compare before and after">
  </div>
  <p class="ba__caption">{pair['caption']}</p>'''


# --------------------------------------------------------------------------
# structured data
# --------------------------------------------------------------------------
def local_business_schema():
    return {
        "@type": ["LocalBusiness", "InteriorDesignService"],
        "@id": f"{SITE}/#business",
        "name": "RDI Luxury Interiors",
        "alternateName": "RDI Luxury Interior Design",
        "description": ("Family-owned luxury interior design studio in Champaign, Illinois, "
                        "serving residential and commercial clients across Central Illinois."),
        "url": SITE + "/",
        "telephone": PHONE_E164,
        "email": EMAIL,
        "image": f"{SITE}/assets/images/og-default.jpg",
        "logo": f"{SITE}/assets/images/logo.svg",
        "priceRange": "$$$",
        "slogan": TAGLINE,
        "founder": {"@type": "Person", "name": "Richard"},
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Champaign",
            "addressRegion": "IL",
            "postalCode": "61820",
            "addressCountry": "US",
        },
        "geo": {"@type": "GeoCoordinates", "latitude": 40.1164, "longitude": -88.2434},
        "areaServed": [
            {"@type": "City", "name": c, "containedInPlace":
                {"@type": "State", "name": "Illinois"}} for c in CITIES],
        "openingHoursSpecification": [{
            "@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"],
            "opens": "09:00", "closes": "17:00",
        }],
        "sameAs": [
            "https://facebook.com/RDILuxuryInterior",
            "https://instagram.com/rdiluxuryinteriors",
            "https://tiktok.com/@rdi.luxury.interiors",
        ],
        "aggregateRating": {
            "@type": "AggregateRating",
            "ratingValue": "5.0",
            "bestRating": "5",
            "ratingCount": REVIEW_COUNT,
            "reviewCount": REVIEW_COUNT,
        },
        "review": [{
            "@type": "Review",
            "author": {"@type": "Person", "name": r["author"]},
            "reviewRating": {"@type": "Rating", "ratingValue": "5", "bestRating": "5"},
            "reviewBody": r["text"],
        } for r in REVIEWS],
        "hasOfferCatalog": {
            "@type": "OfferCatalog",
            "name": "Interior Design Services",
            "itemListElement": [{
                "@type": "Offer",
                "itemOffered": {"@type": "Service", "name": t,
                                "serviceType": t, "provider": {"@id": f"{SITE}/#business"},
                                "areaServed": [{"@type": "City", "name": c} for c in CITIES]},
            } for t in PROJECT_TYPES],
        },
    }


def breadcrumbs(trail):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": name,
             "item": f"{SITE}/{path}" if path else SITE + "/"}
            for i, (name, path) in enumerate(trail)
        ],
    }


# --------------------------------------------------------------------------
# page shell
# --------------------------------------------------------------------------
def page(*, path, title, description, body, depth=0, current="index.html",
         og_image="assets/images/og-default.jpg", extra_schema=None,
         scripts=(), og_type="website", trail=None, css_extra="", lcp_image=None):
    canonical = f"{SITE}/{path}" if path != "index.html" else f"{SITE}/"
    graph = [local_business_schema(),
             {"@type": "WebSite", "@id": f"{SITE}/#website", "url": SITE + "/",
              "name": "RDI Luxury Interiors", "publisher": {"@id": f"{SITE}/#business"},
              "inLanguage": "en-US"},
             {"@type": "WebPage", "@id": canonical + "#webpage", "url": canonical,
              "name": title, "description": description,
              "isPartOf": {"@id": f"{SITE}/#website"},
              "about": {"@id": f"{SITE}/#business"}, "inLanguage": "en-US"}]
    if trail:
        graph.append(breadcrumbs(trail))
    if extra_schema:
        graph.extend(extra_schema)
    schema = json.dumps({"@context": "https://schema.org", "@graph": graph},
                        indent=2, ensure_ascii=False)

    script_tags = "\n  ".join(
        f'<script src="{rel(depth, "assets/js/" + s.replace(".js", ".min.js"))}" defer></script>'
        for s in scripts)
    a = lambda p: rel(depth, p)

    # Preload the hero: it is the Largest Contentful Paint on every page that
    # has one, and the browser would otherwise not discover it until layout.
    lcp_preload = ""
    if lcp_image:
        _reg = REGISTRY.get(lcp_image)
        _ws = [w for w in MANIFEST["widths"] if not _reg or w <= _reg["width"]]
        srcset = ", ".join(
            f"{a('assets/images/')}{lcp_image}{'' if w == 1600 else f'-{w}'}.webp {w}w"
            for w in _ws)
        lcp_preload = (
            f'<link rel="preload" as="image" type="image/webp" fetchpriority="high"\n'
            f'      imagesrcset="{srcset}" imagesizes="100vw">\n')

    return f'''<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{canonical}">
<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">
<meta name="theme-color" content="#14110d">
<meta name="format-detection" content="telephone=no">

<link rel="icon" href="{a('assets/images/favicon.svg')}" type="image/svg+xml">
<link rel="icon" href="{a('favicon.ico')}" sizes="any">
<link rel="apple-touch-icon" href="{a('assets/images/apple-touch-icon.png')}">
<link rel="manifest" href="{a('site.webmanifest')}">

<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="RDI Luxury Interiors">
<meta property="og:locale" content="en_US">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{SITE}/{og_image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="RDI Luxury Interiors — {e(TAGLINE)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(description)}">
<meta name="twitter:image" content="{SITE}/{og_image}">

{lcp_preload}<!-- Self-hosted fonts: no third-party connection on the critical path.
     The two faces that set the page's first impression are preloaded. -->
<link rel="preload" as="font" type="font/woff2" crossorigin
      href="{a('assets/fonts/cormorant-garamond-300-latin.woff2')}">
<link rel="preload" as="font" type="font/woff2" crossorigin
      href="{a('assets/fonts/jost-300-latin.woff2')}">
<link rel="stylesheet" href="{a('assets/css/site.min.css')}">{css_extra}

<script type="application/ld+json">
{schema}
</script>
</head>
<body>
{header(current, depth)}

<main id="main">
{body}
</main>

{footer(depth)}

<script src="{a('assets/js/main.min.js')}" defer></script>
  {script_tags}
</body>
</html>
'''


# --------------------------------------------------------------------------
# project data
# --------------------------------------------------------------------------
PROJECTS = [
    {
        "slug": "sushiritto", "name": "Sushiritto", "type": "Commercial & Hospitality",
        "location": "Champaign, IL", "year": "2024",
        "summary": "A fast-casual sushi counter given the warmth and calm of a far quieter room.",
        "title": "Sushiritto Restaurant Interior Design | Champaign IL | RDI Luxury Interiors",
        "description": ("See how RDI Luxury Interiors designed Sushiritto in Champaign, IL — a "
                        "commercial interior with timber slat ceilings, custom banquettes and a "
                        "backlit sushi bar. Commercial interior design Champaign."),
        "hero": "sushiritto-dining-room",
        "gallery": ["sushiritto-dining-room", "sushiritto-sushi-bar", "sushiritto-booth-seating",
                    "sushiritto-entry", "sushiritto-detail"],
        "ba": "ba-sushiritto",
        "brief": ("Sushiritto came to us with a narrow tenant space and a tight opening date. The "
                  "brief was to make a quick-service format feel considered rather than "
                  "transactional — somewhere guests would choose to sit rather than carry out."),
        "approach": [
            ("Ceiling as the room", "A run of warm timber slats draws the eye the length of the "
             "space and hides the services above it, so the low ceiling reads as a decision."),
            ("A counter worth sitting at", "The sushi bar is backlit stone with a brass foot rail, "
             "detailed so the chefs are the focus and the queue never blocks the seated guests."),
            ("Built to be cleaned", "Every finish was specified for a commercial kitchen "
             "environment — the luxury is in the detailing, not in fragile materials."),
        ],
        "outcome": ("The room opened on schedule and now turns a materially higher share of "
                    "counter traffic into seated covers."),
    },
    {
        "slug": "bronze-owl", "name": "The Bronze Owl", "type": "Commercial & Hospitality",
        "location": "Champaign, IL", "year": "2023",
        "summary": "A low-lit bar and lounge built around antique brass, oxblood leather and shadow.",
        "title": "The Bronze Owl Bar Interior Design | Champaign IL | RDI Luxury Interiors",
        "description": ("The Bronze Owl by RDI Luxury Interiors — a Champaign, IL bar and lounge "
                        "with antique brass back-bar, leather club seating and layered low light. "
                        "Commercial interior design Champaign IL."),
        "hero": "bronze-owl-bar",
        "gallery": ["bronze-owl-bar", "bronze-owl-lounge", "bronze-owl-dining",
                    "bronze-owl-entry", "bronze-owl-detail"],
        "ba": "ba-bronze-owl",
        "brief": ("The Bronze Owl needed an identity you could feel from the doorway. The room had "
                  "good bones and terrible lighting, and the previous fit-out had flattened every "
                  "surface to the same matte grey."),
        "approach": [
            ("Light as material", "We removed the general lighting almost entirely and rebuilt it "
             "in layers — back-bar glow, low pendants over the tables, nothing overhead and even."),
            ("Brass that ages", "Unlacquered brass was specified deliberately so the bar patinas "
             "with use. It looks better in year three than on opening night."),
            ("Rooms within a room", "Club chairs, a banquette run and a standing rail let one "
             "space serve a first date, a group of eight and a quiet drink alone."),
        ],
        "outcome": ("The Bronze Owl now trades as a destination bar rather than a pass-through, "
                    "with dwell time up across every night of the week."),
    },
    {
        "slug": "veggie-grill", "name": "Veggie Grill", "type": "Commercial & Hospitality",
        "location": "Central Illinois", "year": "2023",
        "summary": "Daylight, planting and honest materials for a fast-casual room that had to feel fresh.",
        "title": "Veggie Grill Restaurant Interior Design | Central Illinois | RDI Luxury Interiors",
        "description": ("Veggie Grill by RDI Luxury Interiors — a bright fast-casual restaurant "
                        "interior in Central Illinois with communal seating, living planting and "
                        "warm natural materials. Commercial interior design."),
        "hero": "veggie-grill-dining",
        "gallery": ["veggie-grill-dining", "veggie-grill-counter", "veggie-grill-seating",
                    "veggie-grill-facade", "veggie-grill-detail"],
        "ba": "ba-veggie-grill",
        "brief": ("A plant-forward menu deserved a room that agreed with it. The existing unit was "
                  "dark at the back and every guest bunched at the two window tables."),
        "approach": [
            ("Pull the daylight deeper", "A pale ceiling plane and a mirrored return push window "
             "light to the rear wall, so the back of the room stopped being the last resort."),
            ("Planting that survives", "Species were chosen against the actual lux readings in "
             "each zone — real greenery, specified like a material rather than a garnish."),
            ("One long table", "A communal oak table anchors the centre and gives solo diners "
             "somewhere comfortable to sit at midday."),
        ],
        "outcome": ("Covers are now spread evenly across the room, and the rear seating is "
                    "occupied through the lunch peak."),
    },
    {
        "slug": "ongi-broadway", "name": "ONGI Broadway", "type": "Commercial & Hospitality",
        "location": "Urbana, IL", "year": "2025",
        "summary": "A restrained Korean dining room where every screen, seat and light was drawn for the space.",
        "title": "ONGI Broadway Restaurant Interior Design | Urbana IL | RDI Luxury Interiors",
        "description": ("ONGI Broadway by RDI Luxury Interiors — a Korean restaurant interior in "
                        "Urbana, IL with custom joinery, screen partitions and a private dining "
                        "room. Commercial interior design Champaign-Urbana."),
        "hero": "ongi-broadway-dining",
        "gallery": ["ongi-broadway-dining", "ongi-broadway-bar", "ongi-broadway-private-room",
                    "ongi-broadway-entry", "ongi-broadway-detail"],
        "ba": "ba-ongi-broadway",
        "brief": ("ONGI wanted a dining room with the discipline of the cooking — nothing "
                  "decorative for its own sake, and a private room that could close off without "
                  "feeling like a cupboard."),
        "approach": [
            ("Draw everything", "Screens, banquettes, the host stand and the light fittings were "
             "all drawn for this room and fabricated locally. Nothing was chosen from a catalogue."),
            ("Ventilation, solved early", "Table-side grills drove the plan. Extract was designed "
             "before the layout was fixed, so the ceiling stayed calm."),
            ("A private room that breathes", "A timber screen wall slides closed for a party of "
             "twelve and opens back into the main room the rest of the week."),
        ],
        "outcome": ("ONGI Broadway opened in 2025 and books its private room weeks ahead."),
    },
]

# Full portfolio. Pages are generated for every project that has ingested
# photos (tools/photo-registry.json); until then, only the four projects above
# with their manifest art exist. Location/year appear only where known — no
# invented facts on the newer entries until Richard supplies them.
CATALOG = [
    # slug, name, category, location ("" = unknown, omitted from the page)
    ("ruthrauff", "Ruthrauff", "Residential", ""),
    ("pulaski", "Pulaski", "Residential", ""),
    ("mulberry", "Mulberry", "Residential", ""),
    ("macadamia", "Macadamia", "Residential", ""),
    ("kendall", "Kendall", "Residential", ""),
    ("ironwood", "Ironwood", "Residential", ""),
    ("green", "Green", "Residential", ""),
    ("coventry", "Coventry", "Residential", ""),
    ("bradford", "Bradford", "Residential", ""),
    ("bom", "BOM", "Commercial & Hospitality", ""),
    ("bronze-owl", "The Bronze Owl", "Commercial & Hospitality", ""),
    ("ess-a-bagel", "Ess-a-Bagel", "Commercial & Hospitality", ""),
    ("lets-meat-bbq", "Let's Meat BBQ", "Commercial & Hospitality", ""),
    ("metro-marche", "Metro Marché", "Commercial & Hospitality", ""),
    ("mulberry-vine", "Mulberry & Vine", "Commercial & Hospitality", ""),
    ("murrays-cheese", "Murray's Cheese", "Commercial & Hospitality", ""),
    ("oiji", "Oiji", "Commercial & Hospitality", ""),
    ("oiji-mi-nyc", "Oiji Mi NYC", "Commercial & Hospitality", "New York, NY"),
    ("ongi-broadway", "ONGI Broadway", "Commercial & Hospitality", ""),
    ("sea-lab", "Sea Lab", "Commercial & Hospitality", ""),
    ("sushiritto", "Sushiritto", "Commercial & Hospitality", ""),
    ("sushiritto-nyc", "Sushiritto NYC", "Commercial & Hospitality", "New York, NY"),
    ("arabica", "Arabica", "Commercial & Hospitality", ""),
    ("dr-smood", "Dr Smood", "Commercial & Hospitality", ""),
    ("oath-pizza", "Oath Pizza", "Commercial & Hospitality", ""),
    ("salad-box", "Salad Box", "Commercial & Hospitality", ""),
    ("jungsik", "Jungsik", "Commercial & Hospitality", ""),
    ("veggie-grill", "Veggie Grill", "Commercial & Hospitality", ""),
]

# The earlier written case studies described rooms invented before any real
# photography existed; with the actual photos on the pages they read as false,
# so every project is now gallery-led and factual.
RICH_COPY = {}
FLAGSHIPS = ["bronze-owl", "oiji-mi-nyc", "ongi-broadway", "murrays-cheese"]

_cur_path = ROOT / "tools" / "photo-curation.json"
CURATION = json.loads(_cur_path.read_text()) if _cur_path.exists() else {}
REAL_BA = CURATION.get("ba", {})


def registry_gallery(slug):
    """Ingested photo slugs for a project: the curated hero first, hidden
    images (workers in frame, mid-demolition shots) excluded."""
    import re as _re
    pat = _re.compile(_re.escape(slug) + r"-(\d{2})$")
    hits = [(int(m.group(1)), k) for k in REGISTRY if (m := pat.match(k))]
    ordered = [k for _, k in sorted(hits) if not REGISTRY[k].get("hidden")]
    hero = next((k for k in ordered if REGISTRY[k].get("hero")), None)
    if hero:
        ordered.remove(hero)
        ordered.insert(0, hero)
    return ordered


def load_projects():
    """One record per project with photos; static fallback until ingest runs."""
    records, have_photos = [], False
    for slug, name, category, location in CATALOG:
        gallery = registry_gallery(slug)
        rich = RICH_COPY.get(slug, {})
        if not gallery:
            # No real photos yet: only the four flagships (manifest art) exist.
            if rich:
                records.append(rich)
            continue
        have_photos = True
        kind = ("private residence" if category == "Residential"
                else "restaurant and hospitality space")
        loc_phrase = f" in {location}" if location else ""
        records.append({
            "slug": slug, "name": name, "type": category,
            "location": location or rich.get("location", ""),
            "year": rich.get("year", ""),
            "summary": rich.get("summary",
                f"A {kind}{loc_phrase} designed by RDI Luxury Interiors."),
            "title": rich.get("title",
                f"{name} | {category} Interior Design | RDI Luxury Interiors"),
            "description": rich.get("description",
                f"{name} — a {kind} designed by RDI Luxury Interiors, the "
                f"family-owned luxury interior design studio in Champaign, IL. "
                f"View the project gallery."),
            "hero": gallery[0], "gallery": gallery,
            "real_ba": REAL_BA.get(slug),
            "brief": rich.get("brief"), "approach": rich.get("approach"),
            "outcome": rich.get("outcome"),
        })
    return records, have_photos


PROJECTS, HAVE_PHOTOS = load_projects()


SERVICES = [
    ("Residential Design", "Whole homes and single rooms, from first drawings to the last cushion. "
     "We handle procurement, trades and installation so you live through it, not around it."),
    ("Commercial &amp; Hospitality", "Restaurants, bars and workplaces that trade better because "
     "the room works. Designed for real service, real cleaning and real wear."),
    ("Renovation Consulting", "Already have a builder? We plan the layout, light and finishes, "
     "then stay on hand through construction to keep the detail intact."),
    ("Custom Furniture", "When nothing fits, we draw it and have it made — casegoods, seating and "
     "millwork built by makers we have worked with for years."),
]


def project_card(p, depth):
    meta = " &middot; ".join(x for x in (e(p.get("location", "")), p.get("year", "")) if x)
    return f'''<a class="project-card reveal" href="{rel(depth, 'projects/' + p['slug'] + '.html')}">
      <span class="project-card__media">{picture(p['hero'], sizes="(min-width:60rem) 38rem, 100vw", width=1200, depth=depth)}</span>
      <span class="project-card__body">
        <span class="eyebrow">{p['type']}</span>
        <h3>{e(p['name'])}</h3>
        <span class="project-card__meta">{meta}</span>
      </span>
    </a>'''


def cta_band(depth, heading, body, label="Start Your Project"):
    return f'''<section class="section--tight" style="border-block:1px solid var(--rule)">
  <div class="wrap center stack reveal" style="max-width:40rem">
    <h2 style="font-size:var(--step-2)">{heading}</h2>
    <p class="muted">{body}</p>
    <div class="btn-row"><a class="btn btn--solid" href="{rel(depth, 'contact.html')}#enquire">{label}</a>
      <a class="btn" href="tel:{PHONE_E164}">{PHONE_DISPLAY}</a></div>
  </div>
</section>'''


# ------------------------------------------------------------------ home --
def build_home():
    services = "".join(f'''<article class="card reveal">
        <p class="card__num">{i+1:02d}</p><h3>{name}</h3><p>{copy}</p>
      </article>''' for i, (name, copy) in enumerate(SERVICES))
    by_slug = {p["slug"]: p for p in PROJECTS}
    featured = [by_slug[sl] for sl in FLAGSHIPS if sl in by_slug] or PROJECTS[:4]
    projects = "".join(project_card(p, 0) for p in featured)

    body = f'''<section class="hero">
  <div class="hero__media">{picture('bronze-owl-01', sizes="100vw", lazy=False, width=1600)}</div>
  <div class="wrap hero__inner">
    <p class="eyebrow reveal">Champaign, Illinois</p>
    <h1 class="reveal">Timeless Elegance,<em>Crafted for You.</em></h1>
    <p class="hero__sub reveal">A family-owned studio designing luxury interiors across Central
      Illinois &mdash; with the patience to get every detail right.</p>
    <div class="btn-row reveal">
      <a class="btn btn--solid" href="#enquire">Book a Consultation</a>
      <a class="btn" href="projects/index.html">View Our Work</a>
    </div>
  </div>
</section>

<section aria-labelledby="intro-heading">
  <div class="wrap split">
    <div class="split__media reveal">{picture('richard-portrait', sizes="(min-width:60rem) 32rem, 100vw", width=1200)}</div>
    <div class="stack reveal">
      <p class="eyebrow">Our Philosophy</p>
      <h2 id="intro-heading">Intentional luxury, <em>never decoration for its own sake.</em></h2>
      <p class="lede">Richard founded RDI Luxury Interiors on a simple idea: a room should be
        designed around how you actually live in it.</p>
      <p class="muted">We are a family business in Champaign, and we work the way a family business
        should &mdash; one project at a time, with the principal designer in the room. Every material
        is chosen for a reason, every proportion is drawn before anything is ordered, and nothing
        is specified because it happens to be fashionable this year.</p>
      <div class="btn-row"><a class="btn" href="about.html">Meet Richard</a></div>
    </div>
  </div>
</section>

<section class="section--alt" aria-labelledby="services-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:40rem">
      <p class="eyebrow">What We Do</p>
      <h2 id="services-heading">Four ways we work</h2>
    </div>
    <div class="grid grid--4" style="margin-top:clamp(2rem,5vw,3.5rem)">{services}</div>
  </div>
</section>

<section aria-labelledby="ba-heading">
  <div class="wrap">
    <div class="center stack reveal" style="max-width:40rem">
      <p class="eyebrow">Before &amp; After</p>
      <h2 id="ba-heading">Drag to see the difference</h2>
      <p class="muted">The same room, before we started and after we finished &mdash; both
        photographs from one of our renovation projects. Drag the gold handle, or use the
        arrow keys.</p>
    </div>
    <div class="reveal" style="margin-top:clamp(2rem,5vw,3.5rem)">
      {real_before_after(REAL_BA[CURATION.get("homepage_ba", "ironwood")], 0)}
    </div>
  </div>
</section>

<section class="section--alt" aria-labelledby="work-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:40rem">
      <p class="eyebrow">Selected Work</p>
      <h2 id="work-heading">Recent projects</h2>
    </div>
    <div class="grid grid--2" style="margin-top:clamp(2rem,5vw,3.5rem)">{projects}</div>
    <div class="center btn-row reveal" style="margin-top:clamp(2rem,5vw,3rem)">
      <a class="btn" href="projects/index.html">All Projects</a>
    </div>
  </div>
</section>

<section aria-labelledby="video-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:42rem">
      <p class="eyebrow">Client Stories</p>
      <h2 id="video-heading">Hear it from them, not from us</h2>
      <p class="muted">Five clients sat down on camera to talk about what it is actually like to
        work with Richard.</p>
    </div>
    <div style="margin-top:clamp(2rem,5vw,3.5rem)">{video_grid(0)}</div>
    <div class="center btn-row reveal" style="margin-top:clamp(2rem,5vw,3rem)">
      <a class="btn" href="testimonials.html">All Client Stories</a>
    </div>
  </div>
</section>

{quotes_section(0, alt=True)}
{reviews_section(0, alt=False)}
{service_map(0, alt=True)}
{lead_form(0, heading="Let us design something lasting", alt=False)}

<div class="modal" id="welcome-modal" role="dialog" aria-modal="true"
     aria-labelledby="welcome-title" aria-hidden="true" data-open="false" inert>
  <div class="modal__dialog">
    <button class="modal__close" type="button" data-close aria-label="Close welcome video">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">
        <path d="M18 6 6 18M6 6l12 12"/></svg>
    </button>
    <video class="modal__video" controls playsinline preload="none"
           poster="assets/images/hero-detail-brass.jpg">
      <source src="assets/videos/welcome.mp4" type="video/mp4">
      Your browser does not support embedded video.
    </video>
    <div class="modal__body">
      <p class="eyebrow">A Personal Welcome</p>
      <h2 id="welcome-title">Hello, I&rsquo;m Richard.</h2>
      <p class="muted">Thank you for visiting our family&rsquo;s studio. Take a moment to hear how
        we work &mdash; then have a look around.</p>
      <button class="modal__skip" type="button" data-autofocus data-close>Skip &amp; explore</button>
    </div>
  </div>
</div>

{VIDEO_LIGHTBOX}'''

    if not WELCOME_MODAL_ENABLED:
        # Strip the modal markup; its trigger logic in video.js is guarded by
        # the element's existence, so nothing auto-opens and nothing errors.
        import re as _re
        body = _re.sub(
            r'<div class="modal" id="welcome-modal".*?</div>\s*</div>\s*</div>\n',
            '', body, flags=_re.S)
        assert 'welcome-modal' not in body, "welcome modal strip failed"

    return page(
        path="index.html", current="index.html", depth=0, body=body,
        title="Luxury Interior Design Champaign IL | RDI Luxury Interiors",
        description=("Family-owned luxury interior design in Champaign, IL. Residential, commercial "
                     "and hospitality interiors across Central Illinois. Timeless elegance, crafted "
                     "for you. Call (217) 512-0502."),
        scripts=("video.js", "before-after.js", "form.js"),
        lcp_image="bronze-owl-01",
        trail=[("Home", "")],
    )


# ----------------------------------------------------------------- about --
def build_about():
    process = [
        ("Conversation", "We start by listening. How you use the room, what you own already, what "
         "you have always disliked about it. No mood boards yet."),
        ("Concept", "Plans, elevations and a material palette you can hold. You see the room "
         "before a single thing is ordered."),
        ("Craft", "We manage procurement, trades and lead times. Custom pieces go to makers we "
         "have worked with for years."),
        ("Completion", "We install, style and walk the room with you. Then we stay reachable &mdash; "
         "a family business does not disappear after handover."),
    ]
    steps = "".join(f'''<article class="card reveal">
        <p class="card__num">{i+1:02d}</p><h3>{n}</h3><p>{c}</p></article>'''
        for i, (n, c) in enumerate(process))

    body = f'''<section class="hero hero--page">
  <div class="wrap hero__inner stack">
    <p class="eyebrow reveal">About the Studio</p>
    <h1 class="reveal">A family business,<br><em>designing for families.</em></h1>
    <p class="lede muted reveal">RDI Luxury Interiors has been shaping homes and hospitality
      spaces across Central Illinois from our studio in Champaign.</p>
  </div>
</section>

<section aria-labelledby="richard-heading">
  <div class="wrap split split--media-right">
    <div class="split__media reveal">{picture('richard-portrait', sizes="(min-width:60rem) 32rem, 100vw", width=1200)}</div>
    <div class="stack reveal">
      <p class="eyebrow">The Founder</p>
      <h2 id="richard-heading">Richard</h2>
      <p class="lede">&ldquo;I would rather draw a room three times than install one that is nearly
        right.&rdquo;</p>
      <p class="muted">Richard leads every project personally. That is the whole proposition: you
        are not handed to a junior after the pitch. He is in the first conversation, on site during
        construction, and in the room on install day.</p>
      <p class="muted">The approach he calls <em>intentional luxury</em> means nothing is in the
        room by accident. Not the height of a rail, not the direction a chair faces, not the
        temperature of a lamp. Luxury, in this studio, is the accumulation of decisions somebody
        took the time to make properly.</p>
      <div class="btn-row"><a class="btn" href="contact.html#enquire">Work With Richard</a></div>
    </div>
  </div>
</section>

<section class="section--alt" aria-labelledby="process-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:40rem">
      <p class="eyebrow">How We Work</p>
      <h2 id="process-heading">Four steps, no surprises</h2>
      <p class="muted">Clients tell us the communication is the part they remember. This is why.</p>
    </div>
    <div class="grid grid--4" style="margin-top:clamp(2rem,5vw,3.5rem)">{steps}</div>
  </div>
</section>

<section aria-labelledby="studio-heading">
  <div class="wrap split">
    <div class="split__media reveal">{picture('studio-champaign', sizes="(min-width:60rem) 32rem, 100vw", width=1200)}</div>
    <div class="stack reveal">
      <p class="eyebrow">The Studio</p>
      <h2 id="studio-heading">Champaign, by appointment</h2>
      <p class="muted">Our studio holds the material library &mdash; stone, timber, textiles and
        finishes you can put your hands on. Most clients visit once early in the process and find
        it changes how they choose.</p>
      <p class="muted">We design throughout Champaign, Bloomington, Decatur, Mattoon, Danville and
        Kankakee, and regularly travel further for the right project.</p>
      <div class="btn-row"><a class="btn" href="contact.html#enquire">Arrange a Visit</a></div>
    </div>
  </div>
</section>

{quotes_section(0, alt=True)}
{service_map(0, alt=False)}
{lead_form(0, heading="Tell us about your home", alt=True)}'''

    return page(
        path="about.html", current="about.html", depth=0, body=body,
        title="About Richard | Luxury Interior Designer Champaign IL | RDI",
        description=("Meet Richard, founder of RDI Luxury Interiors — a family-owned interior "
                     "design studio in Champaign, IL. Our process, our philosophy of intentional "
                     "luxury, and the Central Illinois areas we serve."),
        scripts=("form.js",),
        trail=[("Home", ""), ("About", "about.html")],
    )


# -------------------------------------------------------------- projects --
def build_projects_index():
    res = [p for p in PROJECTS if p["type"] == "Residential"]
    com = [p for p in PROJECTS if p["type"] != "Residential"]

    def block(title, plist, blurb):
        if not plist:
            return ""
        cards = "".join(project_card(p, 1) for p in plist)
        hid = title.lower().split()[0]
        return f"""<section class="section--alt" aria-labelledby="{hid}-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:42rem">
      <p class="eyebrow">{title}</p>
      <h2 id="{hid}-heading">{blurb}</h2>
    </div>
    <div class="grid grid--2" style="margin-top:clamp(2rem,5vw,3.5rem)">{cards}</div>
  </div>
</section>"""

    grouped = (
        block("Commercial &amp; Hospitality", com,
              "Restaurants, bars and retail") +
        block("Residential", res, "Private residences"))
    cards = "".join(project_card(p, 1) for p in PROJECTS)
    schema = [{
        "@type": "CollectionPage",
        "name": "Projects",
        "hasPart": [{"@type": "CreativeWork", "name": p["name"],
                     "url": f"{SITE}/projects/{p['slug']}.html"} for p in PROJECTS],
    }]

    body = f'''<section class="hero hero--page">
  <div class="wrap hero__inner stack">
    <p class="eyebrow reveal">Selected Work</p>
    <h1 class="reveal">Projects</h1>
    <p class="lede muted reveal">Restaurants, bars and homes across Central Illinois. Each one
      drawn from scratch for the people who use it.</p>
  </div>
</section>

{grouped}

{cta_band(1, "Could your space be next?",
          "Tell us what you are working with and we will tell you honestly what it could become.")}
{quotes_section(1, alt=False)}
{lead_form(1, heading="Start a project", alt=True)}'''

    return page(
        path="projects/index.html", current="projects/index.html", depth=1, body=body,
        title="Interior Design Projects | Champaign & Central Illinois | RDI",
        description=("Commercial and residential interior design projects by RDI Luxury Interiors "
                     "— Sushiritto, The Bronze Owl, Veggie Grill and ONGI Broadway across "
                     "Champaign and Central Illinois."),
        scripts=("form.js",), extra_schema=schema,
        trail=[("Home", ""), ("Projects", "projects/index.html")],
    )


def build_project(p):
    meta_bits = " &middot; ".join(x for x in (e(p.get("location", "")), p.get("year", "")) if x)
    meta_line = (f'<p class="project-card__meta reveal">{meta_bits}</p>' if meta_bits else "")

    approach = "".join(f'''<article class="card reveal">
        <p class="card__num">{i+1:02d}</p><h3>{n}</h3><p>{c}</p></article>'''
        for i, (n, c) in enumerate(p.get("approach") or []))

    brief_section = f'''<section aria-labelledby="brief-heading">
  <div class="wrap stack reveal" style="max-width:46rem">
    <p class="eyebrow">The Brief</p>
    <h2 id="brief-heading">What they came to us with</h2>
    <p class="lede">{p['brief']}</p>
  </div>
</section>''' if p.get("brief") else ""

    approach_section = f'''<section class="section--alt" aria-labelledby="approach-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:40rem">
      <p class="eyebrow">Our Approach</p>
      <h2 id="approach-heading">How we solved it</h2>
    </div>
    <div class="grid grid--3" style="margin-top:clamp(2rem,5vw,3.5rem)">{approach}</div>
  </div>
</section>''' if approach else ""

    ba_section = f'''<section aria-labelledby="ba-heading">
  <div class="wrap">
    <div class="center stack reveal" style="max-width:40rem">
      <p class="eyebrow">Before &amp; After</p>
      <h2 id="ba-heading">{e(p['name'])}, transformed</h2>
      <p class="muted">Both photographs are from this project. Drag the gold handle to compare.</p>
    </div>
    <div class="reveal" style="margin-top:clamp(2rem,5vw,3rem)">
      {real_before_after(p['real_ba'], 1)}
    </div>
  </div>
</section>''' if p.get("real_ba") else ""

    outcome_section = f'''<section aria-labelledby="outcome-heading">
  <div class="wrap center stack reveal" style="max-width:42rem">
    <p class="eyebrow">The Outcome</p>
    <h2 id="outcome-heading">Where it landed</h2>
    <p class="lede">{p['outcome']}</p>
  </div>
</section>''' if p.get("outcome") else ""

    def caption(sl):
        if sl in IMG:
            return f"{e(IMG[sl]['title'])} &mdash; {e(p['name'])}"
        n = sl.rsplit("-", 1)[-1]
        return f"{e(p['name'])} &mdash; view {int(n) if n.isdigit() else n}"
    figs = "".join(f'''<figure>{picture(s, sizes="(min-width:60rem) 32rem, 100vw", width=1200, depth=1)}
      <figcaption>{caption(s)}</figcaption></figure>'''
        for s in p["gallery"])

    siblings = [o for o in PROJECTS if o["slug"] != p["slug"] and o["type"] == p["type"]]
    others = "".join(project_card(o, 1) for o in (siblings or PROJECTS)[:3])

    schema = [{
        "@type": "CreativeWork",
        "name": p["name"],
        "about": p["type"],
        **({"dateCreated": p["year"]} if p.get("year") else {}),
        "creator": {"@id": f"{SITE}/#business"},
        "locationCreated": {"@type": "Place", "name": p["location"]},
        "description": p["summary"],
        "image": [f"{SITE}/assets/images/{s}.jpg" for s in p["gallery"]],
    }, {
        "@type": "Service",
        "name": p["type"],
        "serviceType": p["type"],
        "provider": {"@id": f"{SITE}/#business"},
        "areaServed": [{"@type": "City", "name": c} for c in CITIES],
    }]

    body = f'''<section class="hero">
  <div class="hero__media">{picture(p['hero'], sizes="100vw", lazy=False, width=1600, depth=1)}</div>
  <div class="wrap hero__inner stack">
    <p class="eyebrow reveal">{p['type']}</p>
    <h1 class="reveal">{e(p['name'])}</h1>
    <p class="hero__sub reveal">{p['summary']}</p>
    {meta_line}
  </div>
</section>

{brief_section}

{approach_section}

{ba_section}

<section class="section--alt" aria-labelledby="gallery-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:40rem">
      <p class="eyebrow">Gallery</p>
      <h2 id="gallery-heading">Inside {e(p['name'])}</h2>
    </div>
    <div class="gallery gallery--feature reveal" style="margin-top:clamp(2rem,5vw,3.5rem)">{figs}</div>
  </div>
</section>

{outcome_section}

{cta_band(1, f"Planning something like {e(p['name'])}?",
          ("We take on a limited number of projects each year so every one gets "
           "the principal designer. Tell us your timeline."))}

<section class="section--alt" aria-labelledby="more-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:40rem">
      <p class="eyebrow">More Work</p>
      <h2 id="more-heading">Other projects</h2>
    </div>
    <div class="grid grid--3" style="margin-top:clamp(2rem,5vw,3.5rem)">{others}</div>
  </div>
</section>

{lead_form(1, heading=f"Enquire about a project like {e(p['name'])}", alt=False)}'''

    return page(
        path=f"projects/{p['slug']}.html", current="projects/index.html", depth=1, body=body,
        title=p["title"], description=p["description"], og_type="article",
        og_image=f"assets/images/{p['hero']}.jpg",
        scripts=(("before-after.js", "form.js") if p.get("real_ba") else ("form.js",)),
        extra_schema=schema,
        lcp_image=p["hero"],
        trail=[("Home", ""), ("Projects", "projects/index.html"),
               (p["name"], f"projects/{p['slug']}.html")],
    )


# -------------------------------------------------------- testimonials ----
def build_testimonials():
    schema = [{
        "@type": "VideoObject",
        "name": f"{v['name']} on working with RDI Luxury Interiors",
        "description": f"{v['name']} of {v['place']} describes working with Richard at RDI "
                       f"Luxury Interiors. {v['blurb']}",
        "thumbnailUrl": f"{SITE}/assets/videos/interviews/{v['slug']}-poster.jpg",
        "contentUrl": f"{SITE}/assets/videos/interviews/{v['slug']}.mp4",
        "uploadDate": "2026-01-15",
        "publisher": {"@id": f"{SITE}/#business"},
    } for v in INTERVIEWS]

    body = f'''<section class="hero hero--page">
  <div class="wrap hero__inner stack">
    <p class="eyebrow reveal">Client Stories</p>
    <h1 class="reveal">Testimonials</h1>
    <p class="lede muted reveal">Five clients, on camera, with nothing scripted. This is the most
      honest thing on our website.</p>
  </div>
</section>

<section class="section--alt" aria-labelledby="films-heading">
  <div class="wrap--wide">
    <div class="center stack reveal" style="max-width:42rem">
      <p class="eyebrow">Filmed Interviews</p>
      <h2 id="films-heading">In their own words</h2>
      <p class="muted">Choose a story to watch. Videos load only when you press play.</p>
    </div>
    <div style="margin-top:clamp(2rem,5vw,3.5rem)">{video_grid(0)}</div>
  </div>
</section>

{quotes_section(0, alt=False)}
{reviews_section(0, alt=True)}
{cta_band(0, "Ready to start your own?",
          "Every project on this page began with one conversation.")}
{lead_form(0, heading="Become our next story", alt=False)}

{VIDEO_LIGHTBOX}'''

    return page(
        path="testimonials.html", current="testimonials.html", depth=0, body=body,
        title="Client Testimonials & Reviews | RDI Luxury Interiors Champaign IL",
        description=("Watch five RDI Luxury Interiors clients from Champaign, Congerville, Gridley "
                     "and across Central Illinois describe working with Richard. Rated 5.0 on "
                     "Google."),
        scripts=("video.js", "form.js"), extra_schema=schema,
        trail=[("Home", ""), ("Testimonials", "testimonials.html")],
    )


# ------------------------------------------------------------- contact ----
def build_contact():
    schema = [{
        "@type": "ContactPage",
        "name": "Contact RDI Luxury Interiors",
        "mainEntity": {"@id": f"{SITE}/#business"},
    }]

    body = f'''<section class="hero hero--page">
  <div class="wrap hero__inner stack">
    <p class="eyebrow reveal">Get in Touch</p>
    <h1 class="reveal">Let&rsquo;s begin</h1>
    <p class="lede muted reveal">Tell us about your space. Richard reads every enquiry and replies
      within one business day.</p>
  </div>
</section>

<section class="section--alt" aria-labelledby="details-heading">
  <div class="wrap split">
    <div class="stack reveal">
      <p class="eyebrow">The Studio</p>
      <h2 id="details-heading">Champaign, Illinois</h2>
      <p class="muted">Visits are by appointment so we can give you the whole hour. If you would
        rather talk first, call &mdash; you will reach the studio, not a call centre.</p>
      <ul class="contact-list">
        <li><span class="k">Telephone</span>
          <a class="v" href="tel:{PHONE_E164}">{PHONE_DISPLAY}</a></li>
        <li><span class="k">Email</span>
          <a class="v" href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li><span class="k">Studio hours</span>
          <span class="v">Monday&ndash;Friday, 9am&ndash;5pm CT</span></li>
        <li><span class="k">Serving</span>
          <span class="v">{', '.join(CITIES)}</span></li>
      </ul>
      <div class="socials">
        <a href="https://facebook.com/RDILuxuryInterior" rel="noopener noreferrer me" target="_blank" aria-label="RDI Luxury Interiors on Facebook">
          <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-8h2.7l.4-3h-3.1V8.1c0-.9.3-1.5 1.5-1.5H17V3.9c-.3 0-1.3-.1-2.4-.1-2.4 0-4.1 1.5-4.1 4.2V10H7.8v3h2.7v8z"/></svg></a>
        <a href="https://instagram.com/rdiluxuryinteriors" rel="noopener noreferrer me" target="_blank" aria-label="RDI Luxury Interiors on Instagram">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1.1" fill="currentColor" stroke="none"/></svg></a>
        <a href="https://tiktok.com/@rdi.luxury.interiors" rel="noopener noreferrer me" target="_blank" aria-label="RDI Luxury Interiors on TikTok">
          <svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.5 3c.3 2 1.5 3.4 3.5 3.6v2.6c-1.3.1-2.5-.3-3.6-1v5.6c0 4-2.8 6.4-6 6.2-2.8-.2-5-2.5-5-5.4 0-3.2 2.7-5.7 6-5.2v2.8c-1.7-.5-3.2.6-3.2 2.3 0 1.4 1.1 2.5 2.5 2.5 1.5 0 2.5-1.1 2.5-3V3z"/></svg></a>
      </div>
    </div>
    <div class="split__media reveal">{picture('studio-champaign', sizes="(min-width:60rem) 32rem, 100vw", width=1200)}</div>
  </div>
</section>

{lead_form(0, heading="Request your consultation", alt=False,
           intro="The more you tell us, the more useful our first conversation will be.")}
{service_map(0, alt=True)}
{quotes_section(0, alt=False)}'''

    return page(
        path="contact.html", current="contact.html", depth=0, body=body,
        title="Contact | Interior Designer Champaign IL | RDI Luxury Interiors",
        description=("Contact RDI Luxury Interiors in Champaign, IL. Call (217) 512-0502 or request "
                     "a consultation online. Serving Champaign, Bloomington, Decatur, Mattoon, "
                     "Danville and Kankakee."),
        scripts=("form.js",), extra_schema=schema,
        trail=[("Home", ""), ("Contact", "contact.html")],
    )


def build_404():
    body = f'''<section class="hero hero--page">
  <div class="wrap hero__inner stack">
    <p class="eyebrow">Error 404</p>
    <h1>This room doesn&rsquo;t exist</h1>
    <p class="lede muted">The page you were looking for has moved or was never here. Let us point
      you somewhere better.</p>
    <div class="btn-row center">
      <a class="btn btn--solid" href="/">Return Home</a>
      <a class="btn" href="/projects/index.html">View Projects</a>
    </div>
  </div>
</section>'''
    return page(path="404.html", current="", depth=0, body=body,
                title="Page Not Found | RDI Luxury Interiors",
                description="The page you requested could not be found.",
                trail=None)


# --------------------------------------------------------------- writer ---
def main():
    # Emit the production CSS/JS first: the HTML links the .min files.
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "tools" / "minify.py")], check=True)

    pages = {
        "index.html": build_home(),
        "about.html": build_about(),
        "projects/index.html": build_projects_index(),
        "testimonials.html": build_testimonials(),
        "contact.html": build_contact(),
        "404.html": build_404(),
    }
    for p in PROJECTS:
        pages[f"projects/{p['slug']}.html"] = build_project(p)

    for path, content in pages.items():
        out = ROOT / path
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(content, encoding="utf-8")
        print(f"  {path:34} {len(content):>7,} bytes")

    # ------------------------------------------------------------ sitemap --
    today = datetime.date.today().isoformat()
    urls = [("", "1.0", "monthly"), ("about.html", "0.8", "yearly"),
            ("projects/index.html", "0.9", "monthly"),
            ("testimonials.html", "0.8", "monthly"), ("contact.html", "0.9", "yearly")]
    urls += [(f"projects/{p['slug']}.html", "0.7", "yearly") for p in PROJECTS]
    entries = "\n".join(
        f"  <url>\n    <loc>{SITE}/{loc}</loc>\n    <lastmod>{today}</lastmod>\n"
        f"    <changefreq>{freq}</changefreq>\n    <priority>{pri}</priority>\n  </url>"
        for loc, pri, freq in urls)
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n</urlset>\n", encoding="utf-8")

    (ROOT / "robots.txt").write_text(
        "User-agent: *\nAllow: /\n\n"
        "# Nothing here is private; crawl freely.\n"
        f"Sitemap: {SITE}/sitemap.xml\n", encoding="utf-8")

    (ROOT / "site.webmanifest").write_text(json.dumps({
        "name": "RDI Luxury Interiors",
        "short_name": "RDI",
        "description": TAGLINE,
        "start_url": "/",
        "display": "standalone",
        "background_color": "#14110d",
        "theme_color": "#14110d",
        "icons": [
            {"src": "/assets/images/favicon.svg", "sizes": "any", "type": "image/svg+xml"},
            {"src": "/assets/images/apple-touch-icon.png", "sizes": "180x180", "type": "image/png"},
        ],
    }, indent=2) + "\n", encoding="utf-8")

    print(f"\n  sitemap.xml, robots.txt, site.webmanifest written")
    print(f"  {len(pages)} pages total")


if __name__ == "__main__":
    main()
