#!/usr/bin/env python3
"""
RDI Luxury Interiors — full photo downloader
Run:  python3 download_rdi_photos.py
Downloads EVERY full-resolution image from rdiluxuryinteriors.com
into a folder called rdi-photos/ next to this script.

Method 1: WordPress media library API (gets everything, even projects
          hidden behind "Load More" buttons)
Method 2: Fallback page crawler if the API is blocked
No installs needed — pure Python standard library.
"""

import json
import os
import re
import sys
import urllib.request

SITE = "https://rdiluxuryinteriors.com"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "rdi-photos")
HEADERS = {"User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15) AppleWebKit/537.36"}

PAGES = [
    "/", "/about/", "/contact/", "/testimonials/",
    "/projects/", "/projects/projects-commercial/", "/projects/projects-residential/",
    "/projectposts/bom/", "/projectposts/bronze-owl/", "/projectposts/ess-a-bagel/",
    "/projectposts/lets-meat-bbq/", "/projectposts/metro-marche/", "/projectposts/mulberry-vine/",
    "/projectposts/murrays-cheese/", "/projectposts/oiji/", "/projectposts/ongi/",
    "/projectposts/sushiritto/", "/veggie-grill/",
    "/projectposts/coventry/", "/projectposts/green/", "/projectposts/ironwood/",
    "/projectposts/3647/", "/projectposts/pulaski/", "/projectposts/3642/",
    "/projectposts/mulberry/", "/projectposts/bradford/",
]

def get(url):
    req = urllib.request.Request(url, headers=HEADERS)
    return urllib.request.urlopen(req, timeout=30).read()

def save(url, done):
    # strip WordPress size suffix (-768x512 etc.) to get the original
    url = re.sub(r"-\d{2,4}x\d{2,4}(\.\w{3,4})$", r"\1", url)
    if url in done:
        return
    done.add(url)
    name = url.split("/")[-1].split("?")[0]
    path = os.path.join(OUT, name)
    if os.path.exists(path):
        return
    try:
        data = get(url)
        if len(data) < 5000:  # skip icons/tiny junk
            return
        with open(path, "wb") as f:
            f.write(data)
        print(f"  + {name}  ({len(data)//1024} KB)")
    except Exception as e:
        print(f"  ! {name}: {e}")

def method_media_api(done):
    print("\n- Method 1: WordPress media library -")
    page, found = 1, 0
    while True:
        url = f"{SITE}/wp-json/wp/v2/media?per_page=100&page={page}"
        try:
            items = json.loads(get(url))
        except Exception as e:
            if page == 1:
                print(f"  media API unavailable ({e})")
            return found
        if not items:
            return found
        for it in items:
            src = it.get("source_url", "")
            mime = it.get("mime_type", "")
            if src and mime.startswith("image/"):
                save(src, done)
                found += 1
        page += 1

def method_crawl(done):
    print("\n- Method 2: crawling site pages -")
    pat = re.compile(r"https://rdiluxuryinteriors\.com/wp-content/uploads/[^\s\"'\\)>]+?\.(?:jpe?g|png|webp)", re.I)
    for p in PAGES:
        try:
            html = get(SITE + p).decode("utf-8", "ignore")
            for m in set(pat.findall(html)):
                save(m, done)
        except Exception as e:
            print(f"  page {p}: {e}")

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    done = set()
    n = method_media_api(done)
    if n == 0:
        method_crawl(done)
    else:
        method_crawl(done)  # sweep pages too, catches anything hotlinked
    total = len(os.listdir(OUT))
    print(f"\nDone - {total} photos in {OUT}")
    if total == 0:
        sys.exit("Nothing downloaded - send me the error output and I'll fix it.")
