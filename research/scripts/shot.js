// Screenshot the built Crooked page's FLEX tab at a phone width. Usage: node shot.js SITE_DIR OUT_PNG SCALE
const { chromium } = require('playwright');
(async () => {
  const [site, out, scale] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 412, height: 915 }, deviceScaleFactor: Number(scale || 1) });
  await page.goto('file://' + site + '/crooked/index.html#FLEX');
  await page.waitForTimeout(300);
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  await page.screenshot({ path: out, fullPage: true });
  const tabs = await page.$$eval('.tabbar label', els => els.map(e => e.textContent));
  const height = await page.evaluate(() => document.body.scrollHeight);
  console.log(JSON.stringify({ tabs, height, errors }));
  await browser.close();
})();
