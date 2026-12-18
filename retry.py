"""Re-fetch rate-limited pages slowly, backing off on 429, merging into results.json."""
import json
import sys
import time

import importlib.util

spec = importlib.util.spec_from_file_location("scrape", sys.argv[3])
scrape = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scrape)

DELAY_S = 6
BACKOFFS_S = [60, 120, 240, 480]


def get(path):
    for wait in [0] + BACKOFFS_S:
        if wait:
            print(f"  429, waiting {wait}s", flush=True)
            time.sleep(wait)
        code, body = scrape.fetch(path)
        if code != "429":
            return scrape.parse(path, code, body)
    return {"path": path, "http": "429", "rating": None}


def main(retry_file, results_file):
    paths = [l.strip() for l in open(retry_file, encoding="utf-8") if l.strip()]
    rows = json.load(open(results_file, encoding="utf-8"))
    index = {r["path"]: i for i, r in enumerate(rows)}
    for n, p in enumerate(paths, 1):
        row = get(p)
        rows[index[p]] = row
        json.dump(rows, open(results_file, "w", encoding="utf-8"), indent=1)
        print(f"{n}/{len(paths)} {row.get('http')} {row.get('rating')} {row.get('votes')} "
              f"{row.get('gender')} {p}", flush=True)
        time.sleep(DELAY_S)
    left = sum(1 for r in rows if r.get("rating") is None)
    print(f"done: {left} still without a rating", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
