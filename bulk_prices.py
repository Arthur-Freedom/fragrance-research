"""Read public retailer product offers and conservatively match catalogue identities.

Reads saved sitemaps in raw/bulk; writes factual retailer_catalogs.json and bulk_offers.json.
No login, cart, checkout, proxy rotation or challenge retries. Stops each host on 403/429.
"""
import concurrent.futures
from datetime import datetime, timezone, timedelta
import json
import re
import threading
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT=Path(__file__).resolve().parent
DATE=datetime.now(timezone(timedelta(hours=8))).date().isoformat()
RAW=ROOT/'raw/bulk'
ALIASES={'giorgio armani':['armani','ga'], 'jean paul gaultier':['jpg'],
 'lattafa perfumes':['lattafa'], 'al haramain perfumes':['al haramain'],
 'parfums de marly':['pdm'], 'maison francis kurkdjian':['mfk'],
 'dolce gabbana':['dolce and gabbana','d g']}
GENERIC=set('for men women unisex pria wanita original ori perfume perfumes spray eau de parfum toilette cologne edp edt edc tester box segel segelpack new of ml milliliter men s woman man pour homme femme botol'.split())
NAME_NOISE=set('for men women woman man unisex pria wanita pour homme femme de of the'.split())

def norm(s):
    s=unicodedata.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()
    s=re.sub(r'\b(edp)\b','eau de parfum',s)
    s=re.sub(r'\b(edt)\b','eau de toilette',s)
    s=re.sub(r'\b(edc)\b','eau de cologne',s)
    s=re.sub(r'(\d+(?:[.,]\d+)?)\s*ml\b', '', s)
    return re.sub(r'[^a-z0-9]+',' ',s).strip()

def prepare():
    records=json.loads((ROOT/'historical_catalog.json').read_text(encoding='utf8'))['rows']
    records+=json.loads((ROOT/'indonesia_prices.json').read_text(encoding='utf8'))['catalog']
    by_id={r['fragrance_id']:r for r in records}
    variants={};index={}
    for pid,r in by_id.items():
        name=re.sub(r' (?:19|20)\d\d$','',norm(r['name']))
        house=norm(r['house'])
        for brand in [house]+ALIASES.get(house,[]):
            required=set((brand+' '+name).split())
            if not required:continue
            anchor=max(required,key=len)
            entry=(pid,required,len(name.split()))
            index.setdefault(anchor,[]).append(entry)
            variants.setdefault(pid,[]).append(entry)
    queue=[]
    for source,seller in [('bakul_sitemap','Bakul Parfum'),('golden','Golden Gift Parfum'),('qammaris_sitemap','Qammaris Perfumes')]:
        if not (RAW/(source+'.txt')).exists():
            RAW.mkdir(parents=True,exist_ok=True)
            endpoints={'bakul_sitemap':'https://www.bakulparfum.com/sitemap.xml','golden':'https://www.goldengiftparfum.com/sitemap.xml','qammaris_sitemap':'https://qammarisparfum.id/sitemap.xml'}
            req=urllib.request.Request(endpoints[source],headers={'User-Agent':'Mozilla/5.0'})
            with urllib.request.urlopen(req,timeout=25) as response:(RAW/(source+'.txt')).write_bytes(response.read())
        tree=ET.fromstring((RAW/(source+'.txt')).read_text(encoding='utf8'))
        urls=[e.text for e in tree.iter() if e.tag.endswith('loc')]
        for url in urls:
            if not(url.endswith('.html') or '/products/' in url) or any(x in url for x in ['/content/','/brand/','/category/']):continue
            words=set(norm(urllib.parse.unquote(urllib.parse.urlsplit(url).path)).split());ids=set()
            for word in words:
                for pid,required,_ in index.get(word,[]):
                    if required.issubset(words):ids.add(pid)
            if ids:queue.append(dict(url=url,seller=seller,candidates=list(ids)))
    return queue,by_id,variants

def products(value):
    if isinstance(value,list):
        for x in value:yield from products(x)
    elif isinstance(value,dict):
        t=value.get('@type',[]);t=[t] if isinstance(t,str) else t
        if 'Product' in t:yield value
        if '@graph' in value:yield from products(value['@graph'])

