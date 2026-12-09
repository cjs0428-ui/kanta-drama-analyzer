const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const scale = +(process.argv[4] || 1);
  const p = await b.newPage({ viewport: { width: 800, height: 1000 }, deviceScaleFactor: scale });
  await p.goto('file://' + path.resolve(process.argv[2])); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(800);
  await p.screenshot({ path: process.argv[3], fullPage: true }); await b.close();
})();
