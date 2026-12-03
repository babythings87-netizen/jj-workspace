#!/usr/bin/env python3
"""Printable red envelopes, style C (cute pastel), Year of the Goat 2027.

Writes one multi-page HTML per PDF into <out_dir>:
  red-envelopes-{simplified,traditional}-{letter,a4}.html
Page 1: how to make + learn the blessings. Pages 2-5: colour designs.
Pages 6-9: colour-your-own (line art) designs.

Render each one with render.js, e.g.
  node render.js out/red-envelopes-simplified-letter.html preview.png 816 1056 1 out.pdf

Usage: python3 gen_red_envelopes.py <out_dir> <node_modules> [brand]
"""
import math
import os
import sys

PX = 96                                   # CSS px per inch
EW, EH = 3.5 * PX, 6.75 * PX              # envelope front; fits US bills (6.14 x 2.61 in) unfolded
S_W, B_H, T_H = 0.45 * PX, 0.85 * PX, 1.15 * PX   # side glue flap, bottom glue flap, top flap
K = EW / 300                              # design units (300 wide) -> px
DH = EH / K                               # design height, about 578.6
PAPERS = {"letter": (8.5 * PX, 11 * PX, "8.5in 11in"),
          "a4": (210 / 25.4 * PX, 297 / 25.4 * PX, "210mm 297mm")}

BROWN, INK, CUT = "#8A5A44", "#4A4542", "#A08F88"
GOLD, GOLD_D = "#F6C95E", "#DB9A2E"
TONES = "ˊˇˋ"

DESIGNS = [
    dict(badge="福", badge_py="fú", badge_zy="ㄈㄨˊ", badge_en="good fortune",
         simp="羊年快乐", py=["yáng", "nián", "kuài", "lè"],
         trad="羊年快樂", zy=["ㄧㄤˊ", "ㄋㄧㄢˊ", "ㄎㄨㄞˋ", "ㄌㄜˋ"],
         en="Happy Year of the Goat!", meaning="Happy Year of the Goat!",
         note="2027 is the Year of the Goat (also called the Sheep).",
         bg0="#FFEAE1", bg1="#FFDCCF", main="#F59AAE", flap="#F7AEBD", accent="#EE7790"),
    dict(badge="春", badge_py="chūn", badge_zy="ㄔㄨㄣ", badge_en="spring",
         simp="新年快乐", py=["xīn", "nián", "kuài", "lè"],
         trad="新年快樂", zy=["ㄒㄧㄣ", "ㄋㄧㄢˊ", "ㄎㄨㄞˋ", "ㄌㄜˋ"],
         en="Happy New Year!", meaning="Happy New Year!",
         note="Say it to everyone you see during the holiday.",
         bg0="#FFEDE8", bg1="#FFDDD6", main="#F28B82", flap="#F6A39B", accent="#E46A61"),
    dict(badge="吉", badge_py="jí", badge_zy="ㄐㄧˊ", badge_en="good luck",
         simp="恭喜发财", py=["gōng", "xǐ", "fā", "cái"],
         trad="恭喜發財", zy=["ㄍㄨㄥ", "ㄒㄧˇ", "ㄈㄚ", "ㄘㄞˊ"],
         en="Wishing You Prosperity!", meaning="Wishing you prosperity!",
         note="The classic greeting for red envelope time.",
         bg0="#FFF4DE", bg1="#FFE8C2", main="#F2B13F", flap="#F6C565", accent="#D98E12"),
    dict(badge="羊", badge_py="yáng", badge_zy="ㄧㄤˊ", badge_en="goat",
         simp="身体健康", py=["shēn", "tǐ", "jiàn", "kāng"],
         trad="身體健康", zy=["ㄕㄣ", "ㄊㄧˇ", "ㄐㄧㄢˋ", "ㄎㄤ"],
         en="Wishing You Good Health!", meaning="Wishing you good health!",
         note="A sweet wish for grandparents.",
         bg0="#FFE7E2", bg1="#FFD6D0", main="#E95A66", flap="#F07D86", accent="#D6434F"),
]
for _i, _d in enumerate(DESIGNS):
    _d["i"] = _i

