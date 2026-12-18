#!/usr/bin/env python3
"""Build the RDI Luxury Interiors site: every page is /{slug}/index.html.

There is no framework. This script stamps the shared header, footer, CTA band and
tracking include (partials/tracking.html) into every page so they stay in sync,
writes sitemap.xml / robots.txt / vercel.json, and minifies the one CSS and one
JS file.  Copy lives in tools/content.py; images are described in tools/images.json.

    python3 tools/build.py
"""
import datetime, html, json, pathlib, re, shutil, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import content as C  # noqa: E402

SITE = "https://rdiluxuryinteriors.com"
PHONE, PHONE_TEL, EMAIL = "(217) 512-0502", "+12175120502", "info@rdiluxuryinteriors.com"
GOOGLE = "https://maps.google.com/?cid=2635100921077040678"
# Where 4- and 5-star clients are sent from /review/: opens the Google "write a review" box.
GOOGLE_REVIEW = "https://g.page/r/CSYGGoxTwpEkEAE/review"
SOCIAL = {
    "Facebook": "https://www.facebook.com/RDILuxuryInterior/",
    "Instagram": "https://www.instagram.com/rdiluxuryinteriors",
    "TikTok": "https://www.tiktok.com/@rdi.luxury.interiors",
}
TODAY = datetime.date.today().isoformat()
IMAGES = json.loads((ROOT / "tools" / "images.json").read_text())
LIVE = json.loads((ROOT / "tools" / "live" / "live-pages.json").read_text())
TRACKING = (ROOT / "partials" / "tracking.html").read_text().strip()
PAGES = {}        # path -> dict(title, desc, h1, lastmod)
e = lambda s: html.escape(str(s), quote=True)


# ---------------------------------------------------------------- images ----
def img(key, sizes="(min-width: 1200px) 400px, (min-width: 700px) 50vw, 100vw",
        cls="", eager=False, alt=None, extra=""):
    m = IMAGES[key]
    ws = m["widths"]
    default = 800 if 800 in ws else ws[-1]
    srcset = ", ".join(f"/images/{key}-{w}.webp {w}w" for w in ws)
    load = 'fetchpriority="high" decoding="async"' if eager else 'loading="lazy" decoding="async"'
    return (f'<img src="/images/{key}-{default}.webp" srcset="{srcset}" sizes="{sizes}" '
            f'width="{m["width"]}" height="{m["height"]}" alt="{e(alt if alt is not None else m["alt"])}"'
            f'{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} {load}{extra}>')


def preload(key):
    m = IMAGES[key]
    srcset = ", ".join(f"/images/{key}-{w}.webp {w}w" for w in m["widths"])
    return (f'<link rel="preload" as="image" type="image/webp" fetchpriority="high" '
            f'imagesrcset="{srcset}" imagesizes="100vw">')


# ----------------------------------------------------------------- chrome ---
ICONS = {
    "Facebook": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M13.5 21v-8h2.7l.4-3h-3.1V8.1c0-.9.3-1.5 1.5-1.5H17V3.9c-.3 0-1.3-.1-2.4-.1-2.4 0-4.1 1.5-4.1 4.2V10H7.8v3h2.7v8z"/></svg>',
    "Instagram": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.3" cy="6.7" r="1" fill="currentColor"/></svg>',
    "TikTok": '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M16.5 3c.3 2 1.5 3.4 3.5 3.6v2.6c-1.3.1-2.5-.3-3.6-1v5.6c0 4-2.8 6.4-6 6.2-2.8-.2-5-2.5-5-5.4 0-3.2 2.7-5.7 6-5.2v2.8c-1.7-.5-3.2.6-3.2 2.3 0 1.4 1.1 2.5 2.5 2.5 1.5 0 2.5-1.1 2.5-3V3z"/></svg>',
}


def socials(cls="socials"):
    return f'<div class="{cls}">' + "".join(
        f'<a href="{u}" rel="noopener me" target="_blank" aria-label="RDI Luxury Interiors on {n}">{ICONS[n]}</a>'
        for n, u in SOCIAL.items()) + "</div>"


def header(path):
    def cur(p):
        return ' aria-current="page"' if p == path else ""
    svc = "".join(f'<li><a href="/{s["slug"]}/"{cur("/"+s["slug"]+"/")}>{e(s["name"])}</a></li>' for s in C.SERVICES)
    loc = "".join(f'<li><a href="/{l["slug"]}/"{cur("/"+l["slug"]+"/")}>{e(l["city"])}</a></li>' for l in C.LOCATIONS)
    return f'''<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap hdr">
    <a class="brand" href="/" aria-label="RDI Luxury Interiors home">
      <img src="/images/logo-mark.png" srcset="/images/logo-mark.png 96w, /images/logo-mark-2x.png 192w" sizes="56px" width="96" height="96" alt="RDI Luxury Interiors logo">
      <span>RDI Luxury Interiors<small>Champaign, IL</small></span>
    </a>
    <nav class="nav" id="nav" aria-label="Main">
      <ul>
        <li class="has-dd"><button class="dd" type="button" aria-expanded="false" aria-controls="dd-svc">Services</button>
          <ul class="dd-menu" id="dd-svc">{svc}</ul></li>
        <li class="has-dd"><button class="dd" type="button" aria-expanded="false" aria-controls="dd-loc">Areas we serve</button>
          <ul class="dd-menu" id="dd-loc">{loc}</ul></li>
        <li><a href="/projects/"{cur("/projects/")}>Projects</a></li>
        <li><a href="/about/"{cur("/about/")}>About</a></li>
        <li><a href="/testimonials/"{cur("/testimonials/")}>Testimonials</a></li>
        <li><a href="/contact/"{cur("/contact/")}>Contact</a></li>
      </ul>
    </nav>
    <div class="hdr-cta">
      <a class="hdr-phone" href="tel:{PHONE_TEL}">{PHONE}</a>
      <a class="btn" href="#estimate">Free Estimate</a>
      <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav" aria-label="Menu"><span></span><span></span><span></span></button>
    </div>
  </div>
</header>'''


def footer():
    svc = "".join(f'<li><a href="/{s["slug"]}/">{e(s["name"])}</a></li>' for s in C.SERVICES)
    loc = "".join(f'<li><a href="/{l["slug"]}/">Home remodeling in {e(l["city"])}</a></li>' for l in C.LOCATIONS)
    return f'''<footer class="site-footer">
  <div class="wrap">
    <div class="ft-grid">
      <div>
        <h2>RDI Luxury Interiors</h2>
        <p>Family-owned remodeling and interiors for homes and restaurants in Champaign and Central Illinois.</p>
        <ul>
          <li><a href="tel:{PHONE_TEL}">{PHONE}</a></li>
          <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
          <li>Champaign, IL</li>
          <li><a href="{GOOGLE}" rel="noopener" target="_blank">5.0 on Google — read the reviews</a></li>
        </ul>
        {socials()}
      </div>
      <div><h2>Services</h2><ul>{svc}</ul></div>
      <div><h2>Areas we serve</h2><ul>{loc}</ul></div>
      <div><h2>Company</h2><ul>
        <li><a href="/projects/">Projects</a></li>
        <li><a href="/projects/projects-residential/">Residential Works</a></li>
        <li><a href="/projects/projects-commercial/">Commercial Works</a></li>
        <li><a href="/about/">About</a></li>
        <li><a href="/testimonials/">Testimonials</a></li>
        <li><a href="/contact/">Contact</a></li>
      </ul></div>
    </div>
    <div class="ft-bar"><span>© {datetime.date.today().year} RDI Luxury Interiors · {PHONE} · {EMAIL} · Champaign, IL · <a href="/privacy-policy/">Privacy Policy</a> · <a href="/sms-terms/">SMS Terms &amp; Conditions</a></span>
      <span>Serving {", ".join(l["city"] for l in C.LOCATIONS)}</span></div>
  </div>
</footer>
{socials("socials float-social")}
<nav class="mobile-bar" aria-label="Quick contact"><a href="tel:{PHONE_TEL}">Call</a><a href="#estimate">Free Estimate</a></nav>'''


