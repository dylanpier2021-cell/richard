#!/usr/bin/env python3
"""Turn the deduped photo inventory into site-ready project galleries.

Reads tools/photo-inventory.json (from tools/prepare-photos.py), then for each
project copies up to GALLERY_CAP photos into assets/images/ under stable SEO
slugs ({project}-{nn}.jpg), records each image's true dimensions and alt text
in tools/photo-registry.json, emits the responsive WebP/JPG sets, and rebuilds.

Alt text: defaults are generated from the project name and category; refine
individual entries in tools/photo-registry.json afterwards (the build reads it
on every run, so edits stick).

Usage:  python3 tools/ingest-projects.py [--cap N] [--no-build]
"""
import json, pathlib, re, subprocess, sys
from PIL import Image, ImageOps

ROOT = pathlib.Path(__file__).resolve().parent.parent
INVENTORY = ROOT / "tools" / "photo-inventory.json"
REGISTRY = ROOT / "tools" / "photo-registry.json"
OUT = ROOT / "assets" / "images"
GALLERY_CAP = 14

ROOM_HINTS = [
    (r"bar", "bar area"), (r"booth|banquette", "banquette seating"),
    (r"kitchen", "kitchen"), (r"bath", "bathroom"), (r"bed", "bedroom"),
    (r"dining", "dining area"), (r"entry|facade|exterior|front", "entrance"),
    (r"counter", "counter"), (r"lounge|living", "lounge"),
    (r"detail", "detail"), (r"patio|terrace", "terrace"),
]


def default_alt(name, category, src_name, index):
    """A descriptive default: project, what the filename hints at, the studio.
    Filename words like 'Bronze-Owl-bar-3.jpg' often carry a real room hint."""
    hint = ""
    lowered = src_name.lower()
    for pat, room in ROOM_HINTS:
        if re.search(pat, lowered):
            hint = f" — {room}"
            break
    kind = "residential interior" if category == "Residential" else "restaurant and hospitality interior"
    return (f"{name}{hint}, {kind} designed by RDI Luxury Interiors"
            f"{'' if hint else f', view {index}'}")


def main():
    cap = GALLERY_CAP
    if "--cap" in sys.argv:
        cap = int(sys.argv[sys.argv.index("--cap") + 1])
    if not INVENTORY.exists():
        sys.exit("Run tools/prepare-photos.py first.")
    inv = json.loads(INVENTORY.read_text())
    photo_dir = ROOT / inv["photo_dir"] if not pathlib.Path(inv["photo_dir"]).is_absolute() \
        else pathlib.Path(inv["photo_dir"])

    registry = json.loads(REGISTRY.read_text()) if REGISTRY.exists() else {}
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0

    for slug, proj in inv["projects"].items():
        files = proj["files"][:cap]
        gallery = []
        for i, src_name in enumerate(files, start=1):
            src = photo_dir / src_name
            if not src.exists():
                print(f"  ! missing {src_name}, skipped")
                continue
            out_slug = f"{slug}-{i:02d}"
            dest = OUT / f"{out_slug}.jpg"
            try:
                im = Image.open(src)
                # Bake in EXIF orientation before stripping metadata — camera
                # originals otherwise land sideways once re-saved.
                im = ImageOps.exif_transpose(im)
                im = im.convert("RGB")
                # Master capped at 1600 wide: the optimizer's largest emit.
                if im.width > 1600:
                    im = im.resize((1600, round(im.height * 1600 / im.width)),
                                   Image.LANCZOS)
                im.save(dest, "JPEG", quality=88, optimize=True, progressive=True)
            except Exception as e:
                print(f"  ! {src_name}: {e}")
                continue
            entry = registry.get(out_slug, {})
            entry.update({
                "source": src_name,
                "width": im.width, "height": im.height,
                "alt": entry.get("alt") or default_alt(
                    proj["name"], proj["category"], src_name, i),
            })
            registry[out_slug] = entry
            gallery.append(out_slug)
            total += 1
        if gallery:
            print(f"  {proj['name']:20} {len(gallery)} photos ingested")

    REGISTRY.write_text(json.dumps(registry, indent=2, ensure_ascii=False) + "\n",
                        encoding="utf-8")
    print(f"\n{total} masters written; registry -> {REGISTRY.relative_to(ROOT)}")

    if "--no-build" not in sys.argv:
        print("\nOptimising (this is the slow part)...")
        subprocess.run([str(ROOT / "tools" / "optimize-images.sh")], check=True)
        subprocess.run([sys.executable, str(ROOT / "tools" / "build_site.py")], check=True)


if __name__ == "__main__":
    main()
