#!/usr/bin/env python3
"""Audit the built site against the dev server (tools/dev_server.py on :8099).

Prints: required-URL status table, redirect table, per-page SEO table, and a
list of any failures (H1 count, title/description/canonical/robots/OG,
JSON-LD structure, img alt/width/height, broken internal links, HTML parse
errors). Exit code 1 if anything fails.
"""
import json, pathlib, re, sys, urllib.request
from html.parser import HTMLParser
import html5lib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8099"
SITE = "https://rdiluxuryinteriors.com"
sys.path.insert(0, str(ROOT / "tools"))
import content as C  # noqa: E402

REQUIRED = ["/", "/about/", "/contact/", "/projects/", "/projects/projects-commercial/",
            "/projects/projects-residential/", "/testimonials/"] + [f"/projectposts/{s}/" for s in
            ["bradford", "mulberry", "3642", "pulaski", "3647", "ironwood", "green", "coventry", "bom",
             "bronze-owl", "ess-a-bagel", "lets-meat-bbq", "metro-marche", "mulberry-vine", "murrays-cheese",
             "oiji", "ongi", "sea-lab", "sushiritto", "arabica", "dr-smood", "oath-pizza", "salad-box", "veggie-grill"]]
NEW = [f"/{s['slug']}/" for s in C.SERVICES] + [f"/{l['slug']}/" for l in C.LOCATIONS]
LEGAL = ["/privacy-policy/", "/sms-terms/"]
REDIRECTS = [(f"/{s}/", f"/projectposts/{s}/") for s in
             ["bradford", "mulberry", "pulaski", "ironwood", "green", "coventry", "bom", "bronze-owl", "ess-a-bagel",
              "lets-meat-bbq", "metro-marche", "mulberry-vine", "murrays-cheese", "oiji", "ongi", "sea-lab",
              "dr-smood", "oath-pizza", "salad-box", "veggie-grill"]]
REDIRECTS += [("/sushirrito/", "/projectposts/sushiritto/"), ("/ruthrauff/", "/projectposts/3642/"),
              ("/macadamia/", "/projectposts/3647/"), ("/kendall/", "/projects/projects-residential/"),
              ("/pgc_simply_gallery/bradford-before/", "/projectposts/bradford/"),
              ("/pgc_simply_gallery/mulberry-before/", "/projectposts/mulberry/"),
              ("/pgc_simply_gallery/green-before/", "/projectposts/green/"),
              ("/pgc_simply_gallery/sushiritto/", "/projectposts/sushiritto/"),
              ("/pgc_simply_gallery/1697/", "/projects/"),
              ("/pgc_simply_gallery/ongi/", "/projectposts/ongi/"),
              ("/pgc_simply_gallery/ruthrauff/", "/projectposts/3642/"),
              ("/pgc_simply_gallery/kendall/", "/projects/projects-residential/"),
              ("/category/commercial-work/", "/projects/projects-commercial/"),
              ("/category/residential-work/", "/projects/projects-residential/"),
              ("/category/before-after/", "/projects/"),
              ("/wp-sitemap.xml", "/sitemap.xml"), ("/wp-sitemap-posts-post-1.xml", "/sitemap.xml"),
              ("/wp-sitemap-users-1.xml", "/sitemap.xml"), ("/bradford", "/projectposts/bradford/"),
              ("/about.html", "/about/"), ("/contact.html", "/contact/"), ("/testimonials.html", "/testimonials/"),
              ("/projects/index.html", "/projects/"), ("/projects/macadamia.html", "/projectposts/3647/"),
              ("/projects/ruthrauff.html", "/projectposts/3642/"), ("/projects/bradford.html", "/projectposts/bradford/"),
              ("/projects/kendall.html", "/projects/projects-residential/"), ("/index.html", "/"),
              ("/about/index.html", "/about/"), ("/projectposts/3642/index.html", "/projectposts/3642/")]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def fetch(path):
    try:
        r = OPENER.open(BASE + path)
        return r.status, r.headers.get("Location"), r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        return e.code, e.headers.get("Location"), ""