# ------------------------------------------------------------------ forms ---
CITY_OPTS = [l["city"] for l in C.LOCATIONS] + ["Other"]
SMS_TXN = ("I agree to receive automated transactional and customer care text messages (such as appointment "
           "reminders and project updates) from RDI Luxury Interiors LLC at the phone number provided. Message "
           "frequency varies. Message and data rates may apply. Text HELP for help or STOP to cancel.")
SMS_MKT = ("I agree to receive automated marketing and promotional text messages from RDI Luxury Interiors LLC "
           "at the phone number provided. Message frequency varies. Message and data rates may apply. "
           "Text HELP for help or STOP to cancel.")
FORM_LEGAL = ('<p class="form-legal">By submitting this form, you agree to our <a href="/privacy-policy/">Privacy Policy</a> '
              'and <a href="/sms-terms/">SMS Terms &amp; Conditions</a>. Providing your phone number and SMS consent is '
              'optional and not a condition of purchase.</p>')


def consent_boxes(p):
    """Two separate, optional, unchecked-by-default SMS opt-ins (A2P 10DLC)."""
    return (f'<div class="consents">'
            f'<label class="consent" for="{p}-sms_consent"><input id="{p}-sms_consent" type="checkbox" name="sms_consent" value="yes"> <span>{SMS_TXN}</span></label>'
            f'<label class="consent" for="{p}-sms_marketing_consent"><input id="{p}-sms_marketing_consent" type="checkbox" name="sms_marketing_consent" value="yes"> <span>{SMS_MKT}</span></label>'
            f'</div>')


def options(items, ph):
    return f'<option value="">{ph}</option>' + "".join(f'<option>{e(i)}</option>' for i in items)


def field(fid, label, control, req=True):
    star = ' <span aria-hidden="true">*</span>' if req else ""
    return (f'<div class="field"><label for="{fid}">{label}{star}</label>{control}'
            f'<span class="err" id="{fid}-err" aria-live="polite"></span></div>')


def full_form(p="f"):
    def inp(n, t, ac, req=True, extra=""):
        r = " required" if req else ""
        return f'<input id="{p}-{n}" name="{n}" type="{t}" autocomplete="{ac}"{r} aria-describedby="{p}-{n}-err"{extra}>'
    return f'''<!-- GHL FORM EMBED: Free Estimate (full) — replace this <form> with the GHL embed code, or keep it (it posts to the GHL inbound webhook) -->
<form class="form" data-lead="free-estimate" novalidate>
  <div class="row">{field(f"{p}-first_name","First name",inp("first_name","text","given-name"))}{field(f"{p}-last_name","Last name",inp("last_name","text","family-name"))}</div>
  <div class="row">{field(f"{p}-phone","Phone",inp("phone","tel","tel",extra=' inputmode="tel"'))}{field(f"{p}-email","Email",inp("email","email","email",req=False),req=False)}</div>
  <div class="row">{field(f"{p}-project_type","Project type",f'<select id="{p}-project_type" name="project_type" required aria-describedby="{p}-project_type-err">{options(C.PROJECT_TYPES,"Choose one")}</select>')}{field(f"{p}-service_city","City",f'<select id="{p}-service_city" name="service_city" required aria-describedby="{p}-service_city-err">{options(CITY_OPTS,"Choose one")}</select>')}</div>
  {field(f"{p}-project_timeline","Timeline",f'<select id="{p}-project_timeline" name="project_timeline">{options(C.TIMELINES,"Choose one")}</select>',req=False)}
  {field(f"{p}-message","Project details",f'<textarea id="{p}-message" name="message" rows="4" placeholder="What needs doing? Rooms, damage, timing, anything that helps."></textarea>',req=False)}
  {consent_boxes(p)}
  <div class="hp" aria-hidden="true"><label for="{p}-website">Website</label><input id="{p}-website" name="website" tabindex="-1" autocomplete="off"></div>
  <div><button class="btn" type="submit">Get my free estimate</button></div>
  {FORM_LEGAL}
  <div class="status" aria-live="polite"></div>
</form>'''


def hero_form():
    p = "h"
    return f'''<div class="hero-form">
  <h2>Free estimate</h2><p>Four quick fields. Richard calls you back, usually the same day.</p>
  <!-- GHL FORM EMBED: Hero quick estimate — replace this <form> with the GHL embed code, or keep it (it posts to the GHL inbound webhook) -->
  <form class="form" data-lead="hero-quick" novalidate>
    {field(f"{p}-first_name","Name",f'<input id="{p}-first_name" name="first_name" type="text" autocomplete="name" required aria-describedby="{p}-first_name-err">')}
    {field(f"{p}-phone","Phone",f'<input id="{p}-phone" name="phone" type="tel" inputmode="tel" autocomplete="tel" required aria-describedby="{p}-phone-err">')}
    {field(f"{p}-project_type","Project type",f'<select id="{p}-project_type" name="project_type" required aria-describedby="{p}-project_type-err">{options(C.PROJECT_TYPES,"Choose one")}</select>')}
    {field(f"{p}-service_city","City",f'<select id="{p}-service_city" name="service_city" required aria-describedby="{p}-service_city-err">{options(CITY_OPTS,"Choose one")}</select>')}
    {consent_boxes(p)}
    <div class="hp" aria-hidden="true"><label for="{p}-website">Website</label><input id="{p}-website" name="website" tabindex="-1" autocomplete="off"></div>
    <button class="btn" type="submit">Schedule a free consultation</button>
    {FORM_LEGAL}
    <div class="status" aria-live="polite"></div>
  </form>
</div>'''


def cta_band(heading=None, sub=None):
    heading = heading or "Tell us about your project"
    sub = sub or ("Call, text, or send the form. Richard calls back quickly, comes out to look at "
                  "the space, and gives you a quote while he's there.")
    return f'''<section class="band band--dark cta-band" id="estimate" aria-labelledby="cta-h">
  <div class="wrap split">
    <div class="fade">
      <p class="eyebrow">Free estimate</p>
      <h2 id="cta-h">{heading}</h2>
      <p class="lead">{sub}</p>
      <ul class="nap">
        <li><a href="tel:{PHONE_TEL}">{PHONE}</a></li>
        <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
        <li>Champaign, IL · Serving {", ".join(l["city"] for l in C.LOCATIONS[1:])}</li>
      </ul>
    </div>
    <div class="cta-panel fade">{full_form()}</div>
  </div>
</section>'''


# ----------------------------------------------------------------- schema ---
def business():
    return {
        "@type": "HomeAndConstructionBusiness", "@id": f"{SITE}/#business",
        "name": "RDI Luxury Interiors", "url": f"{SITE}/",
        "telephone": "+1-217-512-0502", "email": EMAIL,
        "image": f"{SITE}/images/og-default.jpg", "logo": f"{SITE}/images/icon-512.png",
        "address": {"@type": "PostalAddress", "addressLocality": "Champaign",
                    "addressRegion": "IL", "addressCountry": "US"},
        "areaServed": [{"@type": "City", "name": f"{l['city']}, IL"} for l in C.LOCATIONS],
        "founder": {"@type": "Person", "name": "Richard Macedo"},
        "sameAs": list(SOCIAL.values()) + [GOOGLE],
    }


def crumbs_schema(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + p}
        for i, (n, p) in enumerate(trail)]}


def faq_schema(faqs):
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}}
        for q, a in faqs]}


def crumbs_html(trail):
    items = "".join(
        f'<li><a href="{p}">{e(n)}</a></li>' if i < len(trail) - 1 else f'<li aria-current="page">{e(n)}</li>'
        for i, (n, p) in enumerate(trail))
    return f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{items}</ol></nav>'


