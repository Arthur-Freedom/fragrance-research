'use strict';
const $ = s => document.querySelector(s);
const fmt = n => 'Rp' + Math.round(n).toLocaleString('id-ID');
const html = s => String(s ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const url = s => { try { const u = new URL(s); return u.protocol === 'https:' ? u.href : '#'; } catch { return '#'; } };
const tokens = r => String(r.accords || '').split(',').map(s => s.trim().toLowerCase()).filter(Boolean);
const elixir = LOCAL.catalog.find(r => r.fragrance_id === '111894');
const elixirAccords = tokens(elixir);
const selectedAccords = new Set();
const primaryAccords = ['warm spicy','vanilla','aromatic','fresh spicy','leather','woody','sweet','citrus','amber','musky','fruity','powdery'];
let view = 'strict', shown = 40, historyLoaded = false, historyFailed = false;
let catalog = LOCAL.catalog;
const priced = catalog.filter(r => r.rankable);
let sheetRows = [], sheetShown = 30;

function preferences() {
  return {
    budget: Math.max(0, Number($('#budget').value) || 0),
    min: Math.min(5, Math.max(1, Number($('#min-score').value) || 1)),
    bottle: $('#bottle-cap').checked, gender: $('#gender').value,
    scope: $('#catalog-scope').value, accordMode: $('#accord-mode').value
  };
}
const within = (r,p) => r.rankable && r.per100_idr <= p.budget && (!p.bottle || r.price_idr <= p.budget);
const shared = r => tokens(r).filter(a => elixirAccords.includes(a)).length;
function profileMatches(r,p) {
  const g = r.gender_label;
  if (p.gender === 'both' && g !== 'For men' && g !== 'Unisex') return false;
  if (p.gender === 'men' && g !== 'For men') return false;
  if (p.gender === 'unisex' && g !== 'Unisex') return false;
  if (p.gender === 'women' && g !== 'For women') return false;
  if (!selectedAccords.size) return true;
  const count = tokens(r).filter(a => selectedAccords.has(a)).length;
  const required = p.accordMode === 'all' ? selectedAccords.size : p.accordMode === 'two' ? 2 : 1;
  return count >= required;
}
const accords = r => tokens(r).map(a => `<span class="accord ${selectedAccords.has(a) ? 'matched' : ''}">${html(a)}</span>`).join('');
const shopee = r => 'https://shopee.co.id/search?keyword=' + encodeURIComponent([r.house, r.name, r.bottle_ml ? r.bottle_ml+'ml' : '', 'original'].filter(Boolean).join(' '));
const dateLabel = r => r.rating_date === '2024-09' ? 'September 2024' : '18 Dec 2026';
function overlap(r) {
  return selectedAccords.size ? `<span class="match-note">${shared(r)} of ${elixirAccords.length} listed accords shared with Elixir</span>` : '';
}
function renderAccordOptions() {
  const vocabulary = [...new Set(catalog.flatMap(tokens))].sort();
  const button = a => `<button type="button" data-accord="${html(a)}" aria-pressed="${selectedAccords.has(a)}">${html(a)}</button>`;
  $('#accord-options').innerHTML = primaryAccords.map(button).join('');
  $('#more-accords').innerHTML = vocabulary.filter(a => !primaryAccords.includes(a)).map(button).join('');
  $('#accord-note').textContent = selectedAccords.size
    ? `Selected: ${[...selectedAccords].join(', ')}. Shared accords suggest scent-family overlap, not measured similarity.`
    : 'No scent filter selected. Accords describe scent families, not chemical ingredients.';
}
function sourceRows(p) {
  return p.scope === 'priced' ? priced : p.scope === 'recent' ? LOCAL.catalog : catalog;
}
function eligible(p) {
  return sourceRows(p).filter(r => profileMatches(r,p) && (!r.rankable || within(r,p)) && (view !== 'strict' || r.score >= p.min) && (view !== 'dupes' || r.clone));
}
function card(r) {
  return `<article class="card"><span class="badge">Checked price · meets these filters</span><div><h3>${html(r.name)}</h3><p class="muted">${html(r.house)} · ${html(r.gender_label)} · ${r.score.toFixed(2)}/5</p></div><div class="accords">${accords(r)}</div>${overlap(r)}<div class="price">${fmt(r.price_idr)}</div><p>${r.bottle_ml} ml · ${fmt(r.per100_idr)} per 100 ml</p><p class="note">${html(r.seller)} · shipping extra</p><a href="${url(r.url)}" target="_blank" rel="noopener">See checked retailer offer</a><a href="${url(r.fragrantica_url)}" target="_blank" rel="noopener" class="secondary">Fragrantica · score and notes</a><a href="${shopee(r)}" target="_blank" rel="noopener" class="secondary">Search Shopee · price not verified there</a></article>`;
}
function tableRow(r) {
  const price = r.rankable;
  return `<tr data-id="${html(r.fragrance_id)}" class="${r.fragrance_id === '111894' ? 'selected' : ''}"><td class="product"><strong>${html(r.name)}</strong><small>${html(r.house)}</small><span class="badge gray">${html(r.gender_label)}</span><div class="accords">${accords(r)}</div>${overlap(r)}${r.fragrance_id === '111894' ? '<span class="badge warn">Your Elixir</span>' : ''}</td><td class="rating num"><strong>${r.score.toFixed(2)}</strong><small>${r.votes.toLocaleString()} fragrance votes</small><small>Rating: ${dateLabel(r)}</small></td><td class="offer num">${price ? `<strong>${fmt(r.price_idr)}</strong><small>${r.bottle_ml} ml</small>` : '<span class="badge warn">IDR price unknown</span><small>Budget not confirmed</small>'}</td><td class="unit num">${price ? `<strong>${fmt(r.per100_idr)}</strong><small>shipping extra</small>` : '—'}</td><td class="seller">${html(r.seller || 'No checked in-stock Indonesian offer')}${r.clone ? `<small>Compared with ${html(r.clone.original_house + ' ' + r.clone.original)}</small><small>${html(r.clone.reviewers_say || r.clone.evidence)}</small>${String(r.clone.review_links || '').split(' ').filter(Boolean).slice(0,2).map((u,i) => `<a href="${url(u)}" target="_blank" rel="noopener">Review ${i+1}</a>`).join(' · ')}` : ''}</td><td class="action">${price ? `<a class="button" href="${url(r.url)}" target="_blank" rel="noopener">See offer</a>` : ''}<a class="secondary" href="${shopee(r)}" target="_blank" rel="noopener">Search Shopee</a><a class="secondary" href="${url(r.fragrantica_url)}" target="_blank" rel="noopener">Fragrantica · score & notes</a></td></tr>`;
}
function render() {
  hideTip();
  const p = preferences();
  const visible = eligible(p).sort((a,b) => Number(b.rankable) - Number(a.rankable) || (selectedAccords.size ? shared(b)-shared(a) : 0) || b.score-a.score || b.votes-a.votes);
  const known = visible.filter(r => r.rankable), unknown = visible.length-known.length;
  $('#result-summary').textContent = `${known.length.toLocaleString()} confirmed budget match${known.length === 1 ? '' : 'es'}${unknown ? ` + ${unknown.toLocaleString()} discovery candidate${unknown === 1 ? '' : 's'} with IDR price unknown` : ''}.`;
  $('#mode-note').textContent = (view === 'strict' ? `Score ${p.min.toFixed(2)}+; ` : 'Minimum-score filter paused in this route; ') + `${fmt(p.budget)} per 100 ml${p.bottle ? ' and per bottle' : ''}. Gender and accord filters apply to the list, chart and suggestions. Unpriced candidates are not proven to fit this budget.`;
  $('#min-score').disabled = view !== 'strict';
  $('#cards').innerHTML = known.slice(0,3).map(card).join('') || '<div class="empty">No checked local-price matches for these filters. Unpriced discovery candidates, if any, remain below. Try fewer accords or adjust your limits.</div>';
  $('#list-title').textContent = '2. Matching fragrances · priced first';
  $('#catalog-status').textContent = historyFailed
    ? `The historical catalogue could not load. Showing ${LOCAL.catalog.length} newer researched perfumes; retry by reloading. No data has been deleted.`
    : !historyLoaded ? `Loading 24,063 historical perfumes. The ${LOCAL.catalog.length} newer researched perfumes are already available.`
    : `${catalog.length.toLocaleString()} distinct perfumes available: 24,063 in the September 2024 source, merged by Fragrantica ID with ${LOCAL.catalog.length} newer observations. ${priced.length} have checked in-stock IDR prices. This is not a complete current census of Fragrantica.`;
  $('#list').innerHTML = visible.length ? `<div class="tablewrap mainTable"><table><thead><tr><th>Fragrance / scent profile</th><th class="num">Own score</th><th class="num">Bottle cost</th><th class="num">Per 100 ml</th><th>Seller / comparison</th><th>Links</th></tr></thead><tbody>${visible.slice(0,shown).map(tableRow).join('')}</tbody></table></div>` : '<p class="empty">No checked offers or discovery candidates match this combination. Clear some accords, lower the minimum score, or browse the full catalogue.</p>';
  $('#pagination').innerHTML = visible.length ? `<span class="note">Showing ${Math.min(shown,visible.length).toLocaleString()} of ${visible.length.toLocaleString()} matches</span>${visible.length > shown ? '<button id="show-more" type="button">Show 40 more</button>' : ''}` : '';
  const chartRows = priced.filter(r => profileMatches(r,p) && (view !== 'dupes' || r.clone));
  $('#coverage').textContent = `${chartRows.length} priced scents match your gender / accords`;
  document.querySelectorAll('[data-view]').forEach(b => { b.classList.toggle('active',b.dataset.view===view); b.setAttribute('aria-pressed',String(b.dataset.view===view)); });
  drawChart(p,chartRows);
}

// Let the pointer travel from a bubble to its links without leaving a stuck tooltip.
let tipTimer;
const tip = $('#tooltip');
function hideTip() { clearTimeout(tipTimer); tip.hidden = true; }
function scheduleHide() { clearTimeout(tipTimer); tipTimer = setTimeout(hideTip,180); }
function showTip(event,r) {
  clearTimeout(tipTimer);
  tip.innerHTML = `<button class="tooltip-close" type="button" aria-label="Close fragrance details">×</button><strong>${html(r.name)}</strong><div class="tip-copy">${html(r.gender_label)} · ${r.score.toFixed(2)} / 5<br>${fmt(r.price_idr)} / ${r.bottle_ml} ml<br>${fmt(r.per100_idr)} per 100 ml<br>${html(r.accords)}<br><a href="${url(r.fragrantica_url)}" target="_blank" rel="noopener">Fragrantica</a> · <a href="${shopee(r)}" target="_blank" rel="noopener">Shopee</a></div>`;
  tip.hidden = false;
  const b = event.target.getBoundingClientRect(), t = tip.getBoundingClientRect();
  tip.style.left = Math.max(8,Math.min(innerWidth-t.width-8,b.x+8))+'px';
  const top = b.top-t.height-10 >= 8 ? b.top-t.height-10 : b.bottom+10;
  tip.style.top = Math.max(8,Math.min(innerHeight-t.height-8,top))+'px';
}
tip.addEventListener('pointerenter',() => clearTimeout(tipTimer));
tip.addEventListener('pointerleave',scheduleHide);
tip.addEventListener('focusin',() => clearTimeout(tipTimer));
tip.addEventListener('focusout',scheduleHide);
tip.addEventListener('click',e => { if(e.target.closest('.tooltip-close')) hideTip(); });
document.addEventListener('pointerdown',e => { if(!tip.contains(e.target) && !e.target.closest('.point')) hideTip(); });
document.addEventListener('keydown',e => { if(e.key==='Escape') hideTip(); });
window.addEventListener('scroll',hideTip,{passive:true});

function drawChart(p,rows) {
  hideTip();
  const root = $('#chart'); root.replaceChildren();
  const W = Math.max(260,root.clientWidth), H = W<500 ? 310 : 350;
  const m = {top:24,right:18,bottom:50,left:44};
  const svg = d3.select(root).append('svg').attr('viewBox',`0 0 ${W} ${H}`).attr('role','img').attr('aria-label','Price and score chart, filtered by gender and accords. Only checked Indonesian prices can be plotted.');
  const x = d3.scaleLinear().domain([0,Math.max(p.budget,...rows.map(r=>r.per100_idr))*1.06]).nice().range([m.left,W-m.right]);
  const y = d3.scaleLinear().domain([Math.min(3.9,p.min-0.1),Math.max(4.65,p.min+0.05)]).range([H-m.bottom,m.top]);
  if(view==='strict') svg.append('rect').attr('x',m.left).attr('y',m.top).attr('width',x(p.budget)-m.left).attr('height',Math.max(0,y(p.min)-m.top)).attr('fill','#e3f3e7');
  svg.append('g').attr('class','grid').attr('transform',`translate(${m.left},0)`).call(d3.axisLeft(y).ticks(5).tickSize(-(W-m.left-m.right)).tickFormat(''));
  svg.append('g').attr('transform',`translate(${m.left},0)`).call(d3.axisLeft(y).ticks(5));
  svg.append('g').attr('transform',`translate(0,${H-m.bottom})`).call(d3.axisBottom(x).ticks(W<500?3:6).tickFormat(v=>v>=1e6?(v/1e6).toFixed(1)+'m':Math.round(v/1000)+'k'));
  svg.append('text').attr('class','axis-label').attr('x',W-m.right).attr('y',H-7).attr('text-anchor','end').text('Rp per 100 ml · shipping extra');
  svg.append('line').attr('x1',x(p.budget)).attr('x2',x(p.budget)).attr('y1',m.top).attr('y2',H-m.bottom).attr('stroke','#28775d').attr('stroke-dasharray','5 4');
  if(view==='strict') svg.append('line').attr('x1',m.left).attr('x2',W-m.right).attr('y1',y(p.min)).attr('y2',y(p.min)).attr('stroke','#28775d').attr('stroke-dasharray','5 4');
  svg.selectAll('.point').data(rows.slice().sort((a,b)=>b.votes-a.votes)).join('circle').attr('class','point').attr('cx',r=>x(r.per100_idr)).attr('cy',r=>y(r.score)).attr('r',r=>Math.max(4,Math.sqrt(r.votes/30000)*12)).attr('fill',r=>r.fragrance_id==='111894'?'#b65b26':within(r,p)&&(view!=='strict'||r.score>=p.min)?'#126c53':'#9aafaa').attr('tabindex',0).attr('data-id',r=>r.fragrance_id).attr('aria-label',r=>`${r.name}, score ${r.score}, ${fmt(r.per100_idr)} per 100 ml`).on('pointerenter',showTip).on('pointerleave',scheduleHide).on('focus',showTip).on('blur',scheduleHide).on('click',showTip).on('keydown',(e,r)=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();showTip(e,r);}});
  const lynked=rows.find(r=>r.fragrance_id==='119003');
  if(lynked) svg.append('text').attr('x',Math.min(W-110,x(lynked.per100_idr)+10)).attr('y',y(lynked.score)-12).attr('font-weight',700).text('Lynked Freedom');
  if(!rows.length) svg.append('text').attr('x',(m.left+W-m.right)/2).attr('y',H/2).attr('text-anchor','middle').text('No checked prices for these scent filters');
}
function evidence() {
  $('#evidence-list').innerHTML = `<table class="evidenceTable"><thead><tr><th>Fragrance / seller</th><th>Listed offer</th><th>Evidence</th><th>Notes</th></tr></thead><tbody>${LOCAL.rows.map(r=>`<tr><td><a href="${url(r.url)}" target="_blank" rel="noopener">${html(r.name)}</a><small>${html(r.seller)} · ${html(r.gender_label)}</small></td><td>${fmt(r.price_idr)} / ${r.bottle_ml} ml<small>${fmt(r.per100_idr)} per 100 ml</small></td><td><span class="badge ${r.rankable?'':'warn'}">${r.evidence==='search'?'Index only':r.evidence==='collector'?'Collector page read':'Product page read'}</span><small>${html(r.availability)} · ${html(r.checked_date)}</small></td><td>${html(r.note)}</td></tr>`).join('')}</tbody></table>`;
}
function renderSheet() {
  const query=$('#sheet-search').value.trim().toLowerCase();
  const rows=sheetRows.filter(r=>[r.house,r.original,...r.dupes].join(' ').toLowerCase().includes(query));
  $('#sheet-results').innerHTML=`<table class="sheet-table"><thead><tr><th>Original</th><th>Listed dupes · community claims</th></tr></thead><tbody>${rows.slice(0,sheetShown).map(r=>`<tr><td><strong>${html(r.original)}</strong><small>${html(r.house)}</small></td><td>${r.dupes.map(html).join('<br>')}</td></tr>`).join('')}</tbody></table>`;
  $('#sheet-pagination').innerHTML=`<span class="note">Showing ${Math.min(sheetShown,rows.length)} of ${rows.length} original-fragrance rows</span>${rows.length>sheetShown?'<button id="sheet-more" type="button">Show 30 more</button>':''}`;
}
async function loadHistory() {
  try {
    const response=await fetch('historical_catalog.json'); if(!response.ok) throw Error('Historical data unavailable');
    const data=await response.json();
    const merged=new Map(data.rows.map(r=>[r.fragrance_id,{...r,rankable:false,clone:null}]));
    LOCAL.catalog.forEach(r=>merged.set(r.fragrance_id,r)); catalog=[...merged.values()]; historyLoaded=true;
    $('#catalog-scope option[value="all"]').textContent=`All saved fragrances (${catalog.length.toLocaleString()})`;
  } catch { historyFailed=true; $('#catalog-scope option[value="all"]').textContent='Newer shortlist · historical data unavailable'; }
  renderAccordOptions(); render();
}
async function loadSheet() {
  try {
    const response=await fetch('clone_sheet_catalog.json'); if(!response.ok) throw Error('Sheet unavailable');
    sheetRows=(await response.json()).rows;
    $('#sheet-status').textContent=`${sheetRows.length} original-fragrance rows and ${sheetRows.reduce((n,r)=>n+r.dupes.length,0).toLocaleString()} listed dupe entries, saved 21 Dec 2026. Community comparisons, not independently verified; no ratings, accords or prices are supplied.`;
    renderSheet();
  } catch { $('#sheet-status').textContent='Could not load the saved workbook listing. The original workbook link below is still available.'; }
}
document.querySelectorAll('[data-view]').forEach(b=>b.addEventListener('click',()=>{view=b.dataset.view;shown=40;render();}));
document.querySelectorAll('#budget,#min-score,#bottle-cap,#gender,#catalog-scope,#accord-mode').forEach(x=>x.addEventListener('change',()=>{shown=40;render();}));
document.querySelectorAll('#accord-options,#more-accords').forEach(root=>root.addEventListener('click',e=>{const b=e.target.closest('[data-accord]');if(!b)return;const a=b.dataset.accord;selectedAccords.has(a)?selectedAccords.delete(a):selectedAccords.add(a);shown=40;renderAccordOptions();render();}));
$('#clear-accords').addEventListener('click',()=>{selectedAccords.clear();shown=40;renderAccordOptions();render();});
$('#elixir-preset').addEventListener('click',()=>{selectedAccords.clear();elixirAccords.forEach(a=>selectedAccords.add(a));$('#accord-mode').value='two';$('#gender').value='both';$('#min-score').value=(elixir.score+0.01).toFixed(2);view='strict';shown=40;renderAccordOptions();render();});
$('#pagination').addEventListener('click',e=>{if(e.target.closest('#show-more')){shown+=40;render();}});
$('#sheet-search').addEventListener('input',()=>{sheetShown=30;renderSheet();});
$('#sheet-pagination').addEventListener('click',e=>{if(e.target.closest('#sheet-more')){sheetShown+=30;renderSheet();}});
$('#clone-sheet').addEventListener('toggle',()=>{if($('#clone-sheet').open&&!sheetRows.length)loadSheet();});
window.addEventListener('resize',()=>{const p=preferences();drawChart(p,priced.filter(r=>profileMatches(r,p)&&(view!=='dupes'||r.clone)));});
$('#catalog-scope option[value="recent"]').textContent=`Newer researched shortlist (${LOCAL.catalog.length})`;
$('#catalog-scope option[value="priced"]').textContent=`Checked Indonesian prices only (${priced.length})`;
renderAccordOptions(); evidence(); render(); loadHistory();
