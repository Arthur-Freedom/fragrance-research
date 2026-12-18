"""Lowest-scoring Fragrantica perfumes with 500+ votes (Sept 2024 dataset), plus regular Le Male
for comparison -> low_examples.json. Names are rebuilt from the dataset's URL slugs."""
import csv
import json
import re
import sys

MIN_VOTES = 500
HOW_MANY = 10
COMPARE = ("jean-paul-gaultier", "le-male")  # same notes as Le Male Pride Collector
LABELS = {"men": "For men", "women": "For women", "unisex": "Unisex"}


# Slugs lose accents and apostrophes; these names are as Fragrantica's pages spell them.
SPELLING = {"Tutti Twilly D Hermes": "Tutti Twilly d'Herm\u00e8s", "Hermes": "Herm\u00e8s"}


def pretty(slug):
    name = " ".join(w.capitalize() for w in slug.split("-"))
    return SPELLING.get(name, name)


def main(src, out):
    rows = []
    with open(src, encoding="cp1252", errors="replace") as f:
        for r in csv.DictReader(f, delimiter=";"):
            try:
                score = float(r["Rating Value"].replace(",", "."))
                votes = int(r["Rating Count"])
            except ValueError:
                continue  # a row without a numeric score or vote count is left out
            m = re.search(r"-(\d+)\.html$", r["url"])
            rows.append({"id": m.group(1) if m else r["url"], "name": pretty(r["Perfume"]),
                         "house": pretty(r["Brand"]), "label": LABELS.get(r["Gender"], r["Gender"]),
                         "score": score, "votes": votes, "year": r["Year"] or None, "url": r["url"],
                         "slug": (r["Brand"], r["Perfume"])})
    low = sorted((r for r in rows if r["votes"] >= MIN_VOTES), key=lambda r: r["score"])[:HOW_MANY]
    ref = [r for r in rows if r["slug"] == COMPARE]
    out_rows = []
    for r in low + ref:
        r = dict(r)
        r["is_reference"] = r["slug"] == COMPARE
        del r["slug"]
        out_rows.append(r)
    meta = [{"label": "Source", "value": "Fragrantica perfumes as captured in a public dataset in September 2024 (fra_cleaned.csv); the 10 lowest scores among perfumes with 500+ votes, plus regular Le Male for comparison"},
            {"label": "build_low.py", "value": open(__file__, encoding="utf-8").read(), "type": "code", "lang": "python"}]
    json.dump({"rows": out_rows, "meta": meta}, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    for r in out_rows:
        print(r["id"], r["score"], r["votes"], r["name"], "|", r["house"], "| ref" if r["is_reference"] else "")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
