"""Uniform random sample of Fragrantica perfume IDs, read live, saved to sample.json.

Fragrantica serves a perfume page for /perfume/x/x-<id>.html whatever the slug; an ID with no
perfume serves the magazine home page. IDs run to about 150,000 in Dec 2026.
"""
import json
import random
import sys
import time
import importlib.util

spec = importlib.util.spec_from_file_location("scrape", "scrape.py")
scrape = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scrape)

SEED = 20261218
MAX_ID = 155000
DELAY_S = 5
BACKOFFS_S = [60, 120, 240, 480]
HOME_TITLE = "Perfumes and Colognes Magazine"


def read(pid):
    path = f"/perfume/x/x-{pid}.html"
    for wait in [0] + BACKOFFS_S:
        if wait:
            print(f"  429, waiting {wait}s", flush=True)
            time.sleep(wait)
        code, body = scrape.fetch(path)
        if code == "200":
            row = scrape.parse(path, code, body)
            row["id"] = pid
            row["exists"] = HOME_TITLE not in (row.get("title") or "")
            row.pop("accords", None)
            return row
        if code != "429":
            break  # 403 and the like mean blocked, not "no perfume": stop, don't count it
    return {"id": pid, "http": code, "exists": None}


def main(n, out_file, delay):
    ids = random.Random(SEED).sample(range(1, MAX_ID + 1), n)
    try:  # resume: keep rows already read, in the same seeded order
        rows = [r for r in json.load(open(out_file, encoding="utf-8")) if r.get("exists") is not None]
    except (OSError, ValueError):
        rows = []
    done = {r["id"] for r in rows}
    for i, pid in enumerate(ids, 1):
        if pid in done:
            continue
        row = read(pid)
        if row["exists"] is None:
            print(f"stopped at {i}/{n}: HTTP {row['http']} for {pid}; nothing recorded for it", flush=True)
            break
        rows.append(row)
        json.dump(rows, open(out_file, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(i, n, pid, row.get("http"), row.get("exists"), row.get("rating"), row.get("votes"),
              row.get("gender"), flush=True)
        time.sleep(delay)
    ok = [r for r in rows if r.get("exists")]
    print(f"done: {len(rows)} ids, {len(ok)} perfumes, "
          f"{sum(1 for r in ok if r.get('rating') is not None)} with a score, "
          f"{sum(1 for r in rows if r.get('exists') is None)} unread", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else DELAY_S)
