// Render the distribution section of harness.html headless at 1100 and 400 px; print what it shows.
const { chromium } = require(require.resolve('playwright', { paths: [process.cwd()] }));
const path = require('path');
const txt = (s) => s.replace(/\s+/g, ' ').trim();

async function facts(page) {
  return page.evaluate(() => {
    const t = (s) => s.replace(/\s+/g, ' ').trim();
    const q = (s) => document.querySelector(s);
    return {
      errors: window.__errors, faults: window.__faults,
      lede: t(q('.fx-lede').textContent),
      pct: t(q('.fx-pct').textContent),
      bars: document.querySelectorAll('.fx-hist svg rect').length,
      bands: [...document.querySelectorAll('.fx-bandtable tbody tr')].map((tr) => t(tr.textContent)),
      sample: t(q('.fx-sample').textContent),
      lemale: t(q('[data-draw="lemale-score"]').textContent),
      low: [...document.querySelectorAll('.fx-low tbody tr')].map((tr) => t(tr.textContent)).slice(0, 3)
        .concat(['…', t(document.querySelector('.fx-low tbody tr:last-child').textContent)]),
      skeletons: document.querySelectorAll('.dash-skeleton').length,
      ingr: [...document.querySelectorAll('.fx-ingr tbody tr')].map((tr) => t(tr.textContent)).slice(0, 2).concat([document.querySelectorAll('.fx-ingr tbody tr').length + ' rows']),
      scrollW: document.documentElement.scrollWidth
    };
  });
}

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
    console.log('WIDTH', w, JSON.stringify({ errs, ...(await facts(page)) }, null, 1));

    const sec = await page.locator('#fx-dist').boundingBox();
    const grid = await page.locator('.fx-distgrid').boundingBox();
    await page.screenshot({ path: path.join(dir, `w${w}-dist-top.png`), clip: { x: 0, y: 0, width: w, height: Math.ceil(grid.y + grid.height + 8) }, fullPage: true });
    const samp = await page.locator('.fx-sample').boundingBox();
    await page.screenshot({ path: path.join(dir, `w${w}-dist-low.png`), clip: { x: 0, y: Math.floor(samp.y - 8), width: w, height: Math.ceil(sec.y + sec.height - samp.y + 16) }, fullPage: true });

    await page.locator('#fx-health').screenshot({ path: path.join(dir, `w${w}-health.png`) });
    // hover the bar just right of the 9PM Elixir line (4.20-4.24)
    await page.locator('.fx-hist').scrollIntoViewIfNeeded(); // the health screenshot scrolled it away
    const line = await page.locator('.fx-hist svg > line').boundingBox();
    await page.mouse.move(line.x + 3, line.y + line.height - 20, { steps: 4 }); // one jump can miss the pointermove
    await page.waitForTimeout(150);
    console.log('TIP', w, await page.evaluate(() => { const t = document.querySelector('.fx-hist .fx-tip'); return t.style.display + ' | ' + t.textContent; }));
    await page.locator('.fx-hist').screenshot({ path: path.join(dir, `w${w}-hist-tip.png`) });
    await page.mouse.move(2, 2);

    // men's only, 1,000+ votes
    await page.selectOption('#fx-group', 'men');
    await page.check('#fx-popular');
    await page.waitForTimeout(150);
    const f2 = await facts(page);
    console.log('MEN+POPULAR', w, JSON.stringify({ pct: f2.pct, bars: f2.bars, bands: f2.bands, faults: f2.faults, errors: f2.errors }));
    await page.screenshot({ path: path.join(dir, `w${w}-dist-men.png`), clip: { x: 0, y: Math.floor(sec.y), width: w, height: Math.ceil(grid.y + grid.height - sec.y + 8) }, fullPage: true });
    await page.close();
  }

  // a failed load of the score data: each part says so in its own place
  const page = await browser.newPage({ viewport: { width: 1100, height: 900 } });
  await page.goto(url + '?fail=ingredients');
  await page.waitForTimeout(300);
  console.log('FAIL ingredients', JSON.stringify(await page.evaluate(() => ({
    errors: window.__errors, faults: window.__faults,
    lede: document.querySelector('.fx-lede').textContent.replace(/\s+/g, ' ').trim(),
    pct: document.querySelector('.fx-pct').textContent.replace(/\s+/g, ' ').trim(),
    ingr: document.querySelector('.fx-ingr tbody').textContent, hist: document.querySelectorAll('.fx-hist svg').length
  }))));
  await browser.close();
})().catch((e) => { console.error('FAILED', e); process.exit(1); });
