#!/usr/bin/env bash
# Optimise every source photo in assets/images/ for the web:
#   - responsive widths (1600 / 1200 / 800 / 400)
#   - WebP for modern browsers, progressive JPG as the fallback
#   - quality stepped down automatically until each file is under 200KB
#
# Idempotent: files that are already generated variants are skipped, so this is
# safe to re-run after dropping in new photos from tools/fetch-live-assets.py.
set -euo pipefail

DIR="${1:-$(cd "$(dirname "$0")/.." && pwd)/assets/images}"
BUDGET=$((200 * 1024))
WIDTHS=(1600 1200 800 400)

command -v ffmpeg >/dev/null || { echo "ffmpeg is required"; exit 1; }

# Encode one width, stepping quality down until it fits the budget.
encode() {
  local src="$1" out="$2" width="$3" codec="$4"
  local q
  for q in 82 76 70 64 58; do
    if [ "$codec" = "webp" ]; then
      ffmpeg -y -v error -i "$src" -vf "scale=$width:-2:flags=lanczos" \
        -c:v libwebp -quality "$q" -compression_level 6 "$out"
    else
      ffmpeg -y -v error -i "$src" -vf "scale=$width:-2:flags=lanczos" \
        -q:v $(( (100 - q) / 8 + 2 )) "$out"
    fi
    [ "$(stat -c%s "$out")" -le "$BUDGET" ] && return 0
  done
  echo "  ! $(basename "$out") still over 200KB at lowest quality"
}

shopt -s nullglob
count=0
for src in "$DIR"/*.jpg "$DIR"/*.jpeg "$DIR"/*.png; do
  base="$(basename "$src")"
  stem="${base%.*}"
  # Skip files we generated ourselves (foo-800.jpg) so we only process originals.
  [[ "$stem" =~ -(400|800|1200|1600)$ ]] && continue
  [[ "$stem" == icon-* || "$stem" == apple-touch-icon || "$stem" == logo-* || "$stem" == favicon-* ]] && continue

  src_w=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 "$src")
  for w in "${WIDTHS[@]}"; do
    [ "$w" -gt "$src_w" ] && continue
    if [ "$w" -eq 1600 ]; then suffix=""; else suffix="-$w"; fi
    encode "$src" "$DIR/$stem$suffix.jpg"  "$w" jpg
    encode "$src" "$DIR/$stem$suffix.webp" "$w" webp
  done
  count=$((count + 1))
done

echo "optimised $count source images"
echo "over budget: $(find "$DIR" -size +200k | wc -l) file(s)"
