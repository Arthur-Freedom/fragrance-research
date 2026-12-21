"""Regenerate factual catalogue snapshots: import_catalog.py <fra_cleaned.csv> <clones.xlsx>.

Raw inputs are intentionally not committed. See README for provenance and access.
"""
import csv
import json
import re
import sys
from pathlib import Path


def main(csv_path, xlsx_path):
    rows = []
    with open(csv_path, encoding='cp1252', newline='') as source:
        for r in csv.DictReader(source, delimiter=';'):
            rows.append(dict(
                fragrance_id=re.search(r'-(\d+)\.html', r['url'])[1],
                name=r['Perfume'].replace('-', ' ').title(),
                house=r['Brand'].replace('-', ' ').title(),
                gender_label={'men': 'For men', 'women': 'For women', 'unisex': 'Unisex'}.get(r['Gender'], 'Unknown'),
                score=float(r['Rating Value'].replace(',', '.')), votes=int(r['Rating Count']),
                accords=', '.join(r['mainaccord'+str(i)] for i in range(1, 6)
                                 if r['mainaccord'+str(i)] and r['mainaccord'+str(i)] != 'unknown'),
                fragrantica_url=r['url'], rating_date='2024-09',
                rating_source='Fragrantica dataset · September 2024'))
    Path('historical_catalog.json').write_text(json.dumps(dict(rows=rows, meta=dict(
        source='https://github.com/PullenN9163/scentiq/tree/main/datasets/raw', snapshot='September 2024',
        coverage='24,063 perfumes with 26+ votes, not a complete current Fragrantica census',
        names='Names are formatted from source slugs; original spelling may differ.')),
        ensure_ascii=False, separators=(',', ':'))+'\n', encoding='utf8')

    from openpyxl import load_workbook
    sheet = load_workbook(xlsx_path, read_only=True, data_only=True).active
    rows = []
    for r in list(sheet.iter_rows(values_only=True))[1:]:
        if len(r) < 3 or not r[1]:
            continue
        rows.append(dict(house=str(r[0] or '').strip(), original=str(r[1]).strip(),
                         dupes=[s.strip() for s in str(r[2] or '').splitlines() if s.strip()]))
    Path('clone_sheet_catalog.json').write_text(json.dumps(dict(rows=rows, meta=dict(
        source='https://docs.google.com/spreadsheets/d/1aj6VLPhKYIbdiNA6zxZfi87VfEEmD52b/edit#gid=672499679',
        title='MIDDLE EASTERN CLONES 2024', read_date='2026-12-21',
        evidence='Community-listed comparisons; not independently verified. No similarity percentages, scores or local prices supplied.')),
        ensure_ascii=False, indent=1)+'\n', encoding='utf8')


if __name__ == '__main__':
    main(*sys.argv[1:3])
