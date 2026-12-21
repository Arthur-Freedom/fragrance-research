"""Join saved Indonesian single-bottle listings to the fragrance catalogue."""
import gzip
import importlib.util
import json
import re
from collections import Counter
from pathlib import Path

spec = importlib.util.spec_from_file_location("retail_match", Path(__file__).with_name("retail_match.py"))
match = importlib.util.module_from_spec(spec)
spec.loader.exec_module(match)
load, save = match.load, match.save


def join():
    catalog = {r['fragrance_id']: r for r in json.load(gzip.open("catalog.json.gz"))}
    idx = match.index_rows(catalog)
    prior = (load("indonesia_offers.json")["offers"] + load("bulk_offers.json")["offers"]
             + load("expanded_offers.json") + load("local_offers.json") + load("batch_offers.json"))
    used = {r["url"] for r in prior}
    decisions = load("price_review.json")
    offers = []
    reviewed = set()
    candidates = (load("price_listings.json") + load("expanded_retailers.json")
                  + load("local_retailers.json") + load("retail_batch.json"))
    for x in candidates:
        url = x["url"]
        if url in used or not match.eligible(x) or x['seller'] == "Butiqque":
            continue
        if re.search(r'\b(roll|perfumed|miniature|testser|hair|giftset|set|box|tutup|reject|seal|tanpa|second|repack|lilin|candle|testeur|discovery|tester|damaged|bundle|body|oil|solid|unboxed|refillable pack|defect|vintage|used|isi ulang)\b',x['name'],re.I):
            continue
        if url in decisions:
            pid = decisions[url]
            reviewed.add(url)
        elif x["seller"] in ("C&F", "Rumah Parfum", "Tuesbelle Scent"):
            pid = match.identify(x, idx, catalog)
        else:
            continue
        if not pid:
            continue
        assert pid in catalog and match.compatible(x['name'], catalog[pid]), x
        assert url.startswith('https://') and match.sizes(x['name']+' '+x.get('details','')) == {x['bottle_ml']}, x
        availability = {'InStock':'in stock', 'OutOfStock':'out of stock'}.get(x['availability'], 'stock unknown')
        used.add(url)
        note = ('Reviewed listing' if url in decisions else 'Catalogue match') + ' — ' + x['name']
        if pid == "94022" and x["seller"] == "C&F":
            note += " · Stock and price from the first product-page check. A repeat request was blocked."
        offers.append(dict(fragrance_id=pid, seller=x['seller'], url=url, price_idr=x['price_idr'],
            bottle_ml=x['bottle_ml'], checked_date=x['checked_date'], note=note, evidence='page',
            availability=availability))
    assert reviewed == set(decisions), set(decisions) - reviewed
    save("additional_offers.json", sorted(offers, key=lambda r:r["url"]))
    print(len(offers), Counter(x['seller'] for x in offers))


if __name__ == "__main__":
    join()
