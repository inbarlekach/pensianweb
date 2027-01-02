"""Rebuilds static/fonts/icons.woff2 with only the icons the site uses (operator tool, not run on the server).

Needs: pip install fonttools brotli, and material-symbols-rounded.woff2 from the npm package "material-symbols".
Run:   python frontend/scripts/build_icons.py path/to/material-symbols-rounded.woff2
"""
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

STATIC = Path(__file__).resolve().parents[1] / "static"
LETTERS = "abcdefghijklmnopqrstuvwxyz0123456789_"

font = instancer.instantiateVariableFont(TTFont(sys.argv[1]), {"opsz": 24, "GRAD": 0, "FILL": 0, "wght": 450})
code = "".join((STATIC / n).read_text(encoding="utf-8") for n in ("index.html", "app.js", "race.js", "slider.js", "a11y-menu.js"))
glyphs = set(font.getGlyphOrder())
icons = sorted(w for w in set(re.findall(r"[a-z][a-z0-9_]+", code)) if w in glyphs)   # a few extra words are harmless
cmap = font.getBestCmap()

options = subset.Options(layout_closure=False, layout_features=["*"], flavor="woff2")
s = subset.Subsetter(options)
s.populate(glyphs=icons + [cmap[ord(c)] for c in LETTERS if ord(c) in cmap], text=LETTERS)
s.subset(font)
(STATIC / "fonts").mkdir(exist_ok=True)
subset.save_font(font, str(STATIC / "fonts" / "icons.woff2"), options)
(STATIC / "fonts" / "icons.txt").write_text("\n".join(icons) + "\n", encoding="utf-8")
print(len(icons), "icons")
