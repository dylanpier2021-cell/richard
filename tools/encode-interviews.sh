#!/usr/bin/env bash
# Compress client interview MP4s for web delivery.
#
# Source clips are portrait (9:16). The scale filter caps the long edge at 1080x1920
# so a large 1080p master is brought down to size, while an already-web-sized
# 720x1280 master passes through untouched.
#
# Some masters arrive already compressed. Re-encoding those at CRF 28 makes the
# file *bigger* while losing generation quality, so we also build a stream-copy
# remux (which still adds the +faststart moov atom needed for progressive
# playback) and keep whichever result is smaller.
set -euo pipefail

SRC_DIR="${1:?usage: encode-interviews.sh <src-dir> <out-dir>}"
OUT_DIR="${2:?usage: encode-interviews.sh <src-dir> <out-dir>}"
BUDGET_MB="${BUDGET_MB:-25}"
mkdir -p "$OUT_DIR"

human() { numfmt --to=iec --suffix=B --format="%.1f" "$1" 2>/dev/null || echo "${1}B"; }

encode() {
  local src="$1"
  local slug="$2"
  local out="$OUT_DIR/$slug.mp4"
  [ -f "$src" ] || { echo "SKIP (missing): $src"; return 0; }

  local enc="$OUT_DIR/.$slug.enc.mp4"
  local rmx="$OUT_DIR/.$slug.rmx.mp4"
  rm -f "$enc" "$rmx"

  ffmpeg -y -v error -i "$src" \
    -vf "scale='min(1080,iw)':'min(1920,ih)':force_original_aspect_ratio=decrease:force_divisible_by=2,format=yuv420p" \
    -c:v libx264 -profile:v high -level 4.0 -preset slow -crf 28 \
    -c:a aac -b:a 128k -ac 2 -ar 48000 \
    -movflags +faststart "$enc"

  # Stream-copy remux is only valid if the master is already H.264/AAC and
  # within our resolution cap; otherwise it stays unavailable and we take the encode.
  local vcodec acodec width height
  vcodec=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 "$src")
  acodec=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$src")
  width=$(ffprobe  -v error -select_streams v:0 -show_entries stream=width  -of csv=p=0 "$src")
  height=$(ffprobe -v error -select_streams v:0 -show_entries stream=height -of csv=p=0 "$src")
  if [ "$vcodec" = "h264" ] && [ "$acodec" = "aac" ] && [ "$width" -le 1080 ] && [ "$height" -le 1920 ]; then
    ffmpeg -y -v error -i "$src" -c copy -movflags +faststart "$rmx" || rm -f "$rmx"
  fi

  local enc_sz rmx_sz choice mode
  enc_sz=$(stat -c%s "$enc")
  choice="$enc"; mode="re-encode crf28"
  if [ -f "$rmx" ]; then
    rmx_sz=$(stat -c%s "$rmx")
    if [ "$rmx_sz" -lt "$enc_sz" ]; then choice="$rmx"; mode="remux (master already web-sized)"; fi
  fi
  mv -f "$choice" "$out"
  rm -f "$enc" "$rmx"

  local final_sz
  final_sz=$(stat -c%s "$out")
  if [ "$final_sz" -gt $((BUDGET_MB * 1024 * 1024)) ]; then
    echo "  !! $slug is $(human "$final_sz") — over the ${BUDGET_MB}MB budget; raise CRF or trim length."
  fi

  # Poster frame. These clips carry burnt-in captions, so which frame we grab
  # matters: export POSTER_TS_<slug>=<seconds> to pin an exact moment when the
  # default lands mid-caption. e.g. POSTER_TS_sarah=6.5
  local dur ts override
  override="POSTER_TS_${slug}"
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")
  if [ -n "${!override:-}" ]; then
    ts="${!override}"
  else
    ts=$(awk -v d="$dur" 'BEGIN{printf "%.2f", d*0.12}')
  fi
  ffmpeg -y -v error -ss "$ts" -i "$out" -frames:v 1 -q:v 6 "$OUT_DIR/$slug-poster.jpg"
  ffmpeg -y -v error -ss "$ts" -i "$out" -frames:v 1 -c:v libwebp -quality 70 "$OUT_DIR/$slug-poster.webp"

  printf '%-9s %8s -> %8s  %s\n' "$slug" \
    "$(human "$(stat -c%s "$src")")" "$(human "$final_sz")" "$mode"
}

encode "$SRC_DIR/42 New Sarah Interview Full.mp4"           sarah
encode "$SRC_DIR/44 New Jay Congerville Interview Full.mp4" jay
encode "$SRC_DIR/36 Gridley David Interview.mp4"            david
encode "$SRC_DIR/43 New Laura Interview Full.mp4"           laura
encode "$SRC_DIR/38 Shankar Interview.mp4"                  shankar
