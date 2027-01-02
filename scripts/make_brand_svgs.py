"""Generate the pixel-oak brand mark, pixel 'MKWord' wordmark and favicon as SVG."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WEB = ROOT / "assets" / "web"
WEB.mkdir(parents=True, exist_ok=True)

# 16 x 14 pixel oak tree with a tiny acorn in the canopy.
OAK = [
    ".....dd..dd.....",
    "...ddmmddmmdd...",
    "..dmmllmmllmmd..",
    ".dmllmmddmmllmd.",
    ".dmmllllllllmmd.",
    ".dmmllllggllmmd.",
    "..ddmmllllmmdd..",
    "......dTTd......",
    ".......TT.......",
    "......hTTd......",
    "......TTTT......",
    ".....TTTTTT.....",
    "....TTT..TTT....",
    "...ttt....ttt...",
]
assert len({len(r) for r in OAK}) == 1 and len(OAK[0]) == 16, [len(r) for r in OAK]

OAK_COLORS = {
    "d": "var(--oak-deep)",
    "m": "var(--oak-mid)",
    "l": "var(--oak-light)",
    "g": "var(--oak-acorn)",
    "T": "var(--oak-trunk)",
    "h": "var(--oak-highlight)",
    "t": "var(--oak-root)",
}
# crisp pixel rectangles; each block 3 units, viewBox 48 x 42
B = 3
rects = []
for y, row in enumerate(OAK):
    for x, ch in enumerate(row):
        if ch == ".":
            continue
        rects.append(f'<rect x="{x*B}" y="{y*B}" width="{B}" height="{B}" fill="{OAK_COLORS[ch]}"/>')
oak_svg = (
    '<svg class="oak-mark" viewBox="0 0 48 42" width="48" height="42" role="img" aria-label="像素橡树标志" '
    'shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">'
    + "".join(rects)
    + "</svg>"
)
(WEB / "oak_tree_inline.svg").write_text(oak_svg, encoding="utf-8")

_fixed = {
    "var(--oak-deep)": "#2E5E46", "var(--oak-mid)": "#3F7C58", "var(--oak-light)": "#68A069",
    "var(--oak-acorn)": "#F0BF6A", "var(--oak-trunk)": "#C58F58", "var(--oak-highlight)": "#E8B987",
    "var(--oak-root)": "#8A5A36",
}
_oak_fixed = oak_svg
for k, v in _fixed.items():
    _oak_fixed = _oak_fixed.replace(k, v)
(WEB / "oak_tree.svg").write_text(_oak_fixed.replace('class="oak-mark" ', 'class="oak-tree-file" ').replace("var(--oak-deep)", "#2E5E46"), encoding="utf-8")

# 5x7 pixel glyphs spelling "MKWord"
GLYPHS = {
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "o": ["00000", "00000", "01110", "10001", "10001", "10001", "01110"],
    "r": ["00000", "00000", "10110", "11001", "10000", "10000", "10000"],
    "d": ["00001", "00001", "01111", "10001", "10001", "10001", "01111"],
}
word = "MKWord"
P = 4  # pixel block size
gap = 1  # columns of gap between glyphs
cols = len(word) * 5 + (len(word) - 1) * gap
W = cols * P
H = 7 * P
word_rects = []
for gi, ch in enumerate(word):
    gx = gi * (5 + gap)
    cls = "wm-a" if ch in "MK" else "wm-b"
    for y, row in enumerate(GLYPHS[ch]):
        for x, bit in enumerate(row):
            if bit == "1":
                word_rects.append(
                    f'<rect class="{cls}" x="{(gx+x)*P}" y="{y*P}" width="{P}" height="{P}" fill="currentColor"/>'
                )
word_svg = (
    f'<svg class="mkword-svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="MKWord" '
    'shape-rendering="crispEdges" xmlns="http://www.w3.org/2000/svg">'
    + "".join(word_rects)
    + "</svg>"
)
(WEB / "mkword_inline.svg").write_text(word_svg, encoding="utf-8")

# Favicon: oak tree on a warm rounded tile
favicon = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" shape-rendering="crispEdges">'
    '<rect width="64" height="64" rx="14" fill="#0C1728"/>'
    '<g transform="translate(8 11)">'
    + "".join(r.replace("var(--oak-deep)", _fixed["var(--oak-deep)"]).replace("var(--oak-mid)", _fixed["var(--oak-mid)"])
              .replace("var(--oak-light)", _fixed["var(--oak-light)"]).replace("var(--oak-acorn)", _fixed["var(--oak-acorn)"])
              .replace("var(--oak-trunk)", _fixed["var(--oak-trunk)"]).replace("var(--oak-highlight)", _fixed["var(--oak-highlight)"])
              .replace("var(--oak-root)", _fixed["var(--oak-root)"])
              for r in rects)
    + "</g></svg>"
)
(WEB / "favicon.svg").write_text(favicon, encoding="utf-8")

print("oak tree:", len(rects), "pixels;", W, "x", H, "wordmark")
print("snippets:", WEB / "oak_tree_inline.svg", WEB / "mkword_inline.svg", WEB / "favicon.svg")
