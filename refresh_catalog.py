"""Build a compact, dated catalogue from the LeDecanteur Kaggle archive."""
import csv,io,json,zipfile,gzip,re
from pathlib import Path
from decimal import Decimal,ROUND_HALF_UP
def read(f):
    return json.loads(Path(f).read_text(encoding='utf8'))
def build():
    data={}
    with zipfile.ZipFile('raw/db.zip') as z:
        for r in csv.DictReader(io.TextIOWrapper(z.open('perfumes.csv'),encoding='utf-8-sig')):
            pid=r['id']
            assert pid not in data and r['url'].endswith('-'+pid+'.html')
            votes=int(r['vote_count'])
            data[pid]=dict(fragrance_id=pid,name=r['name'],house=r['brand'],year=r['year'],gender_label={'male':'For men','female':'For women','unisex':'Unisex'}[r['gender']],
                score=float(Decimal(r['rating_avg']).quantize(Decimal('.01'),rounding=ROUND_HALF_UP)) if votes else None,votes=votes,
                accords=', '.join(a.rsplit(':',1)[0] for a in r['accords'].split('|')[:5]),fragrantica_url=r['url'],rating_date='2026-09',rating_source='LeDecanteur · Fragrantica export')
    old=read('historical_catalog.json')['rows']
    for r in old:data.setdefault(r['fragrance_id'],r)
    for f in ['results.json','live2.json']:
        for r in read(f):
            m=re.search(r'-(\d+)\.html$',r['path'])
            if not m or not r.get('rating') or not r.get('votes'):continue
            pid=m[1]
            if pid in data:
                data[pid].update(score=r['rating'],votes=r['votes'],rating_date='2026-12-18',rating_source='Saved Fragrantica page')
    for x in read('fragrances.json')['rows']:
        data[x['id']].update(score=x['score'],votes=x['votes'],rating_date='2026-12-18',rating_source='Saved Fragrantica page')
    assert data['95180']['name']=='Cocktail Intense'
    data['95180'].update(score=4.38,votes=674,rating_date='2026-12-21',rating_source='Reader-reported Fragrantica page')
    # Explicit catalogue exclusion. All history and ranking exports join against these IDs.
    for pid in read('catalog_exclusions.json'):
        data.pop(pid, None)
    assert all(r['votes']>0 and 1<=r['score']<=5 or r['votes']==0 and r['score'] is None for r in data.values())
    audit=[dict(id=r['fragrance_id'],name=r['name'],old=r['score'],new=data[r['fragrance_id']]['score']) for r in old if r['fragrance_id'] in data and r['score']>=4.5 and (data[r['fragrance_id']]['score'] or 0)<4.5]
    print(len(data),len(audit),'crossed below',sum(x['new'] is None for x in audit),'now unrated')
    raw=json.dumps(list(data.values()),ensure_ascii=False,separators=(',',':')).encode()
    Path('catalog.json.gz').write_bytes(gzip.compress(raw,compresslevel=5,mtime=0))
if __name__=='__main__':build()
