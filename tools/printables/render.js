// Render an HTML page to PNG (and optionally a US Letter PDF).
// Usage: node render.js <page.html> <out.png> <width> <height> [scale] [out.pdf]
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const [html, png, w, h, scale = '1', pdf] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({
    viewport: { width: Number(w), height: Number(h) },
    deviceScaleFactor: Number(scale),
  });
  await page.goto('file://' + path.resolve(html));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(400);
  await page.screenshot({ path: png, fullPage: true });
  if (pdf) await page.pdf({ path: pdf, preferCSSPageSize: true, printBackground: true });
  await browser.close();
  console.log('rendered', png);
})();