# ------------------------------------------------------------------- page ---
def page(path, title, desc, h1, body, trail=None, schema=(), og_image="og-default.jpg",
         lcp=None, cta=True, cta_heading=None, robots="index, follow, max-image-preview:large"):
    assert 150 <= len(desc) <= 160, f"{path}: description is {len(desc)} chars"
    canonical = SITE + path
    graph = [business()]
    if trail:
        graph.append(crumbs_schema(trail))
    graph.extend(schema)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)
    og = f"{SITE}/images/{og_image}"
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="RDI Luxury Interiors">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{og}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#111111">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="icon" href="/images/favicon-48.png" type="image/png">
<link rel="apple-touch-icon" href="/images/apple-touch-icon.png">
<link rel="preload" href="/assets/fonts/poppins-600-latin.woff2" as="font" type="font/woff2" crossorigin>
{preload(lcp) if lcp else ""}
<link rel="stylesheet" href="/assets/css/site.css?v={ASSET_V["css"]}">
{TRACKING}
<script type="application/ld+json">
{ld}
</script>
</head>
<body>
{header(path)}
<main id="main">
{body}
{cta_band(cta_heading) if cta else ""}
</main>
{footer()}
<script src="/assets/js/site.js?v={ASSET_V["js"]}" defer></script>
</body>
</html>
'''
    out = ROOT / ("404.html" if path == "/404/" else path.strip("/") + "/index.html" if path != "/" else "index.html")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(clean_output(version_media(doc)), encoding="utf-8")
    if path != "/404/":
        PAGES[path] = {"title": title, "desc": desc, "h1": h1, "lastmod": TODAY}
    return out


def hero_inner(h1, lead, key, trail, buttons=True, extra=""):
    btns = (f'<div class="btn-row"><a class="btn" href="#estimate">Schedule a free consultation</a>'
            f'<a class="btn btn--outline" href="tel:{PHONE_TEL}">Call {PHONE}</a></div>') if buttons else ""
    return f'''<section class="hero hero--inner">
  <div class="hero-media">{img(key, sizes="100vw", cls="is-on", eager=True)}</div>
  <div class="wrap">
    {crumbs_html(trail) if trail else ""}
    <h1>{e(h1)}</h1>
    {f'<p class="lead">{lead}</p>' if lead else ""}
    {btns}{extra}
  </div>
</section>'''


# ------------------------------------------------------------- components ---
STARS = '<span class="stars" role="img" aria-label="5 out of 5 stars">★★★★★</span>'
BLANK = "data:image/gif;base64,R0lGODlhAQABAAAAACw="


def review_card(rid, cls="review fade", anchor=False):
    r = C.REVIEWS[rid]
    paras = "".join(f"<p>{e(p)}</p>" for p in r["text"].split("\n\n"))
    aid = f' id="review-{rid}"' if anchor else ""
    return f'''<article class="{cls}"{aid} data-cat="{r["cat"]}">
  {STARS}
  <blockquote>{paras}</blockquote>
  <footer><cite>{e(r["name"])}</cite><span class="src">Google review · {e(r["project"])}</span></footer>
</article>'''


def reviews_grid(ids, gid=None, anchor=False):
    return (f'<div class="grid cols-3"{f" id={chr(34)}{gid}{chr(34)}" if gid else ""}>'
            + "".join(review_card(i, anchor=anchor) for i in ids) + "</div>")


def excerpt(text, limit=230):
    """Cut a verbatim review at a word boundary. Never rewrites the words."""
    if len(text) <= limit:
        return text, False
    cut = text[:limit].rsplit(" ", 1)[0].rstrip(",;:—–- ")
    return cut, True


def review_teaser(rid):
    r = C.REVIEWS[rid]
    text, cut = excerpt(r["text"])
    more = (f'… <a class="more" href="/testimonials/#review-{rid}" aria-label="Read the rest of {e(r["name"])}\'s review">more</a>'
            if cut else "")
    return f'''<article class="review fade">
  {STARS}
  <blockquote><p>{e(text)}{more}</p></blockquote>
  <footer><cite>{e(r["name"])}</cite><span class="src">Google review · {e(r["project"])}</span></footer>
</article>'''


def video_ready(slug):
    return ((ROOT / "videos" / f"{slug}.mp4").exists()
            and (ROOT / "images" / f"video-{slug}-360.webp").exists())


NUM_WORDS = dict(enumerate("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()))


def all_videos():
    """Every interview with its files in place: the home-page picks first, then the rest, no repeats."""
    seen, out = set(), []
    for v in C.HOME_VIDEOS + C.VIDEOS:
        if v["slug"] not in seen and video_ready(v["slug"]):
            seen.add(v["slug"]); out.append(v)
    return out


def home_videos():
    """The four clients picked for the home page, in order; a slot without its video yet says "coming soon"."""
    return C.HOME_VIDEOS


def video_slot(v):
    if video_ready(v["slug"]):
        return video_card(v)
    bg = IMAGES[v["bg"]]
    return f'''<div class="vid vid--soon fade">
  <img src="/images/{v["bg"]}-480.webp" width="{bg["width"]}" height="{bg["height"]}" alt="{e(bg["alt"])}" loading="lazy" decoding="async">
  <span class="soon">Video coming soon</span><span class="who">{e(v["name"])}</span></div>'''


def video_card(v):
    who = v["name"] + (f" · {v['place']}" if v["place"] else "")
    return f'''<div class="vid fade"><button type="button" data-video="/videos/{v["slug"]}.mp4" aria-label="Play the interview with {e(who)}">
  <img src="/images/video-{v["slug"]}-360.webp" srcset="/images/video-{v["slug"]}-360.webp 360w, /images/video-{v["slug"]}-720.webp 720w" sizes="(min-width: 900px) 280px, 50vw" width="720" height="1280" alt="{e(v["name"])}, an RDI Luxury Interiors client, in a filmed interview" loading="lazy" decoding="async">
  <span class="play" aria-hidden="true"></span><span class="who">{e(who)}</span></button></div>'''


def project_tile(p, show_blurb=True, with_pair=False, image=None):
    blurb = f"<p>{e(p['blurb'])}</p>" if show_blurb and p.get("blurb") else ""
    tag = "Residential" if p["type"] == "residential" else "Commercial"
    pair = C.PROJECT_PAIRS.get(p["slug"]) if with_pair else None
    if pair:
        blurb = f"<p>Includes {e(PROJ[pair]['h1'])}, part of the same job.</p>" + blurb
        p = dict(p, h1=f"{p['h1']} + {PROJ[pair]['h1']}")
    if image:
        p = dict(p, hero=image)
    return f'''<a class="tile fade" href="/projectposts/{p["slug"]}/" data-cat="{p["type"]}">
  {img(p["hero"])}
  <span class="tile-cap"><span class="tile-tag">{tag}</span><h3>{e(p["h1"])}</h3>{blurb}</span>
</a>'''


def service_tile(s):
    return f'''<a class="tile fade" href="/{s["slug"]}/">
  {img(s["tile"])}
  <span class="tile-cap"><h3>{e(s["name"])}</h3><p>{e(s["blurb"])}</p></span>
</a>'''


def faq_html(faqs):
    return '<div class="faq">' + "".join(
        f"<details><summary>{e(q)}</summary><p>{a}</p></details>" for q, a in faqs) + "</div>"


def ba_slider(before, after, caption, wide=False):
    b, a = IMAGES[before], IMAGES[after]
    return f'''<figure class="fade" style="margin:0">
  <div class="ba{" ba--wide" if wide else ""}" style="--pos:50%">
    {img(before, sizes="(min-width: 900px) 600px, 100vw")}
    {img(after, sizes="(min-width: 900px) 600px, 100vw", cls="after")}
    <span class="lbl lbl--b">Before</span><span class="lbl lbl--a">After</span>
    <input type="range" min="0" max="100" value="50" aria-label="Drag to compare before and after">
    <span class="bar" aria-hidden="true"></span>
  </div>
  <figcaption style="font-size:15px;padding-top:10px;text-align:center">{caption}</figcaption>
