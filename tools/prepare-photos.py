#!/usr/bin/env python3
"""Dedupe and sort the downloaded photo dump, per project.

Input:  a directory of WordPress-named originals (default tools/rdi-photos/).
Output: tools/photo-inventory.json mapping each project slug to its ordered,
        deduplicated file list, plus a report of anything unmatched.

Dedupe rules (in order):
  1. "Name-12.jpg" + "Name-12-scaled.jpg"  -> keep the -scaled one (it is the
     full-resolution original WordPress kept when the upload exceeded 2560px).
  2. "Ironwood-5.jpg" + "Ironwood-5-1.jpg" -> re-upload duplicates. If the
     bytes are identical, keep the shorter name; otherwise keep the larger
     file (higher resolution wins).

Sorting: files group to projects by filename prefix, longest alias first, so
"Mulberry-Vine-3.jpg" lands in Mulberry & Vine and never in Mulberry, and
"Oiji-Mi-NYC-2.jpg" in Oiji Mi NYC rather than Oiji. Within a project, files
order by their trailing number.

Usage:
  python3 tools/prepare-photos.py [photo-dir]           # dedupe + inventory
  python3 tools/prepare-photos.py [photo-dir] --sheets  # + contact sheets
"""
import hashlib, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEFAULT_DIR = ROOT / "tools" / "rdi-photos"
INVENTORY = ROOT / "tools" / "photo-inventory.json"
IMG_EXTS = {".jpg", ".jpeg", ".png", ".webp"}

# slug -> (display name, category, filename aliases). Aliases are matched
# case-insensitively against the start of the normalised filename, longest
# alias across ALL projects first, so overlapping names resolve correctly.
PROJECTS = {
    # Residential
    "ruthrauff":      ("Ruthrauff",        "Residential", ["ruthrauff"]),
    "pulaski":        ("Pulaski",          "Residential", ["pulaski"]),
    "mulberry":       ("Mulberry",         "Residential", ["mulberry"]),
    "macadamia":      ("Macadamia",        "Residential", ["macadamia"]),
    "kendall":        ("Kendall",          "Residential", ["kendall"]),
    "ironwood":       ("Ironwood",         "Residential", ["ironwood"]),
    "green":          ("Green",            "Residential", ["green"]),
    "coventry":       ("Coventry",         "Residential", ["coventry"]),
    "bradford":       ("Bradford",         "Residential", ["bradford"]),
    # Commercial & Hospitality
    "bom":            ("BOM",              "Commercial & Hospitality", ["bom"]),
    "bronze-owl":     ("The Bronze Owl",   "Commercial & Hospitality", ["the-bronze-owl-interiors", "the-bronze-owl", "bronze-owl", "bronzeowl", "bronze"]),
    "ess-a-bagel":    ("Ess-a-Bagel",      "Commercial & Hospitality", ["ess-a-bagel", "essabagel", "ess"]),
    "lets-meat-bbq":  ("Let's Meat BBQ",   "Commercial & Hospitality", ["lets-meat-bbq", "lets-meat", "letsmeat"]),
    "metro-marche":   ("Metro Marché",     "Commercial & Hospitality", ["metro-marche", "metromarche", "metro"]),
    "mulberry-vine":  ("Mulberry & Vine",  "Commercial & Hospitality", ["mulberry-vine", "mulberry-and-vine", "mulberryvine"]),
    "murrays-cheese": ("Murray's Cheese",  "Commercial & Hospitality", ["murrays-cheese", "murrays", "murray"]),
    "oiji":           ("Oiji",             "Commercial & Hospitality", ["oiji"]),
    "oiji-mi-nyc":    ("Oiji Mi NYC",      "Commercial & Hospitality", ["oiji-mi-nyc", "oiji-mi", "oijimi"]),
    "ongi-broadway":  ("ONGI Broadway",    "Commercial & Hospitality", ["ongi-broadway", "ongi"]),
    "sea-lab":        ("Sea Lab",          "Commercial & Hospitality", ["sea-lab", "sealab"]),
    "sushiritto":     ("Sushiritto",       "Commercial & Hospitality", ["sushiritto"]),
    "sushiritto-nyc": ("Sushiritto NYC",   "Commercial & Hospitality", ["sushiritto-nyc", "sushirrito-nyc"]),
    "arabica":        ("Arabica",          "Commercial & Hospitality", ["arabica"]),
    "dr-smood":       ("Dr Smood",         "Commercial & Hospitality", ["dr-smood", "drsmood", "dr-smoods"]),
    "oath-pizza":     ("Oath Pizza",       "Commercial & Hospitality", ["oath-pizza", "oath"]),
    "salad-box":      ("Salad Box",        "Commercial & Hospitality", ["salad-box", "saladbox", "salad"]),
    "jungsik":        ("Jungsik",          "Commercial & Hospitality", ["jungsik"]),
    "veggie-grill":   ("Veggie Grill",     "Commercial & Hospitality", ["veggie-grill", "veggiegrill", "veggie"]),
}

# (alias, slug) pairs, longest alias first — the whole point: "sushiritto-nyc"
# must be tried before "sushiritto", "mulberry-vine" before "mulberry".
ALIAS_ORDER = sorted(
    ((alias, slug) for slug, (_, _, aliases) in PROJECTS.items() for alias in aliases),
    key=lambda t: -len(t[0]))


def norm(name):
    """Normalise a filename stem for matching: lowercase, punctuation -> '-'."""
    stem = re.sub(r"\.[a-z0-9]+$", "", name, flags=re.I)
    stem = re.sub(r"[^a-z0-9]+", "-", stem.lower()).strip("-")
    return stem


