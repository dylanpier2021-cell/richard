#!/usr/bin/env python3
"""Generate the site's art-directed abstract imagery.

These are NOT photographs and are not pretending to be. They are original
abstract compositions in the brand palette — soft light fields, architectural
line geometry, film grain — so the site reads as deliberately art-directed
rather than as a page full of grey boxes waiting for photos.

Replace them with real photography when it is available: put the real files in
assets/images/ under the slugs in tools/image-manifest.json, then run
tools/optimize-images.sh. Anything already present is skipped unless --force.
"""
import hashlib, json, math, pathlib, sys
import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "images"
MANIFEST = json.loads((ROOT / "tools" / "image-manifest.json").read_text())

# Brand palette, linear-ish RGB floats.
INK       = np.array([0x14, 0x11, 0x0d], float)
CHARCOAL  = np.array([0x1e, 0x1a, 0x15], float)
WARM_DEEP = np.array([0x2a, 0x22, 0x18], float)
GOLD      = np.array([0xb9, 0x94, 0x5a], float)
BRASS     = np.array([0xd6, 0xb8, 0x7f], float)
IVORY     = np.array([0xf4, 0xef, 0xe6], float)

RATIOS = {"16:9": (16, 9), "3:2": (3, 2), "4:5": (4, 5), "1:1": (1, 1)}

# Four compositional moods. Each slug is pinned to one deterministically, so
# the same image always regenerates identically and a gallery reads as a set.
MOODS = ("light-pool", "shafts", "arch", "strata")


def rng_for(slug, variant=0):
    seed = int(hashlib.sha256(f"{slug}:{variant}".encode()).hexdigest()[:12], 16)
    return np.random.default_rng(seed)


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def base_field(h, w, rng):
    """Warm diagonal wash — the ground every composition sits on."""
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = xx / max(w - 1, 1), yy / max(h - 1, 1)
    angle = rng.uniform(0.15, 0.85)
    t = smoothstep(u * angle + v * (1 - angle))
    field = INK[None, None, :] * (1 - t)[..., None] + CHARCOAL[None, None, :] * t[..., None]
    return field.astype(np.float32), u, v



def add_planes(field, u, v, rng):
    """Soft-edged tonal planes — a wall meeting a floor, a corner, a reveal.

    Pure light-on-gradient looked fine at card size but dissolved into an empty
    field when shown full-width. A horizon and a vertical break give the frame
    structure that survives being enlarged, without implying it is a photograph.
    """
    # Horizon: the floor plane sits darker than the wall above it.
    horizon = rng.uniform(0.58, 0.78)
    softness = rng.uniform(0.010, 0.045)
    below = smoothstep((v - horizon) / softness)
    field = field * (1.0 - below * rng.uniform(0.16, 0.30))[..., None]
    # A hairline of reflected light catches along the join.
    join = np.exp(-(((v - horizon) / 0.0022) ** 2))
    field = field + GOLD[None, None, :] * (join * rng.uniform(0.10, 0.22))[..., None]

    # Vertical break: a corner, a door reveal, the edge of a joinery run.
    if rng.random() < 0.75:
        edge = rng.uniform(0.18, 0.82)
        side = smoothstep((u - edge) / rng.uniform(0.006, 0.05))
        shade = rng.uniform(0.10, 0.22)
        field = field * (1.0 - (side if rng.random() < 0.5 else 1 - side) * shade)[..., None]
    return field


def add_light(field, u, v, rng, cx, cy, radius, strength, colour=BRASS):
    """A soft elliptical pool of warm light — the single most important move:
    it is what makes the frame feel like a photographed room rather than a fill."""
    aspect = rng.uniform(0.7, 1.5)
    d = np.sqrt(((u - cx) * aspect) ** 2 + (v - cy) ** 2) / radius
    falloff = np.exp(-(d ** 2) * 2.2)
    return field + colour[None, None, :] * (falloff * strength)[..., None]