</figure>'''


def gallery(keys):
    return '<div class="gallery">' + "".join(
        f'<figure class="fade">{img(k, sizes="(min-width: 900px) 380px, (min-width: 600px) 50vw, 100vw")}</figure>'
        for k in keys) + "</div>"


def steps():
    return '<ol class="steps">' + "".join(
        f'<li class="fade"><h3>{e(h)}</h3><p>{p}</p></li>' for h, p in C.PROCESS) + "</ol>"


def linklist(items):
    return '<ul class="linklist">' + "".join(f'<li><a href="{h}">{e(t)}</a></li>' for t, h in items) + "</ul>"


def stats_band():
    filled = all(not v.startswith("{{") for v, _ in C.STATS)
    cells = "".join(
        f'<div class="stat"><b data-count="{e(v)}">{e(v)}</b>{e(l)}</div>' for v, l in C.STATS)
    hide = "" if filled else " hidden"
    note = "" if filled else "<!-- STATS BAND: hidden until YEARS / PROJECTS / STAFF are confirmed in tools/content.py (STATS) -->"
    return f'{note}<section class="band band--dark"{hide} aria-label="By the numbers"><div class="wrap stats">{cells}</div></section>'


def section(inner, cls="band", label=None, sid=None):
    lab = f' aria-labelledby="{label}"' if label else ""
    i = f' id="{sid}"' if sid else ""
    return f'<section class="{cls}"{lab}{i}><div class="wrap">{inner}</div></section>'


def head(eyebrow, h2, hid, lead=None):
    return (f'<div class="section-head fade"><p class="eyebrow">{eyebrow}</p><h2 id="{hid}">{h2}</h2>'
            + (f'<p class="lead">{lead}</p>' if lead else "") + "</div>")


PROJ = {p["slug"]: p for p in C.project_records(IMAGES, LIVE)}


# ------------------------------------------------------- home-page blocks ---
def split_services():
    """Two big cards: Residential and Commercial, each listing its services as pill links."""
    groups = [
        ("Homes", "Residential", C.HOME_IMG["svc_residential"],
         "Kitchens, bathrooms, basements, floors, drywall and paint. Single rooms or the whole house.",
         ["kitchen-remodeling-champaign-il", "bathroom-remodeling-champaign-il", "basement-remodeling-champaign-il",
          "water-damage-restoration-champaign-il", "flooring-installation-champaign-il", "drywall-and-painting-champaign-il"],
         "/projects/projects-residential/", "See residential work"),
        ("Restaurants & shops", "Commercial", C.HOME_IMG["svc_commercial"],
         "Restaurant, bar, café and retail build-outs, from a bare shell to opening day.",
         ["commercial-build-outs-champaign-il", "interior-design-champaign-il"],
         "/projects/projects-commercial/", "See commercial work"),
    ]
    cards = ""
    for tag, title, key, blurb, svcs, href, cta in groups:
        pills = "".join(f'<li><a href="/{x}/">{e(C.SVC[x]["name"])}</a></li>' for x in svcs)
        cards += f'''<article class="svc-card fade">
  <a class="svc-img" href="{href}" tabindex="-1" aria-hidden="true">{img(key, sizes="(min-width: 1000px) 580px, 100vw")}</a>
  <div class="svc-body"><span class="tile-tag">{tag}</span><h3>{title}</h3><p>{blurb}</p>
  <ul class="pills">{pills}</ul>
  <a class="btn btn--dark" href="{href}">{cta}</a></div>
</article>'''
    return f'<div class="grid cols-2">{cards}</div>'


def project_split():
    out = ""
    for kind, label, href in (("commercial", "Commercial", "/projects/projects-commercial/"),
                              ("residential", "Residential", "/projects/projects-residential/")):
        total = sum(1 for x in PROJ.values() if x["type"] == kind)
        tiles = "".join(project_tile(PROJ[sl], False, with_pair=True, image=C.HOME_IMG.get(sl)) for sl in C.HOME_PROJECTS[kind])
        out += f'''<div class="proj-group">
  <div class="proj-group-head fade"><h3>{label}</h3><a class="btn btn--outline-dark btn--sm" href="{href}">See all {total} {kind} projects</a></div>
  <div class="grid cols-3">{tiles}</div></div>'''
    return out


def social_band():
    handle = "rdiluxuryinteriors"
    n_proj = len(C.PROJECT_ORDER)
    stats = [("5.0", True, "Rating on Google"), (str(n_proj), False, "Projects in our portfolio"),
             ("60 mi", False, "Service radius from Champaign"), ("2", False, "Generations on the job, father and son")]
    cells = "".join(f'<div class="sstat"><b>{v}{" <span class=star aria-hidden=true>★</span>" if star else ""}</b><span>{e(l)}</span></div>'
                    for v, star, l in stats)
    strip = "".join(f'<a class="strip-img" href="{SOCIAL["Instagram"]}" rel="noopener" target="_blank" tabindex="-1" aria-hidden="true">{img(k, sizes="(min-width: 900px) 200px, 33vw")}</a>'
                    for k in C.HOME_IMG["strip"])
    return f'''<section class="band band--dark social-band" aria-labelledby="soc-h"><div class="wrap">
  <div class="handle-card fade"><h2 id="soc-h"><span>@</span>{handle}</h2>
  <p>Follow the jobs as they happen on Instagram, Facebook and TikTok.</p>{socials("socials socials--round")}</div>
  <div class="sstats fade">{cells}</div>
  <div class="strip fade">{strip}</div>
</div></section>'''


# Cities inside ~60 miles of Champaign (lat, lon). Ones with a city page get a big pin.
MAP_CITIES = [
    ("Champaign", 40.1164, -88.2434), ("Bloomington", 40.4842, -88.9937),
    ("Decatur", 39.8403, -88.9548), ("Mattoon", 39.4831, -88.3728), ("Danville", 40.1245, -87.6300),
    ("Rantoul", 40.3084, -88.1559), ("Tuscola", 39.7992, -88.2831), ("_monticello", 40.0278, -88.5734),
    ("Paxton", 40.4603, -88.0953), ("Charleston", 39.4961, -88.1761), ("Clinton", 40.1536, -88.9645),
    ("Gibson City", 40.4645, -88.3845), ("Mahomet", 40.1953, -88.4045), ("_arcola", 39.6848, -88.3062),
    # off the ring: only used to carry the interstates out to the edge
    ("_n57", 41.1200, -87.8612), ("_s57", 39.1200, -88.5434), ("_w74", 40.6936, -89.5890),
    ("_e74", 40.1300, -87.0000), ("_w72", 39.8000, -89.6500),
]
MAP_ROADS = [("74", ["_w74", "Bloomington", "Mahomet", "Champaign", "Danville", "_e74"], "_e74"),
             ("57", ["_n57", "Paxton", "Rantoul", "Champaign", "Tuscola", "_arcola", "Mattoon", "_s57"], "_n57"),
             ("72", ["Champaign", "_monticello", "Decatur", "_w72"], "_w72")]
# label placement: (dx, dy, anchor); default sits centred above the dot
MAP_LABELS = {"Gibson City": (-2.2, 1.3, "end"), "Paxton": (2.2, 1.3, "start"), "Rantoul": (-2.2, 1.3, "end"),
              "Mahomet": (-2.2, 1.3, "end"), "Monticello": (-2.2, 1.3, "end"), "Tuscola": (2.2, 1.3, "start"),
              "Charleston": (2.2, 1.3, "start"), "Clinton": (0, -2.4, "middle")}


def service_map(radius=60):
    import math
    lat0, lon0 = 40.1164, -88.2434
    kx, ky = 69.0 * math.cos(math.radians(lat0)), 69.0
    pos = {n: ((lo - lon0) * kx, (lat0 - la) * ky) for n, la, lo in MAP_CITIES}
    pages = {l["city"]: f"/{l['slug']}/" for l in C.LOCATIONS}
    roads, shields = "", ""
    for num, cs, out in MAP_ROADS:
        roads += f'<polyline points="{" ".join(f"{pos[c][0]:.1f},{pos[c][1]:.1f}" for c in cs)}"/>'
        # shield where the road crosses ~67 miles out, just past the ring
        i = cs.index(out)
        inner = pos[cs[i + 1] if i == 0 else cs[i - 1]]
        ox, oy = pos[out]
        r0, r1 = math.hypot(*inner), math.hypot(ox, oy)
        t = (67 - r0) / (r1 - r0)
        x, y = inner[0] + (ox - inner[0]) * t, inner[1] + (oy - inner[1]) * t
        shields += (f'<g class="m-shield" transform="translate({x:.1f} {y:.1f})"><path d="M-5-5h10v5.5a5 4 0 0 1-5 4.5a5 4 0 0 1-5-4.5z"/>'
                    f'<text y="1.6">{num}</text></g>')
    pins = ""
    for n, (x, y) in pos.items():
        if n == "Champaign" or n.startswith("_"):
            continue
        big = n in pages
        if big:
            dot = ('<path class="m-pin" d="M0 0c-1.6-2.4-3.2-4-3.2-6.2a3.2 3.2 0 1 1 6.4 0C3.2-4 1.6-2.4 0 0z"/>'
                   '<circle class="m-pin-c" cy="-6.2" r="1.2"/>')
            lab = f'<text class="m-lbl" y="-11" text-anchor="middle">{e(n)}</text>'
            pins += f'<a href="{pages[n]}" aria-label="Home remodeling in {e(n)}, IL"><g transform="translate({x:.1f} {y:.1f})">{dot}{lab}</g></a>'
        else:
            dx, dy, anc = MAP_LABELS.get(n, (0, -2.4, "middle"))
            pins += (f'<g transform="translate({x:.1f} {y:.1f})"><circle class="m-dot" r="1.1"/>'
                     f'<text class="m-sm" x="{dx}" y="{dy}" text-anchor="{anc}">{e(n)}</text></g>')
    r = radius
    return f'''<svg class="map" viewBox="-80 -76 160 152" role="img" aria-labelledby="map-t map-d">
  <title id="map-t">RDI service area</title>
  <desc id="map-d">A map centered on Champaign, Illinois, with a {r}-mile radius drawn from Champaign that takes in Urbana, Bloomington, Decatur, Mattoon, Danville and the towns between.</desc>
  <defs>
    <radialGradient id="m-fill"><stop offset="0" stop-color="#FEDA75" stop-opacity=".16"/><stop offset="1" stop-color="#FEDA75" stop-opacity=".03"/></radialGradient>
    <filter id="m-glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="1.6" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
    <pattern id="m-grid" width="10" height="10" patternUnits="userSpaceOnUse"><path d="M10 0H0V10" fill="none" stroke="#ffffff" stroke-opacity=".05" stroke-width=".3"/></pattern>
    <clipPath id="m-logo-clip"><circle r="7.5"/></clipPath>
  </defs>
  <rect x="-80" y="-76" width="160" height="152" fill="url(#m-grid)"/>
  <g class="m-roads">{roads}</g>
  <circle r="{r}" fill="url(#m-fill)" class="m-ring" filter="url(#m-glow)"/>
  <circle r="{r * 0.5}" class="m-ring-in"/>
  <g class="m-radius" transform="rotate(-37)"><line x1="9.5" y1="0" x2="{r}" y2="0"/><circle cx="{r}" r="1.2"/>
  <text x="{r * 0.72:.1f}" y="-1.8" text-anchor="middle">{r} mi</text></g>
  {shields}{pins}
  <a href="{pages["Champaign"]}" aria-label="Home remodeling in Champaign, IL"><g filter="url(#m-glow)"><circle r="8.6" class="m-hub"/></g>
  <image href="/images/logo-mark.png" x="-7.5" y="-7.5" width="15" height="15" clip-path="url(#m-logo-clip)"/>
  <text class="m-lbl m-hub-lbl" y="16.5" text-anchor="middle">Champaign</text></a>
