#!/usr/bin/env python3
"""Etsy listing images for the style C red envelopes (3000 x 2250 when rendered at 2x).

Writes listing-01.html ... listing-07.html into <out_dir>. Render each with
  node render.js <out_dir>/listing-01.html listing-01.png 1500 1125 2

Usage: python3 gen_listing_images.py <out_dir> <node_modules> [brand]
"""
import math
import os
import sys

import gen_red_envelopes as R

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
NM = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "node_modules")
R.BRAND = sys.argv[3] if len(sys.argv) > 3 else ""
W, H = 1500, 1125
D = R.DESIGNS
BROWN, PINK = R.BROWN, "#EE7790"
t = R.t
ASPECT = R.DH / 300


def env(svg_body, cx, cy, w, rot=0.0):
    h = w * ASPECT
    return (f'<g transform="translate({cx:.1f} {cy:.1f}) rotate({rot})" filter="url(#sh)">'
            f'<svg x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'viewBox="0 0 300 {R.DH:.2f}">{svg_body}</svg></g>')


def assembled_back(d, script):
    """Back of a finished envelope: glue flaps and the top flap folded over the back panel."""
    k, dh = R.K, R.DH
    gx, gy, th = 300 - R.S_W / k, dh - R.B_H / k, R.T_H / k
    q = R.PX / k
    flap = (f"M0 0 H300 L{300 - .15 * q:.2f} {th - .25 * q:.2f} Q{300 - .2 * q:.2f} {th:.2f} "
            f"{300 - .45 * q:.2f} {th:.2f} H{.45 * q:.2f} Q{.2 * q:.2f} {th:.2f} {.15 * q:.2f} "
            f"{th - .25 * q:.2f} Z")
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="2.3" fill="#fff" opacity=".75"/>'
                   for y in (14, 38, 62, 86) for x in range(20 + (19 if (y // 24) % 2 else 0), 300, 38))
    i = d["i"]
    return (R.back(d, script, False) +
            f'<path d="M300 0 L{gx:.2f} {.3 * q:.2f} V{dh - .3 * q:.2f} L300 {dh:.2f} Z" fill="{d["bg1"]}" '
            f'stroke="rgba(138,90,68,.18)" stroke-width="1"/>'
            f'<path d="M0 {dh:.2f} L{.35 * q:.2f} {gy:.2f} H{300 - .35 * q:.2f} L300 {dh:.2f} Z" '
            f'fill="{d["bg1"]}" stroke="rgba(138,90,68,.18)" stroke-width="1"/>'
            f'<defs><clipPath id="af{i}{script[0]}"><path d="{flap}"/></clipPath></defs>'
            f'<path d="{flap}" fill="{d["flap"]}" stroke="rgba(138,90,68,.25)" stroke-width="1"/>'
            f'<g clip-path="url(#af{i}{script[0]})">{dots}</g>'
            f'<path transform="translate(150 {th - .42 * q:.2f}) scale(.5)" d="{R.HEART}" fill="#fff"/>')


def pill(cx, cy, text, size=28, fill="#fff", stroke="#F7AEBD", color=BROWN):
    w = len(text) * size * 0.56 + size * 1.6
    h = size * 1.9
    return (f'<rect x="{cx - w / 2:.1f}" y="{cy - h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{h / 2:.1f}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="3"/>' +
            t(cx, cy + size * 0.35, text, size, "Fredoka", color, 600))


def backdrop(color="#FFF5EF", dot="#FCE1D7"):
    o = [f'<rect width="{W}" height="{H}" fill="{color}"/>']
    o += [f'<circle cx="{x + (30 if (y // 60) % 2 else 0)}" cy="{y}" r="4" fill="{dot}"/>'
          for y in range(30, H, 60) for x in range(30, W, 60)]
    return "".join(o)


def sparkles(points):
    return "".join(R.sparkle(x, y, s, c, False) for x, y, s, c in points)


def title(text, sub=None, y=118):
    o = t(W / 2, y, text, 66, "Fredoka", BROWN, 600)
    if sub:
        o += t(W / 2, y + 56, sub, 30, "Fredoka", PINK, 500)
    return o


def img1():
    o = [backdrop(), t(W / 2, 150, "Printable Red Envelopes", 92, "Fredoka", BROWN, 600),
         t(W / 2, 218, "Lunar New Year 2027  ·  Year of the Goat", 42, "Fredoka", PINK, 500)]
    for i, d in enumerate(D):
        off = i - 1.5
        o.append(env(R.front(d, "simplified", False), 750 + off * 238, 700 + abs(off) * 26, 268, off * 7))
    o.append(sparkles([(150, 420, 3, R.GOLD, ), (1350, 380, 2.6, R.GOLD), (210, 860, 2, "#F59AAE"),
                       (1300, 900, 2.2, "#F59AAE")]))
    o += [pill(470, 1058, "Pinyin & Zhuyin"), pill(750, 1058, "Color-Your-Own"), pill(1030, 1058, "Instant Download")]
    return "".join(o)


def check(x, y, text):
    return (f'<circle cx="{x}" cy="{y - 12}" r="19" fill="#F59AAE"/>'
            f'<path d="M{x - 9} {y - 12} l6 6 l11 -12" fill="none" stroke="#fff" stroke-width="4.5" '
            f'stroke-linecap="round" stroke-linejoin="round"/>' +
            t(x + 36, y, text, 34, "Fredoka", BROWN, 500, anchor="start"))


def img2():
    o = [backdrop(), title("What's Included")]
    for i, d in enumerate(D):
        o.append(env(R.front(d, "simplified", False), 150 + i * 168, 370, 150))
        o.append(env(R.front(d, "simplified", True), 150 + i * 168, 742, 150))
    o += [t(402, 552, "4 color designs", 28, "Fredoka", PINK, 600),
          t(402, 924, "4 color-your-own designs", 28, "Fredoka", PINK, 600)]
    items = ["4 cute designs + 4 to color", "Simplified Chinese + pinyin", "Traditional Chinese + zhuyin",
             "US Letter & A4 PDFs", "How-to page + Learn the Blessings", "Fits US bills, no folding"]
    for k, s in enumerate(items):
        o.append(check(830, 300 + k * 92, s))
    o.append(t(W / 2, 1060, "Instant digital download  ·  no physical item will be shipped", 26, "Fredoka",
               BROWN, 500, extra='opacity=".75"'))
    return "".join(o)


def img3():
    d = D[0]
    o = [backdrop(), title("Front & Back", "Write names in the To / From lines")]
    o.append(env(R.front(d, "simplified", False), 520, 640, 340))
    o.append(env(assembled_back(d, "simplified"), 980, 640, 340))
    o += [t(520, 1010 + 40, "Front", 32, "Fredoka", BROWN, 600), t(980, 1050, "Back", 32, "Fredoka", BROWN, 600)]
    return "".join(o)


def img4():
    d = D[1]
    o = [backdrop(), title("Two Versions in Every Download")]
    o.append(env(R.front(d, "simplified", False), 470, 610, 330))
    o.append(env(R.front(d, "traditional", False), 1030, 610, 330))
    o.append(t(750, 640, "+", 90, "Fredoka", PINK, 600))
    for x, zh, en in ((470, "简体", "Simplified + pinyin"), (1030, "繁體", "Traditional + zhuyin")):
        o.append(f'<text x="{x}" y="1010" text-anchor="middle" font-size="34" fill="{BROWN}" '
                 f'font-family="Fredoka" font-weight="600"><tspan font-family="Huninn" font-size="36">{zh}</tspan>'
                 f'  {en}</text>')
    o.append(t(W / 2, 1066, "Every download includes both", 26, "Fredoka", BROWN, 500, extra='opacity=".75"'))
    return "".join(o)


def img5():
    o = [backdrop("#FFFBF7", "#F3E6DF"), title("Color Your Own!", "Line-art versions of all 4 designs, great for classrooms")]
    for i, d in enumerate(D):
        off = i - 1.5
        o.append(env(R.front(d, "simplified", True), 750 + off * 250, 700 + abs(off) * 20, 270, off * 5))
    o.append(sparkles([(140, 460, 2.6, R.GOLD), (1370, 470, 2.4, "#F59AAE"), (180, 960, 2, "#F2B13F"),
                       (1330, 980, 2.2, "#E95A66")]))
    return "".join(o)


def page_mock(inner, pw, ph, cx, cy, w, rot):
    h = w * ph / pw
    return (f'<g transform="translate({cx} {cy}) rotate({rot})" filter="url(#sh)">'
            f'<rect x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#fff"/>'
            f'<svg x="{-w / 2:.1f}" y="{-h / 2:.1f}" width="{w:.1f}" height="{h:.1f}" '
            f'viewBox="0 0 {pw} {ph}">{inner}</svg></g>')


def img6():
    pw, ph, _ = R.PAPERS["letter"]
    o = [backdrop(), title("Easy How-To + Learn the Blessings", "Print · Cut · Fold · Glue")]
    o.append(page_mock(R.info_page("simplified", pw, ph), pw, ph, 470, 670, 560, -3))
    oy = max(0.5 * R.PX, (ph - (R.T_H + R.EH + R.B_H) - 150) / 2)
    body, (ybt, _, _) = R.template((pw - (R.S_W + 2 * R.EW)) / 2, oy, D[0], "simplified", False, "m6")
    o.append(page_mock(body + R.how_band(ybt, pw, False), pw, ph, 1040, 680, 560, 3))
    return "".join(o)


def img7():
    d = D[3]
    o = [backdrop(), title("Fits US Bills, No Folding Needed")]
    s = 104                                    # px per inch in this image
    ew, eh = 3.5 * s, 6.75 * s
    ex, ey = 560, 640
    o.append(env(R.front(d, "simplified", False), ex, ey, ew))
    c = BROWN
    x0, x1, y0, y1 = ex - ew / 2, ex + ew / 2, ey - eh / 2, ey + eh / 2
    o += [f'<path d="M{x0} {y1 + 34} H{x1} M{x0} {y1 + 24} v20 M{x1} {y1 + 24} v20" stroke="{c}" stroke-width="2.5"/>',
          t(ex, y1 + 74, "3.5 in", 30, "Fredoka", c, 600),
          f'<path d="M{x0 - 34} {y0} V{y1} M{x0 - 44} {y0} h20 M{x0 - 44} {y1} h20" stroke="{c}" stroke-width="2.5"/>',
          t(x0 - 54, ey, "6.75 in", 30, "Fredoka", c, 600,
            extra=f'transform="rotate(-90 {x0 - 54} {ey})"')]
    bw, bh = 2.61 * s, 6.14 * s
    bx, by = 1010, ey
    o += [f'<rect x="{bx - bw / 2:.1f}" y="{by - bh / 2:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="10" '
          f'fill="#E3F0DD" stroke="#9DBB8F" stroke-width="3" stroke-dasharray="10 7"/>',
          t(bx, by - 10, "$", 120, "Fredoka", "#86A877", 600),
          t(bx, by + 60, "US bill", 32, "Fredoka", "#6E8F60", 600),
          t(bx, by + 100, "6.14 × 2.61 in", 26, "Fredoka", "#6E8F60", 500),
          t(1250, 1064, "Print at 100% (Actual size)", 26, "Fredoka", BROWN, 500, extra='opacity=".75"')]
    return "".join(o)


def page(body):
    links = "\n".join(f'<link rel="stylesheet" href="file://{NM}/@fontsource/{c}">' for c in R.FONT_CSS)
    shadow = ('<svg width="0" height="0" style="position:absolute"><defs>'
              '<filter id="sh" x="-30%" y="-30%" width="160%" height="160%">'
              '<feDropShadow dx="0" dy="14" stdDeviation="16" flood-color="#7A4A34" flood-opacity=".2"/>'
              '</filter></defs></svg>')
    return (f'<!doctype html><html><head><meta charset="utf-8">{links}<style>html,body{{margin:0}}'
            f'svg{{display:block}}</style></head><body>{R.defs()}{shadow}'
            f'<svg width="{W}" height="{H}" viewBox="0 0 {W} {H}">{body}</svg></body></html>')


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, fn in enumerate((img1, img2, img3, img4, img5, img6, img7), 1):
        path = os.path.join(OUT, f"listing-{n:02d}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(page(fn()))
        print("wrote", path)
