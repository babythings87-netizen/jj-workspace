# 著色頁產生器

用程式畫向量線條，輸出美國 Letter 尺寸的 PNG 預覽和 PDF。

```bash
cd tools/coloring
npm install @fontsource/huninn @fontsource/fredoka
python3 gen_bubble_tea.py
node render.js . 2
```

- 字型：jf open 粉圓（Huninn）、Fredoka，都是 OFL 授權，可以商用
- `gen_bubble_tea.py` 產生 `page.html`，`render.js` 把它輸出成 `bubble-tea-sample.png` 和 `.pdf`