</svg>'''


# ------------------------------------------------------------------ pages ---
def build_home():
    slides = C.HOME_SLIDES
    imgs = [img(slides[0], sizes="100vw", cls="is-on", eager=True)]
    for k in slides[1:]:
        m = IMAGES[k]
        srcset = ", ".join(f"/images/{k}-{w}.webp {w}w" for w in m["widths"])
        imgs.append(f'<img src="{BLANK}" data-src="/images/{k}-800.webp" data-srcset="{srcset}" sizes="100vw" '
                    f'width="{m["width"]}" height="{m["height"]}" alt="{e(m["alt"])}" decoding="async">')
    hero = f'''<section class="hero">
  <div class="hero-media">{"".join(imgs)}</div>
  <div class="wrap hero-grid hero-grid--form">
    <div>
      <h1>{e(LIVE["pages"]["/"]["h1"])}</h1>
      <p class="lead">{C.HOME["lead"]}</p>
      <div class="btn-row"><a class="btn" href="#estimate">Schedule a free consultation</a><a class="btn btn--outline" href="tel:{PHONE_TEL}">Call {PHONE}</a></div>
      <p class="trust">{STARS}<span>5.0 on Google · Family-owned · Homes &amp; restaurants</span></p>
    </div>
    {hero_form()}
  </div>
</section>'''
    services = section(head("What we do", "Remodeling for homes and restaurants", "svc-h", C.HOME["services_lead"])
                       + split_services(), label="svc-h")
    n_rev = len(C.REVIEWS)
    more = n_rev - len(C.HOME_REVIEWS)
    reviews = section(head("Reviews", "What our clients say", "rev-h")
                      + f'<div class="g-score fade"><b>5.0</b>{STARS}<span>{n_rev} Google reviews on our site</span>'
                        f'<a href="{GOOGLE}" rel="noopener" target="_blank">See them on Google</a></div>'
                      + '<div class="grid cols-3">' + "".join(review_teaser(r) for r in C.HOME_REVIEWS) + "</div>"
                      + f'<div class="more-row fade"><span class="badge">+{more} more reviews</span>'
                        f'<a class="btn btn--dark" href="/testimonials/">Read all {n_rev} reviews</a></div>'
                      + '<h3 style="margin-top:56px" class="fade">Hear it from them</h3>'
                      + '<div class="vids vids--4">' + "".join(video_slot(v) for v in home_videos()) + "</div>"
                      + f'<p style="margin-top:24px" class="fade"><a class="btn btn--outline-dark" href="/testimonials/#vid-h">See more client videos</a></p>',
                      cls="band band--cream", label="rev-h")
    projects = section(head("Recent work", "Projects", "proj-h", "Our top restaurant build-outs and home remodels.")
                       + project_split()
                       + '<p style="margin-top:32px" class="fade"><a class="btn btn--dark" href="/projects/">See all projects</a></p>',
                       label="proj-h")
    process = section(head("How it works", "What to expect when you call", "how-h") + steps(), cls="band band--cream", label="how-h")
    about = section(f'''<div class="split">
  <div class="fade">{img(C.HOME["about_img"], sizes="(min-width: 900px) 560px, 100vw")}</div>
  <div class="fade"><p class="eyebrow">About us</p><h2 id="ab-h">A family business, on the job ourselves</h2>
  {"".join(f"<p>{p}</p>" for p in C.HOME["about"])}
  <a class="btn btn--dark" href="/about/">About RDI</a></div></div>''', label="ab-h")
    areas = section(f'''<div class="split map-split">
  <div class="fade">{service_map()}</div>
  <div class="fade"><p class="eyebrow">Areas we serve</p><h2 id="area-h">About 60 miles around Champaign</h2>
  <p class="lead">{C.HOME["areas_lead"]}</p>
  {linklist([(f"Home remodeling in {l['city']}, IL", f"/{l['slug']}/") for l in C.LOCATIONS])}</div></div>''',
                    cls="band band--dark map-band", label="area-h")
    body = hero + services + reviews + projects + social_band() + process + about + areas
    t = "RDI Luxury Interiors | Refined Interiors for Modern Luxury Living"
    page("/", t, C.DESC["/"], LIVE["pages"]["/"]["h1"], body, lcp=slides[0], og_image="og-default.jpg")


def build_about():
    trail = [("Home", "/"), ("About", "/about/")]
    body = hero_inner("About", "Family-owned remodeling and interiors out of Champaign, Illinois.", C.ABOUT["hero"], trail)
    body += section(f'''<div class="split"><div class="prose fade">{C.ABOUT["story"]}</div>
