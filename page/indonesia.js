'use strict';
const $=s=>document.querySelector(s);
const html=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const safe=s=>{try{const u=new URL(s);return u.protocol==='https:'?u.href:'#'}catch{return '#'}};
const fmt=n=>'Rp'+Math.round(n).toLocaleString('id-ID');
const short=n=>n>=1e6?(n/1e6).toFixed(n%1e6?1:0)+'m':n>=1000?Math.round(n/1000)+'k':String(n);
const tokens=r=>String(r.accords||'').split(',').map(s=>s.trim().toLowerCase()).filter(Boolean);
const selectedAccords=new Set();
const elixir=LOCAL.catalog.find(r=>r.fragrance_id==='111894');
const elixirAccords=tokens(elixir);
const primaryAccords=['warm spicy','vanilla','woody','aromatic','fresh spicy','leather','sweet','citrus','amber','musky','fruity','powdery'];
let catalog=LOCAL.catalog,priced=LOCAL.catalog.filter(r=>r.rankable),historyLoaded=false,historyFailed=false;
let mode='catalog',pageNumber=1,focusChart=false,plotPoints=[],plotNearest=null,plotScale=null;
let sheetRows=[],sheetPage=1,matchingRows=[];
const PAGE_SIZE=20;
const shopee=r=>'https://shopee.co.id/search?keyword='+encodeURIComponent([r.house,r.name,r.bottle_ml?r.bottle_ml+'ml':'','original'].filter(Boolean).join(' '));
const dateLabel=r=>({'2024-09':'Export · Sep 2024','2026-09':'Export · Sep 2026','2026-12-18':'Page · 18 Dec 2026','2026-12-21':'Reader · 21 Dec 2026'})[r.rating_date];
const rating=r=>r.votes?r.score.toFixed(2):'Unrated';
const uae=new Set(['afnan','armaf','lattafa perfumes','maison alhambra','french avenue','fragrance world','rasasi','khadlaj perfumes','paris corner','zimaya','al haramain perfumes','arabiyat prestige','ahmed al maghribi','rayhaan','riiffs','emir','swiss arabian','orientica','al wataniah']);