def add_shafts(field, u, v, rng, count, strength):
    """Vertical light shafts — drapery, tall windows, fluting."""
    for _ in range(count):
        x0 = rng.uniform(0.05, 0.95)
        width = rng.uniform(0.012, 0.05)
        lean = rng.uniform(-0.10, 0.10)
        band = np.exp(-(((u - x0 - v * lean) / width) ** 2))
        fade = smoothstep(1.0 - v * rng.uniform(0.4, 1.0))
        field = field + BRASS[None, None, :] * (band * fade * strength)[..., None]
    return field


def add_arc(field, u, v, rng, strength):
    """A single wide arc — an archway or a vaulted reveal."""
    cx, cy = rng.uniform(0.35, 0.65), rng.uniform(0.85, 1.25)
    r = rng.uniform(0.45, 0.8)
    aspect = rng.uniform(0.9, 1.4)
    d = np.abs(np.sqrt(((u - cx) * aspect) ** 2 + (v - cy) ** 2) - r)
    line = np.exp(-((d / rng.uniform(0.006, 0.014)) ** 2))
    glow = np.exp(-((d / 0.16) ** 2)) * 0.35
    return field + GOLD[None, None, :] * ((line * 0.85 + glow) * strength)[..., None]


def add_strata(field, u, v, rng, strength):
    """Horizontal bands — stone strata, stacked shelving, a long banquette."""
    n = rng.integers(3, 6)
    for _ in range(n):
        y0 = rng.uniform(0.15, 0.9)
        thick = rng.uniform(0.004, 0.02)
        band = np.exp(-(((v - y0) / thick) ** 2))
        taper = smoothstep(1.2 - np.abs(u - rng.uniform(0.2, 0.8)) * 1.6)
        field = field + GOLD[None, None, :] * (band * taper * strength)[..., None]
    return field


def add_rule_lines(field, u, v, rng, strength=0.16):
    """A few hairline verticals: the thin gold rules of the design system."""
    for _ in range(rng.integers(1, 4)):
        x0 = rng.uniform(0.08, 0.92)
        line = np.exp(-(((u - x0) / 0.0016) ** 2))
        extent = smoothstep((v - rng.uniform(0.0, 0.3)) * 3) * \
                 smoothstep((rng.uniform(0.7, 1.0) - v) * 3)
        field = field + GOLD[None, None, :] * (line * extent * strength)[..., None]
    return field


def vignette(field, u, v, amount=0.42):
    d = np.sqrt((u - 0.5) ** 2 + (v - 0.5) ** 2) / 0.72
    return field * (1.0 - smoothstep(d) * amount)[..., None]


def grain(field, rng, amount=3.4):
    """Fine luminance grain stops the gradients banding on wide screens and
    gives the surface a photographic texture. Softened with a small separable
    box blur so it reads as film grain rather than digital salt-and-pepper."""
    n = rng.normal(0.0, amount, size=field.shape[:2]).astype(np.float32)
    for axis in (0, 1):
        n = (n + np.roll(n, 1, axis) + np.roll(n, -1, axis)) / 3.0
    return field + n[..., None]


def compose(slug, ratio, width, variant=0, dim=1.0):
    rw, rh = RATIOS[ratio]
    h = round(width * rh / rw)
    rng = rng_for(slug, variant)
    mood = MOODS[int(hashlib.sha256(slug.encode()).hexdigest(), 16) % len(MOODS)]

    field, u, v = base_field(h, width, rng)
    field = field + WARM_DEEP[None, None, :] * (smoothstep(1 - v) * 0.28)[..., None]
    field = add_planes(field, u, v, rng)

    if mood == "light-pool":
        field = add_light(field, u, v, rng, rng.uniform(0.25, 0.75),
                          rng.uniform(0.2, 0.55), rng.uniform(0.30, 0.55),
                          rng.uniform(0.16, 0.30))
        field = add_rule_lines(field, u, v, rng, rng.uniform(0.10, 0.20))
    elif mood == "shafts":
        field = add_light(field, u, v, rng, rng.uniform(0.3, 0.7), 0.15, 0.6, 0.12)
        field = add_shafts(field, u, v, rng, int(rng.integers(3, 7)), rng.uniform(0.05, 0.11))
    elif mood == "arch":
        field = add_light(field, u, v, rng, 0.5, rng.uniform(0.45, 0.75), 0.55, 0.13)
        field = add_arc(field, u, v, rng, rng.uniform(0.20, 0.34))
    else:  # strata
        field = add_light(field, u, v, rng, rng.uniform(0.2, 0.8), 0.5, 0.5, 0.12)
        field = add_strata(field, u, v, rng, rng.uniform(0.14, 0.26))
        field = add_rule_lines(field, u, v, rng, rng.uniform(0.08, 0.16))

    field = vignette(field, u, v)
    field = grain(field, rng)
    field = field * dim
    return Image.fromarray(np.clip(field, 0, 255).astype(np.uint8), "RGB")



