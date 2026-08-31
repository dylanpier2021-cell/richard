#!/usr/bin/env python3
"""Bridge between the photo downloader and the site.

tools/download_rdi_photos.py leaves full-res originals in tools/rdi-photos/
under their WordPress filenames. The site's HTML expects the slugs declared in
tools/image-manifest.json. This script connects the two:

  1. python3 tools/ingest-photos.py --scan
       Lists every downloaded photo and every manifest slot, and writes a
       mapping template at tools/photo-mapping.json. Fill in the "file" value
       for each slot you want backed by a real photo (leave "" to keep the
       generated art for that slot).

  2. python3 tools/ingest-photos.py --apply
       Copies each mapped photo into assets/images/<slug>.jpg, then runs
       tools/optimize-images.sh (responsive WebP/JPG under 200KB) and
       tools/build_site.py. Slots left unmapped keep their current imagery.

Safe to re-run; --apply only touches mapped slugs.
"""
import argparse, json, pathlib, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PHOTOS = ROOT / "tools" / "rdi-photos"
MAPPING = ROOT / "tools" / "photo-mapping.json"
MANIFEST = json.loads((ROOT / "tools" / "image-manifest.json").read_text())
OUT = ROOT / "assets" / "images"

IMG_EXTS = {".jpg", ".jpeg", ".png", ".webp"}


def slots():
    for spec in MANIFEST["images"]:
        yield spec["slug"], spec["alt"]
    for spec in MANIFEST["before_after"]:
        yield f"{spec['slug']}-before", spec["before_alt"]
        yield f"{spec['slug']}-after", spec["after_alt"]


def scan():
    if not PHOTOS.is_dir():
        sys.exit(f"No {PHOTOS.relative_to(ROOT)}/ yet - run tools/download_rdi_photos.py first "
                 "(on a machine with normal internet access).")
    files = sorted(p.name for p in PHOTOS.iterdir() if p.suffix.lower() in IMG_EXTS)
    print(f"{len(files)} downloaded photos in {PHOTOS.relative_to(ROOT)}/\n")

    existing = json.loads(MAPPING.read_text()) if MAPPING.exists() else {}
    mapping = {}
    for slug, alt in slots():
        mapping[slug] = {
            "file": existing.get(slug, {}).get("file", ""),
            "_wants": alt,
        }
    MAPPING.write_text(json.dumps(mapping, indent=2) + "\n", encoding="utf-8")
    print(f"Mapping template written to {MAPPING.relative_to(ROOT)}")
    print('Fill each "file" with a filename from the list below, then run --apply.\n')
    for f in files:
        print(f"  {f}")


def apply():
    if not MAPPING.exists():
        sys.exit("Run --scan first to create tools/photo-mapping.json.")
    mapping = json.loads(MAPPING.read_text())
    copied = 0
    for slug, entry in mapping.items():
        name = (entry.get("file") or "").strip()
        if not name:
            continue
        src = PHOTOS / name
        if not src.exists():
            print(f"  ! {slug}: {name} not found in {PHOTOS.relative_to(ROOT)}/ - skipped")
            continue
        # Everything lands as the slug's .jpg master; the optimizer emits the
        # responsive JPG + WebP set from it, overwriting the generated art.
        # PIL (not a bare copy) so EXIF orientation is baked in and PNG/WebP
        # originals convert along the way.
        dest = OUT / f"{slug}.jpg"
        from PIL import Image, ImageOps
        im = ImageOps.exif_transpose(Image.open(src)).convert("RGB")
        if im.width > 1600:
            im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
        im.save(dest, "JPEG", quality=88, optimize=True, progressive=True)
        print(f"  {slug}  <-  {name}")
        copied += 1

    if not copied:
        sys.exit("No slots mapped - edit tools/photo-mapping.json first.")
    print(f"\n{copied} slots filled. Optimising + rebuilding...")
    subprocess.run([str(ROOT / "tools" / "optimize-images.sh")], check=True)
    subprocess.run([sys.executable, str(ROOT / "tools" / "build_site.py")], check=True)
    print("Done - review with: python3 -m http.server 8099")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--scan", action="store_true")
    g.add_argument("--apply", action="store_true")
    args = ap.parse_args()
    scan() if args.scan else apply()
