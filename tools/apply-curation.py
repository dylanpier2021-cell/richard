#!/usr/bin/env python3
"""Fold tools/photo-curation.json into tools/photo-registry.json.

Sets reviewed alt text, marks hidden images, and flags each project's hero.
Safe to re-run; curation always wins over the generated defaults.
"""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
reg = json.loads((ROOT / "tools" / "photo-registry.json").read_text())
cur = json.loads((ROOT / "tools" / "photo-curation.json").read_text())

for slug, alt in cur["alts"].items():
    if slug in reg:
        reg[slug]["alt"] = alt
    else:
        print(f"  ! alt for unknown slug {slug}")

for proj, spec in cur["projects"].items():
    for slug in spec.get("hidden", []):
        if slug in reg:
            reg[slug]["hidden"] = True
        else:
            print(f"  ! hidden unknown {slug}")
    hero = spec.get("hero")
    if hero:
        if hero in reg:
            reg[hero]["hero"] = True
        else:
            print(f"  ! hero unknown {hero}")

(ROOT / "tools" / "photo-registry.json").write_text(
    json.dumps(reg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
heroes = sum(1 for v in reg.values() if v.get("hero"))
hidden = sum(1 for v in reg.values() if v.get("hidden"))
print(f"registry updated: {heroes} heroes, {hidden} hidden, {len(reg)} images")