BACK = {
    "simplified": dict(word="红包", word_r=["hóng", "bāo"], to="给", to_r="gěi", frm="从", frm_r="cóng",
                       learn="学吉祥话", label="Simplified Chinese with pinyin"),
    "traditional": dict(word="紅包", word_r=["ㄏㄨㄥˊ", "ㄅㄠ"], to="給", to_r="ㄍㄟˇ", frm="從", frm_r="ㄘㄨㄥˊ",
                        learn="學吉祥話", label="Traditional Chinese with zhuyin"),
}

FONT_CSS = ["huninn/400.css", "fredoka/500.css", "fredoka/600.css", "andika/400.css"]


# ------------------------------------------------------------------ helpers
def t(x, y, s, size, family, fill, weight=400, anchor="middle", ls=0, extra="",
      hollow=False, sw=3.0):
    if anchor == "middle" and ls:
        x += ls / 2
    paint = (f'fill="#fff" stroke="{INK}" stroke-width="{sw}" paint-order="stroke" '
             f'stroke-linejoin="round"') if hollow else f'fill="{fill}"'
    return (f'<text x="{x:.2f}" y="{y:.2f}" font-family="{family}" font-size="{size:.2f}" '
            f'font-weight="{weight}" {paint} text-anchor="{anchor}" letter-spacing="{ls}" '
            f'{extra}>{s}</text>')


def paint(fill, line, sw=1.8):
    if line:
        return f'fill="#fff" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round"'
    return f'fill="{fill}"'


def zhuyin_col(syl, cx, center, zs, zcol, fill):
    """Vertical zhuyin column centred on `center`; tone mark beside the last symbol."""
    neutral = "˙" in syl
    syl = syl.replace("˙", "")
    tone = syl[-1] if syl[-1] in TONES else ""
    syms = syl[:-1] if tone else syl
    step = zs * 1.03
    top = center - len(syms) * step / 2
    out, last_y = [], center
    for k, s in enumerate(syms):
        last_y = top + (k + 1) * step - zs * 0.13
        out.append(t(cx, last_y, s, zs, "Huninn", fill))
    if tone:
        out.append(t(cx + zcol / 2 + zs * 0.03, last_y - zs * 0.23, tone, zs, "Huninn", fill,
                     anchor="start"))
    if neutral:
        out.append(t(cx, top - zs * 0.05, "˙", zs, "Huninn", fill))
    return "".join(out)


def word_zhuyin(chars, zys, cx, base, fs, fill, zfill, hollow=False, sw=3.0):
    zs, zcol, gcz, gap = fs * 0.31, fs * 0.33, fs * 0.06, fs * 0.12
    unit = fs + gcz + zcol
    x0 = cx - (unit * len(chars) + gap * (len(chars) - 1)) / 2
    out = []
    for i, (ch, zy) in enumerate(zip(chars, zys)):
        x = x0 + i * (unit + gap)
        out.append(t(x, base, ch, fs, "Huninn", fill, anchor="start", hollow=hollow, sw=sw))
        out.append(zhuyin_col(zy, x + fs + gcz + zcol / 2, base - 0.40 * fs, zs, zcol, zfill))
    return "".join(out)


def word_pinyin(chars, pys, cx, base, fs, adv, ps, fill, pfill, hollow=False, sw=3.0):
    """Characters with pinyin centred above each one."""
    out = []
    n = len(chars)
    for i, (ch, py) in enumerate(zip(chars, pys)):
        x = cx + (i - (n - 1) / 2) * adv
        out.append(t(x, base, ch, fs, "Huninn", fill, hollow=hollow, sw=sw))
        out.append(t(x, base - fs * 1.02, py, ps, "Andika", pfill))
    return "".join(out)