class Scan(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.h = []; s.imgs = []; s.links = []; s.meta = {}; s.title = ""; s._t = False; s._h1 = False
        s.h1text = ""; s.canon = None; s.ld = []; s._ld = False; s.ids = []
    def handle_starttag(s, t, a):
        d = dict(a)
        if d.get("id"): s.ids.append(d["id"])
        if re.fullmatch(r"h[1-6]", t): s.h.append(int(t[1])); s._h1 = t == "h1"
        if t == "img": s.imgs.append(d)
        if t == "a" and d.get("href"): s.links.append(d["href"])
        if t == "meta": s.meta[d.get("name") or d.get("property")] = d.get("content")
        if t == "link" and d.get("rel") == "canonical": s.canon = d.get("href")
        if t == "title": s._t = True
        if t == "script" and d.get("type") == "application/ld+json": s._ld = True; s.ld.append("")
    def handle_endtag(s, t):
        if t == "title": s._t = False
        if t == "h1": s._h1 = False
        if t == "script": s._ld = False
    def handle_data(s, data):
        if s._t: s.title += data
        if s._h1: s.h1text += data
        if s._ld: s.ld[-1] += data


def main():
    fails = []
    print("\n## Required + new URLs (expect 200)\n")
    print("| URL | Status |\n|---|---|")
    pages = {}
    for p in REQUIRED + NEW + LEGAL:
        code, _, body = fetch(p)
        pages[p] = body
        print(f"| {p} | {code} |")
        if code != 200: fails.append(f"{p} returned {code}")

    print("\n## Redirects (expect 301 to target)\n")
    print("| From | Status | To | OK |\n|---|---|---|---|")
    for src, dst in REDIRECTS:
        code, loc, _ = fetch(src)
        ok = code == 301 and loc == dst
        print(f"| {src} | {code} | {loc} | {'yes' if ok else 'NO'} |")
        if not ok: fails.append(f"redirect {src} -> {code} {loc}")

    print("\n## SEO per page\n")
    print("| URL | Title | H1 | Desc | Canonical OK |\n|---|---|---|---|---|")
    sitemap = (ROOT / "sitemap.xml").read_text()
    for p, body in pages.items():
        s = Scan(); s.feed(body)
        desc = s.meta.get("description") or ""
        canon_ok = s.canon == SITE + p
        print(f"| {p} | {s.title} | {s.h1text.strip()} | {len(desc)} | {'yes' if canon_ok else 'NO'} |")
        h1n = s.h.count(1)
        if h1n != 1: fails.append(f"{p}: {h1n} h1")
        for a, b in zip(s.h, s.h[1:]):
            if b > a + 1: fails.append(f"{p}: heading jump h{a}->h{b}"); break
        if not s.title: fails.append(f"{p}: no title")
        if not 150 <= len(desc) <= 160: fails.append(f"{p}: description {len(desc)} chars")
        if not canon_ok: fails.append(f"{p}: canonical {s.canon}")
        if s.meta.get("robots") != "index, follow, max-image-preview:large": fails.append(f"{p}: robots {s.meta.get('robots')}")
        for k in ("og:title", "og:description", "og:url", "og:image", "og:type", "og:site_name"):
            if not s.meta.get(k): fails.append(f"{p}: missing {k}")
        if f"<loc>{SITE}{p}</loc>" not in sitemap: fails.append(f"{p}: not in sitemap")
        dup = {i for i in s.ids if s.ids.count(i) > 1}
        if dup: fails.append(f"{p}: duplicate ids {sorted(dup)[:3]}")
        for im in s.imgs:
            if not (im.get("alt") or "").strip(): fails.append(f"{p}: img without alt {im.get('src','')[:50]}")
            if not (im.get("width") and im.get("height")): fails.append(f"{p}: img without width/height")
        # JSON-LD structure
        for raw in s.ld:
            try:
                g = json.loads(raw)["@graph"]
            except Exception as ex:
                fails.append(f"{p}: JSON-LD parse {ex}"); continue
            types = {n["@type"] for n in g}
            biz = next((n for n in g if n["@type"] == "HomeAndConstructionBusiness"), None)
            if not biz: fails.append(f"{p}: no HomeAndConstructionBusiness")
            else:
                for k in ("name", "url", "telephone", "email", "address", "areaServed", "founder", "sameAs"):
                    if k not in biz: fails.append(f"{p}: business missing {k}")
            if p != "/" and "BreadcrumbList" not in types: fails.append(f"{p}: no BreadcrumbList")
            if p in NEW and not {"Service", "FAQPage"} <= types: fails.append(f"{p}: missing Service/FAQPage")
            if types & {"Review", "AggregateRating"} or '"aggregateRating"' in raw: fails.append(f"{p}: has review schema")
            for n in g:
                if n["@type"] == "FAQPage":
                    for q in n["mainEntity"]:
                        if q["@type"] != "Question" or q["acceptedAnswer"]["@type"] != "Answer":
                            fails.append(f"{p}: bad FAQ node")
        # internal links resolve
        for href in s.links:
            if href.startswith(("http", "mailto:", "tel:", "#")): continue
            path = href.split("#")[0]
            if not path: continue
            code, _, _ = fetch(path) if path not in pages else (200, None, None)
            if code != 200: fails.append(f"{p}: link {href} -> {code}")
        # strict HTML parse
        parser = html5lib.HTMLParser(strict=False)
        parser.parse(body)
        errs = [e for e in parser.errors if e[1] not in ("unknown-doctype",)]
        if errs: fails.append(f"{p}: {len(errs)} HTML parse errors, first {errs[0]}")

    # banned copy across all pages (outside the verbatim review blockquotes)
    banned = ["elevate your space", "transform your vision", "unlock", "nestled", "fast-paced world", "kankaee", "across chicago"]
    for p, body in pages.items():
        text = re.sub(r"<blockquote>.*?</blockquote>", "", body, flags=re.S).lower()
        text = re.sub(r"<script.*?</script>", "", text, flags=re.S)
        for b in banned:
            if b in text: fails.append(f"{p}: banned phrase '{b}'")
        if "seamless" in text: fails.append(f"{p}: 'seamless' outside a review quote")

    print(f"\n## Result: {len(pages)} pages checked, {len(REDIRECTS)} redirects, {len(fails)} failures")
    for f in fails[:60]:
        print(" -", f)
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
