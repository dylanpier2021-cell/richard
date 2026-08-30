#!/usr/bin/env python3
"""Crawl the live WordPress site and download every image under wp-content/uploads.

STATUS: written but NOT run in the build environment — rdiluxuryinteriors.com is
blocked by that environment's network egress policy. Run it from a machine with
normal internet access:

    python3 tools/fetch-live-assets.py                 # download + report
    python3 tools/fetch-live-assets.py --optimize      # then optimise in place

What it does
  1. Fetches the page list below plus any same-host page it discovers that looks
     like a project post, so new /projectposts/* pages are picked up automatically.
  2. Extracts image URLs from <img src>, <img srcset>, <source srcset>,
     inline style="background-image:url(...)" and og:image meta tags.
  3. Collapses WordPress's generated size variants (foo-1024x683.jpg,
     foo-scaled.jpg) back to the original upload, so we fetch full resolution once.
  4. Saves into assets/images/ under a descriptive, slugified filename derived
     from the upload name, and writes tools/downloaded-assets.json mapping each
     local file back to its source URL, alt text and the page it appeared on.

Only stdlib is used, so there is nothing to install.
"""
import argparse, json, os, pathlib, re, subprocess, sys, time
import urllib.parse as up
import urllib.request as ur
from html.parser import HTMLParser

SITE = "https://rdiluxuryinteriors.com"
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "images"
REPORT = ROOT / "tools" / "downloaded-assets.json"

SEED_PATHS = [
    "/", "/about/", "/projects/", "/testimonials/", "/contact/",
    "/projects/projects-commercial/", "/projects/projects-residential/",
    "/projectposts/bom/", "/projectposts/bronze-owl/", "/projectposts/ess-a-bagel/",
    "/projectposts/lets-meat-bbq/", "/projectposts/metro-marche/",
    "/projectposts/mulberry-vine/", "/projectposts/murrays-cheese/",
    "/projectposts/oiji/", "/projectposts/ongi/", "/projectposts/sushiritto/",
    "/veggie-grill/",
    "/projectposts/coventry/", "/projectposts/green/", "/projectposts/ironwood/",
    "/projectposts/3647/", "/projectposts/pulaski/", "/projectposts/3642/",
    "/projectposts/mulberry/", "/projectposts/bradford/",
]

UA = "Mozilla/5.0 (compatible; RDI-site-migration/1.0)"
UPLOADS_RE = re.compile(r"wp-content/uploads/", re.I)
# WordPress appends -WxH before the extension for generated sizes, and -scaled
# for its large-image handling. Both point back at one original upload.
SIZE_SUFFIX_RE = re.compile(r"-\d{2,5}x\d{2,5}(?=\.[a-z]{3,4}$)", re.I)
SCALED_RE = re.compile(r"-scaled(?=\.[a-z]{3,4}$)", re.I)
IMG_EXT_RE = re.compile(r"\.(jpe?g|png|webp|gif|avif|svg)$", re.I)
PROJECT_HINT_RE = re.compile(r"/(projectposts|projects|project)/", re.I)


class Extractor(HTMLParser):
    """Pull image URLs (with alt text) and same-host links out of one page."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.images = []   # (url, alt)
        self.links = []

    def _add_srcset(self, value, alt):
        for part in value.split(","):
            url = part.strip().split(" ")[0].strip()
            if url:
                self.images.append((url, alt))

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        style = a.get("style") or ""
        if "url(" in style:
            for m in re.finditer(r"url\(\s*['\"]?([^'\")]+)", style):
                self.images.append((m.group(1), a.get("alt", "")))

        if tag == "img":
            alt = a.get("alt", "") or ""
            for key in ("src", "data-src", "data-lazy-src"):
                if a.get(key):
                    self.images.append((a[key], alt))
            for key in ("srcset", "data-srcset", "data-lazy-srcset"):
                if a.get(key):
                    self._add_srcset(a[key], alt)
        elif tag == "source" and a.get("srcset"):
            self._add_srcset(a["srcset"], "")
        elif tag == "meta" and a.get("property") in ("og:image", "twitter:image"):
            if a.get("content"):
                self.images.append((a["content"], ""))
        elif tag == "a" and a.get("href"):
            self.links.append(a["href"])


def fetch(url, retries=4):
    """GET with exponential backoff — the live host rate-limits bursts."""
    delay = 2
    for attempt in range(retries):
        try:
            req = ur.Request(url, headers={"User-Agent": UA})
            with ur.urlopen(req, timeout=45) as r:
                return r.read(), r.headers.get("Content-Type", "")
        except Exception as err:
            if attempt == retries - 1:
                print(f"    ! failed {url}: {err}", file=sys.stderr)
                return None, None
            time.sleep(delay)
            delay *= 2
    return None, None


def canonical_upload(url):
    """Strip WordPress size suffixes so variants collapse to one original."""
    url = url.split("?")[0].split("#")[0]
    url = SIZE_SUFFIX_RE.sub("", url)
    url = SCALED_RE.sub("", url)
    return url


def slugify(url):
    """assets/images/<descriptive-name>.<ext> from the upload's own filename."""
    name = up.unquote(os.path.basename(up.urlparse(url).path))
    stem, ext = os.path.splitext(name)
    stem = re.sub(r"[^a-zA-Z0-9]+", "-", stem).strip("-").lower()
    stem = re.sub(r"-(scaled|copy|final|\d{1,2})$", "", stem) or "image"
    return f"{stem}{ext.lower()}"