def word(script, chars, reading, cx, base, fs, fill, rfill, hollow=False, sw=3.0):
    if script == "simplified":
        return word_pinyin(chars, reading, cx, base, fs, fs * 1.15, fs * 0.345, fill, rfill, hollow, sw)
    return word_zhuyin(chars, reading, cx, base, fs, fill, rfill, hollow, sw)


def badge_path(cx, cy, R=64.0, r=15.0, n=16):
    """Outline of a flower badge: n petals (radius r) on a ring of radius R."""
    half = math.pi / n
    h = math.sqrt(r * r - (R * math.sin(half)) ** 2)
    rho = R * math.cos(half) + h
    pts = [(cx + rho * math.cos((2 * k - 1) * half), cy + rho * math.sin((2 * k - 1) * half))
           for k in range(n)]
    d = f"M{pts[0][0]:.2f} {pts[0][1]:.2f} "
    for k in range(n):
        x, y = pts[(k + 1) % n]
        d += f"A{r} {r} 0 0 1 {x:.2f} {y:.2f} "
    return d + "Z"


def sparkle(cx, cy, s, fill, line):
    return (f'<path transform="translate({cx} {cy}) scale({s})" '
            f'd="M0 -8 Q1.4 -1.4 8 0 Q1.4 1.4 0 8 Q-1.4 1.4 -8 0 Q-1.4 -1.4 0 -8Z" '
            f'{paint(fill, line, 1.4 / s)}/>')


def cloud(cx, cy, s, line):
    return (f'<path transform="translate({cx} {cy}) scale({s})" '
            f'd="M-22 8 H22 A9 9 0 0 0 20 -9 A12 12 0 0 0 -2 -14 A10 10 0 0 0 -19 -6 A8 8 0 0 0 -22 8Z" '
            f'{paint("#fff", line, 1.8 / s)}/>')


def coin(cx, cy, r, bg, line):
    hole = r * 0.27
    rim = INK if line else GOLD_D
    return (f'<circle cx="{cx}" cy="{cy}" r="{r}" {paint(GOLD, line)} '
            f'{"" if line else f"stroke={chr(34)}{GOLD_D}{chr(34)} stroke-width={chr(34)}2{chr(34)}"}/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.72:.2f}" fill="none" stroke="{rim}" '
            f'stroke-width="1" opacity=".7"/>'
            f'<rect x="{cx - hole:.2f}" y="{cy - hole:.2f}" width="{2 * hole:.2f}" '
            f'height="{2 * hole:.2f}" fill="{"#fff" if line else bg}" stroke="{rim}" stroke-width="1.5"/>')


HEART = ("M0,14 C -26,-4 -22,-26 -6,-24 C -2,-23.5 0,-20 0,-17 "
         "C 0,-20 2,-23.5 6,-24 C 22,-26 26,-4 0,14 Z")


def fit(text, size, width, k=0.55):
    """Shrink a font size so an approximate text width fits."""
    return min(size, width / (k * len(text)))