function prefs(){return {min:Math.max(0,Math.min(5,Number($('#min-score').value)||0)),votes:Math.max(0,Number($('#min-votes').value)||0),collection:$('#collection').value,budget:Math.max(1,Number($('#budget').value)||1),gender:$('#gender').value,query:$('#search').value.trim().toLowerCase(),accordMode:$('#accord-mode').value};}
function profileMatches(r,p){
 if(r.votes<p.votes)return false;
 if(['dubai','new'].includes(p.collection)&&!uae.has(r.house.toLowerCase()))return false;
 if(['recent','new'].includes(p.collection)&&!['2025','2026'].includes(String(r.year)))return false;
 const g=r.gender_label;
 if(p.gender==='both'&&!['For men','Unisex'].includes(g))return false;
 if(p.gender==='men'&&g!=='For men')return false;
 if(p.gender==='unisex'&&g!=='Unisex')return false;
 if(p.gender==='women'&&g!=='For women')return false;
 if(p.query&&!`${r.house} ${r.name}`.toLowerCase().includes(p.query))return false;
 if(selectedAccords.size){const count=tokens(r).filter(a=>selectedAccords.has(a)).length;const required=p.accordMode==='all'?selectedAccords.size:p.accordMode==='two'?2:1;if(count<required)return false;}
 return true;
}
const within=(r,p)=>r.rankable&&r.per100_idr<=p.budget&&r.price_idr<=p.budget;
const qualifies=(r,p)=>profileMatches(r,p)&&(!p.min||r.score>=p.min)&&(mode!=='prices'||within(r,p));
const shared=r=>tokens(r).filter(a=>elixirAccords.includes(a)).length;
function sortedRows(p){
 const rows=(mode==='prices'?priced:catalog).filter(r=>qualifies(r,p));
 const sort=$('#sort').value;
 return rows.sort((a,b)=>sort==='score'?b.score-a.score||b.votes-a.votes:sort==='similar'?shared(b)-shared(a)||b.score-a.score:sort==='price'?(a.rankable?a.per100_idr:Infinity)-(b.rankable?b.per100_idr:Infinity)||b.votes-a.votes:b.votes-a.votes||b.score-a.score);
}
let vocabulary;
function renderAccords(){
 const make=a=>`<button type="button" data-accord="${html(a)}" aria-pressed="${selectedAccords.has(a)}">${html(a)}</button>`;
 $('#accord-options').innerHTML=primaryAccords.map(make).join('');
 $('#more-accords').innerHTML=(vocabulary??=[...new Set(catalog.flatMap(tokens))]).filter(a=>!primaryAccords.includes(a)).sort().map(make).join('');
 $('#scent-count').textContent=selectedAccords.size?'· '+selectedAccords.size:'';
 $('#scent-toggle').classList.toggle('active',selectedAccords.size>0);
 $('#scent-note').textContent=selectedAccords.size?`${[...selectedAccords].join(' · ')}. Shared accords describe a scent family, not an identical perfume.`:'Shared accords suggest a similar scent family, not an identical perfume.';
}
function tableRow(r){
 const profile=tokens(r).map(a=>selectedAccords.has(a)?`<mark>${html(a)}</mark>`:html(a)).join(' · ');
 return `<tr data-id="${html(r.fragrance_id)}" class="${r.fragrance_id==='111894'?'my-row':''}"><td><a href="${safe(r.fragrantica_url)}" target="_blank" rel="noopener"><strong>${html(r.name)}</strong></a><small>${html(r.house)} · ${html(r.gender_label)}${r.year?' · '+html(r.year):''}</small></td><td class="num"><strong>${rating(r)}</strong><small>${r.votes.toLocaleString('en-US')} votes</small><small>${dateLabel(r)}</small></td><td class="profile mobile-hide">${profile}${selectedAccords.size?`<small>${shared(r)}/5 accords shared with Elixir</small>`:''}</td><td class="num">${r.rankable?fmt(r.per100_idr):'<span title="No checked in-stock Indonesian price">—</span>'}${r.rankable?`<small>${fmt(r.price_idr)} / ${r.bottle_ml} ml</small>`:'<small>IDR unknown</small>'}</td><td class="links"><a href="${shopee(r)}" target="_blank" rel="noopener">Shopee ↗</a>${r.rankable?`<a href="${safe(r.url)}" target="_blank" rel="noopener">Seller ↗</a>`:''}<a href="${safe(r.fragrantica_url)}" target="_blank" rel="noopener">Notes ↗</a></td></tr>`;
}
function renderTable(p){
 matchingRows=sortedRows(p);
 const totalPages=Math.max(1,Math.ceil(matchingRows.length/PAGE_SIZE));pageNumber=Math.min(pageNumber,totalPages);
 const local=matchingRows.filter(r=>r.rankable).length;
 $('#results-title').textContent=`${matchingRows.length.toLocaleString()} matching perfume${matchingRows.length===1?'':'s'}`;
 $('#result-summary').textContent=mode==='prices'?`Score ${p.min?p.min.toFixed(2)+'+':'any'} · bottle and price per 100 ml ≤ ${fmt(p.budget)} · shipping extra.`:`${local.toLocaleString()} with checked IDR prices. A dash means price unknown. Rating dates are shown below each score.`;
 $('#results-table').innerHTML=matchingRows.length?`<table><thead><tr><th>Fragrance</th><th class="num">Score</th><th class="mobile-hide">Scent profile</th><th class="num">IDR / 100 ml</th><th>Links</th></tr></thead><tbody>${matchingRows.slice((pageNumber-1)*PAGE_SIZE,pageNumber*PAGE_SIZE).map(tableRow).join('')}</tbody></table>`:'<div class="empty">No matches. Try fewer scent accords, a lower score, or a higher budget.</div>';
 $('#pagination').innerHTML=`<span>${matchingRows.length?((pageNumber-1)*PAGE_SIZE+1).toLocaleString()+'–'+Math.min(pageNumber*PAGE_SIZE,matchingRows.length).toLocaleString()+' of '+matchingRows.length.toLocaleString():'0 results'}</span><div class="pages"><button data-page="prev" ${pageNumber===1?'disabled':''}>← Previous</button><span>${pageNumber} / ${totalPages.toLocaleString()}</span><button data-page="next" ${pageNumber>=totalPages?'disabled':''}>Next →</button></div>`;
}
function render(){
 hideTip();const p=prefs();$('#budget-field').hidden=mode!=='prices';
 document.querySelectorAll('[data-mode]').forEach(b=>b.setAttribute('aria-selected',String(b.dataset.mode===mode)));
 $('#explorer').setAttribute('aria-labelledby',mode==='catalog'?'tab-catalog':'tab-prices');
 $('#catalog-count').textContent=catalog.length.toLocaleString();$('#price-count').textContent=priced.length.toLocaleString();
 $('#chart-title').textContent=mode==='catalog'?`${catalog.length.toLocaleString()} perfumes · the full catalogue`:`${priced.length.toLocaleString()} perfumes · Indonesian prices`;
 $('#chart-description').textContent=mode==='catalog'?'Rated perfumes only · clear the score to include unrated entries in the table.':`${LOCAL.rows.length.toLocaleString()} seller offers · normalized to 100 ml. Both bottle cost and unit price must fit your budget.`;
 $('#chart-loading').hidden=historyLoaded||historyFailed||mode==='prices';
 if(historyFailed&&mode==='catalog')$('#chart-description').textContent='The historical catalogue could not load. Showing a limited saved shortlist; reload to retry.';
 renderTable(p);drawChart();
 $('#data-summary').textContent=`${catalog.length.toLocaleString()} distinct records merged by Fragrantica ID. ${priced.length.toLocaleString()} have readable in-stock Indonesian offers. The original research, ingredient notes and reviewed clone pairs remain in the archive.`;
}
let hideTimer,lastTipId=null;
const tip=$('#tooltip');
function hideTip(){clearTimeout(hideTimer);tip.hidden=true;lastTipId=null;const ring=$('#hover-ring');if(ring)ring.setAttribute('visibility','hidden');}
function scheduleHide(){clearTimeout(hideTimer);hideTimer=setTimeout(hideTip,160);}
function showTip(point){
 clearTimeout(hideTimer);const r=point.r,rect=$('#chart').getBoundingClientRect();
 if(lastTipId!==r.fragrance_id||tip.hidden){
 tip.innerHTML=`<button class="tip-close" type="button" aria-label="Close fragrance details">×</button><strong>${html(r.name)}</strong><div>${html(r.house)} · ${html(r.gender_label)}<br>${rating(r)} / 5 · ${r.votes.toLocaleString()} ratings · ${dateLabel(r)}</div><p style="margin-top:6px">${html(r.accords)}</p><p style="margin-top:6px">${r.rankable?`${fmt(r.price_idr)} / ${r.bottle_ml} ml · ${fmt(r.per100_idr)} per 100 ml`:'Indonesian price unknown'}</p><div class="tip-links"><a href="${safe(r.fragrantica_url)}" target="_blank" rel="noopener">Fragrantica ↗</a><a href="${shopee(r)}" target="_blank" rel="noopener">Shopee ↗</a></div>`;
 tip.hidden=false;lastTipId=r.fragrance_id;
 }
 const t=tip.getBoundingClientRect(),x=rect.left+point.x,y=rect.top+point.y;
 tip.style.left=Math.max(8,Math.min(innerWidth-t.width-8,x+12))+'px';
 const above=y-point.radius-t.height-12;
 tip.style.top=Math.max(8,Math.min(innerHeight-t.height-8,above>=8?above:y+point.radius+12))+'px';
 d3.select('#hover-ring').attr('cx',point.x).attr('cy',point.y).attr('r',point.radius+3).attr('visibility','visible');
}
function drawChart(){
 const root=$('#chart'),W=root.clientWidth,H=root.clientHeight,m={top:24,right:22,bottom:55,left:mode==='prices'?58:48};
 const p=prefs(),rows=mode==='prices'?priced:catalog;
 const svg=d3.select('#chart-axes');svg.selectAll('*').remove();svg.attr('viewBox',`0 0 ${W} ${H}`);
 const canvas=$('#chart-canvas'),dpr=Math.min(devicePixelRatio||1,2);canvas.width=Math.round(W*dpr);canvas.height=Math.round(H*dpr);const ctx=canvas.getContext('2d');ctx.scale(dpr,dpr);ctx.clearRect(0,0,W,H);
 const votesMax=d3.max(rows,r=>r.votes),votesMin=Math.max(1,1*.85),prices=rows.map(r=>r.per100_idr).filter(v=>v>0);
 const x=mode==='prices'?d3.scaleLog().domain([Math.max(1000,Math.min(...prices,p.budget)*.8),focusChart?p.budget*1.3:Math.max(p.budget,...prices)*1.1]).range([m.left,W-m.right]):d3.scaleLog().domain([votesMin,votesMax*1.15]).range([m.left,W-m.right]);
 const scoreMin=mode==='prices'?Math.max(1,Math.floor((Math.min(...rows.filter(r=>r.votes).map(r=>r.score))-.1)*5)/5):1;const scoreMax=mode==='prices'?Math.max(4.8,p.min+.08,Math.max(...rows.filter(r=>r.votes).map(r=>r.score))+.12):5.04;
 const y=d3.scaleLinear().domain([focusChart?Math.max(scoreMin,p.min-.2):scoreMin,scoreMax]).range([H-m.bottom,m.top]);
 if(mode==='prices'&&p.min)svg.append('rect').attr('x',m.left).attr('y',m.top).attr('width',Math.max(0,Math.min(W-m.right,x(p.budget))-m.left)).attr('height',Math.max(0,y(p.min)-m.top)).attr('fill','#edf3e8');
 svg.append('g').attr('class','grid').attr('transform',`translate(${m.left},0)`).call(d3.axisLeft(y).ticks(focusChart?5:8).tickSize(-(W-m.left-m.right)).tickFormat(''));
 svg.append('g').attr('transform',`translate(${m.left},0)`).call(d3.axisLeft(y).ticks(focusChart?5:8).tickFormat(d3.format('.1f')));
 svg.append('g').attr('transform',`translate(0,${H-m.bottom})`).call(d3.axisBottom(x).ticks(W<600?3:7,mode==='prices'?v=>'Rp'+short(v):v=>short(v)).tickSizeOuter(0));
 svg.append('text').attr('class','axis-label').attr('x',m.left).attr('y',14).text('Fragrantica score');
 svg.append('text').attr('class','axis-label').attr('x',W-m.right).attr('y',H-12).attr('text-anchor','end').text(mode==='prices'?'IDR per 100 ml · log scale':'Number of ratings · log scale');
 if(p.min>=y.domain()[0])svg.append('line').attr('x1',m.left).attr('x2',W-m.right).attr('y1',y(p.min)).attr('y2',y(p.min)).attr('stroke','#5d8665').attr('stroke-dasharray','5 4');
 if(mode==='prices')svg.append('line').attr('x1',x(p.budget)).attr('x2',x(p.budget)).attr('y1',m.top).attr('y2',H-m.bottom).attr('stroke','#5d8665').attr('stroke-dasharray','5 4');
 plotPoints=rows.filter(r=>r.votes&&profileMatches(r,p)).map(r=>({r,x:x(mode==='prices'?r.per100_idr:r.votes),y:y(r.score),radius:Math.max(mode==='prices'?3:1.25,Math.min(8,Math.sqrt(r.votes/1000)*2)),match:qualifies(r,p)})).filter(pt=>pt.x>=m.left&&pt.x<=W-m.right&&pt.y>=m.top&&pt.y<=H-m.bottom);
 const paint=pt=>{ctx.beginPath();ctx.arc(pt.x,pt.y,pt.radius,0,Math.PI*2);ctx.fill();};
 ctx.fillStyle='rgba(150,159,141,.32)';plotPoints.filter(pt=>!pt.match).sort((a,b)=>b.radius-a.radius).forEach(paint);
 ctx.fillStyle='rgba(39,107,83,.78)';plotPoints.filter(pt=>pt.match).sort((a,b)=>b.radius-a.radius).forEach(paint);
 const own=plotPoints.find(pt=>pt.r.fragrance_id==='111894');
 if(own){ctx.fillStyle='#b46736';ctx.beginPath();ctx.arc(own.x,own.y,Math.max(5,own.radius),0,Math.PI*2);ctx.fill();ctx.strokeStyle='#fffefa';ctx.lineWidth=2;ctx.stroke();svg.append('text').attr('x',Math.max(m.left+5,Math.min(W-110,own.x+10))).attr('y',own.y-12).attr('fill','#8c4e25').attr('font-weight',600).text('9PM Elixir · 4.22');}
 svg.append('circle').attr('id','hover-ring').attr('fill','none').attr('stroke','#1d3e2a').attr('stroke-width',1.3).attr('visibility','hidden');
 plotNearest=plotPoints.length?d3.quadtree(plotPoints,pt=>pt.x,pt=>pt.y):null;plotScale={x,y,W,H};
 canvas.dataset.plotted=plotPoints.length;canvas.dataset.total=rows.length;
 canvas.setAttribute('aria-label',`${plotPoints.length.toLocaleString()} of ${rows.length.toLocaleString()} perfumes plotted by ${mode==='prices'?'IDR price':'vote count'} and score. Use the results table for accessible individual records.`);
 $('#plot-count').textContent=`${plotPoints.length.toLocaleString()}${plotPoints.length!==rows.length?' / '+rows.length.toLocaleString():''} bubbles · one per perfume${mode==='catalog'?' · size = votes':''}`;
 $('#zoom-focus').setAttribute('aria-pressed',String(focusChart));$('#zoom-focus').textContent=focusChart?'Show all':'Focus';
}
function pointAt(event){if(!plotNearest)return null;const b=$('#chart-canvas').getBoundingClientRect(),x=event.clientX-b.left,y=event.clientY-b.top;const pt=plotNearest.find(x,y);return pt&&Math.hypot(pt.x-x,pt.y-y)<=pt.radius+5?pt:null;}
$('#chart-canvas').addEventListener('pointermove',event=>{const pt=pointAt(event);$('#chart-canvas').style.cursor=pt?'pointer':'default';if(pt)showTip(pt);else scheduleHide();});
$('#chart-canvas').addEventListener('pointerleave',scheduleHide);
$('#chart-canvas').addEventListener('click',event=>{const pt=pointAt(event);if(pt)showTip(pt);else hideTip();});
$('#chart-canvas').tabIndex=0;
let keyboardPoint=0;
$('#chart-canvas').addEventListener('keydown',event=>{if(['ArrowRight','ArrowLeft','Enter'].includes(event.key)){event.preventDefault();const matches=plotPoints.filter(pt=>pt.match);if(matches.length){keyboardPoint=(keyboardPoint+(event.key==='ArrowLeft'?-1:1)+matches.length)%matches.length;showTip(matches[keyboardPoint]);}}});
$('#chart-canvas').addEventListener('blur',scheduleHide);
for(const event of ['pointerenter','focusin'])tip.addEventListener(event,()=>clearTimeout(hideTimer));
for(const event of ['pointerleave','focusout'])tip.addEventListener(event,scheduleHide);
tip.addEventListener('click',event=>{if(event.target.closest('.tip-close'))hideTip();});
document.addEventListener('pointerdown',event=>{if(!tip.contains(event.target)&&event.target!==$('#chart-canvas'))hideTip();});
document.addEventListener('keydown',event=>{if(event.key==='Escape')hideTip();});
window.addEventListener('scroll',hideTip,{passive:true});
function setMode(next){mode=next;pageNumber=1;focusChart=false;render();}
document.querySelectorAll('[data-mode]').forEach(b=>b.addEventListener('click',()=>setMode(b.dataset.mode)));
$('#scent-toggle').addEventListener('click',()=>{const open=$('#scents').hidden;$('#scents').hidden=!open;$('#scent-toggle').setAttribute('aria-expanded',String(open));});
document.querySelectorAll('#gender,#collection,#min-votes,#min-score,#budget,#accord-mode,#sort').forEach(input=>input.addEventListener('change',()=>{pageNumber=1;render();}));
let searchTimer;$('#search').addEventListener('input',()=>{clearTimeout(searchTimer);searchTimer=setTimeout(()=>{pageNumber=1;render();},130);});
for(const id of ['#accord-options','#more-accords'])$(id).addEventListener('click',event=>{const button=event.target.closest('[data-accord]');if(!button)return;const a=button.dataset.accord;selectedAccords.has(a)?selectedAccords.delete(a):selectedAccords.add(a);pageNumber=1;renderAccords();render();});
$('#clear-accords').addEventListener('click',()=>{selectedAccords.clear();pageNumber=1;renderAccords();render();});
$('#elixir-preset').addEventListener('click',()=>{selectedAccords.clear();elixirAccords.forEach(a=>selectedAccords.add(a));$('#accord-mode').value='two';$('#gender').value='both';$('#min-score').value=(elixir.score+.01).toFixed(2);$('#search').value='';pageNumber=1;renderAccords();render();});
$('#reset').addEventListener('click',()=>{selectedAccords.clear();$('#gender').value='all';$('#collection').value='all';$('#min-votes').value='0';$('#min-score').value='4.50';$('#budget').value='1000000';$('#search').value='';$('#accord-mode').value='any';$('#sort').value='votes';pageNumber=1;focusChart=false;renderAccords();render();});
$('#pagination').addEventListener('click',event=>{const b=event.target.closest('[data-page]');if(!b)return;pageNumber+=b.dataset.page==='next'?1:-1;renderTable(prefs());$('#results-table').scrollTop=0;});
$('#zoom-focus').addEventListener('click',()=>{focusChart=!focusChart;hideTip();drawChart();});
$('#chart-fullscreen').addEventListener('click',async()=>{const panel=$('#chart-panel');if(panel.classList.contains('expanded')){panel.classList.remove('expanded');document.body.style.overflow='';}else{try{if(document.fullscreenElement)await document.exitFullscreen();else await panel.requestFullscreen();}catch{panel.classList.add('expanded');document.body.style.overflow='hidden';}}hideTip();requestAnimationFrame(drawChart);});
 document.addEventListener('keydown',event=>{if(event.key==='Escape'&&$('#chart-panel').classList.contains('expanded')){$('#chart-panel').classList.remove('expanded');document.body.style.overflow='';requestAnimationFrame(drawChart);}});