def crawl():
    seen_pages, queue = set(), [up.urljoin(SITE, p) for p in SEED_PATHS]
    found = {}   # canonical image url -> {alt, pages[]}

    while queue:
        page = queue.pop(0)
        if page in seen_pages:
            continue
        seen_pages.add(page)
        print(f"  crawling {page}")

        body, ctype = fetch(page)
        if not body or "html" not in (ctype or ""):
            continue

        ex = Extractor()
        try:
            ex.feed(body.decode("utf-8", "replace"))
        except Exception as err:
            print(f"    ! parse error: {err}", file=sys.stderr)
            continue

        for raw, alt in ex.images:
            absolute = up.urljoin(page, raw)
            if not UPLOADS_RE.search(absolute) or not IMG_EXT_RE.search(absolute.split("?")[0]):
                continue
            key = canonical_upload(absolute)
            entry = found.setdefault(key, {"alt": "", "pages": []})
            if alt and not entry["alt"]:
                entry["alt"] = alt.strip()
            if page not in entry["pages"]:
                entry["pages"].append(page)

        # Follow same-host project pages we have not queued yet.
        for href in ex.links:
            absolute = up.urljoin(page, href).split("#")[0]
            if up.urlparse(absolute).netloc != up.urlparse(SITE).netloc:
                continue
            if PROJECT_HINT_RE.search(absolute) and absolute not in seen_pages:
                queue.append(absolute)

    return found


def download(found):
    OUT.mkdir(parents=True, exist_ok=True)
    report, used = {}, {}

    for url, meta in sorted(found.items()):
        name = slugify(url)
        # Two different uploads can slugify identically; keep both.
        if name in used and used[name] != url:
            stem, ext = os.path.splitext(name)
            n = 2
            while f"{stem}-{n}{ext}" in used:
                n += 1
            name = f"{stem}-{n}{ext}"
        used[name] = url

        dest = OUT / name
        if dest.exists():
            print(f"  = {name} (already present)")
        else:
            data, _ = fetch(url)
            if not data:
                continue
            dest.write_bytes(data)
            print(f"  + {name}  ({len(data) // 1024} KB)")

        report[name] = {"source": url, "alt": meta["alt"], "pages": meta["pages"]}

    REPORT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--optimize", action="store_true",
                    help="run tools/optimize-images.sh after downloading")
    args = ap.parse_args()

    print("Crawling", SITE)
    found = crawl()
    print(f"\nFound {len(found)} unique uploads. Downloading into {OUT}\n")
    report = download(found)

    print(f"\nWrote {len(report)} files. Manifest: {REPORT.relative_to(ROOT)}")
    print("\nNext steps:")
    print("  1. Rename downloads to the slugs in tools/image-manifest.json")
    print("     (or edit the manifest to point at the real filenames).")
    print("  2. python3 tools/make-placeholders.py   # fills any slot still empty")
    print("  3. ./tools/optimize-images.sh           # WebP + responsive sizes")
    print("  4. python3 tools/build_site.py          # re-render the HTML")

    if args.optimize:
        subprocess.run([str(ROOT / "tools" / "optimize-images.sh")], check=False)


if __name__ == "__main__":
    main()