# ------------------------------------------------------------------ front and back (design units)
def front(d, script, line):
    i = d["i"]
    o = [f'<rect width="300" height="{DH:.2f}" fill="{"#fff" if line else f"url(#bg{i})"}"/>']
    sc = "".join(f"A18.75 16 0 0 1 {37.5 * (k - 1):.2f} 78 " for k in range(8, 0, -1))
    o.append(f'<path d="M0 0 H300 V78 {sc}Z" {paint(d["flap"], line)}/>')
    if not line:
        o += [f'<circle cx="{x}" cy="{y}" r="2.3" fill="#fff" opacity=".75"/>'
              for y in (18, 40, 62) for x in range(18 if y != 40 else 37, 300, 38)]
    o += [cloud(56, 162, 1.05, line), cloud(248, 300, .85, line)]
    o.append(f'<path d="{badge_path(150, 228)}" {paint(d["main"], line)}/>')
    o.append(f'<circle cx="150" cy="228" r="57" fill="none" stroke="{INK if line else "#fff"}" '
             f'stroke-width="1.8" stroke-dasharray="5 4.2"/>')
    o.append(t(150, 258, d["badge"], 82, "Huninn", "#fff", hollow=line, sw=4))
    o += [sparkle(244, 148, 1.25, GOLD, line), sparkle(50, 312, .95, GOLD, line)]
    if not line:
        o += [sparkle(264, 206, .6, "#fff", False), sparkle(38, 232, .55, d["main"], False)]
    chars = d["simp"] if script == "simplified" else d["trad"]
    reading = d["py"] if script == "simplified" else d["zy"]
    o.append(word(script, chars, reading, 150, 393, 42, BROWN, INK if line else d["accent"],
                  hollow=line, sw=3))
    o.append(t(150, 438, d["en"], fit(d["en"], 19, 250), "Fredoka", INK if line else d["accent"], 600))
    o += [coin(98, 492, 17, d["bg1"], line), coin(150, 504, 19, d["bg1"], line),
          coin(202, 492, 17, d["bg1"], line)]
    if not line:
        o += [f'<circle cx="66" cy="466" r="3" fill="{d["main"]}"/>',
              f'<circle cx="236" cy="458" r="2.5" fill="{GOLD}"/>',
              f'<circle cx="250" cy="528" r="3" fill="{d["main"]}"/>',
              f'<circle cx="48" cy="520" r="2.5" fill="{GOLD}"/>']
    o.append(t(150, 556, "Year of the Goat · 2027", 10.5, "Fredoka", INK if line else BROWN, 500,
               ls=.8, extra='opacity=".75"'))
    return "".join(o)


def back(d, script, line):
    i, b = d["i"], BACK[script]
    gx, gy = 300 - S_W / K, DH - B_H / K          # glue zones: right strip, bottom strip
    cx = gx / 2
    fill_r = INK if line else d["accent"]
    o = [f'<rect width="300" height="{DH:.2f}" fill="{"#fff" if line else f"url(#bg{i})"}"/>',
         f'<rect x="{gx:.2f}" y="0" width="{300 - gx:.2f}" height="{DH:.2f}" '
         f'fill="url(#{"hatchL" if line else "hatchC"})"/>',
         f'<rect x="0" y="{gy:.2f}" width="{gx:.2f}" height="{DH - gy:.2f}" '
         f'fill="url(#{"hatchL" if line else "hatchC"})"/>',
         t(gx + (300 - gx) / 2, DH / 2, "glue", 10, "Fredoka", INK if line else BROWN, 500, ls=2,
           extra=f'transform="rotate(90 {gx + (300 - gx) / 2:.2f} {DH / 2:.2f})" opacity=".7"'),
         t(cx, gy + (DH - gy) / 2 + 4, "glue", 10, "Fredoka", INK if line else BROWN, 500, ls=2,
           extra='opacity=".7"'),
         cloud(52, 150, .8, line), sparkle(214, 136, 1.0, GOLD, line), sparkle(232, 168, .55, GOLD, line),
         word(script, b["word"], b["word_r"], cx, 236, 34, BROWN, fill_r, hollow=line, sw=2.6),
         t(cx, 266, "red envelope", 12, "Fredoka", fill_r, 500, ls=1.5)]
    for k, (lab, ch, r) in enumerate((("To", b["to"], b["to_r"]), ("From", b["frm"], b["frm_r"]))):
        y = 336 + k * 62
        o.append(t(30, y, lab, 15, "Fredoka", INK if line else BROWN, 600, anchor="start"))
        lx = 30 + (22 if lab == "To" else 42)
        o.append(t(lx, y, ch, 18, "Huninn", INK if line else BROWN, anchor="start"))
        if script == "simplified":
            o.append(t(lx + 9, y - 19, r, 9, "Andika", fill_r))
            line_x = lx + 30
        else:
            o.append(zhuyin_col(r, lx + 24, y - 7.5, 8.2, 8.6, fill_r))
            line_x = lx + 40
        o.append(f'<path d="M{line_x} {y + 2} H{gx - 22:.2f}" stroke="{INK if line else BROWN}" '
                 f'stroke-opacity=".45" stroke-width="1.2" stroke-linecap="round"/>')
    o += [coin(cx - 30, 452, 10, d["bg1"], line), coin(cx, 458, 11, d["bg1"], line),
          coin(cx + 30, 452, 10, d["bg1"], line)]
    o.append(t(cx, 490, "Year of the Goat · 2027", 9.5, "Fredoka", INK if line else BROWN, 500, ls=.8,
               extra='opacity=".7"'))
    return "".join(o)