def main():
    queue,by_id,variants=prepare()
    semaphores={s:threading.Semaphore(2) for s in {q['seller'] for q in queue}}
    blocked=set();observed=[];offers=[];errors=[]
    previous=ROOT/'retailer_catalogs.json'
    cached={r['url']:r for r in json.loads(previous.read_text(encoding='utf8'))['rows']} if previous.exists() else {}
    def fetch(q):
        if q['url'] in cached:return cached[q['url']]
        with semaphores[q['seller']]:
            if q['seller'] in blocked:return dict(url=q['url'],error='host blocked; stopped')
            try:
                req=urllib.request.Request(q['url'],headers={'User-Agent':'Mozilla/5.0'})
                with urllib.request.urlopen(req,timeout=20) as response:body=response.read().decode('utf8',errors='replace')
                found=[]
                for script in re.findall(r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',body,re.S|re.I):
                    try:found.extend(products(json.loads(script)))
                    except (ValueError,TypeError):continue
                for product in found:
                    listing=product.get('offers',{})
                    if isinstance(listing,list):
                        if len(listing)!=1:continue
                        listing=listing[0]
                    if listing.get('priceCurrency')!='IDR' or not listing.get('price'):continue
                    name=product.get('name','')
                    sizes={float(v.replace(',','.')) for v in re.findall(r'(\d+(?:[.,]\d+)?)\s*ml\b',name,re.I)}
                    row=dict(url=q['url'],seller=q['seller'],name=name,price_idr=float(listing['price']),currency='IDR',availability=listing.get('availability','').split('/')[-1],bottle_ml=next(iter(sizes)) if len(sizes)==1 else None,checked_date=DATE)
                    return row
                return dict(url=q['url'],error='No unambiguous structured IDR product offer')
            except urllib.error.HTTPError as e:
                if e.code in (403,429):blocked.add(q['seller'])
                return dict(url=q['url'],error='HTTP '+str(e.code))
            except Exception as e:return dict(url=q['url'],error=type(e).__name__)
            finally:time.sleep(0.12)
    print('Reading',len(queue),'candidate product pages across three retailers',flush=True)
    def save():
        (ROOT/'retailer_catalogs.json').write_text(json.dumps(dict(rows=observed,meta=dict(checked_date=DATE,pages_attempted=len(observed)+len(errors),queue=len(queue),blocked_sellers=sorted(blocked),errors=errors)),ensure_ascii=False,indent=1)+'\n',encoding='utf8')
        (ROOT/'bulk_offers.json').write_text(json.dumps(dict(offers=offers,meta=dict(checked_date=DATE,matching='Exact brand/name token coverage, ordered variant phrases, gender compatibility and concentration checks; ambiguous identities excluded. Stock is the seller structured-data claim, not an independent stock count.')),ensure_ascii=False,indent=1)+'\n',encoding='utf8')
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
        futures={pool.submit(fetch,q):q for q in queue}
        for i,future in enumerate(concurrent.futures.as_completed(futures),1):
            q=futures[future];r=future.result()
            if r.get('error'):errors.append(r)
            else:
                r.pop('fragrance_id',None)
                observed.append(r)
                name=r['name'];words=set(norm(name).split());possible=[]
                # Exclude sets, decants and ambiguous sizes rather than guess their unit cost.
                if r['bottle_ml'] and r['bottle_ml']>=30 and not re.search(r'\b(set|decant|miniature|travel|refill)\b',name,re.I):
                    for pid in q['candidates']:
                        gender=by_id[pid].get('gender_label')
                        male=bool(re.search(r'\b(men|man|pria|homme)\b',name,re.I))
                        female=bool(re.search(r'\b(women|woman|wanita|femme)\b',name,re.I))
                        if male and not female and gender=='For women':continue
                        if female and not male and gender=='For men':continue
                        for _,required,specificity in variants[pid]:
                            if not required.issubset(words) or words-required-GENERIC:continue
                            # Flanker names must occur in order, not borrow "parfum" from
                            # a marketing prefix such as "Original Parfum Paco Rabanne ... EDT".
                            house_words=set(norm(by_id[pid]['house']).split())
                            for alias in ALIASES.get(norm(by_id[pid]['house']),[]):house_words.update(alias.split())
                            source_name=re.sub(r' (?:19|20)\d\d$','',norm(by_id[pid]['name']))
                            source_phrase=' '.join(w for w in source_name.split() if w not in NAME_NOISE|house_words)
                            seller_phrase=' '.join(w for w in norm(name).split() if w not in NAME_NOISE|house_words)
                            if source_phrase and (' '+source_phrase+' ') not in (' '+seller_phrase+' '):continue
                            if 'parfum' in source_name.split() and re.search(r'\b(eau de toilette|edt)\b',norm(name)):continue
                            possible.append((specificity,pid));break
                if possible:
                    specificity=max(s for s,pid in possible);identities={pid for s,pid in possible if s==specificity}
                    if len(identities)==1:
                        pid=identities.pop();r['fragrance_id']=pid
                        offers.append(dict(fragrance_id=pid,bottle_ml=r['bottle_ml'],price_idr=r['price_idr'],seller=r['seller'],url=r['url'],availability='in stock' if r['availability']=='InStock' else 'out of stock' if r['availability']=='OutOfStock' else 'stock unknown',evidence='page',checked_date=DATE,note='Bulk exact-name match. Seller page: '+name+'. Availability is the structured-data stock claim.'))
            if i%25==0 or i==len(queue):
                save();print(i,'/',len(queue),'read;',len(observed),'offers;',len(offers),'identity matches;',len({o['fragrance_id'] for o in offers}),'perfumes',flush=True)
    save()

if __name__=='__main__':main()
