const { chromium } = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const { pathToFileURL } = require('node:url');
const path = require('node:path');
const assert = require('node:assert/strict');
(async()=>{const browser=await chromium.launch({headless:true});try{
for(const width of [1280,400]){const page=await browser.newPage({viewport:{width,height:950},deviceScaleFactor:1});const errors=[];page.on('pageerror',e=>errors.push(e.message));await page.goto(pathToFileURL(path.resolve('dist/index.html')).href);await page.waitForSelector('#list tbody tr');
const facts=await page.evaluate(()=>({summary:document.querySelector('#result-summary').textContent,rows:document.querySelectorAll('#list tbody tr').length,shortlist:document.querySelector('#list').textContent,offers:LOCAL.rows.length,rankable:priced.length,overflow:document.documentElement.scrollWidth>innerWidth,circles:document.querySelectorAll('#chart circle').length,firstCard:document.querySelector('#cards').textContent}));assert.equal(facts.rows,1);assert.match(facts.shortlist,/Lynked Freedom/);assert.match(facts.shortlist,/675.000/);assert.equal(facts.overflow,false);assert.equal(errors.length,0);console.log(width,JSON.stringify(facts));await page.screenshot({path:`harness/id-${width}-top.png`,fullPage:false});
await page.click('[data-view="dupes"]');await page.waitForTimeout(30);const dupes=await page.locator('#list').innerText();assert.match(dupes,/Liquid Brun/);assert.match(dupes,/Turathi Blue/);assert.match(dupes,/Ultra Male/);assert.equal(await page.locator('#min-score').isDisabled(),true);await page.locator('#list').screenshot({path:`harness/id-${width}-dupes.png`});
await page.click('[data-view="strict"]');await page.fill('#budget','600000');await page.locator('#budget').dispatchEvent('change');assert.equal(await page.locator('#list tbody tr').count(),0);assert.match(await page.locator('#list').innerText(),/No checked offers/);
await page.fill('#budget','1000000');await page.locator('#budget').dispatchEvent('change');await page.fill('#min-score','4.4');await page.locator('#min-score').dispatchEvent('change');assert.ok(await page.locator('#list tbody tr').count()>1);await page.click('[data-view="all"]');const all=await page.locator('#list').innerText();assert.match(all,/90 ml/);assert.match(all,/150 ml/);assert.doesNotMatch(all,/Le Male Le Parfum/);assert.equal(errors.length,0);
await page.click('#evidence summary');await page.locator('#evidence').screenshot({path:`harness/id-${width}-evidence.png`});console.log('validated filters, exact sizes, index exclusion',width);await page.close()}
}finally{await browser.close()}})().catch(e=>{console.error(e);process.exit(1)});


