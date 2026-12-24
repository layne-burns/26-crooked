// Tab bar and top of the RB/WR/TE tab at three phone widths: does the longer name fit on one line without sideways scroll?
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const width of [320, 360, 412]) {
    const p = await b.newPage({ viewport: { width, height: 900 } });
    await p.goto('file://' + process.argv[2] + '/index.html'); await p.click('label[for="tab-FLEX"]', { timeout: 5000 });
    const r = await p.evaluate(() => ({ tabs: [...document.querySelectorAll('.tabbar label')].map(l => [l.textContent, Math.round(l.getBoundingClientRect().width), Math.round(l.getBoundingClientRect().height), l.scrollWidth <= l.clientWidth]), sideways: document.documentElement.scrollWidth > innerWidth }));
    console.log(width, JSON.stringify(r));
    const y = await p.evaluate(() => document.querySelector('.now').getBoundingClientRect().top + scrollY);
    await p.screenshot({ path: `${process.argv[3]}/tabs${width}.png`, fullPage: true, clip: { x: 0, y, width, height: 820 } }); await p.close();
  }
  await b.close();
})();