def as_before(img):
    """Render the "before" half as a cold, flat, unfinished room against the
    warm lit "after". Desaturating alone was not enough — both halves read as
    dark rectangles — so we also lift the shadows, crush the contrast and tint
    the greys cool, which is what an unrenovated space actually looks like."""
    a = np.asarray(img, dtype=np.float32)
    lum = a @ np.array([0.299, 0.587, 0.114], dtype=np.float32)
    grey = np.repeat(lum[..., None], 3, axis=2)
    a = grey * 0.88 + a * 0.12                      # almost fully desaturated
    a = (a - a.mean()) * 0.55 + a.mean() + 26.0     # flatter, and lifted off black
    a = a * np.array([0.94, 0.97, 1.06], dtype=np.float32)   # cool cast
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGB")


def check_exposure(slug, img, max_blown=0.012, max_mean=110):
    """These are backdrops for overlaid ivory text, so they must stay dark and
    must not clip. Raise rather than quietly shipping a blown-out frame."""
    a = np.asarray(img.convert("L"), dtype=np.float32)
    blown = float((a > 246).mean())
    mean = float(a.mean())
    if blown > max_blown or mean > max_mean:
        raise SystemExit(
            f"{slug}: exposure out of range (blown={blown:.3%}, mean={mean:.1f}). "
            "Lower the light strengths in compose().")
    return blown, mean


def save_variants(img, slug, widths):
    base_w, base_h = img.size
    for tw in widths:
        if tw > base_w:
            continue
        r = img.resize((tw, round(base_h * tw / base_w)), Image.LANCZOS)
        suffix = "" if tw == max(widths) else f"-{tw}"
        r.save(OUT / f"{slug}{suffix}.jpg", "JPEG", quality=82, optimize=True, progressive=True)
        r.save(OUT / f"{slug}{suffix}.webp", "WEBP", quality=82, method=6)


def main():
    force = "--force" in sys.argv
    OUT.mkdir(parents=True, exist_ok=True)
    widths = MANIFEST["widths"]
    made = 0

    for spec in MANIFEST["images"]:
        slug = spec["slug"]
        if (OUT / f"{slug}.jpg").exists() and not force:
            continue
        img = compose(slug, spec.get("ratio", "3:2"), max(widths))
        # Hero images sit behind a gradient that clears on the right, so they
        # can run brighter than a card image without hurting text contrast.
        if slug.startswith("hero-"):
            img = Image.fromarray(
                np.clip(np.asarray(img, np.float32) * 1.45, 0, 255).astype(np.uint8), "RGB")
        check_exposure(slug, img, max_mean=130)
        save_variants(img, slug, widths)
        made += 1

    for spec in MANIFEST["before_after"]:
        for state in ("before", "after"):
            slug = f"{spec['slug']}-{state}"
            if (OUT / f"{slug}.jpg").exists() and not force:
                continue
            img = compose(slug, "3:2", max(widths),
                          variant=0 if state == "after" else 5)
            if state == "before":
                img = as_before(img)
            check_exposure(slug, img)
            save_variants(img, slug, widths)
            made += 1

    # Open Graph card, 1200x630 — only when no real one exists: og-default.jpg
    # is now a crop of real project photography and must not be clobbered.
    if not (OUT / "og-default.jpg").exists():
        og = compose("og-default", "16:9", 1200).crop((0, 0, 1200, 630))
        og.save(OUT / "og-default.jpg", "JPEG", quality=86, optimize=True, progressive=True)

    print(f"generated {made} image slots")


if __name__ == "__main__":
    main()
