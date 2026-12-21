"""Rebuild additional seller offers from the saved IDR facts. See README for data sources."""
from collections import defaultdict, Counter
from pathlib import Path
import gzip
import html
import json
import re
import unicodedata


def load(f):
    return json.loads(Path(f).read_text(encoding="utf8"))


def save(f, rows):
    Path(f).write_text(json.dumps(rows, ensure_ascii=False, indent=1)+"\n", encoding="utf8")


def sizes(s):
    return {float(size.replace(',', '.')) for size in re.findall(r'(\d+(?:[.,]\d+)?)\s*ml\b', s, re.I)}


def store_rows(products, seller, checked):
    for x in products:
        p = x['prices']
        if (x['type']!='simple' or p['currency_code']!='IDR' or not p['price']
                or p.get('price_range') or int(p['price'])<=0):
            continue
        name = html.unescape(x['name']).strip()
        spec = ''
        if seller == 'BEYOUTEE':
            brief = html.unescape(re.sub(r'<[^>]*>', ' ', x['short_description']))
            if sizes(brief):
                if len(sizes(brief)) != 1:
                    continue
                spec = f"{next(iter(sizes(brief))):g} ml"
        ml = sizes(name+' '+spec)
        if len(ml)!=1 or not 30<=min(ml)<=250:
            continue
        stock = x['is_in_stock'] and x['is_purchasable'] and not x.get('is_on_backorder')
        yield dict(url=x['permalink'], name=name, details=spec, seller=seller, checked_date=checked,
                   availability='InStock' if stock else 'OutOfStock', currency='IDR', bottle_ml=min(ml),
                   price_idr=int(p['price'])/10**int(p['currency_minor_unit']))


def import_saved():
    # Original public store exports, kept outside version control.
    rows = [json.loads(s) for s in Path('raw/more_ids.jsonl').read_text(encoding='utf8').splitlines()]
    for seller, files in [('BEYOUTEE', ['raw/pass0.data','raw/pass20.data']),
                          ('Zervinco', ['raw/pass22.data']+[f'raw/zerv{i}.json' for i in range(2,10)])]:
        for f in files:
            rows.extend(store_rows(load(f),seller,'2026-12-21'))
    assert len(rows)==len({x['url'] for x in rows})
    save('retail_batch.json', sorted(rows,key=lambda r:r['url']))


def norm(s):
    s=unicodedata.normalize('NFKD',html.unescape(s).lower()).encode('ascii','ignore').decode()
    s=re.sub(r'\d+(?:[.,]\d+)?\s*ml\b',' ',s)
    s=re.sub('[^a-z0-9]+',' ',s).strip()
    for a,b in [('christian dior','dior'),('dolce and gabbana','dolce gabbana'),('paco rabanne','rabanne'),
                ('ysl yves saint laurent','yves saint laurent'),('jean paul gaultier jpg','jean paul gaultier'),
                ('jpg jean paul gaultier','jean paul gaultier'),('extrait de parfum','extrait'),
                ('eau de toilette','edt'),('eau de parfum','edp'),('eau de cologne','edc')]:
        s=s.replace(a,b)
    s=re.sub('^ysl ','yves saint laurent ',s)
    s=re.sub('^jpg ','jean paul gaultier ',s)
    return ' '.join(re.sub(r'\b(produk|perfumes|for unisex|for women|for men|for woman|for man|for him|for her|pour homme|pour femme|pria|wanita|spray|unisex|men|women|man|woman)\b',' ',s).split())


def index_rows(catalog):
    lookup=defaultdict(set)
    for pid, item in catalog.items():
        house, product=norm(item['house']),norm(item['name'])
        if not house or not product:
            continue
        keys={house+' '+product}
        if product.startswith(house+' '):
            keys.add(product)
        for k in keys:
            # Keep both original and undated keys to detect ambiguous vintage editions.
            for variant in {k,re.sub(r' (?:19|20)\d\d$','',k)}:
                lookup[variant.replace(' ','')].add(pid)
    return lookup


def compatible(title, row):
    male=bool(re.search(r'\b(man|men|homme|him|pria)\b',title,re.I))
    female=bool(re.search(r'\b(woman|women|femme|her|wanita)\b',title,re.I))
    if male!=female and row['gender_label']==('For women' if male else 'For men'):
        return False
    return True


def identify(x,lookup,catalog):
    k=norm(x['name'])
    details=norm(x.get('details',''))
    if not k:
        return None
    explicit=re.search(r'\b(edp|edt|edc|extrait|parfum)$',k)
    # Prefer the specific concentration over a parent scent with the same name.
    keys=[k]
    if details in ('edt','edp','edc','extrait','parfum') and not explicit:
        keys.insert(0,k+' '+details)
    if explicit and explicit[1]!='parfum':
        keys.append(k[:explicit.start()].strip())
    for key in keys:
        ids=lookup.get(key.replace(' ',''),set())
        if ids:
            good=[pid for pid in ids if compatible(x['name'],catalog[pid])]
            return good[0] if len(good)==1 else None
    return None


def eligible(x):
    return (x['currency']=='IDR' and 30<=(x['bottle_ml'] or 0)<=250 and x['price_idr']>0 and
            not re.search(r'\b(tester|defect|inspired|dupe|refill|roll on|mini|sample|vial|gift|giftset|set|decant|lotion|deodorant|deo|body|hair|mist|bibit|travel|shower|aftershave|sachet)\b|\b\d+\s*x\s*\d+|\+',x['name'],re.I))


def main():
    catalog={r['fragrance_id']:r for r in json.load(gzip.open('catalog.json.gz'))}
    lookup=index_rows(catalog)
    used={r['url'] for r in load('indonesia_offers.json')['offers']+load('bulk_offers.json')['offers']
          +load('expanded_offers.json')+load('local_offers.json')}
    reviewed=load('batch_review.json')
    offers=[]
    pool=load('retail_batch.json')+load('local_retailers.json')+load('expanded_retailers.json')
    for x in pool:
        url=x['url']
        if url in used or not eligible(x):
            continue
        pid=reviewed[url] if url in reviewed else identify(x,lookup,catalog)
        if not pid:
            continue
        assert pid in catalog and compatible(x['name'],catalog[pid]), x
        used.add(url)
        outlet=x['seller']=='Butiqque'
        note=('Reviewed listing' if url in reviewed else 'Catalogue match')+' — '+x['name']
        if x.get('details'):
            note+=' · '+' '.join(x['details'].split())
        if outlet:
            note+=' · Reference only. Seller may supply older or former display stock.'
        offers.append(dict(fragrance_id=pid,seller=x['seller'],url=url,price_idr=x['price_idr'],
            bottle_ml=x['bottle_ml'],checked_date=x['checked_date'],note=note,
            evidence='condition unknown' if outlet else 'page',
            availability={'InStock':'in stock','OutOfStock':'out of stock'}.get(x['availability'],'stock unknown')))
    assert all(url in used for url,pid in reviewed.items() if pid)
    save('batch_offers.json',sorted(offers,key=lambda r:r['url']))
    print('offers',len(offers),Counter(r['seller'] for r in offers))
    print('distinct new price batch',len(set(r['fragrance_id'] for r in offers if r['availability']=='in stock' and r['evidence']=='page')))


if __name__=='__main__':
    import sys
    if '--import' in sys.argv:
        import_saved()
    main()
