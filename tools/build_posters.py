"""Poster frames for the interview videos: images/video-{slug}-{360,720}.webp.

Frame times are pinned in tools/poster-timestamps.env (the clips have burnt-in
captions, so the default first frame is unusable). -ss is placed after -i so the
seek is frame-exact: caption gaps last only a frame or two. Needs ffmpeg + Pillow.
"""
import io, pathlib, re, subprocess
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Crop (left, top, right, bottom as fractions) for clips whose full frame shows something messy.
# Sarah sits behind a bubble-wrapped table: keep her head and shoulders only (still 9:16).
# Gregory and Katie: captions run almost nonstop just above their heads, so trim that strip.
CROP = {"sarah": (0.30, 0.07, 0.70, 0.47),
        "gregory": (0.15, 0.28, 0.85, 0.98),
        "katie": (0.12, 0.24, 0.88, 1.0)}
times = dict(re.findall(r"^POSTER_TS_(\w+)=([\d.]+)", (ROOT / "tools/poster-timestamps.env").read_text(), re.M))
for slug, ts in times.items():
    src = ROOT / "videos" / f"{slug}.mp4"
    png = subprocess.run(["ffmpeg", "-v", "error", "-i", str(src), "-ss", ts, "-frames:v", "1",
                          "-f", "image2pipe", "-vcodec", "png", "-"], check=True, capture_output=True).stdout
    im = Image.open(io.BytesIO(png)).convert("RGB")
    if slug in CROP:
        l, t, r, b = CROP[slug]
        im = im.crop((round(im.width * l), round(im.height * t), round(im.width * r), round(im.height * b)))
    for w in (360, 720):
        im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(
            ROOT / "images" / f"video-{slug}-{w}.webp", "WEBP", quality=72, method=6)
    print("poster", slug, ts)
