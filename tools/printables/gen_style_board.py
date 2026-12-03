#!/usr/bin/env python3
"""Style board: three red-envelope styles plus a matching flashcard each.

Writes page.html into <out_dir>. Fonts come from @fontsource packages in
<node_modules> (all OFL). Render with: node render.js <out_dir>/page.html out.png 1180 1080 2

Usage: python3 gen_style_board.py <out_dir> <node_modules>
"""
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
NM = os.path.abspath(sys.argv[2] if len(sys.argv) > 2 else "node_modules")

CSS = [
    "ma-shan-zheng/400.css",
    "lxgw-wenkai-tc/700.css",
    "noto-serif-tc/700.css", "noto-serif-tc/900.css",
    "noto-sans-tc/400.css", "noto-sans-tc/500.css", "noto-sans-tc/700.css",
    "huninn/400.css",
    "fredoka/500.css", "fredoka/600.css",
    "cormorant-garamond/500.css", "cormorant-garamond/600.css",
    "cormorant-garamond/500-italic.css", "cormorant-garamond/600-italic.css",
    "dm-sans/300.css", "dm-sans/400.css", "dm-sans/500.css",
]
links = "\n".join(
    f'<link rel="stylesheet" href="file://{NM}/@fontsource/{c}">' for c in CSS)

W, H = 300, 580      # envelope front
CW, CH = 300, 190    # flashcard


def t(x, y, s, size, family, fill, weight=400, anchor="middle", ls=0, style="normal", extra=""):
    # Letter spacing adds space after the last glyph too; shift centred text back.
    if anchor == "middle" and ls:
        x += ls / 2
    return (f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
            f'font-weight="{weight}" font-style="{style}" fill="{fill}" '
            f'text-anchor="{anchor}" letter-spacing="{ls}" {extra}>{s}</text>')


def grain(w, h, op=0.35, rx=0):
    return (f'<rect width="{w}" height="{h}" rx="{rx}" fill="#000" filter="url(#grain)" '
            f'opacity="{op}" style="mix-blend-mode:multiply"/>')


def meander(x0, x1, y, h, stroke, sw=1.0):
    """回紋 band: square spirals on a baseline."""
    u = h  # unit width equals height
    parts = []
    n = int((x1 - x0) // u)
    start = x0 + ((x1 - x0) - n * u) / 2
    for i in range(n):
        x = start + i * u
        s = u / 16
        parts.append(
            f"M{x:.2f} {y + h:.2f} V{y:.2f} H{x + 12 * s:.2f} V{y + 12 * s:.2f} "
            f"H{x + 4 * s:.2f} V{y + 4 * s:.2f} H{x + 8 * s:.2f} V{y + 8 * s:.2f}")
    parts.append(f"M{start:.2f} {y + h:.2f} H{start + n * u:.2f}")
    return (f'<path d="{" ".join(parts)}" fill="none" stroke="{stroke}" '
            f'stroke-width="{sw}" stroke-linecap="square"/>')


def concave_frame(x, y, w, h, r, stroke, sw):
    """Frame with inward (concave) corners, a classic Chinese border."""
    x1, y1 = x + w, y + h
    d = (f"M{x + r} {y} H{x1 - r} A{r} {r} 0 0 0 {x1} {y + r} V{y1 - r} "
         f"A{r} {r} 0 0 0 {x1 - r} {y1} H{x + r} A{r} {r} 0 0 0 {x} {y1 - r} "
         f"V{y + r} A{r} {r} 0 0 0 {x + r} {y} Z")
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}"/>'


def sparkle(cx, cy, s, fill):
    return (f'<path transform="translate({cx} {cy}) scale({s})" '
            f'd="M0 -8 Q1.4 -1.4 8 0 Q1.4 1.4 0 8 Q-1.4 1.4 -8 0 Q-1.4 -1.4 0 -8Z" fill="{fill}"/>')


def cloud(cx, cy, s, fill, stroke=None):
    st = f'stroke="{stroke}" stroke-width="{1.4 / s:.2f}"' if stroke else ""
    return (f'<g transform="translate({cx} {cy}) scale({s})">'
            f'<path d="M-22 8 H22 A9 9 0 0 0 20 -9 A12 12 0 0 0 -2 -14 A10 10 0 0 0 -19 -6 '
            f'A8 8 0 0 0 -22 8Z" fill="{fill}" {st}/></g>')


def coin(cx, cy, r, bg):
    hole = r * 0.27
    return (f'<g><circle cx="{cx}" cy="{cy}" r="{r}" fill="#F6C95E" stroke="#E0A33C" stroke-width="2"/>'
            f'<circle cx="{cx}" cy="{cy}" r="{r * 0.72:.1f}" fill="none" stroke="#E0A33C" '
            f'stroke-width="1" opacity=".7"/>'
            f'<rect x="{cx - hole:.1f}" y="{cy - hole:.1f}" width="{2 * hole:.1f}" height="{2 * hole:.1f}" '
            f'fill="{bg}" stroke="#E0A33C" stroke-width="1.5"/></g>')


