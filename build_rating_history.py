"""Prepare the dated score/count pairs. See README for the versioned inputs."""
import csv
import gzip
import io
import json
import zipfile
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def exports(file):
    with zipfile.ZipFile(ROOT / 'raw' / file) as z:
        with io.TextIOWrapper(z.open('perfumes.csv'), encoding='utf-8-sig') as stream:
            for r in csv.DictReader(stream):
                assert r['url'].endswith('-' + r['id'] + '.html')
                if int(r['vote_count']):
                    yield r['id'], r['rating_avg'], r['vote_count']


def wilson():
    import openpyxl
    with zipfile.ZipFile(ROOT / 'raw/oct.zip') as z:
        for name in z.namelist():
            with io.BytesIO(z.read(name)) as stream:
                book = openpyxl.load_workbook(stream, read_only=True, data_only=True)
                rows = book.active.iter_rows(max_col=8, values_only=True)
                headers = next(rows)
                assert headers[0] == 'id' and headers[5:8] == ('rating','best_rating','rating_count')
                for pid, _, url, _, _, rating, scale, votes in rows:
                    if rating is None or not votes:
                        continue  # Continuation rows for a single perfume
                    assert url.endswith('-' + str(pid) + '.html') and scale == 5, (pid,url,scale)
                    yield str(pid), rating, votes
                book.close()


def pairs(rows, known):
    data, conflicts = {}, set()
    for pid, score, votes in rows:
        if pid not in known:
            continue
        rounded = float(Decimal(str(score)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP))
        assert 1 <= rounded <= 5 and int(votes) == float(votes)
        assert int(votes) > 0
        pair = [rounded,int(votes)]
        if data.setdefault(pid, pair) != pair:
            conflicts.add(pid)
    if conflicts:
        print(len(conflicts), "ambiguous IDs excluded")
        for pid in conflicts:
            del data[pid]
    return data


def build():
    with gzip.open(ROOT / 'catalog.json.gz') as f:
        latest = {r['fragrance_id']:r for r in json.load(f)}
    old = json.loads((ROOT / 'historical_catalog.json').read_text(encoding='utf8'))['rows']
    history = {
        '2024-09': pairs(((r['fragrance_id'],r['score'],r['votes']) for r in old), latest),
        '2025-10': pairs(wilson(),latest),
        '2026-06': pairs(exports('june.zip'),latest),
        '2026-09': pairs(exports('db.zip'),latest),
        '2026-12': pairs(((pid,r['score'],r['votes']) for pid,r in latest.items()
                          if r['rating_date'].startswith('2026-12')),latest),
    }
    for date, data in history.items():
        print(date,len(data),[data.get(i) for i in ['95180','111894','73664','61856']])
        for pid, pair in data.items():
            r = latest[pid]
            if r['rating_date'].startswith(date):
                assert pair == [r['score'],r['votes']], pid
    assert history['2024-09']['95180'] == [4.64,55]
    assert history['2026-09']['95180'] == [4.38,632]
    assert history['2026-12']['95180'] == [4.38,674]
    payload = json.dumps(history,separators=(',',':')).encode('utf8')
    (ROOT / 'rating_history.json.gz').write_bytes(gzip.compress(payload,mtime=0))


if __name__ == '__main__':
    build()
