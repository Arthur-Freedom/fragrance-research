"""Count Fragrantica perfumes at each score (0.01 steps) from the Sept 2024 dataset -> score_bins.json.

Input: fra_cleaned.csv from the Kaggle "fragrantica-com-fragrance-dataset" (mirrored at GitHub
PullenN9163/scentiq, datasets/raw/fragrantica_fra_perfumes.zip): 24,063 perfumes with 26+ votes.
"""
import csv
import json
import sys

POPULAR = 1000  # votes


def main(src, out):
    counts = {}
    with open(src, encoding="cp1252", errors="replace") as f:
        for r in csv.DictReader(f, delimiter=";"):
            try:
                score = round(float(r["Rating Value"].replace(",", ".")), 2)
                votes = int(r["Rating Count"])
            except ValueError:
                continue  # a row without a numeric score or vote count is left out
            key = f"{score:.2f}"
            c = counts.setdefault(key, {"all": 0, "men": 0, "all_popular": 0, "men_popular": 0})
            c["all"] += 1
            men = r["Gender"] == "men"
            c["men"] += men
            if votes >= POPULAR:
                c["all_popular"] += 1
                c["men_popular"] += men
    rows = []
    for i in range(100, 501):
        key = f"{i / 100:.2f}"
        c = counts.get(key, {"all": 0, "men": 0, "all_popular": 0, "men_popular": 0})
        rows.append({"score": i / 100, **c})
    meta = [{"label": "Source", "value": "Fragrantica perfumes with 26 or more votes, as captured in a public dataset in September 2024 (fra_cleaned.csv, 24,063 perfumes)"},
            {"label": "Columns", "value": "all / men: perfumes at this score (men = labelled 'for men'); all_popular / men_popular: the same, counting only perfumes with 1,000+ votes"},
            {"label": "build_bins.py", "value": open(__file__, encoding="utf-8").read(), "type": "code", "lang": "python"}]
    json.dump({"rows": rows, "meta": meta}, open(out, "w", encoding="utf-8"), ensure_ascii=False)
    total = sum(r["all"] for r in rows)
    below = sum(r["all"] for r in rows if r["score"] < 4.22)
    print(len(rows), "bins;", total, "perfumes;", f"{below / total:.1%} below 4.22")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