# ---------------------------------------------------------------- A 傳統紅金
GOLD = "url(#gold)"
env_a = f'''
<rect width="{W}" height="{H}" fill="url(#aRed)"/>
<circle cx="150" cy="290" r="150" fill="url(#aGlow)"/>
{grain(W, H, .45)}
<rect x="12" y="12" width="{W - 24}" height="{H - 24}" fill="none" stroke="{GOLD}" stroke-width="1.3"/>
{concave_frame(19, 19, W - 38, H - 38, 11, GOLD, .8)}
<path d="M0 0 H{W} V92 Q150 140 0 92 Z" fill="#9C0E18"/>
{grain(W, 120, .35)}
<path d="M0 92 Q150 140 {W} 92" fill="none" stroke="{GOLD}" stroke-width="1.3"/>
<circle cx="150" cy="116" r="18" fill="{GOLD}"/>
<circle cx="150" cy="116" r="14.5" fill="none" stroke="#9C0E18" stroke-width=".8"/>
{t(150, 124, "吉", 21, "Ma Shan Zheng", "#9C0E18")}
<path d="M150 204 L232 286 L150 368 L68 286 Z" fill="#A50F1A" stroke="{GOLD}" stroke-width="2.2"/>
<path d="M150 213 L223 286 L150 359 L77 286 Z" fill="none" stroke="{GOLD}" stroke-width=".8"/>
{t(150, 326, "福", 114, "Ma Shan Zheng", GOLD)}
{t(150, 430, "三羊开泰", 36, "Ma Shan Zheng", GOLD, ls=8)}
{t(150, 456, "sān yáng kāi tài", 16, "Cormorant Garamond", "#EBCB82", 500, ls=1, style="italic")}
<path d="M98 478 H140 M160 478 H202" stroke="{GOLD}" stroke-width=".9"/>
<path d="M150 474 L154 478 L150 482 L146 478 Z" fill="{GOLD}"/>
{t(150, 506, "HAPPY LUNAR NEW YEAR", 12.5, "Cormorant Garamond", "#F1D79A", 600, ls=3.4)}
{t(150, 523, "YEAR OF THE GOAT · 2027", 9.5, "Cormorant Garamond", "#E2BE74", 600, ls=2.4)}
{meander(34, 266, 537, 10, GOLD, .9)}
'''

card_a = f'''
<rect width="{CW}" height="{CH}" fill="#FBF3E3"/>
{grain(CW, CH, .25)}
<rect x="8" y="8" width="{CW - 16}" height="{CH - 16}" fill="none" stroke="#B3121F" stroke-width="2.4"/>
{concave_frame(14, 14, CW - 28, CH - 28, 8, "#C9973F", .8)}
{t(113, 62, "yé", 19, "Cormorant Garamond", "#B3121F", 600)}
{t(187, 62, "ye", 19, "Cormorant Garamond", "#B3121F", 600)}
{t(113, 126, "爷", 62, "LXGW WenKai TC", "#2B1A14", 700)}
{t(187, 126, "爷", 62, "LXGW WenKai TC", "#2B1A14", 700)}
{t(150, 162, "Grandpa  (Dad’s dad)", 16, "Cormorant Garamond", "#2B1A14", 600)}
'''

# ---------------------------------------------------------------- B 現代簡約
RED_B, INK_B, PAPER_B = "#C8302C", "#2A2522", "#F4ECDF"
env_b = f'''
<rect width="{W}" height="{H}" fill="{PAPER_B}"/>
{grain(W, H, .3)}
<path d="M0 0 H{W} V62 L150 98 L0 62 Z" fill="#EEE3D2"/>
<path d="M0 62 L150 98 L{W} 62" fill="none" stroke="#D6C7B0" stroke-width=".9"/>
<circle cx="150" cy="246" r="98" fill="{RED_B}"/>
{t(150, 290, "羊", 124, "Noto Serif TC", PAPER_B, 900)}
{t(34, 438, "2027", 66, "DM Sans", INK_B, 300, anchor="start", ls=-1)}
{t(37, 470, "Year of the Goat", 23, "Cormorant Garamond", INK_B, 500, anchor="start", style="italic")}
{t(38, 494, "sān yáng kāi tài", 11, "DM Sans", "#8C7F72", 400, anchor="start", ls=1.4)}
{t(253, 396, "三", 21, "Noto Serif TC", RED_B, 700)}
{t(253, 424, "羊", 21, "Noto Serif TC", RED_B, 700)}
{t(253, 452, "开", 21, "Noto Serif TC", RED_B, 700)}
{t(253, 480, "泰", 21, "Noto Serif TC", RED_B, 700)}
<rect x="239" y="498" width="28" height="28" rx="3" fill="{RED_B}"/>
{t(253, 518, "吉", 17, "Noto Serif TC", PAPER_B, 900)}
<path d="M36 546 H264" stroke="{INK_B}" stroke-opacity=".25" stroke-width=".8"/>
{t(36, 562, "HAPPY LUNAR NEW YEAR", 8.5, "DM Sans", INK_B, 500, anchor="start", ls=3)}
{t(264, 562, "丁未", 9, "Noto Serif TC", INK_B, 700, anchor="end", ls=2)}
'''

