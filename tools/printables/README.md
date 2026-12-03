# printables

Etsy 列印品的產生程式（Python 產生 HTML／SVG，Playwright 轉成圖檔）。

## 準備字型（都是 OFL，可商用）
```bash
npm install @fontsource/ma-shan-zheng @fontsource/lxgw-wenkai-tc @fontsource/noto-serif-tc @fontsource/noto-sans-tc @fontsource/huninn @fontsource/fredoka @fontsource/cormorant-garamond @fontsource/dm-sans
```

## 紅包風格選擇圖
```bash
python3 gen_style_board.py <輸出資料夾> <node_modules 路徑>
node render.js <輸出資料夾>/page.html board.png 1180 1080 2
```
