#!/usr/bin/env python3
"""Build /images/ from the real photo dump (rdi-photos/).

Every served image is a WebP at 480/800/1200 px wide; images used as heroes also
get a 1920 px version. Sources are the owner's originals; EXIF orientation is
baked in. Output is described in tools/images.json (dims, widths, alt text),
which tools/build.py reads so every <img> carries width/height and alt.

  python3 tools/build_images.py            # incremental (skips existing files)
  python3 tools/build_images.py --force    # re-encode everything
"""
import json, pathlib, sys
from multiprocessing import Pool
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
SRC = ROOT / "rdi-photos"
OUT = ROOT / "images"
TOOLS = ROOT / "tools"
CONTENT_WIDTHS = [480, 800, 1200]
HERO_WIDTH = 1920
GALLERY_CAP = 12

# Live project slug -> registry prefixes holding its photos.
PROJECT_SOURCES = {
    "3642": ["ruthrauff"], "3647": ["macadamia"], "ongi": ["ongi-broadway"],
    "oiji": ["oiji", "oiji-mi-nyc"],
}
LIVE_SLUGS = ["bradford", "mulberry", "3642", "pulaski", "3647", "ironwood", "green",
              "coventry", "bom", "bronze-owl", "ess-a-bagel", "lets-meat-bbq",
              "metro-marche", "mulberry-vine", "murrays-cheese", "oiji", "ongi", "sea-lab",
              "sushiritto", "arabica", "dr-smood", "oath-pizza", "salad-box", "veggie-grill"]

# Images that open a page full-bleed (home slideshow, page heroes).
HERO_KEYS = {
    "bronze-owl-01", "bradford-01", "murrays-cheese-06", "mulberry-01", "oiji-mi-nyc-02",
    "bom-06", "ongi-broadway-09", "murrays-cheese-04", "bronze-owl-04", "mulberry-02",
    "ironwood-07", "bradford-04", "coventry-04", "coventry-09", "macadamia-05",
    "ruthrauff-14", "bradford-02", "pulaski-13", "macadamia-03", "ruthrauff-01",
    "coventry-13", "green-01",
}

# Alt text for the before/after sets, written from the photographs themselves.
PLAN_ALTS = {
    "bradford": {
        "after": ["Finished kitchen with white shaker cabinets in the Bradford new build",
                  "Fireplace wall with marble surround and wood mantel at Bradford",
                  "Bathroom vanity, mirror and light bar at Bradford",
                  "Glass-door tiled shower at Bradford",
                  "Staircase with stained treads and white risers at Bradford",
                  "Exterior of the finished Bradford home",
                  "Walk-in closet shelving at Bradford",
                  "Kitchen island and pendant light at Bradford",
                  "Kitchen cabinet run at Bradford",
                  "Double vanity in the Bradford primary bath",
                  "Bedroom closet with white bifold doors at Bradford",
                  "Bedroom with new plank flooring at Bradford"],
        "before": ["Bradford during construction, drywall up and floors papered",
                   "Open ceiling joists at Bradford before drywall",
                   "Framed interior walls at Bradford before drywall",
                   "Framed bonus room at Bradford",
                   "Taped drywall at Bradford before paint",
                   "Bradford fireplace before the surround and mantel went in"],
    },
    "mulberry": {
        "after": ["Dining room with brick wall and new flooring at Mulberry",
                  "Corner brick fireplace with new floor and fresh walls at Mulberry",
                  "Dining room table set by the windows at Mulberry",
                  "Living room with new plank floor at Mulberry",
                  "Dining room with brick feature wall at Mulberry",
                  "Sitting area with new flooring at Mulberry",
                  "Open living space with new flooring at Mulberry",
                  "Room with ceiling fan and repainted walls at Mulberry",
                  "Dining room from the doorway at Mulberry",
                  "Bedroom with new carpet at Mulberry"],
        "before": ["Mulberry dining room before, with wallpaper and the original carpet",
                   "Mulberry living room before, with built-in bookcases and green carpet",
                   "Mulberry living room before the remodel",
                   "Mulberry den before the remodel",
                   "Mulberry fireplace corner with the floor down to the subfloor",
                   "Mulberry walls in new drywall during the remodel"],
    },
    "green": {
        "after": ["Green bathroom tiled floor to ceiling in pink, with the window",
                  "Pink wall tile set in the Green bathroom",
                  "Tiled walls and ceiling line in the Green bathroom",
                  "New pink floor tile in the Green bathroom"],
        "before": ["Green bathroom stripped to the substrate before tiling",
                   "Green bathroom with patched backer board before tile",
                   "Green bathroom during demolition",
                   "Green bathroom shower wall with plumbing exposed"],
    },
}


def jobs():
    registry = json.loads((TOOLS / "photo-registry.json").read_text())
    plan = json.loads((TOOLS / "before-after-plan.json").read_text())
    manifest, todo = {}, []

    def add(key, src, alt, project, kind):
        manifest[key] = {"source": src, "alt": alt, "project": project, "kind": kind}
        todo.append((key, src, key in HERO_KEYS))

    for slug in LIVE_SLUGS:
        if slug in plan:
            p = plan[slug]
            for i, (src, alt) in enumerate(zip(p["after"], PLAN_ALTS[slug]["after"]), 1):
                add(f"{slug}-{i:02d}", src, alt, slug, "after")
            for i, (src, alt) in enumerate(zip(p["before"], PLAN_ALTS[slug]["before"]), 1):
                add(f"{slug}-before-{i:02d}", src, alt, slug, "before")
            continue
        count = 0
        for prefix in PROJECT_SOURCES.get(slug, [slug]):
            keys = sorted(k for k in registry if k.rsplit("-", 1)[0] == prefix)
            keys = [k for k in keys if not registry[k].get("hidden")]
            hero = next((k for k in keys if registry[k].get("hero")), None)
            if hero:
                keys.remove(hero); keys.insert(0, hero)
            for k in keys:
                if count >= GALLERY_CAP:
                    break
                add(k, registry[k]["source"], registry[k]["alt"], slug, "after")
                count += 1
    return manifest, todo


def encode(job):
    key, src, hero = job
    force = "--force" in sys.argv
    widths = CONTENT_WIDTHS + ([HERO_WIDTH] if hero else [])
    im = Image.open(SRC / src)
    if im.format == "JPEG":
        im.draft("RGB", (2400, 2400))          # fast decode of huge originals
    im = ImageOps.exif_transpose(im).convert("RGB")
    made = []
    for w in widths:
        if w > im.width and w != widths[0]:
            continue
        out = OUT / f"{key}-{w}.webp"
        if not out.exists() or force:
            tw = min(w, im.width)
            r = im.resize((tw, round(im.height * tw / im.width)), Image.LANCZOS)
            r.save(out, "WEBP", quality=70 if w == HERO_WIDTH else 74, method=4)
        made.append(w)
    return key, im.width, im.height, made


def main():
    OUT.mkdir(exist_ok=True)
    manifest, todo = jobs()
    with Pool(4) as pool:
        for n, (key, w, h, made) in enumerate(pool.imap_unordered(encode, todo), 1):
            top = max(made)
            manifest[key].update({"width": top, "height": round(h * min(top, w) / w),
                                  "widths": sorted(made)})
            if n % 40 == 0:
                print(f"  {n}/{len(todo)}", flush=True)
    (TOOLS / "images.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n")
    print(f"{len(manifest)} images -> {OUT.relative_to(ROOT)}/  (manifest tools/images.json)")


if __name__ == "__main__":
    main()
