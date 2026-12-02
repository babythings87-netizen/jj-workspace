"""Generate a sample bilingual (繁中 + 注音 + English) kids coloring page as HTML/SVG.

US Letter at 96 dpi = 816 x 1056 px. All art is hand-built vector shapes (no AI images).
"""
import pathlib

W, H = 816, 1056
INK = "#1d1d1f"
SW = 5  # main line weight

# ---------- title: 珍珠奶茶 with zhuyin on the right of each character ----------
TITLE = [("珍", "ㄓㄣ", ""), ("珠", "ㄓㄨ", ""), ("奶", "ㄋㄞ", "ˇ"), ("茶", "ㄔㄚ", "ˊ")]
FS = 100          # character size
ZS = 31           # zhuyin size
ZCOL = 33         # zhuyin column width
GAP_CZ = 6        # gap char -> zhuyin
GAP = 12          # gap between units
UNIT = FS + GAP_CZ + ZCOL
total = UNIT * len(TITLE) + GAP * (len(TITLE) - 1)
x0 = (W - total) / 2
BASE = 168        # character baseline
CENTER = BASE - 0.40 * FS

title_svg = []
for i, (han, zy, tone) in enumerate(TITLE):
    x = x0 + i * (UNIT + GAP)
    title_svg.append(
        f'<text x="{x:.1f}" y="{BASE}" class="hollow" font-size="{FS}" '
        f'font-family="Huninn">{han}</text>'
    )
    n = len(zy)
    step = ZS + 1
    top = CENTER - n * step / 2
    zx = x + FS + GAP_CZ + ZCOL / 2
    last_y = 0
    for k, sym in enumerate(zy):
        y = top + (k + 1) * step - 4
        last_y = y
        title_svg.append(
            f'<text x="{zx:.1f}" y="{y:.1f}" font-size="{ZS}" text-anchor="middle" '
            f'font-family="Huninn" fill="{INK}">{sym}</text>'
        )
    if tone:
        title_svg.append(
            f'<text x="{zx + ZCOL/2 + 1:.1f}" y="{last_y - 7:.1f}" font-size="{ZS}" '
            f'font-family="Huninn" fill="{INK}">{tone}</text>'
        )

# ---------- helpers ----------
def sparkle(cx, cy, s):
    k = s * 0.16
    return (f'<path d="M {cx} {cy-s} C {cx+k} {cy-k}, {cx+k} {cy-k}, {cx+s} {cy} '
            f'C {cx+k} {cy+k}, {cx+k} {cy+k}, {cx} {cy+s} '
            f'C {cx-k} {cy+k}, {cx-k} {cy+k}, {cx-s} {cy} '
            f'C {cx-k} {cy-k}, {cx-k} {cy-k}, {cx} {cy-s} Z" class="line"/>')

def heart(cx, cy, sc):
    return (f'<path transform="translate({cx} {cy}) scale({sc})" class="line" '
            f'stroke-width="{SW/sc:.2f}" '
            'd="M0,14 C -26,-4 -22,-26 -6,-24 C -2,-23.5 0,-20 0,-17 '
            'C 0,-20 2,-23.5 6,-24 C 22,-26 26,-4 0,14 Z"/>')

def pearl(cx, cy, r):
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" class="line"/>'
            f'<path d="M {cx-r*0.55:.1f} {cy-r*0.15:.1f} Q {cx-r*0.5:.1f} {cy-r*0.6:.1f} '
            f'{cx-r*0.05:.1f} {cy-r*0.62:.1f}" class="stroke" stroke-width="3.5"/>')

# ---------- bubble tea cup (local coords, ~400 x 530) ----------
cup = []
# straw (drawn first, partly hidden by the lid)
cup.append('<g transform="rotate(14 252 70)">'
           '<rect x="232" y="-48" width="42" height="235" rx="21" class="line"/>'
           '<line x1="232" y1="10" x2="274" y2="10" class="stroke"/>'
           '<line x1="232" y1="62" x2="274" y2="62" class="stroke"/>'
           '</g>')