def md5(path, _cache={}):
    if path not in _cache:
        _cache[path] = hashlib.md5(path.read_bytes()).hexdigest()
    return _cache[path]


def dedupe(files):
    """Apply the two dedupe rules. Returns (kept, dropped) name lists."""
    by_stem = {f.name: f for f in files}
    dropped = {}

    # Rule 1: base vs -scaled — prefer -scaled.
    for f in list(files):
        m = re.match(r"^(.*)-scaled(\.[A-Za-z0-9]+)$", f.name)
        if not m:
            continue
        base = m.group(1) + m.group(2)
        if base in by_stem and base not in dropped:
            dropped[base] = f"superseded by {f.name}"

    # Rule 2: "X-1.jpg" beside "X.jpg" (and X-2, X-3 ... re-uploads).
    for f in list(files):
        if f.name in dropped:
            continue
        m = re.match(r"^(.*?)-(\d)(\.[A-Za-z0-9]+)$", f.name)
        if not m:
            continue
        base_name = m.group(1) + m.group(3)
        base = by_stem.get(base_name)
        # Only treat single-digit suffixes as re-uploads, and only when the
        # base exists — "Ironwood-5.jpg" itself has a numeric photo index and
        # must never be collapsed into "Ironwood.jpg" (which doesn't exist).
        if base is None or base.name in dropped:
            continue
        # Identical bytes: keep the canonical (shorter) name.
        if md5(base) == md5(f):
            dropped[f.name] = f"identical to {base.name}"
        elif f.stat().st_size > base.stat().st_size:
            dropped[base.name] = f"smaller than {f.name}"
        else:
            dropped[f.name] = f"smaller than {base.name}"

    kept = [f for f in files if f.name not in dropped]
    return kept, dropped


def assign(kept):
    """Group kept files by project via longest-alias prefix match."""
    groups = {slug: [] for slug in PROJECTS}
    unmatched = []
    for f in kept:
        stem = norm(f.name)
        # Brand marks ride along in the dump under project prefixes
        # (Sushiritto-Logo.png); they are not gallery photographs.
        if "logo" in stem:
            unmatched.append(f.name)
            continue
        for alias, slug in ALIAS_ORDER:
            if stem == alias or stem.startswith(alias + "-"):
                groups[slug].append(f.name)
                break
        else:
            unmatched.append(f.name)

    def photo_index(name):
        nums = re.findall(r"(\d+)", name)
        return (int(nums[-1]) if nums else 0, name)

    for slug in groups:
        groups[slug].sort(key=photo_index)
    return groups, unmatched


def contact_sheets(photo_dir, groups):
    """One indexed grid JPEG per project so a human (or Claude) can pick
    heroes and write alt text without opening hundreds of files."""
    from PIL import Image, ImageDraw
    out_dir = ROOT / "tools" / "contact-sheets"
    out_dir.mkdir(exist_ok=True)
    for slug, names in groups.items():
        if not names:
            continue
        cols, thumb = 6, 300
        rows = (len(names) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * thumb, rows * (thumb + 26)), (20, 17, 13))
        d = ImageDraw.Draw(sheet)
        for i, name in enumerate(names):
            try:
                im = Image.open(photo_dir / name).convert("RGB")
                im.thumbnail((thumb, thumb))
            except Exception:
                continue
            x, y = (i % cols) * thumb, (i // cols) * (thumb + 26)
            sheet.paste(im, (x + (thumb - im.width) // 2, y + (thumb - im.height) // 2))
            d.text((x + 4, y + thumb + 4), f"[{i}] {name[:40]}", fill=(214, 184, 127))
        sheet.save(out_dir / f"{slug}.jpg", quality=80)
        print(f"  sheet: {slug}.jpg ({len(names)} photos)")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    photo_dir = pathlib.Path(args[0]) if args else DEFAULT_DIR
    if not photo_dir.is_dir():
        sys.exit(f"{photo_dir} does not exist.")
    files = sorted(p for p in photo_dir.iterdir() if p.suffix.lower() in IMG_EXTS)
    print(f"{len(files)} images in {photo_dir}")

    kept, dropped = dedupe(files)
    print(f"dedupe: kept {len(kept)}, dropped {len(dropped)}")
    for name, why in sorted(dropped.items())[:12]:
        print(f"  - {name}  ({why})")
    if len(dropped) > 12:
        print(f"  ... and {len(dropped) - 12} more")

    groups, unmatched = assign(kept)
    print("\nper project:")
    for slug, names in groups.items():
        flag = "" if names else "   <- NO PHOTOS"
        print(f"  {PROJECTS[slug][0]:20} {len(names):4}{flag}")
    if unmatched:
        print(f"\nUNMATCHED ({len(unmatched)}):")
        for n in unmatched[:20]:
            print(f"  ? {n}")

    INVENTORY.write_text(json.dumps({
        "photo_dir": str(photo_dir.relative_to(ROOT)) if photo_dir.is_relative_to(ROOT) else str(photo_dir),
        "projects": {slug: {"name": PROJECTS[slug][0], "category": PROJECTS[slug][1],
                            "files": names}
                     for slug, names in groups.items()},
        "unmatched": unmatched,
        "dropped": dropped,
    }, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"\ninventory -> {INVENTORY.relative_to(ROOT)}")

    if "--sheets" in sys.argv:
        contact_sheets(photo_dir, groups)


if __name__ == "__main__":
    main()