document.addEventListener('fullscreenchange',()=>{hideTip();requestAnimationFrame(drawChart);});
new ResizeObserver(()=>{hideTip();drawChart();}).observe($('#chart'));
function bottleLife(){const ml=Number($('#bottle-ml').value),day=Number($('#sprays-day').value),sprays=Number($('#sprays-ml').value);if(!(ml>0&&day>0&&sprays>0)){$('#bottle-result').textContent='Enter positive values to calculate bottle life.';return}const total=ml*sprays,days=total/day;$('#bottle-result').innerHTML=`About <strong>${Math.round(days).toLocaleString()} days</strong> · ${(days/30.44).toFixed(1)} months<br><span class="hint">${ml} ml × ${sprays} sprays/ml = ${total.toLocaleString()} sprays, used at ${day} per day.</span>`;}
for(const id of ['#bottle-ml','#sprays-day','#sprays-ml'])$(id).addEventListener('input',bottleLife);
function renderSheet(){const query=$('#sheet-search').value.toLowerCase().trim();const rows=sheetRows.filter(r=>[r.house,r.original,...r.dupes].join(' ').toLowerCase().includes(query));const pages=Math.max(1,Math.ceil(rows.length/20));sheetPage=Math.min(sheetPage,pages);$('#sheet-results').innerHTML=`<table><thead><tr><th>Original</th><th>Community-listed dupes</th></tr></thead><tbody>${rows.slice((sheetPage-1)*20,sheetPage*20).map(r=>`<tr><td><strong>${html(r.original)}</strong><small>${html(r.house)}</small></td><td>${r.dupes.map(html).join('<br>')}</td></tr>`).join('')}</tbody></table>`;$('#sheet-pagination').innerHTML=`<span>${rows.length} original-fragrance rows</span><div class="pages"><button data-sheet="prev" ${sheetPage===1?'disabled':''}>←</button><span>${sheetPage} / ${pages}</span><button data-sheet="next" ${sheetPage>=pages?'disabled':''}>→</button></div>`;}
$('#sheet-search').addEventListener('input',()=>{sheetPage=1;renderSheet();});$('#sheet-pagination').addEventListener('click',event=>{const b=event.target.closest('[data-sheet]');if(b){sheetPage+=b.dataset.sheet==='next'?1:-1;renderSheet();$('#sheet-results').scrollTop=0;}});
$('#clone-sheet').addEventListener('toggle',async()=>{if(!$('#clone-sheet').open||sheetRows.length)return;try{const response=await fetch('clone_sheet_catalog.json');if(!response.ok)throw Error();sheetRows=(await response.json()).rows;renderSheet();}catch{$('#sheet-status').textContent='The workbook listing could not load. Use the source workbook link below.';}});
$('#offer-evidence').addEventListener('toggle',()=>{if(!$('#offer-evidence').open||$('#evidence-list').childElementCount)return;$('#evidence-list').innerHTML=`<table><thead><tr><th>Perfume / seller</th><th>Price</th><th>Stock / read date</th><th>Evidence</th></tr></thead><tbody>${LOCAL.rows.map(r=>`<tr><td><a href="${safe(r.url)}" target="_blank" rel="noopener">${html(r.name)}</a><small>${html(r.seller)}</small></td><td class="num">${fmt(r.price_idr)} / ${r.bottle_ml} ml</td><td>${html(r.availability)}<small>${html(r.checked_date)}</small></td><td>${html(r.note)}</td></tr>`).join('')}</tbody></table>`;});
async function loadHistory(){try{const response=await fetch('catalog.json.gz?v=0.7.0');if(!response.ok)throw Error();const bytes=new Uint8Array(await response.arrayBuffer());const blob=new Blob([bytes]);const stream=bytes[0]===31?blob.stream().pipeThrough(new DecompressionStream('gzip')):blob.stream();const data=await new Response(stream).json();const merged=new Map(data.map(r=>[r.fragrance_id,r]));LOCAL.catalog.forEach(r=>merged.set(r.fragrance_id,r));catalog=[...merged.values()];historyLoaded=true;vocabulary=null;}catch{historyFailed=true;}renderAccords();render();}
renderAccords();bottleLife();render();loadHistory();