<div class="fade">{img(C.ABOUT["img"], sizes="(min-width: 900px) 560px, 100vw")}</div></div>''')
    body += section(head("How we work", "The same five steps, every job", "how-h", C.ABOUT["process_lead"]) + steps(),
                    cls="band band--cream", label="how-h")
    body += section(head("What we do", "Services", "svc-h")
                    + linklist([(s["name"], f"/{s['slug']}/") for s in C.SERVICES])
                    + '<h3 style="margin-top:36px">Areas we serve</h3>'
                    + linklist([(f"Home remodeling in {l['city']}, IL", f"/{l['slug']}/") for l in C.LOCATIONS]), label="svc-h")
    body += section(head("Reviews", "In our clients' words", "rv-h") + reviews_grid(C.ABOUT["reviews"]),
                    cls="band band--cream", label="rv-h")
    page("/about/", LIVE["pages"]["/about/"]["title"], C.DESC["/about/"], "About", body, trail=trail, lcp=C.ABOUT["hero"])


def build_contact():
    trail = [("Home", "/"), ("Contact", "/contact/")]
    body = hero_inner("Contact", "Call, text or send the form. Richard calls back quickly.", C.CONTACT_HERO, trail, buttons=False,
                      extra=f'<div class="btn-row"><a class="btn" href="tel:{PHONE_TEL}">Call {PHONE}</a><a class="btn btn--outline" href="mailto:{EMAIL}">Email us</a></div>')
    body += section(f'''<div class="split" style="align-items:start">
  <div class="prose fade">{C.CONTACT}</div>
  <div class="fade"><h2 id="who-h" style="font-size:1.4rem">Where we work</h2>
  {linklist([(f"Home remodeling in {l['city']}, IL", f"/{l['slug']}/") for l in C.LOCATIONS])}
  <div style="margin-top:24px">{socials()}</div></div></div>''', label="who-h")
    page("/contact/", LIVE["pages"]["/contact/"]["title"], C.DESC["/contact/"], "Contact", body, trail=trail,
         lcp=C.CONTACT_HERO, cta_heading="Send us your project")


def projects_grid(plist, gid, filters=True):
    bar = ""
    if filters:
        bar = (f'<div class="filters" data-filters="{gid}" role="group" aria-label="Filter projects">'
               '<button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>'
               '<button class="chip" type="button" data-filter="residential" aria-pressed="false">Residential</button>'
               '<button class="chip" type="button" data-filter="commercial" aria-pressed="false">Commercial</button></div>')
    return bar + f'<div class="grid cols-3" id="{gid}">' + "".join(project_tile(p) for p in plist) + "</div>"


def build_projects():
    allp = [PROJ[s] for s in C.PROJECT_ORDER]
    trail = [("Home", "/"), ("Projects", "/projects/")]
    body = hero_inner("Projects", "We work for businesses and families.", C.PROJECTS_HERO, trail)
    body += section(head("Portfolio", "Homes and restaurants", "pg-h",
                         'Filter by type, or go straight to <a href="/projects/projects-residential/">Residential Works</a> or <a href="/projects/projects-commercial/">Commercial Works</a>.')
                    + projects_grid(allp, "pgrid"), label="pg-h")
    page("/projects/", LIVE["pages"]["/projects/"]["title"], C.DESC["/projects/"], "Projects", body, trail=trail, lcp=C.PROJECTS_HERO)
    for kind, path, key in (("commercial", "/projects/projects-commercial/", "COMMERCIAL_HERO"),
                            ("residential", "/projects/projects-residential/", "RESIDENTIAL_HERO")):
        live = LIVE["pages"][path]
        trail2 = trail + [(live["h1"], path)]
        plist = [p for p in allp if p["type"] == kind]
        hero_key = getattr(C, key)
        b = hero_inner(live["h1"], C.WORKS_LEAD[kind], hero_key, trail2)
        b += section(head("Portfolio", f"{len(plist)} {kind} projects", f"{kind}-h")
                     + projects_grid(plist, f"{kind}-grid", filters=False)
                     + f'<p style="margin-top:28px">{C.WORKS_FOOT[kind]}</p>')
        page(path, live["title"], C.DESC[path], live["h1"], b, trail=trail2, lcp=hero_key)


def build_testimonials():
    trail = [("Home", "/"), ("Testimonials", "/testimonials/")]
    chips = '<button class="chip" type="button" data-filter="all" aria-pressed="true">All</button>' + "".join(
        f'<button class="chip" type="button" data-filter="{k}" aria-pressed="false">{e(v)}</button>' for k, v in C.REVIEW_CATS.items())
    body = hero_inner("Testimonials", f"Fifteen of our Google reviews, word for word, plus {NUM_WORDS.get(len(all_videos()), len(all_videos()))} clients on camera.", C.TESTIMONIALS_HERO, trail)
    body += section(f'''<div class="g-score fade"><b>5.0</b>{STARS}<a href="{GOOGLE}" rel="noopener" target="_blank">See every review on Google</a></div>
