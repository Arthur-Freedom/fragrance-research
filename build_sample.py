"""Turn sample.json (random Fragrantica perfume numbers read live by sampler.py) into
random_sample.json, {rows, meta}, for the dashboard. One row per number read."""
import html
import json
import re
import sys

LABELS = {"men": "For men", "women": "For women", "unisex": "Unisex"}
URL = "https://www.fragrantica.com/perfume/x/x-{}.html"


def perfume_name(title):
    """'Kick Rasasi cologne - a fragrance for men 2023' -> 'Kick Rasasi' (name, then house)."""
    t = html.unescape(title or "")
    m = re.match(r"(.*?)\s+(?:perfume|cologne)\s+-\s+a (?:new )?fragrance", t)
    return m.group(1).strip() if m else None


def row(r):
    exists = r.get("exists")
    out = {"id": r["id"], "exists": exists, "perfume": None, "label": None, "score": None,
           "votes": None, "year": None, "url": URL.format(r["id"])}
    if exists:
        out.update(perfume=perfume_name(r.get("title")), label=LABELS.get(r.get("gender")),
                   score=r.get("rating"), votes=r.get("votes"), year=r.get("year"))
    return out


def main(src, out):
    read = [r for r in json.load(open(src, encoding="utf-8")) if r.get("exists") is not None]
    rows = [row(r) for r in read]
    meta = [
        {"label": "Source", "value": "Fragrantica perfume pages read live on 18 Dec 2026 at random "
                                     "perfume numbers between 1 and 155,000 (seed 20261218)"},
        {"label": "Columns", "value": "exists: the number has a perfume page; score and votes: its "
                                      "star rating and vote count (none when nobody has voted)"},
        {"label": "sampler.py", "value": open("sampler.py", encoding="utf-8").read(),
         "type": "code", "lang": "python"},
        {"label": "scrape.py", "value": open("scrape.py", encoding="utf-8").read(),
         "type": "code", "lang": "python"},
        {"label": "build_sample.py", "value": open(__file__, encoding="utf-8").read(),
         "type": "code", "lang": "python"},
    ]
    json.dump({"rows": rows, "meta": meta}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    perf = [r for r in rows if r["exists"]]
    print(f"{len(rows)} numbers read, {len(perf)} perfumes, "
          f"{sum(1 for r in perf if (r['votes'] or 0) >= 26)} with 26+ votes, "
          f"{sum(1 for r in perf if r['perfume'] is None)} without a parsed name")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
