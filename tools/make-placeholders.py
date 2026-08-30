#!/usr/bin/env python3
"""Generate on-brand placeholder imagery for any manifest slot the live-site
crawl has not filled yet.

Every output is visibly stamped PLACEHOLDER so nothing here can be mistaken for
a real RDI project photograph. Once tools/fetch-live-assets.py has downloaded
the genuine photos, re-run tools/optimize-images.sh and these are overwritten.
"""
import json, math, pathlib, subprocess, sys, hashlib
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "images"
MANIFEST = json.loads((ROOT / "tools" / "image-manifest.json").read_text())

INK, CHARCOAL, IVORY = (0x14, 0x11, 0x0d), (0x1e, 0x1a, 0x15), (0xf4, 0xef, 0xe6)
GOLD, LIGHT_BRASS, TAUPE = (0xb9, 0x94, 0x5a), (0xd6, 0xb8, 0x7f), (0x9a, 0x8f, 0x7d)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
RATIOS = {"16:9": (16, 9), "3:2": (3, 2), "4:5": (4, 5), "1:1": (1, 1)}


def font(path, size):
    return ImageFont.truetype(path, size)


def tracked(draw, xy, text, f, fill, tracking):
    """Draw uppercase text with wide letter-spacing, returning total width."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=f, fill=fill)
        x += draw.textlength(ch, font=f) + tracking
    return x - tracking - xy[0]


def tracked_width(draw, text, f, tracking):
    return sum(draw.textlength(c, font=f) for c in text) + tracking * (len(text) - 1)


def render(slug, label, title, ratio, w, variant=0, tag="PLACEHOLDER"):
    rw, rh = RATIOS[ratio]
    h = round(w * rh / rw)
    seed = int(hashlib.md5(f"{slug}{variant}".encode()).hexdigest()[:8], 16)

    img = Image.new("RGB", (w, h), INK)
    d = ImageDraw.Draw(img)

    # Soft diagonal wash from charcoal to ink so tiles are not flat black.
    for i in range(h):
        t = i / max(h - 1, 1)
        d.line([(0, i), (w, i)],
               fill=tuple(round(CHARCOAL[c] + (INK[c] - CHARCOAL[c]) * t) for c in range(3)))

    # Architectural line art: thin gold arcs + rule work, seeded per slug so
    # each image reads differently without looking random.
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    cx = w * (0.30 + 0.40 * ((seed >> 3) % 100) / 100)
    cy = h * (0.28 + 0.44 * ((seed >> 9) % 100) / 100)
    for k in range(4):
        r = w * (0.16 + 0.13 * k) * (0.85 + ((seed >> (k + 2)) % 30) / 100)
        g.ellipse([cx - r, cy - r, cx + r, cy + r], outline=GOLD, width=max(1, w // 900))
    step = h / 7
    for k in range(1, 7):
        y = step * k
        g.line([(w * 0.06, y), (w * (0.20 + 0.10 * ((seed >> k) % 6))), y],
               fill=GOLD, width=max(1, w // 1400))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=max(1, w // 260)))
    img = Image.blend(img, Image.blend(img, glow, 0.55), 0.30)
    d = ImageDraw.Draw(img)

    pad = round(w * 0.055)
    # Thin gold frame — the house rule.
    d.rectangle([pad, pad, w - pad, h - pad], outline=(0x3a, 0x30, 0x22),
                width=max(1, w // 1200))

    # Eyebrow label
    fl = font(SANS, max(9, round(w * 0.0155)))
    tracking = max(1.0, w * 0.0032)
    ly = pad + round(h * 0.055)
    tracked(d, (pad + round(w * 0.035), ly), label.upper(), fl, GOLD, tracking)
    lw = tracked_width(d, label.upper(), fl, tracking)
    d.line([(pad + round(w * 0.035), ly + fl.size * 1.9),
            (pad + round(w * 0.035) + lw, ly + fl.size * 1.9)],
           fill=(0x6b, 0x56, 0x33), width=max(1, w // 1600))

    # Title
    ft = font(SERIF, max(16, round(w * 0.052)))
    ty = h - pad - round(h * 0.20)
    d.text((pad + round(w * 0.035), ty), title, font=ft, fill=IVORY)

    # Honest stamp
    ftag = font(SANS, max(8, round(w * 0.0125)))
    ttrack = max(1.0, w * 0.0040)
    tw = tracked_width(d, tag, ftag, ttrack)
    tracked(d, (w - pad - round(w * 0.035) - tw, pad + round(h * 0.055)),
            tag, ftag, TAUPE, ttrack)
    return img


def save_variants(img, slug, widths, quality=(78, 82)):
    """Write WebP + JPG at each responsive width. Returns list of paths."""
    written = []
    base_w, base_h = img.size
    for tw in widths:
        if tw > base_w:
            continue
        th = round(base_h * tw / base_w)
        r = img.resize((tw, th), Image.LANCZOS)
        suffix = "" if tw == max(widths) or tw == base_w else f"-{tw}"
        jpg = OUT / f"{slug}{suffix}.jpg"
        webp = OUT / f"{slug}{suffix}.webp"
        r.save(jpg, "JPEG", quality=quality[0], optimize=True, progressive=True)
        r.save(webp, "WEBP", quality=quality[1], method=6)
        written += [jpg, webp]
    return written


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    widths = MANIFEST["widths"]
    made = 0

    for spec in MANIFEST["images"]:
        slug = spec["slug"]
        if (OUT / f"{slug}.jpg").exists() and "--force" not in sys.argv:
            continue
        img = render(slug, spec["label"], spec["title"], spec["ratio"], max(widths))
        save_variants(img, slug, widths)
        made += 1

    # Before/after pairs: the "before" reads deliberately duller.
    for spec in MANIFEST["before_after"]:
        for state in ("before", "after"):
            slug = f"{spec['slug']}-{state}"
            if (OUT / f"{slug}.jpg").exists() and "--force" not in sys.argv:
                continue
            img = render(slug, spec["label"], state.title(), "3:2", 1600,
                         variant=0 if state == "after" else 7)
            if state == "before":
                # Desaturate + darken so the slider reads at a glance.
                img = Image.blend(img.convert("L").convert("RGB"), img, 0.35)
                img = Image.eval(img, lambda p: int(p * 0.82))
            save_variants(img, slug, widths)
            made += 1

    # Open Graph card (1200x630).
    og = render("og", "RDI Luxury Interiors", "Timeless Elegance,", "16:9", 1200, tag="")
    og = og.crop((0, 0, 1200, 630))
    d = ImageDraw.Draw(og)
    d.text((round(1200 * 0.055) + round(1200 * 0.035), 630 - 150),
           "Crafted for You.", font=font(SERIF, round(1200 * 0.052)), fill=LIGHT_BRASS)
    og.save(OUT / "og-default.jpg", "JPEG", quality=84, optimize=True, progressive=True)

    print(f"generated {made} placeholder slots")


if __name__ == "__main__":
    main()
