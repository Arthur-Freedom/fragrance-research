"""Build local IDR comparisons and a standalone version of the existing dashboard."""
import gzip, json, re, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
def read(name):
    return json.loads((ROOT / name).read_text(encoding='utf-8-sig'))

def main():
    base = read('fragrances.json')['rows']
    records=json.load(gzip.open(ROOT/'catalog.json.gz'))
    by_id={r['fragrance_id']:dict(r,id=r['fragrance_id'],label=r['gender_label']) for r in records}
    excluded = set(read('catalog_exclusions.json'))
    if excluded.intersection(by_id):
        raise ValueError('Rebuild the catalogue before publishing excluded records')
    originals = read('clone_pairs.json')['rows']
    clone_by_id = {r['copy_key']: r for r in originals}
    raw = read('indonesia_offers.json')
    enriched = []
    combined = {o['url']: dict(o) for o in raw['offers']}
    if (ROOT/'bulk_offers.json').exists():
        for o in read('bulk_offers.json')['offers'] + read('expanded_offers.json') + read('local_offers.json') + read('batch_offers.json') + read('additional_offers.json') + read('shopee_references.json'):
            previous = combined.get(o['url'])
            if previous and previous['fragrance_id'] != o['fragrance_id']:
                raise ValueError('Conflicting fragrance identity: '+o['url'])
            combined[o['url']] = dict(o, note=((previous.get('note', '')+' ') if previous else '')+o['note'])
    for ref in read('shopee_references.json'):
        assert ref['url'].startswith('https://shopee.co.id/') and ref['evidence']=='Shopee index'
        assert ref['availability']=='stock unknown' and 30 <= ref['bottle_ml'] <= 250
    for o in combined.values():
        assert o['fragrance_id'] in by_id, o
        assert o['price_idr'] > 0 and o['bottle_ml'] > 0
        r = by_id[o['fragrance_id']]
        clone = clone_by_id.get(o['fragrance_id'])
        enriched.append(dict(o, year=r.get('year'), score=r['score'], votes=r['votes'], name=r['name'], house=r['house'], gender_label=r.get('label','Unknown'), rating_date=r.get('rating_date','2026-12-18'), rating_source=r.get('rating_source','Saved Fragrantica page'), accords=r.get('accords',''), fragrantica_url=r.get('fragrantica_url'), per100_idr=round(o['price_idr']*100/o['bottle_ml']), checked_date=o.get('checked_date',raw['checked_date']), rankable=o['evidence'] in ('page','collector') and o['availability']=='in stock', clone=clone))
    # Keep the researched catalogue distinct from the much smaller local-price sample.
    catalogue_ids = list(dict.fromkeys([r['id'] for r in base] + [o['fragrance_id'] for o in enriched]))
    catalogue = []
    for pid in catalogue_ids:
        r = by_id[pid]
        clone = clone_by_id.get(pid)
        offers = [o for o in enriched if o['fragrance_id'] == pid and o['rankable']]
        best = min(offers, key=lambda o: o['per100_idr']) if offers else None
        catalogue.append(dict(fragrance_id=pid, name=r['name'], house=r['house'],
            gender_label=r.get('label', 'Unknown'), year=r.get('year'), score=r['score'], votes=r['votes'],
            rating_date=r.get('rating_date','2026-12-18'), rating_source=r.get('rating_source','Saved Fragrantica page'),
            accords=r.get('accords', ''), fragrantica_url=r.get('fragrantica_url'),
            clone=clone, rankable=False, price_idr=None, per100_idr=None, bottle_ml=None,
            seller=None, url=None) | (best or {}))
    output = dict(rows=enriched, catalog=catalogue, meta=dict(checked_date=max(o['checked_date'] for o in enriched), rating_dates=sorted({r['rating_date'] for r in records}), baseline=raw['user_baseline'], budget_per100=1000000, budget_bottle=1000000, min_score=4.45, min_votes=200, gender='both', shipping=raw['shipping'], limitations='Seller listings and claims do not authenticate the actual bottle. A search-index price is never ranked. Ratings are saved Fragrantica scores, not marketplace reviews. Selected market sample; not every perfume or seller.'))
    (ROOT/'indonesia_prices.json').write_text(json.dumps(output,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    with gzip.open(ROOT/'rating_history.json.gz') as snapshots:
        if any(excluded.intersection(rows) for rows in json.load(snapshots).values()):
            raise ValueError('Rebuild rating history to remove excluded IDs')
    import csv
    with (ROOT/'price_coverage.csv').open(encoding='utf-8-sig') as report:
        if any(r['id'] in excluded for r in csv.DictReader(report)):
            raise ValueError('Rebuild price_coverage.csv after exclusions')
    dist=ROOT/'dist'; dist.mkdir(exist_ok=True)
    template=(ROOT/'page/indonesia.html').read_text(encoding='utf8')
    data=json.dumps(output,ensure_ascii=False).replace('</','<\\/')
    page=template.replace('/*__INDONESIA_DATA__*/', 'const LOCAL = '+data+';')
    (dist/'index.html').write_text(page,encoding='utf8')
    shutil.copy(ROOT/'harness/vendor/d3.v7.min.js',dist/'d3.v7.min.js')
    shutil.copy(ROOT/'page/indonesia.js',dist/'indonesia.js')
    shutil.copy(ROOT/'page/indonesia.css',dist/'indonesia.css')
    shutil.copy(ROOT/'page/favicon.svg',dist/'favicon.svg')
    for name in ('historical_catalog.json', 'clone_sheet_catalog.json', 'catalog.json.gz', 'rating_history.json.gz', 'price_coverage.csv'):
        shutil.copy(ROOT/name, dist/name)
    # Keep the previous research and its original currency clearly separated.
    import importlib.util
    spec=importlib.util.spec_from_file_location('harness_builder',ROOT/'build_harness.py')
    harness=importlib.util.module_from_spec(spec); spec.loader.exec_module(harness)
    datasets={k:read(v)['rows'] for k,v in harness.DATASETS.items()}
    head=(ROOT/'harness/head.html').read_text(encoding='utf8').replace('vendor/d3.v7.min.js','d3.v7.min.js')
    old=(ROOT/'page/index.html').read_text(encoding='utf8')
    archive=head+'<script>window.DATASETS='+json.dumps(datasets,ensure_ascii=False).replace('</','<\\/')+';</script><script>'+harness.STAND_IN+'</script></head><body><p style="padding:16px;background:#fff3cd">Historical archive. Scores here include September 2024 values and may be outdated. Prices here are US dollars. <a href="index.html">Use the Indonesia dashboard</a> for local IDR prices.</p><div id="dash-root">'+old+'</div><script>'+harness.WATCH+'</script></body></html>'
    (dist/'research.html').write_text(archive,encoding='utf8')
    shutil.copy(ROOT/'indonesia_prices.json',dist/'indonesia_prices.json')
    print(f'Built {len(enriched)} offers for {len(set(r["fragrance_id"] for r in enriched))} perfumes; {sum(r["rankable"] for r in enriched)} rankable offers')

if __name__=='__main__': main()
