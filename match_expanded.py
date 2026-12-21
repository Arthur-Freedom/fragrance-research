"""Match saved retailer observations to catalogue IDs. Keep ambiguous rows out."""
import json,gzip,re,unicodedata,collections
from pathlib import Path
def read(p):return json.loads(Path(p).read_text(encoding='utf8'))
def key(s):
    s=unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
    s=re.sub(r'\d+(?:[.,]\d+)?\s*ml\b',' ',s)
    s=re.sub(r'[^a-z0-9]+',' ',s)
    for a,b in [('eau de parfum','edp'),('eau de toilette','edt'),('extrait de parfum','extrait'),('original parfum',''),('for men',''),('for women','')]:s=s.replace(a,b)
    return re.sub(r'\b(men|women|woman|man|unisex|pria|wanita|original|spray|perfumes|perfume|jpg)\b','',s).replace(' ','')
data=json.load(gzip.open('catalog.json.gz'))
ix=collections.defaultdict(set)
for r in data:
    h,n=key(r['house']),key(r['name'])
    if not h or not n:continue
    for k in {h+n,n if n.startswith(h) else h+n}:
        ix[k].add(r['fragrance_id'])
by={x['fragrance_id']:x for x in data}
base=read('bulk_offers.json')['offers']
known={x['url'] for x in base+read('indonesia_offers.json')['offers']}
extra=[]
for x in read('expanded_retailers.json'):
    name=x['name']
    if x['url'] in known or not 30<=(x['bottle_ml'] or 0)<=250 or x['price_idr']<=0 or re.search(r'\b(set|refill|mini|tester|decant|lotion|mist|body|travel)\b',name,re.I):continue
    k=key(name)
    cand=ix.get(k) or ix.get(re.sub('edp|edt|extrait','',k),set())
    if len(cand)!=1:continue
    pid=next(iter(cand))
    g=by[pid]['gender_label']
    if g=='For women' and re.search(r'\b(men|man|homme)\b',name,re.I) or g=='For men' and re.search(r'\b(women|woman|femme)\b',name,re.I):continue
    extra.append(dict(fragrance_id=pid,bottle_ml=x['bottle_ml'],price_idr=x['price_idr'],seller=x['seller'],url=x['url'],availability={'InStock':'in stock','OutOfStock':'out of stock'}.get(x['availability'],'stock unknown'),evidence='page',checked_date=x['checked_date'],note='Automated catalogue match. Seller listing — '+name))
Path('expanded_offers.json').write_text(json.dumps(sorted(extra,key=lambda r:r['url']),ensure_ascii=False,indent=1)+'\n',encoding='utf8')
print(len(extra),collections.Counter(x['seller'] for x in extra if x['availability']=='in stock'))
