"""Construct reproducible 2,000-ID comparison lists with explicit pricing gaps."""
import csv
import gzip
import json
from pathlib import Path


def cell(s):
    return "'"+s if s.lstrip().startswith(('=','+','-','@')) else s


def coverage():
    with gzip.open('catalog.json.gz') as catalog:
        ratings=json.load(catalog)
    prices=json.loads(Path('indonesia_prices.json').read_text(encoding='utf8'))
    best={r['fragrance_id']:r for r in prices['catalog'] if r['rankable']}
    offers={r['fragrance_id'] for r in prices['rows']}
    reference={r['fragrance_id'] for r in prices['rows'] if r['evidence']=='condition unknown' and r['availability']=='in stock'}
    ranked=sorted((r for r in ratings if r['votes']),key=lambda r:(-r['score'],-r['votes'],int(r['fragrance_id'])))
    with open('price_coverage.csv','w',encoding='utf-8-sig',newline='') as stream:
        w=csv.writer(stream,lineterminator='\n')
        w.writerow(('min_votes','rank','id','house','name','rating','votes','rating_date','fragrantica','stock_match','bottle_ml','idr','idr_per_100ml','checked','seller_url'))
        for threshold in [0,100,500,1000]:
            top=[r for r in ranked if r['votes']>=threshold][:2000]
            print('Min votes:',threshold,'priced:',sum(r['fragrance_id'] in best for r in top),'of',len(top),'scores:',top[0]['score'],top[-1]['score'])
            for i,r in enumerate(top,1):
                pid=r['fragrance_id']
                b=best.get(pid,{})
                flag='in stock' if b else 'verify condition' if pid in reference else 'no eligible stock' if pid in offers else 'no match in seller sample'
                w.writerow((threshold,i,pid,cell(r['house']),cell(r['name']),r['score'],r['votes'],r['rating_date'],r['fragrantica_url'],flag,
                            b.get('bottle_ml'),b.get('price_idr'),b.get('per100_idr'),b.get('checked_date'),b.get('url')))


if __name__=='__main__':
    coverage()
