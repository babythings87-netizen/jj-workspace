# printables

Etsy 列印品的產生程式（Python 產生 HTML／SVG，Playwright 轉成 PDF 和圖檔）。

## 準備字型（都是 OFL，可商用）
```bash
npm install @fontsource/ma-shan-zheng @fontsource/lxgw-wenkai-tc @fontsource/noto-serif-tc @fontsource/noto-sans-tc @fontsource/huninn @fontsource/fredoka @fontsource/cormorant-garamond @fontsource/dm-sans @fontsource/andika
```

## 紅包風格選擇圖
```bash
python3 gen_style_board.py <輸出資料夾> <node_modules 路徑>
node render.js <輸出資料夾>/page.html board.png 1180 1080 2
```

## 紅包（風格 C）
產生 4 份 HTML（簡體／繁體 × Letter／A4），每份 9 頁：
```bash
python3 gen_red_envelopes.py <輸出資料夾> <node_modules 路徑> [店名]
node render.js <輸出資料夾>/red-envelopes-simplified-letter.html preview.png 816 1056 1 out.pdf
```
A4 用 `794 1123`。

## 商品照片（7 張，3000 × 2250）
```bash
python3 gen_listing_images.py <輸出資料夾> <node_modules 路徑> [店名]
node render.js <輸出資料夾>/listing-01.html 01.png 1500 1125 2
```
