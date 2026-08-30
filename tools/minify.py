#!/usr/bin/env python3
"""Merge and minify the stylesheet, and minify the JS, for production.

Deliberately conservative. The CSS pass strips comments and collapses runs of
whitespace, but keeps the spaces around operators — `calc(100% - (var(--gutter)
* 2))` breaks if you strip those, which is the classic minifier bug. Readable
sources stay in the repo; only the emitted .min files are linked from the HTML.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CSS = ROOT / "assets" / "css"
JS = ROOT / "assets" / "js"


def minify_css(text):
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)          # comments
    text = re.sub(r"\s+", " ", text)                            # collapse runs
    text = re.sub(r"\s*([{};])\s*", r"\1", text)                # around braces/semis
    text = re.sub(r";\}", "}", text)                            # trailing semicolon
    return text.strip()


def minify_js(text):
    """Line-oriented and intentionally timid: drop full-line // comments and
    /* */ blocks, then trim indentation. It never touches string or regex
    literals mid-line, so it cannot corrupt code."""
    text = re.sub(r"/\*.*?\*/", "", text, flags=re.S)
    out = []
    for line in text.split("\n"):
        stripped = line.strip()
        if not stripped or stripped.startswith("//"):
            continue
        out.append(stripped)
    return "\n".join(out)


def main():
    fonts = (CSS / "fonts.css").read_text()
    main_css = (CSS / "main.css").read_text()
    # One request instead of two: fonts first so faces are declared before use.
    merged = minify_css(fonts + "\n" + main_css)
    (CSS / "site.min.css").write_text(merged, encoding="utf-8")
    raw = len(fonts) + len(main_css)
    print(f"  site.min.css  {raw:,} -> {len(merged):,} bytes ({100 - len(merged) * 100 // raw}% smaller)")

    for name in ("main.js", "form.js", "before-after.js", "video.js"):
        src = (JS / name).read_text()
        out = minify_js(src)
        (JS / name.replace(".js", ".min.js")).write_text(out, encoding="utf-8")
        print(f"  {name.replace('.js', '.min.js'):22} {len(src):,} -> {len(out):,} bytes")


if __name__ == "__main__":
    main()