card_b = f'''
<rect width="{CW}" height="{CH}" fill="#F8F3EB"/>
{grain(CW, CH, .22)}
<circle cx="26" cy="26" r="5" fill="{RED_B}"/>
{t(38, 29.5, "FAMILY  01", 8.5, "DM Sans", "#8C7F72", 500, anchor="start", ls=2.4)}
{t(113, 66, "yé", 15, "DM Sans", RED_B, 400)}
{t(187, 66, "ye", 15, "DM Sans", RED_B, 400)}
{t(113, 128, "爷", 58, "Noto Serif TC", INK_B, 700)}
{t(187, 128, "爷", 58, "Noto Serif TC", INK_B, 700)}
{t(150, 162, "Grandpa · Dad’s dad", 13, "DM Sans", INK_B, 400, ls=.4)}
'''

# ---------------------------------------------------------------- C 可愛粉彩
PINK, BROWN, PEACH = "#F59AAE", "#8A5A44", "#FFDFD3"
scallops = "".join(
    f"A18.75 16 0 0 1 {37.5 * (i - 1):.2f} 78 " for i in range(8, 0, -1))
dots = "".join(
    f'<circle cx="{x}" cy="{y}" r="2.3" fill="#fff" opacity=".75"/>'
    for y in (18, 40, 62) for x in range(18 if y != 40 else 37, 300, 38))
petals = "".join(
    f'<circle cx="{150 + 64 * __import__("math").cos(k * 3.14159 / 8):.2f}" '
    f'cy="{236 + 64 * __import__("math").sin(k * 3.14159 / 8):.2f}" r="15" fill="{PINK}"/>'
    for k in range(16))
env_c = f'''
<rect width="{W}" height="{H}" fill="url(#cPeach)"/>
{grain(W, H, .22)}
<path d="M0 0 H{W} V78 {scallops}Z" fill="#F7AEBD"/>
{dots}
{cloud(58, 168, 1.05, "#fff")}
{cloud(246, 314, .85, "#fff")}
{petals}
<circle cx="150" cy="236" r="66" fill="{PINK}"/>
<circle cx="150" cy="236" r="57" fill="none" stroke="#fff" stroke-width="1.8" stroke-dasharray="5 4.2"/>
{t(150, 266, "福", 82, "Huninn", "#fff")}
{sparkle(244, 150, 1.25, "#F6C95E")}
{sparkle(52, 318, .95, "#F6C95E")}
{sparkle(262, 214, .6, "#fff")}
{sparkle(40, 236, .55, PINK)}
{t(150, 382, "羊年快乐", 42, "Huninn", BROWN, ls=4)}
{t(150, 408, "yáng nián kuài lè", 14.5, "Fredoka", "#E68399", 500, ls=.6)}
{t(150, 450, "Happy Lunar New Year", 20, "Fredoka", "#EE7790", 600)}
{coin(98, 508, 17, PEACH)}
{coin(150, 520, 19, PEACH)}
{coin(202, 508, 17, PEACH)}
<circle cx="66" cy="480" r="3" fill="{PINK}"/><circle cx="236" cy="472" r="2.5" fill="#F6C95E"/>
<circle cx="250" cy="540" r="3" fill="{PINK}"/><circle cx="48" cy="530" r="2.5" fill="#F6C95E"/>
{t(150, 563, "Year of the Goat · 2027", 10.5, "Fredoka", BROWN, 500, ls=.8, extra='opacity=".75"')}
'''

card_c = f'''
<rect width="{CW}" height="{CH}" rx="18" fill="#FFF1EB"/>
{grain(CW, CH, .16, rx=18)}
<rect x="9" y="9" width="{CW - 18}" height="{CH - 18}" rx="12" fill="none" stroke="{PINK}"
 stroke-width="1.6" stroke-dasharray="5 4"/>
<path transform="translate(262 34) scale(.9)" d="M0 4 C0 -2 -8 -3 -8 3 C-8 8 0 12 0 14 C0 12 8 8 8 3 C8 -3 0 -2 0 4Z" fill="{PINK}"/>
{sparkle(36, 40, .7, "#F6C95E")}
{t(113, 64, "yé", 16, "Fredoka", "#EE7790", 500)}
{t(187, 64, "ye", 16, "Fredoka", "#EE7790", 500)}
{t(113, 126, "爷", 58, "Huninn", BROWN)}
{t(187, 126, "爷", 58, "Huninn", BROWN)}
{t(150, 162, "Grandpa (Dad’s dad)", 14, "Fredoka", BROWN, 500)}
'''

