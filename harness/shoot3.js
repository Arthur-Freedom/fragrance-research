// Render the "cheap copies" section of harness.html headless at 1100 and 400 px; print what it shows.
// Also loads it with each new dataset forced to fail, to check the error rows.
const { chromium } = require(require.resolve('playwright', { paths: [process.cwd()] }));
const path = require('path');

async function facts(page) {
  return page.evaluate(() => {
    const t = (s) => s.replace(/\s+/g, ' ').trim();
    const rows = (sel) => [...document.querySelectorAll(sel)].map((tr) => t(tr.textContent));
    return {
      errors: window.__errors, faults: window.__faults,
      answer: t(document.querySelector('#fx-copies .fx-pct').textContent),
      brands: rows('.fx-brands tbody tr'),
      pairs: rows('.fx-pairs tbody tr').length,
      firstPairs: rows('.fx-pairs tbody tr').slice(0, 3),
      copyOf: [...document.querySelectorAll('#fx-list tbody tr')].map((tr) => t(tr.children[0].textContent) + ' -> ' + t(tr.children[1].textContent))
        .filter((s) => !s.endsWith('-> —')),
      skeletons: document.querySelectorAll('#fx-copies .dash-skeleton').length,
      scrollW: document.documentElement.scrollWidth
    };
  });
}

(async () => {
  const dir = __dirname;
  const base = 'file:///' + path.join(dir, 'harness.html').replace(/\\/g, '/');
  const browser = await chromium.launch({ headless: true });
  for (const w of [1100, 400]) {
    const page = await browser.newPage({ viewport: { width: w, height: 900 }, deviceScaleFactor: 1 });
    const errs = [];
    page.on('pageerror', (e) => errs.push('pageerror: ' + e.message));
    page.on('console', (m) => { if (m.type() === 'error') errs.push('console: ' + m.text()); });
    await page.goto(base);
    await page.waitForTimeout(400);
    console.log('WIDTH', w, JSON.stringify({ errs, ...(await facts(page)) }, null, 1));
    const sec = await page.locator('#fx-copies').boundingBox();
    const shots = Math.ceil(sec.height / 1400);
    for (let i = 0; i < shots; i++) {
      const y = sec.y + i * 1400;
      await page.screenshot({ path: path.join(dir, `w${w}-copies-${i + 1}.png`), clip: { x: 0, y: Math.floor(y), width: w, height: Math.ceil(Math.min(1400, sec.y + sec.height - y)) }, fullPage: true });
    }
    await page.selectOption('#fx-show', 'all');
    await page.waitForTimeout(100);
    const tb = await page.locator('#fx-list').boundingBox();
    await page.screenshot({ path: path.join(dir, `w${w}-list-copyof.png`), clip: { x: 0, y: tb.y, width: w, height: Math.min(520, tb.height) }, fullPage: true });
    await page.close();
  }
  for (const fail of ['clone_pairs', 'copy_brands']) {
    const page = await browser.newPage({ viewport: { width: 1100, height: 900 } });
    await page.goto(base + '?fail=' + fail);
    await page.waitForTimeout(300);
    const f = await facts(page);
    console.log('FAIL', fail, JSON.stringify({ answer: f.answer, brands: f.brands.slice(0, 1), pairs: f.firstPairs.slice(0, 1), errors: f.errors, faults: f.faults }));
    await page.close();
  }
  await browser.close();
})().catch((e) => { console.error('FAILED', e); process.exit(1); });