# lid dome
cup.append('<path d="M 72 128 Q 200 28 328 128 Z" class="line"/>')
# cup body
cup.append('<path d="M 55 152 L 345 152 L 318 455 Q 316 480 291 480 L 109 480 '
           'Q 84 480 82 455 Z" class="line"/>')
# lid rim (on top of body)
cup.append('<rect x="46" y="120" width="308" height="38" rx="19" class="line"/>')
# tea surface wave
wave = "M 62 222 " + " ".join("q 23 -13 46 0" if j % 2 == 0 else "q 23 13 46 0" for j in range(6))
cup.append(f'<path d="{wave}" class="stroke"/>')
# pearls
for (px, py, r) in [(118, 452, 19), (160, 454, 19), (202, 454, 19), (244, 454, 19), (285, 452, 19),
                    (139, 416, 19), (181, 418, 19), (223, 418, 19), (265, 416, 19),
                    (160, 381, 18), (204, 383, 18), (247, 381, 18)]:
    cup.append(pearl(px, py, r))
# face
cup.append(f'<ellipse cx="162" cy="292" rx="10" ry="13" fill="{INK}"/>'
           f'<ellipse cx="238" cy="292" rx="10" ry="13" fill="{INK}"/>'
           '<circle cx="165.5" cy="287" r="3.6" fill="#fff"/>'
           '<circle cx="241.5" cy="287" r="3.6" fill="#fff"/>'
           '<path d="M 185 314 Q 200 330 215 314" class="stroke"/>'
           '<ellipse cx="128" cy="318" rx="17" ry="10" class="line" stroke-width="4"/>'
           '<ellipse cx="272" cy="318" rx="17" ry="10" class="line" stroke-width="4"/>')

cup_svg = f'<g transform="translate(184 346) scale(1.12)">{"".join(cup)}</g>'

# ---------- decorations ----------
deco = [
    sparkle(108, 430, 26), sparkle(712, 410, 30), sparkle(150, 700, 18), sparkle(676, 640, 20),
    heart(96, 560, 1.25), heart(724, 545, 1.05),
    pearl(92, 790, 16), pearl(130, 830, 12), pearl(724, 780, 16), pearl(688, 826, 12),
    sparkle(250, 300, 14), sparkle(560, 296, 12),
]

# ---------- name line + footer ----------
name_svg = (f'<text x="150" y="975" font-family="Huninn" font-size="27" fill="{INK}">名字 Name：</text>'
            f'<line x1="300" y1="978" x2="666" y2="978" stroke="{INK}" stroke-width="2.5" '
            'stroke-linecap="round"/>')
footer = ('<text x="408" y="1030" text-anchor="middle" font-family="Fredoka" font-size="13" '
          'fill="#8a8a8e">樣品 Sample · 繁體中文＋注音＋English</text>')

html = f"""<!doctype html>
<html><head><meta charset="utf-8">
<link rel="stylesheet" href="node_modules/@fontsource/huninn/400.css">
<link rel="stylesheet" href="node_modules/@fontsource/fredoka/600.css">
<style>
  @page {{ size: Letter; margin: 0; }}
  html, body {{ margin: 0; padding: 0; background: #fff; }}
  svg {{ display: block; }}
  .line {{ fill: #fff; stroke: {INK}; stroke-width: {SW}; stroke-linejoin: round; stroke-linecap: round; }}
  .stroke {{ fill: none; stroke: {INK}; stroke-width: {SW}; stroke-linejoin: round; stroke-linecap: round; }}
  .hollow {{ fill: #fff; stroke: {INK}; stroke-width: 8; paint-order: stroke; stroke-linejoin: round; }}
</style></head>
<body>
<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}" xmlns="http://www.w3.org/2000/svg">
  <rect width="{W}" height="{H}" fill="#fff"/>
  {''.join(title_svg)}
  <text x="{W/2}" y="258" text-anchor="middle" class="hollow" font-family="Fredoka" font-weight="600"
        font-size="62" letter-spacing="2">Bubble Tea</text>
  {''.join(deco)}
  {cup_svg}
  {name_svg}
  {footer}
</svg>
</body></html>"""

pathlib.Path(__file__).with_name("page.html").write_text(html, encoding="utf-8")
print("wrote page.html")