# ------------------------------------------------------------------ flat template (page px)
def template(ox, oy, d, script, line, pid, lw=0.9, dash="5 4", art=True):
    xs0, xf0 = ox, ox + S_W
    xf1, xb1 = xf0 + EW, xf0 + 2 * EW
    yt0, yf0 = oy, oy + T_H
    yf1, ybt = yf0 + EH, yf0 + EH + B_H
    q = PX
    top = (f"M{xf0:.2f} {yf0:.2f} L{xf0 + .15 * q:.2f} {yt0 + .25 * q:.2f} "
           f"Q{xf0 + .2 * q:.2f} {yt0:.2f} {xf0 + .45 * q:.2f} {yt0:.2f} H{xf1 - .45 * q:.2f} "
           f"Q{xf1 - .2 * q:.2f} {yt0:.2f} {xf1 - .15 * q:.2f} {yt0 + .25 * q:.2f} L{xf1:.2f} {yf0:.2f} Z")
    side = (f"M{xf0:.2f} {yf0:.2f} L{xs0:.2f} {yf0 + .3 * q:.2f} V{yf1 - .3 * q:.2f} "
            f"L{xf0:.2f} {yf1:.2f} Z")
    bottom = (f"M{xf0:.2f} {yf1:.2f} L{xf0 + .35 * q:.2f} {ybt:.2f} H{xf1 - .35 * q:.2f} "
              f"L{xf1:.2f} {yf1:.2f} Z")
    o = [f'<defs><clipPath id="tc{pid}"><path d="{top}"/></clipPath></defs>',
         f'<path d="{top}" fill="{"#fff" if line else d["flap"]}"/>',
         f'<path d="{side}" fill="{"#fff" if line else d["bg1"]}"/>',
         f'<path d="{bottom}" fill="{"#fff" if line else d["bg1"]}"/>']
    if not line:
        o.append(f'<g clip-path="url(#tc{pid})">' + "".join(
            f'<circle cx="{x:.2f}" cy="{y:.2f}" r="2.6" fill="#fff" opacity=".75"/>'
            for y in (yt0 + 14, yt0 + 40, yt0 + 66, yt0 + 92)
            for x in [xf0 + 20 + 42 * j + (21 if int((y - yt0) // 26) % 2 else 0) for j in range(8)]) + "</g>")
    hx, hy = (xf0 + xf1) / 2, yt0 + .42 * q
    o.append(f'<path transform="translate({hx:.2f} {hy:.2f}) rotate(180) scale(.55)" d="{HEART}" '
             f'{paint("#fff", line, 1.8 / .55)}/>')
    if art:
        o.append(f'<svg x="{xf0:.2f}" y="{yf0:.2f}" width="{EW:.2f}" height="{EH:.2f}" '
                 f'viewBox="0 0 300 {DH:.2f}">{front(d, script, line)}</svg>')
        o.append(f'<svg x="{xf1:.2f}" y="{yf0:.2f}" width="{EW:.2f}" height="{EH:.2f}" '
                 f'viewBox="0 0 300 {DH:.2f}">{back(d, script, line)}</svg>')
    cut = (f"M{xf0:.2f} {yf0:.2f} L{xs0:.2f} {yf0 + .3 * q:.2f} V{yf1 - .3 * q:.2f} L{xf0:.2f} {yf1:.2f} "
           f"L{xf0 + .35 * q:.2f} {ybt:.2f} H{xf1 - .35 * q:.2f} L{xf1:.2f} {yf1:.2f} "
           f"H{xb1:.2f} V{yf0:.2f} H{xf1:.2f} "
           f"L{xf1 - .15 * q:.2f} {yt0 + .25 * q:.2f} Q{xf1 - .2 * q:.2f} {yt0:.2f} {xf1 - .45 * q:.2f} {yt0:.2f} "
           f"H{xf0 + .45 * q:.2f} Q{xf0 + .2 * q:.2f} {yt0:.2f} {xf0 + .15 * q:.2f} {yt0 + .25 * q:.2f} Z")
    col = "#777" if line else CUT
    o.append(f'<path d="{cut}" fill="none" stroke="{col}" stroke-width="{lw}" stroke-linejoin="round"/>')
    folds = (f"M{xf0:.2f} {yf0:.2f} V{yf1:.2f} M{xf1:.2f} {yf0:.2f} V{yf1:.2f} "
             f"M{xf0:.2f} {yf0:.2f} H{xf1:.2f} M{xf0:.2f} {yf1:.2f} H{xf1:.2f}")
    o.append(f'<path d="{folds}" fill="none" stroke="{col}" stroke-width="{lw}" stroke-dasharray="{dash}"/>')
    return "".join(o), (ybt, xs0, xb1)


# ------------------------------------------------------------------ page pieces
def icon_cut(x, y, c):
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{c}" stroke-width="1.3" '
            f'stroke-linecap="round"><circle cx="-3.2" cy="4.5" r="2.6"/><circle cx="3.2" cy="4.5" r="2.6"/>'
            f'<path d="M-1.8 2.4 L4 -7 M1.8 2.4 L-4 -7"/></g>')


def icon_fold(x, y, c):
    return (f'<g transform="translate({x} {y})" fill="none" stroke="{c}" stroke-width="1.3" '
            f'stroke-linecap="round"><path d="M-6 6 H6 M-6 6 V-6 H6 V6" stroke-dasharray="2.2 2"/>'
            f'<path d="M-3 -2 Q1 -9 5 -3 M5 -3 L5.4 -6.4 M5 -3 L2 -3.6"/></g>')


def icon_glue(x, y, c, line):
    return (f'<rect x="{x - 6}" y="{y - 6}" width="12" height="12" rx="1.5" '
            f'fill="url(#{"hatchL" if line else "hatchC"})" stroke="{c}" stroke-width="1.1"/>')


def how_band(ybt, pw, line):
    c = "#555" if line else BROWN
    y = ybt + 38
    items = [("cut", "Cut on solid lines"), ("fold", "Fold on dashed lines"),
             ("glue", "Glue flaps onto striped areas")]
    o = []
    for k, (kind, label) in enumerate(items):
        gc = pw / 2 + (k - 1) * 236
        tw = len(label) * 6.3
        x = gc - (tw + 20) / 2
        o.append({"cut": icon_cut, "fold": icon_fold}.get(kind, lambda a, b, c_: icon_glue(a, b, c_, line))(x + 6, y - 4, c))
        o.append(t(x + 20, y, label, 12, "Fredoka", c, 500, anchor="start"))
    o.append(t(pw / 2, y + 24, "Print at 100% (Actual size)  ·  3.5 × 6.75 in, fits US bills unfolded  ·  "
               "Close the flap with a sticker", 10.5, "Fredoka", c, 500, extra='opacity=".8"'))
    return "".join(o)


def footer(pw, ph, left):
    brand = f"© 2027 {BRAND}  ·  " if BRAND else ""
    return (t(48, ph - 26, left, 9.5, "Fredoka", "#9A8F89", 500, anchor="start") +
            t(pw - 48, ph - 26, f"{brand}For personal & classroom use. Please do not resell or share the file.",
              9.5, "Fredoka", "#9A8F89", 500, anchor="end"))


def mini_badge(cx, cy, s, d, line=False):
    return (f'<g transform="translate({cx} {cy}) scale({s}) translate(-150 -228)">'
            f'<path d="{badge_path(150, 228)}" {paint(d["main"], line)}/>'
            f'<circle cx="150" cy="228" r="57" fill="none" stroke="#fff" stroke-width="2.4" '
            f'stroke-dasharray="5 4.2"/>' + t(150, 258, d["badge"], 82, "Huninn", "#fff") + '</g>')


def info_page(script, pw, ph):
    b = BACK[script]
    dx, dy = (pw - 816) / 2, (ph - 1056) / 2
    d0 = DESIGNS[0]
    o = [f'<g transform="translate({dx:.2f} {dy:.2f})">',
         t(408, 74, "How to Make Your Red Envelopes", 28, "Fredoka", BROWN, 600),
         t(408, 102, f"Year of the Goat 2027  ·  4 designs + 4 color-your-own  ·  {b['label']}",
           13, "Fredoka", d0["accent"], 500)]
    s = 0.36
    body, _ = template(0, 0, d0, script, False, "info", lw=0.9 / s, dash=f"{5 / s:.1f} {4 / s:.1f}")
    o.append(f'<g transform="translate(70 132) scale({s})">{body}</g>')
    ly = 132 + 840 * s + 26
    o += [f'<path d="M78 {ly - 4} H100" stroke="{CUT}" stroke-width="1.2"/>',
          t(106, ly, "cut", 11.5, "Fredoka", BROWN, 500, anchor="start"),
          f'<path d="M146 {ly - 4} H168" stroke="{CUT}" stroke-width="1.2" stroke-dasharray="4 3"/>',
          t(174, ly, "fold", 11.5, "Fredoka", BROWN, 500, anchor="start"),
          icon_glue(226, ly - 4, CUT, False), t(238, ly, "glue", 11.5, "Fredoka", BROWN, 500, anchor="start")]
    steps = [["Print at 100% (Actual size).", "Cardstock works best; plain paper is fine."],
             ["Cut along the solid lines."],
             ["Fold along every dashed line."],
             ["Glue the side and bottom flaps", "onto the striped areas on the back."],
             ["Write names on the back, slip in a crisp bill,", "and close the top flap with a sticker."]]
    y = 166
    for n, lines in enumerate(steps, 1):
        o.append(f'<circle cx="372" cy="{y - 5}" r="13" fill="{DESIGNS[(n - 1) % 4]["main"]}"/>')
        o.append(t(372, y, str(n), 14, "Fredoka", "#fff", 600))
        for k, ln in enumerate(lines):
            o.append(t(396, y + k * 20, ln, 14.5 if k == 0 else 13, "Fredoka", BROWN, 600 if k == 0 else 500,
                       anchor="start", extra='' if k == 0 else 'opacity=".8"'))
        y += 58
    o.append(f'<path d="M70 500 H746" stroke="{BROWN}" stroke-opacity=".2" stroke-width="1"/>')
    o.append(t(70, 540, "Learn the Blessings", 22, "Fredoka", BROWN, 600, anchor="start"))
    o.append(t(282, 540, b["learn"], 20, "Huninn", d0["accent"], anchor="start", ls=2))
    for k, d in enumerate(DESIGNS):
        cx0, cy0 = 70 + (k % 2) * 346, 562 + (k // 2) * 176
        o.append(f'<rect x="{cx0}" y="{cy0}" width="330" height="160" rx="18" fill="{d["bg0"]}"/>')
        chars = d["simp"] if script == "simplified" else d["trad"]
        reading = d["py"] if script == "simplified" else d["zy"]
        o.append(word(script, chars, reading, cx0 + 165, cy0 + 82, 32, BROWN, d["accent"]))
        o.append(t(cx0 + 165, cy0 + 116, d["meaning"], 15, "Fredoka", d["accent"], 600))
        o.append(t(cx0 + 165, cy0 + 138, d["note"], fit(d["note"], 11.5, 300, .5), "Fredoka", BROWN, 500))
    for k, d in enumerate(DESIGNS):
        bx = 70 + 84.5 + k * 169
        o.append(mini_badge(bx, 952, .3, d))
        r = d["badge_py"] if script == "simplified" else d["badge_zy"]
        rf = "Andika" if script == "simplified" else "Huninn"
        o.append(f'<text x="{bx}" y="998" text-anchor="middle" font-size="12.5" fill="{BROWN}" '
                 f'font-family="Fredoka" font-weight="500"><tspan font-family="Huninn" font-size="14">'
                 f'{d["badge"]}</tspan> <tspan font-family="{rf}" fill="{d["accent"]}">{r}</tspan>'
                 f'  {d["badge_en"]}</text>')
    o.append("</g>")
    o.append(footer(pw, ph, "Red Envelopes · Year of the Goat 2027"))
    return "".join(o)


def defs():
    g = "".join(f'<linearGradient id="bg{d["i"]}" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{d["bg0"]}"/><stop offset="1" stop-color="{d["bg1"]}"/>'
                f'</linearGradient>' for d in DESIGNS)
    hatch = "".join(
        f'<pattern id="{pid}" width="7" height="7" patternUnits="userSpaceOnUse" '
        f'patternTransform="rotate(45)"><line x1="0" y1="0" x2="0" y2="7" stroke="{c}" stroke-width="2.4"/>'
        f'</pattern>' for pid, c in (("hatchC", "rgba(138,90,68,.22)"), ("hatchL", "#C8C8C8")))
    return f'<svg width="0" height="0" style="position:absolute"><defs>{g}{hatch}</defs></svg>'


def document(script, paper):
    pw, ph, size = PAPERS[paper]
    pages = [info_page(script, pw, ph)]
    for line in (False, True):
        for d in DESIGNS:
            oy = max(0.5 * PX, (ph - (T_H + EH + B_H) - 150) / 2)
            ox = (pw - (S_W + 2 * EW)) / 2
            body, (ybt, _, _) = template(ox, oy, d, script, line, f'{d["i"]}{int(line)}')
            kind = "color-your-own" if line else "color"
            pages.append(body + how_band(ybt, pw, line) +
                         footer(pw, ph, f'Design {d["i"] + 1} of 4 ({kind})  ·  {d["badge"]} {d["badge_en"]}'))
    links = "\n".join(f'<link rel="stylesheet" href="file://{NM}/@fontsource/{c}">' for c in FONT_CSS)
    body = "".join(
        f'<div class="page"><svg width="{pw:.2f}" height="{ph:.2f}" viewBox="0 0 {pw:.2f} {ph:.2f}">'
        f'{p}</svg></div>' for p in pages)
    return f'''<!doctype html><html><head><meta charset="utf-8">{links}
<style>
 @page {{ size: {size}; margin: 0 }}
 html, body {{ margin: 0; padding: 0; background: #fff }}
 .page {{ width: {pw:.2f}px; height: {ph - 1:.2f}px; overflow: hidden; break-after: page }}
 .page:last-child {{ break-after: auto }}
 svg {{ display: block }}
</style></head><body>{defs()}{body}</body></html>'''


if __name__ == "__main__":
    OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
    NM = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "node_modules")
    BRAND = sys.argv[3] if len(sys.argv) > 3 else ""
    os.makedirs(OUT, exist_ok=True)
    for script in ("simplified", "traditional"):
        for paper in ("letter", "a4"):
            path = os.path.join(OUT, f"red-envelopes-{script}-{paper}.html")
            with open(path, "w", encoding="utf-8") as f:
                f.write(document(script, paper))
            print("wrote", path)
else:
    NM = os.path.abspath("node_modules")
    BRAND = ""
