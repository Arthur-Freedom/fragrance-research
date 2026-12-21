"""Match single-bottle Indonesian listings. Keep the dated factual rows for offline audits."""
import collections
import gzip
import html
import json
import re
import sys
import unicodedata
from pathlib import Path

def read(path):
    return json.loads(Path(path).read_text(encoding='utf8'))

def save(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=1)+'\n',encoding='utf8')

def collect():
    rows = read('raw/extra.json')['rows']
    for file in ('loveproducts','woo-multiparfum.com','woo-multi-2','woo-multi-3'):
        for x in read('raw/'+file+'.json'):
            p=x['prices']
            if x['type']!='simple' or p['currency_code']!='IDR' or not p['price'] or p.get('price_range'):
                continue
            name=html.unescape(x['name'])
            sizes=set(re.findall(r'(\d+(?:[.,]\d+)?)\s*ml\b',name,re.I))
            size=float(sizes.pop().replace(',','.')) if len(sizes)==1 else None
            rows.append(dict(url=x['permalink'],name=name,seller='Love by Winni' if file=='loveproducts' else 'Multi Parfum',
                checked_date='2026-12-21',bottle_ml=size,currency='IDR',
                price_idr=int(p['price'])/10**int(p['currency_minor_unit']),
                availability='InStock' if x['is_in_stock'] and x['is_purchasable'] and not x.get('is_on_backorder') else 'OutOfStock'))
    save('local_retailers.json',sorted(rows,key=lambda r:r['url']))

def norm(s):
    s=unicodedata.normalize('NFKD',html.unescape(s).lower()).encode('ascii','ignore').decode()
    s=re.sub(r'\d+(?:[.,]\d+)?\s*ml\b',' ',s)
    s=re.sub('[^a-z0-9]+',' ',s).strip()
    for a,b in [('christian dior','dior'),('ysl yves saint laurent','yves saint laurent'),('dolce and gabbana','dolce gabbana'),
                ('extrait de parfum','extrait'),('eau de toilette','edt'),('eau de parfum','edp'),('eau de cologne','edc')]:
        s=s.replace(a,b)
    return re.sub(r'\s+',' ',re.sub(r'\b(for (men|women|unisex)|unisex|perfumes|spray|pria|wanita|original)\b',' ',s)).strip()

def main():
    if '--import' in sys.argv:
        collect()
    rows=read('local_retailers.json')+read('expanded_retailers.json')
    data=json.load(gzip.open('catalog.json.gz'))
    by_id={r['fragrance_id']:r for r in data}
    index=collections.defaultdict(set)
    for r in data:
        house,name=norm(r['house']),norm(r['name'])
        if not house or not name:continue
        full=house+' '+name
        index[full.replace(' ','')].add(r['fragrance_id'])
        if name.startswith(house+' '):
            index[name.replace(' ','')].add(r['fragrance_id'])
    used={r['url'] for r in read('indonesia_offers.json')['offers']+read('bulk_offers.json')['offers']+read('expanded_offers.json')}
    reviewed=read("reviewed_matches.json")
    offers=[]
    for x in rows:
        if x['url'] in used or x.get('currency')!='IDR' or not 30<=(x['bottle_ml'] or 0)<=250 or x['price_idr']<=0:continue
        title=x['name']
        if re.search(r'\b(set|giftset|tester|vial|miniatur\w*|sample|mini|travel|refill|decant|body|hair|lotion|bibit|inspired|mist)\b',title,re.I):continue
        k=norm(title)
        ids=index.get(k.replace(' ',''))
        if not ids:
            ids=index.get(re.sub(r' (?:edp|edt|extrait|edc)$','',k).replace(' ',''),set())
        if x["url"] in reviewed:
            ids={reviewed[x["url"]]}
        if len(ids)!=1:continue
        pid=next(iter(ids))
        r=by_id[pid]
        if r['gender_label']=='For women' and re.search(r'\b(men|man|homme|pria)\b',title,re.I):continue
        if r['gender_label']=='For men' and re.search(r'\b(women|woman|femme|wanita)\b',title,re.I):continue
        if pid in EXCLUDE:continue
        used.add(x['url'])
        offers.append(dict(fragrance_id=pid,bottle_ml=x['bottle_ml'],price_idr=x['price_idr'],seller=x['seller'],url=x['url'],
            availability={'InStock':'in stock','OutOfStock':'out of stock'}.get(x['availability'],'stock unknown'),
            evidence='page',checked_date=x['checked_date'],note=('Reviewed listing — ' if x['url'] in reviewed else 'Matched to seller listing — ')+title))
    assert set(reviewed).issubset(used)
    save('local_offers.json',sorted(offers,key=lambda r:r['url']))
    print(len(rows),'seller rows',len(offers),'new offers',collections.Counter(x['seller'] for x in offers if x['availability']=='in stock'))

# Current listings omit the year needed to disambiguate older editions.
EXCLUDE = {'92','223','4033','11400','15270','23280','27417','58737'}
if __name__=='__main__':
    main()