<div class="filters" data-filters="rgrid" role="group" aria-label="Filter reviews">{chips}</div>
{reviews_grid(list(C.REVIEWS), "rgrid", anchor=True)}''', label=None)
    body += section(head("On camera", "Client interviews", "vid-h", "Press play. Nothing plays until you do.")
                    + '<div class="vids vids--5">' + "".join(video_card(v) for v in all_videos()) + "</div>",
                    cls="band band--cream", label="vid-h")
    body += section(head("On Google", "See every review on our Google profile", "gm-h",
                         "Our rating and the full, current list of reviews live on Google. Load the map to see them here.")
                    + f'''<div class="gmap fade" data-gmap="https://maps.google.com/maps?cid={GOOGLE.rsplit("=", 1)[1]}&amp;output=embed">
  <button class="btn" type="button">Show RDI on Google Maps</button>
  <a href="{GOOGLE}" rel="noopener" target="_blank">or open Google in a new tab</a></div>''', label="gm-h")
    page("/testimonials/", LIVE["pages"]["/testimonials/"]["title"], C.DESC["/testimonials/"], "Testimonials", body,
         trail=trail, lcp=C.TESTIMONIALS_HERO)


def build_project(p):
    trail = [("Home", "/"), ("Projects", "/projects/"),
             ("Residential Works" if p["type"] == "residential" else "Commercial Works",
              "/projects/projects-residential/" if p["type"] == "residential" else "/projects/projects-commercial/"),
             (p["h1"], f"/projectposts/{p['slug']}/")]
    path = f"/projectposts/{p['slug']}/"
    body = hero_inner(p["h1"], e(p["lead"]), p["hero"], trail)
    scope = "".join(f"<li>{e(s)}</li>" for s in p["scope"])
    body += section(f'''<div class="split" style="align-items:start">
  <div class="prose fade"><h2 id="ov-h">The project</h2>{"".join(f"<p>{x}</p>" for x in p["intro"])}{pair_note(p)}</div>
  <div class="fade"><h3>Scope</h3><ul class="scope">{scope}</ul>
  <p style="margin-top:24px"><a class="btn" href="#estimate">Get a quote for a project like this</a></p></div></div>''', label="ov-h")
    if p.get("ba"):
        b = p["ba"]
        body += section(head("Before &amp; after", "Drag to compare", "ba-h", "Both photos are from this job.")
                        + f'<div style="max-width:620px;margin-inline:auto">{ba_slider(b["before"], b["after"], b["caption"])}</div>',
                        cls="band band--cream", label="ba-h")
    if p.get("before"):
        body += section(head("Before", "Where it started", "bf-h") + gallery(p["before"]), label="bf-h")
        body += section(head("After", "Where it ended up", "af-h") + gallery(p["gallery"]), cls="band band--cream", label="af-h")
    else:
        body += section(head("Gallery", f"{e(p['h1'])} in photos", "gl-h") + gallery(p["gallery"]), label="gl-h")
    pair = C.PROJECT_PAIRS.get(p["slug"])
    sib = ([PROJ[pair]] if pair else []) + [PROJ[s] for s in C.PROJECT_ORDER
                                           if PROJ[s]["type"] == p["type"] and s not in (p["slug"], pair)]
    sib = sib[:3]
    body += section(head("More work", "Related projects", "rel-h") + '<div class="grid cols-3">'
                    + "".join(project_tile(x, False) for x in sib) + "</div>"
                    + "<h3 style='margin-top:36px'>Services behind this kind of job</h3>"
                    + linklist([(C.SVC[s]["name"], f"/{s}/") for s in p["services"]]),
                    cls="band band--cream" if not p.get("before") else "band", label="rel-h")
    page(path, f"{p['h1']} – RDI Luxury Interiors", p["desc"], p["h1"], body, trail=trail, lcp=p["hero"],
         og_image=f"{p['hero']}-1200.webp" if 1200 in IMAGES[p["hero"]]["widths"] else "og-default.jpg",
         cta_heading=f"Want something like {p['h1']}?")


def pair_note(p):
    pair = C.PROJECT_PAIRS.get(p["slug"])
    if not pair:
        return ""
    q = PROJ[pair]
    return f'<p class="pair-note">{e(p["h1"])} and <a href="/projectposts/{pair}/">{e(q["h1"])}</a> are part of the same job.</p>'


def related_projects(slugs):
    return '<div class="grid cols-3">' + "".join(project_tile(PROJ[s], False) for s in slugs) + "</div>"


def build_service(s):
    path = f"/{s['slug']}/"
    trail = [("Home", "/"), ("Services", "/#svc-h"), (s["name"], path)]
    trail_schema = [("Home", "/"), (s["h1"], path)]
    body = hero_inner(s["h1"], s["lead"], s["hero"], [("Home", "/"), (s["name"], path)])
    body += section(f'''<div class="split" style="align-items:start">
  <div class="prose fade">{s["body"]}</div>
  <div class="fade"><h3>What's included</h3><ul class="checks">{"".join(f"<li>{e(x)}</li>" for x in s["scope"])}</ul>
  <p style="margin-top:24px"><a class="btn" href="#estimate">Get a free estimate</a></p></div></div>''')
    body += section(head("The process", s["process_h"], "pr-h") + '<ol class="steps">' + "".join(
        f'<li class="fade"><h3>{e(h)}</h3><p>{p}</p></li>' for h, p in s["process"]) + "</ol>",
        cls="band band--cream", label="pr-h")
    body += section(head("Reviews", "What clients said about this kind of work", "rv-h") + reviews_grid(s["reviews"]), label="rv-h")
    body += section(head("Recent work", "Related projects", "rp-h") + related_projects(s["projects"]),
                    cls="band band--cream", label="rp-h")
    body += section(head("FAQ", f"{s['name']} questions", "fq-h") + faq_html(s["faqs"]), label="fq-h")
    body += section(head("Keep looking", "Related services", "rs-h")
                    + linklist([(C.SVC[x]["name"], f"/{x}/") for x in s["related"]])
                    + '<h3 style="margin-top:36px" id="ar-h">Areas we serve</h3>'
                    + linklist([(f"Home remodeling in {l['city']}, IL", f"/{l['slug']}/") for l in C.LOCATIONS]),
                    cls="band band--cream", label="rs-h")
    svc_schema = {"@type": "Service", "name": s["h1"], "serviceType": s["name"],
                  "provider": {"@id": f"{SITE}/#business"},
                  "areaServed": [{"@type": "City", "name": f"{l['city']}, IL"} for l in C.LOCATIONS],
                  "url": SITE + path}
    page(path, f"{s['h1']} | RDI Luxury Interiors", s["desc"], s["h1"], body, trail=trail_schema,
         schema=[svc_schema, faq_schema(s["faqs"])], lcp=s["hero"])


def build_location(l):
    path = f"/{l['slug']}/"
    trail = [("Home", "/"), (l["h1"], path)]
    body = hero_inner(l["h1"], l["lead"], l["hero"], trail)
    body += section(f'''<div class="split" style="align-items:start">
  <div class="prose fade">{l["body"]}</div>
  <div class="fade"><h3>What we do in {e(l["city"])}</h3>{linklist([(C.SVC[x]["name"], f"/{x}/") for x in [s["slug"] for s in C.SERVICES]])}
  <p style="margin-top:24px"><a class="btn" href="#estimate">Get a free estimate</a></p></div></div>''')
    body += section(head("How it works", f"What to expect in {e(l['city'])}", "pr-h") + steps(), cls="band band--cream", label="pr-h")
    body += section(head("Reviews", l["reviews_h"], "rv-h") + reviews_grid(l["reviews"]), label="rv-h")
    body += section(head("Recent work", "Projects worth a look", "rp-h") + related_projects(l["projects"]),
                    cls="band band--cream", label="rp-h")
    body += section(head("FAQ", f"Remodeling in {e(l['city'])}: common questions", "fq-h") + faq_html(l["faqs"]), label="fq-h")
    near = [x for x in C.LOCATIONS if x["slug"] in l["nearby"]]
    body += section(head("Nearby", "Other areas we serve", "nb-h")
                    + linklist([(f"Home remodeling in {x['city']}, IL", f"/{x['slug']}/") for x in near])
                    + '<h3 style="margin-top:36px">Services</h3>'
                    + linklist([(s["name"], f"/{s['slug']}/") for s in C.SERVICES]),
                    cls="band band--cream", label="nb-h")
    svc_schema = {"@type": "Service", "name": l["h1"], "serviceType": "Home remodeling",
                  "provider": {"@id": f"{SITE}/#business"},
                  "areaServed": {"@type": "City", "name": f"{l['city']}, IL"}, "url": SITE + path}
    page(path, f"Home Remodeling in {l['city']}, IL | RDI Luxury Interiors", l["desc"], l["h1"], body,
         trail=trail, schema=[svc_schema, faq_schema(l["faqs"])], lcp=l["hero"])


def build_404():
    body = f'''<section class="hero hero--inner"><div class="hero-media">{img(C.NOTFOUND_HERO, sizes="100vw", cls="is-on", eager=True)}</div>
<div class="wrap"><h1>We can't find that page</h1><p class="lead">It may have moved when we rebuilt the site. These will get you where you're going:</p>
<div class="btn-row"><a class="btn" href="/">Home</a><a class="btn btn--outline" href="/home-remodeling-champaign-il/">Remodeling</a><a class="btn btn--outline" href="/contact/">Contact</a></div></div></section>'''
    page("/404/", "Page not found – RDI Luxury Interiors",
         "This page has moved. Find RDI Luxury Interiors' home remodeling services, projects and contact details for Champaign and Central Illinois homes here today.",
         "We can't find that page", body, robots="noindex, follow", lcp=C.NOTFOUND_HERO)


def build_review():
    """/review/ — the page clients get sent to after a job. Not in the sitemap, not indexed.
    4-5 stars: straight to Google. 1-3 stars: a private note to Richard, with the Google link
    still offered (Google's policy doesn't allow hiding the public option from anyone)."""
    stars = "".join(f'<button type="button" class="rstar" data-rate="{n}" aria-label="{n} star{"s" if n > 1 else ""}">★</button>'
                    for n in range(1, 6))
    body = f'''<section class="band band--cream review-page"><div class="wrap">
<div class="rcard" data-review="{GOOGLE_REVIEW}">
  <img src="/images/logo-mark-2x.png" width="96" height="96" alt="RDI Luxury Interiors logo" class="rlogo">
  <h1>How did we do?</h1>
  <p class="lead">Thanks for letting us work on your home. Tap a star. It takes ten seconds, and Richard reads every one.</p>
  <div class="rstars" role="group" aria-label="Rate your experience">{stars}</div>
  <div class="rstep" data-step="high" hidden>
    <h2>Thank you! That means a lot.</h2>
    <p>Would you share it on Google? It's the biggest help to a small family business. Opening Google now…</p>
    <a class="btn" href="{GOOGLE_REVIEW}" rel="noopener">Leave your Google review</a>
  </div>
  <div class="rstep" data-step="low" hidden>
    <h2>We're sorry it wasn't a five.</h2>
    <p>Tell Richard what we could have done better. This goes straight to him, not to the public.</p>
    <form class="form" data-feedback novalidate>
      <input type="hidden" name="rating">
      <div class="field"><label for="fb-msg">What happened?</label><textarea id="fb-msg" name="message" required></textarea><span class="err" aria-live="polite"></span></div>
      <div class="row">
        <div class="field"><label for="fb-name">Your name (optional)</label><input id="fb-name" name="name" autocomplete="name"></div>
        <div class="field"><label for="fb-contact">Phone or email (optional)</label><input id="fb-contact" name="contact" autocomplete="email"></div>
      </div>
      <input class="hp" type="text" name="website" tabindex="-1" autocomplete="off" aria-hidden="true">
      <button class="btn btn--dark" type="submit">Send to Richard</button>
      <div class="status"></div>
    </form>
    <p class="rpublic">Prefer to post publicly? <a href="{GOOGLE_REVIEW}" rel="noopener">Leave a Google review</a>.</p>
  </div>