DEFS = '''
<svg width="0" height="0" style="position:absolute">
 <defs>
  <linearGradient id="aRed" x1="0" y1="0" x2="0" y2="1">
   <stop offset="0" stop-color="#C61E29"/><stop offset="1" stop-color="#A1101B"/>
  </linearGradient>
  <radialGradient id="aGlow"><stop offset="0" stop-color="#E0444A" stop-opacity=".55"/>
   <stop offset="1" stop-color="#E0444A" stop-opacity="0"/></radialGradient>
  <linearGradient id="gold" x1="0" y1="0" x2="1" y2="1">
   <stop offset="0" stop-color="#F7E2A6"/><stop offset=".42" stop-color="#DDB463"/>
   <stop offset=".68" stop-color="#C38E3E"/><stop offset="1" stop-color="#EECF87"/>
  </linearGradient>
  <linearGradient id="cPeach" x1="0" y1="0" x2="0" y2="1">
   <stop offset="0" stop-color="#FFEAE1"/><stop offset="1" stop-color="#FFDCCF"/>
  </linearGradient>
  <filter id="grain" x="0" y="0" width="100%" height="100%">
   <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="3" seed="7" stitchTiles="stitch"/>
   <feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  1.1 0 0 0 -.42"/>
  </filter>
 </defs>
</svg>'''


def col(key, name, note, env, card):
    return f'''
  <div class="col">
   <div class="lab"><span class="k">{key}</span><div><b>{name}</b><i>{note}</i></div></div>
   <svg class="obj" viewBox="0 0 {W} {H}" width="{W}" height="{H}">{env}</svg>
   <svg class="obj" viewBox="0 0 {CW} {CH}" width="{CW}" height="{CH}">{card}</svg>
  </div>'''


html = f'''<!doctype html><html lang="zh-Hant"><head><meta charset="utf-8">
{links}
<style>
 html,body{{margin:0;background:#E6E0D6}}
 .board{{width:1180px;box-sizing:border-box;padding:48px 64px 36px;font-family:'Noto Sans TC';color:#3A332D}}
 header h1{{font-family:'Noto Serif TC';font-weight:700;font-size:30px;margin:0 0 6px;letter-spacing:2px}}
 header p{{margin:0;font-size:14.5px;color:#6E655C}}
 .cols{{display:flex;justify-content:space-between;margin-top:30px}}
 .col{{width:300px;display:flex;flex-direction:column;gap:26px}}
 .lab{{display:flex;align-items:center;gap:12px;height:44px}}
 .k{{width:40px;height:40px;border-radius:50%;background:#3A332D;color:#F4EFE8;display:flex;
     align-items:center;justify-content:center;font:600 19px 'DM Sans'}}
 .lab b{{display:block;font-size:19px;font-weight:700;letter-spacing:1px}}
 .lab i{{display:block;font-style:normal;font-size:13px;color:#7A7067;margin-top:1px}}
 .obj{{display:block;filter:drop-shadow(0 14px 22px rgba(70,45,25,.17)) drop-shadow(0 2px 4px rgba(70,45,25,.12))}}
 footer{{margin-top:34px;font-size:13.5px;color:#6E655C;border-top:1px solid #CFC6BA;padding-top:16px;
         display:flex;justify-content:space-between}}
</style></head><body>{DEFS}
<div class="board">
 <header>
  <h1>紅包風格選擇</h1>
  <p>選一個當整家店的風格。上面是紅包，下面是同一個風格的學習字卡（家人稱謂系列）。</p>
 </header>
 <div class="cols">
  {col("A", "傳統紅金", "年味最濃 ・ 滿版紅色，家裡印比較耗墨", env_a, card_a)}
  {col("B", "現代簡約", "有質感、跟別家不一樣 ・ 省墨好印", env_b, card_b)}
  {col("C", "可愛粉彩", "小朋友最喜歡 ・ 學習教材最自然", env_c, card_c)}
 </div>
 <footer><span>每款都附兩版：簡體＋拼音（主力）、繁體＋注音</span><span>插圖之後可以換成你的手繪</span></footer>
</div></body></html>'''

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "page.html"), "w", encoding="utf-8") as f:
    f.write(html)
print("wrote", os.path.join(OUT, "page.html"))
