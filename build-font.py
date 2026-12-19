"""Build syrian-flag.woff2 from 1f1f8-1f1fe.svg.

Usage: pip install fonttools brotli && python build-font.py
"""
import re
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.cu2quPen import Cu2QuPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path import parse_path

ROOT = Path(__file__).resolve().parent
WIDTH = 1200  # flag width in a 1000-unit em
SCALE = WIDTH / 36  # the SVG is 36x36
CENTER_Y = 350  # height of the flag's middle above the baseline

svg = (ROOT / "1f1f8-1f1fe.svg").read_text()
paths = re.findall(r'<path d="([^"]+)" fill="#(\w{6})"', svg)
layers = [f"layer{i}" for i in range(len(paths))]


def draw(shapes):
    pen = TTGlyphPen(None)
    to_font = (SCALE, 0, 0, -SCALE, 0, CENTER_Y + 18 * SCALE)
    target = TransformPen(Cu2QuPen(pen, 1.0), to_font)
    for shape in shapes:
        parse_path(shape, target)
    return pen.glyph()


glyphs = {name: TTGlyphPen(None).glyph() for name in (".notdef", "riS", "riY")}
glyphs["syria"] = draw(d for d, _ in paths[:3])  # the stripes: outline without color
glyphs.update({name: draw([d]) for name, (d, _) in zip(layers, paths)})

fb = FontBuilder(1000, isTTF=True)
fb.setupGlyphOrder(list(glyphs))
fb.setupCharacterMap({0x1F1F8: "riS", 0x1F1FE: "riY"})
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics(
    {name: (WIDTH, getattr(g, "xMin", 0) or 0) for name, g in glyphs.items()}
)
fb.setupHorizontalHeader(ascent=950, descent=-250)
fb.setupNameTable({"familyName": "SyrianFlag", "styleName": "Regular"})
fb.setupOS2(sTypoAscender=950, sTypoDescender=-250, usWinAscent=950, usWinDescent=250)
fb.setupPost()
fb.setupCOLR({"syria": [(name, i) for i, name in enumerate(layers)]}, version=0)
fb.setupCPAL(
    [[tuple(int(c[i : i + 2], 16) / 255 for i in (0, 2, 4)) + (1.0,) for _, c in paths]]
)

# S+Y becomes the flag. Any S or Y left over becomes .notdef, so other flags
# that use those letters (e.g. South Sudan) fall back to the normal emoji font.
fb.addOpenTypeFeatures("""
feature ccmp {
  lookup flag { sub riS riY by syria; } flag;
  lookup others { sub riS by .notdef; sub riY by .notdef; } others;
} ccmp;
""")
fb.font.flavor = "woff2"
fb.save(ROOT / "syrian-flag.woff2")