</div></div></section>'''
    page("/review/", "Review RDI Luxury Interiors",
         "Tell us how your RDI Luxury Interiors project went. Tap a star rating and share your review on Google, or send Richard a private note on what we can do better.",
         "How did we do?", body, cta=False, robots="noindex, nofollow")
    PAGES.pop("/review/", None)   # keep it out of the sitemap


def build_legal():
    for path, name in (("/privacy-policy/", "Privacy Policy"), ("/sms-terms/", "SMS Terms & Conditions")):
        L = C.LEGAL[path]
        trail = [("Home", "/"), (name, path)]
        body = hero_inner(name, L["lead"], C.CONTACT_HERO, trail, buttons=False)
        body += section(f'<div class="prose legal fade">{L["body"]}</div>', label=None)
        page(path, f"{name} – RDI Luxury Interiors", L["desc"], name, body, trail=trail,
             lcp=C.CONTACT_HERO, cta=False)


# ---------------------------------------------------------- site outputs ----
ROOT_POSTS = ["bradford", "mulberry", "pulaski", "ironwood", "green", "coventry", "bom", "bronze-owl",
              "ess-a-bagel", "lets-meat-bbq", "metro-marche", "mulberry-vine", "murrays-cheese", "oiji",
              "ongi", "sea-lab", "dr-smood", "oath-pizza", "salad-box", "veggie-grill"]
GALLERY_TARGET = {"1697": "/projects/", "kendall": "/projects/projects-residential/",
                  "macadamia": "/projectposts/3647/", "ruthrauff": "/projectposts/3642/",
                  "bradford-before": "/projectposts/bradford/", "mulberry-before": "/projectposts/mulberry/",
                  "green-before": "/projectposts/green/"}
GALLERIES = ["1697", "salad-box", "oath-pizza", "dr-smood", "arabica", "sushiritto", "sea-lab", "ongi",
             "oiji", "murrays-cheese", "mulberry-vine", "metro-marche", "lets-meat-bbq", "ess-a-bagel",
             "bronze-owl", "bom", "bradford", "coventry", "green", "ironwood", "kendall", "macadamia",
             "mulberry", "pulaski", "ruthrauff", "bradford-before", "mulberry-before", "green-before"]


OLD_PROJECT_FILES = ["arabica", "bom", "bradford", "bronze-owl", "coventry", "dr-smood", "ess-a-bagel", "green",
                     "ironwood", "jungsik", "kendall", "lets-meat-bbq", "macadamia", "metro-marche", "mulberry-vine",
                     "mulberry", "murrays-cheese", "oath-pizza", "oiji-mi-nyc", "oiji", "ongi-broadway", "pulaski",
                     "ruthrauff", "salad-box", "sea-lab", "sushiritto-nyc", "sushiritto", "veggie-grill"]
OLD_PROJECT_HTML = {"macadamia": "/projectposts/3647/", "ruthrauff": "/projectposts/3642/",
                    "ongi-broadway": "/projectposts/ongi/", "oiji-mi-nyc": "/projectposts/oiji/",
                    "sushiritto-nyc": "/projectposts/sushiritto/", "jungsik": "/projects/projects-commercial/",
                    "kendall": "/projects/projects-residential/"}


def redirects():
    r = [(f"/{s}", f"/projectposts/{s}/") for s in ROOT_POSTS]
    r += [("/sushirrito", "/projectposts/sushiritto/"), ("/ruthrauff", "/projectposts/3642/"),
          ("/macadamia", "/projectposts/3647/"), ("/kendall", "/projects/projects-residential/")]
    r += [(f"/pgc_simply_gallery/{g}", GALLERY_TARGET.get(g, f"/projectposts/{g}/")) for g in GALLERIES]
    r += [("/category/commercial-work", "/projects/projects-commercial/"),
          ("/category/residential-work", "/projects/projects-residential/"),
          ("/category/before-after", "/projects/")]
    out = [{"source": f"{s}(/?)", "destination": d, "statusCode": 301} for s, d in r]
    # .html URLs the previous flat-file build served on Vercel -> their clean URLs.
    html = [("/about.html", "/about/"), ("/contact.html", "/contact/"), ("/testimonials.html", "/testimonials/"),
            ("/projects.html", "/projects/"), ("/projects/index.html", "/projects/")]
    html += [(f"/projects/{old}.html", OLD_PROJECT_HTML.get(old, f"/projectposts/{old}/")) for old in OLD_PROJECT_FILES]
    out += [{"source": s, "destination": d, "statusCode": 301} for s, d in html]
    # Any /{path}/index.html -> /{path}/ so each page has exactly one URL.
    out.append({"source": "/index.html", "destination": "/", "statusCode": 301})
    out.append({"source": "/:path*/index.html", "destination": "/:path*/", "statusCode": 301})
    out.append({"source": "/pgc_simply_gallery/(.*)", "destination": "/projects/", "statusCode": 301})
    out.append({"source": "/wp-sitemap(.*)", "destination": "/sitemap.xml", "statusCode": 301})
    return out


def write_meta_files():
    urls = "\n".join(f"  <url><loc>{SITE}{p}</loc><lastmod>{v['lastmod']}</lastmod></url>" for p, v in PAGES.items())
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n'
                                      f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    cache = [
        {"source": "/assets/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]},
        {"source": "/images/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]},
        {"source": "/videos/(.*)", "headers": [{"key": "Cache-Control", "value": "public, max-age=31536000, immutable"}]},
        {"source": "/(.*)", "headers": [
            {"key": "X-Content-Type-Options", "value": "nosniff"},
            {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
            {"key": "X-Frame-Options", "value": "SAMEORIGIN"}]},
    ]
    cfg = {"$schema": "https://openapi.vercel.sh/vercel.json", "cleanUrls": False, "trailingSlash": True,
           "redirects": redirects(), "headers": cache}
    (ROOT / "vercel.json").write_text(json.dumps(cfg, indent=2) + "\n")
    (ROOT / "site.webmanifest").write_text(json.dumps({
        "name": "RDI Luxury Interiors", "short_name": "RDI", "start_url": "/", "display": "standalone",
        "background_color": "#111111", "theme_color": "#111111",
        "icons": [{"src": "/images/icon-192.png", "sizes": "192x192", "type": "image/png"},
                  {"src": "/images/icon-512.png", "sizes": "512x512", "type": "image/png"}]}, indent=2) + "\n")


ASSET_V = {"css": "0", "js": "0"}


def minify():
    css = (ROOT / "assets/css/site.src.css").read_text()
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};])\s*", r"\1", css).replace(";}", "}").strip()
    (ROOT / "assets/css/site.css").write_text(css)
    src, dst = ROOT / "assets/js/site.src.js", ROOT / "assets/js/site.js"
    try:
        subprocess.run(["npx", "--no-install", "terser", str(src), "-c", "-m", "-o", str(dst)],
                       check=True, capture_output=True, cwd=ROOT)
    except Exception:
        shutil.copyfile(src, dst)
    print(f"  site.css {len(css):,} B · site.js {dst.stat().st_size:,} B")
    # Cache-busting: the files are served immutable for a year, so the URL must change with the content.
    import hashlib
    ASSET_V["css"] = hashlib.sha1(css.encode()).hexdigest()[:10]
    ASSET_V["js"] = hashlib.sha1(dst.read_bytes()).hexdigest()[:10]


_MEDIA_V = {}
_MEDIA_RE = re.compile(r"(/(?:images|videos)/[\w.\-]+\.(?:webp|jpe?g|png|svg|avif|mp4|ico))(?=[\s\"',)])")


def media_v(url):
    """Short content hash for an /images/ or /videos/ file (served immutable, so the URL must change)."""
    if url not in _MEDIA_V:
        f = ROOT / url.lstrip("/")
        import hashlib
        _MEDIA_V[url] = hashlib.sha1(f.read_bytes()).hexdigest()[:8] if f.exists() else ""
    return _MEDIA_V[url]


def clean_output(doc):
    """Published HTML carries no developer notes and no unfilled {{PLACEHOLDER}} values
    (an empty tracking ID simply means that tag does not load)."""
    doc = re.sub(r"<!--.*?-->\n?", "", doc, flags=re.S)
    return re.sub(r'"\{\{[A-Z0-9_]+\}\}"', '""', doc)


def version_media(doc):
    return _MEDIA_RE.sub(lambda m: m.group(1) + (f"?v={media_v(m.group(1))}" if media_v(m.group(1)) else ""), doc)


def main():
    minify()
    build_home(); build_about(); build_contact(); build_projects(); build_testimonials()
    for p in C.PROJECT_ORDER:
        build_project(PROJ[p])
    for s in C.SERVICES:
        build_service(s)
    for l in C.LOCATIONS:
        build_location(l)
    build_legal()
    build_review()
    build_404()
    write_meta_files()
    print(f"  {len(PAGES)} indexable pages + 404 · {len(redirects())} redirects")


if __name__ == "__main__":
    main()
