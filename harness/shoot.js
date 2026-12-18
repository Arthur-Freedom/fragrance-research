const { chromium } = require(require.resolve('playwright', { paths: [process.cwd()] }));
const path = require('path');
(async () => {
  const dir = __dirname;
  const url = 'file:///' + path.join(dir, 'harness.html').replace(/\\/g, '/');
  const browser = await chromium.launch({ headless: true });
  for (const w of [1100, 400]) {
    const page = await browser.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
    const errs = [];
    page.on('pageerror', (e) => errs.push('pageerror: ' + e.message));
    page.on('console', (m) => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
    await page.goto(url);
    await page.waitForTimeout(400);
    const inner = await page.evaluate(() => window.__errors);
    const facts = await page.evaluate(() => ({
      lede: document.querySelector('.fx-lede').textContent.replace(/\s+/g, ' ').trim(),
      cards: [...document.querySelectorAll('.fx-card .fx-stat')].map((e) => e.textContent.replace(/\s+/g, ' ').trim()),
      caveatShown: !document.getElementById('fx-cheap-caveat').hidden,
      dots: document.querySelectorAll('#fx-scatter .fx-chart circle').length,
      labels: [...document.querySelectorAll('.fx-lbl')].map((e) => e.textContent),
      rows: document.querySelectorAll('#fx-list tbody tr').length,
      scrollW: document.documentElement.scrollWidth
    }));
    console.log('WIDTH', w, JSON.stringify({ errs, inner, facts }, null, 1));
    await page.locator('#fx-head').screenshot({ path: path.join(dir, `w${w}-head.png`) }).catch(()=>{});
    const top = await page.locator('.fx-cards').boundingBox();
    const chart = await page.locator('#fx-scatter').boundingBox();
    await page.screenshot({ path: path.join(dir, `w${w}-top.png`), clip: { x: 0, y: 0, width: w, height: Math.ceil(chart.y + chart.height + 8) }, fullPage: true });
    // hover the Lynked Freedom dot (best value, $50)
    await page.locator('#fx-scatter').scrollIntoViewIfNeeded();
    const target = await page.evaluate(() => {
      const c = [...document.querySelectorAll('#fx-scatter .fx-chart circle')].find((n) => n.__data__ && n.__data__.name === 'Lynked Freedom');
      const r = c.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 };
    });
    await page.mouse.move(target.x, target.y);
    await page.waitForTimeout(150);
    const tip = await page.evaluate(() => { const t = document.querySelector('#fx-scatter .fx-tip'); return t.style.display + ' | ' + t.textContent; });
    console.log('TIP', w, tip);
    await page.locator('#fx-scatter').screenshot({ path: path.join(dir, `w${w}-tip.png`) });
    await page.click('button[data-sort="usd_per_100ml"]');
    await page.waitForTimeout(100);
    const firstRows = await page.evaluate(() => [...document.querySelectorAll('#fx-list tbody tr')].slice(0, 4).map((tr) => tr.textContent.replace(/\s+/g, ' ').trim()));
    console.log('SORTED', w, JSON.stringify(firstRows));
    const tb = await page.locator('#fx-list').boundingBox();
    await page.screenshot({ path: path.join(dir, `w${w}-table.png`), clip: { x: 0, y: tb.y, width: w, height: Math.min(700, tb.height) }, fullPage: true });
    await page.close();
  }
  await browser.close();
})().catch((e) => { console.error('FAILED', e); process.exit(1); });
