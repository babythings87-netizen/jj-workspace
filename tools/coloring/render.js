// Render page.html to a PNG preview and a US Letter PDF.
// Usage: node render.js <out-dir> [scale]
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const outDir = process.argv[2] || __dirname;
  const scale = Number(process.argv[3] || 1);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 816, height: 1056 }, deviceScaleFactor: scale });
  await page.goto('file://' + path.join(__dirname, 'page.html'));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  await page.screenshot({ path: path.join(outDir, 'bubble-tea-sample.png') });
  await page.pdf({ path: path.join(outDir, 'bubble-tea-sample.pdf'), format: 'Letter', printBackground: true });
  await browser.close();
  console.log('rendered to', outDir);
})();
