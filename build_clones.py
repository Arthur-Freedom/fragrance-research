"""Build clone_pairs.json and copy_brands.json ({rows, meta}) for the "cheap copies" section.

Usage: build_clones.py <fra_cleaned.csv>

Inputs:
  clone_pairs.txt         hand-checked original -> copy pairs, with evidence and review links
  results.json, live2.json  live Fragrantica reads, 18 Dec 2026 (preferred for scores)
  fra_cleaned.csv         the Sept 2024 Fragrantica dataset (scores for pages not read live; brand stats)
  ulta_prices.json, clone_prices.json, mapping.txt  Ulta prices (ulta_product.py)
  ulta_tiles.json         every Ulta listing of a brand, for each copy brand's typical price
"""
import csv
import importlib.util
import json
import re
import statistics
import sys

spec = importlib.util.spec_from_file_location("build_dataset", "build_dataset.py")
bd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bd)

BRAND_VOTES = 500  # a brand's "popular" perfumes: 500+ votes in the 2024 dataset
GOOD_SCORE = 4.0
EVIDENCE = {"both-lists": "Both lists", "list+reviews": "A list and reviewers", "reviews": "Reviewers"}
# Each copy brand: its Fragrantica slugs in the 2024 dataset and its name on Ulta
BRANDS = [
    ("Afnan", ["afnan"], ["afnan"]),
    ("Al Haramain", ["al-haramain-perfumes"], []),
    ("Armaf", ["armaf"], ["armaf"]),
    ("Fragrance World / French Avenue", ["fragrance-world", "french-avenue"], ["french avenue"]),
    ("Khadlaj", ["khadlaj-perfumes", "khadlaj"], []),
    ("Lattafa", ["lattafa-perfumes"], ["lattafa"]),
    ("Maison Alhambra", ["maison-alhambra"], []),
    ("Rasasi", ["rasasi"], []),
]
HOUSE_TO_BRAND = {"Afnan": "Afnan", "Al Haramain Perfumes": "Al Haramain", "Armaf": "Armaf",
                  "Fragrance World": "Fragrance World / French Avenue",
                  "French Avenue": "Fragrance World / French Avenue", "Khadlaj Perfumes": "Khadlaj",
                  "Lattafa Perfumes": "Lattafa", "Maison Alhambra": "Maison Alhambra", "Rasasi": "Rasasi"}
NOT_A_BOTTLE = re.compile(r"(?i)\b(set|kit|deodorant|body|mist|oil|gift|travel|sample|hair|candle|lotion|wash|vial)\b")


def load_pairs():
    rows = []
    for line in open("clone_pairs.txt", encoding="utf-8"):
        if not line.strip() or line.startswith("#"):
            continue
        f = line.rstrip("\n").split("|")
        if len(f) != 9 or f[6] not in EVIDENCE:
            raise SystemExit("bad line in clone_pairs.txt: " + line)
        rows.append(dict(zip(["o_id", "o_name", "o_house", "c_id", "c_name", "c_house", "evidence", "note", "links"], f)))
    return rows


def load_kaggle(path):
    by_id, by_brand = {}, {}
    with open(path, encoding="cp1252", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            row = {"score": float(r["Rating Value"].replace(",", ".")), "votes": int(r["Rating Count"]),
                   "url": r["url"], "slug": r["Perfume"]}
            by_id[re.search(r"-(\d+)\.html$", r["url"]).group(1)] = row
            by_brand.setdefault(r["Brand"], []).append(row)
    return by_id, by_brand


def load_prices():
    """Fragrantica id -> US$ per 100 ml, from the hand-checked Ulta pairs."""
    prices = {p["url"].split("?")[0]: p for f in ("ulta_prices.json", "clone_prices.json")
              for p in json.load(open(f, encoding="utf-8")) if p.get("usd_per_100ml")}
    out = {}
    for line in open("mapping.txt", encoding="utf-8"):
        path, frag = line.strip().split("|")
        p = prices.get("https://www.ulta.com/p/" + frag)
        if p:
            out[bd.perfume_id(path)] = p
    return out


CLONE_PRICE_IDS = {  # Fragrantica id -> its listing in clone_price_urls.txt (checked by hand)
    "68283": "https://www.ulta.com/p/supremacy-in-oud-eau-de-parfum-mkt77006410",
    "34696": "https://www.ulta.com/p/armaf-club-de-nuit-intense-eau-de-toilette-mkt77009826",
    "68415": "https://www.ulta.com/p/sauvage-elixir-pimprod2027461",
}


def score_of(pid, live, kaggle):
    if pid in live and live[pid].get("rating") is not None:
        r = live[pid]
        return r["rating"], r["votes"], "18 Dec 2026", "https://www.fragrantica.com" + r["path"]
    if pid in kaggle:
        k = kaggle[pid]
        return k["score"], k["votes"], "Sept 2024", k["url"]
    return None, None, None, None


def pair_rows(pairs, live, kaggle, prices):
    clone_prices = {p["url"].split("?")[0]: p for p in json.load(open("clone_prices.json", encoding="utf-8"))}
    rows = []
    for p in pairs:
        os_, ov, ow, ourl = score_of(p["o_id"], live, kaggle)
        cs, cv, cw, curl = score_of(p["c_id"], live, kaggle) if p["c_id"] != "-" else (None, None, None, None)
        if os_ is None:
            raise SystemExit("no score for original " + p["o_name"])

        def usd(pid):
            if pid in prices:
                return prices[pid]["usd_per_100ml"]
            if pid in CLONE_PRICE_IDS:
                return clone_prices[CLONE_PRICE_IDS[pid]]["usd_per_100ml"]
            return None
        rows.append({
            "original_id": p["o_id"], "original": p["o_name"], "original_house": p["o_house"],
            "original_score": os_, "original_votes": ov, "original_score_read": ow, "original_url": ourl,
            "original_usd_per_100ml": usd(p["o_id"]),
            "copy_key": p["c_id"] if p["c_id"] != "-" else p["c_house"] + ": " + p["c_name"],
            "copy": p["c_name"], "copy_house": p["c_house"], "copy_brand": HOUSE_TO_BRAND[p["c_house"]],
            "copy_score": cs, "copy_votes": cv, "copy_score_read": cw, "copy_url": curl,
            "copy_usd_per_100ml": usd(p["c_id"]) if p["c_id"] != "-" else None,
            "evidence": EVIDENCE[p["evidence"]],
            "reviewers_say": None if p["note"] == "-" else p["note"],
            "review_links": None if p["links"] == "-" else p["links"]})
    rows.sort(key=lambda r: (-r["original_score"], r["original"], -(r["copy_score"] or 0)))
    return rows


SMALL_WORDS = {"de", "of", "the", "and", "al"}
SPELLING = {"Detour Noir": "Détour Noir"}  # the 2024 dataset's slugs drop accents


def pretty(slug):
    """'club-de-nuit-intense-man' -> 'Club de Nuit Intense Man'; '9pm' stays '9pm'."""
    words = slug.split("-")
    out = " ".join(w if (w[:1].isdigit() or (i and w in SMALL_WORDS)) else w.capitalize() for i, w in enumerate(words))
    return SPELLING.get(out, out)


def ulta_typical(names):
    """Median price of a brand's single-bottle Ulta marketplace listings (no size given: 100 ml)."""
    tiles = json.load(open("ulta_tiles.json", encoding="utf-8"))
    got = []
    for t in tiles:
        if t["brand"].lower() not in names or "mkt" not in t["url"] or NOT_A_BOTTLE.search(t["title"]):
            continue
        vals = [float(s.strip("$").replace(",", "")) for s in t["prices"]]
        if vals and t.get("n_sizes") == 1 and len(set(vals)) <= 2:
            got.append(min(vals))  # the price you'd pay: the sale price when there is one
    return (round(statistics.median(got), 2), len(got)) if got else (None, 0)


def brand_rows(by_brand, pairs):
    rows = []
    for name, slugs, ulta in BRANDS:
        pop = [r for s in slugs for r in by_brand.get(s, []) if r["votes"] >= BRAND_VOTES]
        scores = [r["score"] for r in pop]
        top = max(pop, key=lambda r: (r["score"], r["votes"])) if pop else None
        usd, n_ulta = ulta_typical(ulta)
        mine = [p for p in pairs if p["copy_brand"] == name]
        rows.append({
            "brand": name, "top_copies": len(mine),
            "originals_copied": ", ".join(sorted({p["original"] for p in mine})),
            "popular_2024": len(pop),
            "median_score_2024": round(statistics.median(scores), 2) if scores else None,
            "share_4plus_2024": round(100 * sum(s >= GOOD_SCORE for s in scores) / len(scores)) if scores else None,
            "best_2024": pretty(top["slug"]) if top else None,
            "best_2024_score": top["score"] if top else None,
            "usd_per_100ml_typical": usd, "ulta_listings": n_ulta})
    rows.sort(key=lambda r: (r["median_score_2024"] is None, -(r["median_score_2024"] or 0)))
    return rows


def main(kaggle_csv):
    pairs_in = load_pairs()
    live = bd.load_live()
    kaggle, by_brand = load_kaggle(kaggle_csv)
    pairs = pair_rows(pairs_in, live, kaggle, load_prices())
    brands = brand_rows(by_brand, pairs)
    code = {n: open(n, encoding="utf-8").read() for n in
            ("build_clones.py", "find_clone_pairs.py", "decode_scentclones.py", "clone_pairs.txt")}
    lists = ("Two public clone lists, read 18 Dec 2026: a shared spreadsheet of originals and their dupes "
             "(docs.google.com/spreadsheets/d/1aj6VLPhKYIbdiNA6zxZfi87VfEEmD52b, 1,000+ pairs) and ScentClones' "
             "\"Master Fragrance Clone Spreadsheet\" (scentclones.com, 469 entries)")
    meta_pairs = [
        {"label": "Which pairs", "value": "Originals labelled for men or unisex on Fragrantica, scoring 4.20 or more with 1,000+ votes, "
                                          "whose copy is named by both clone lists, or by one list or a retailer and by reviewers. Checked by hand."},
        {"label": "Clone lists", "value": lists},
        {"label": "Scores", "value": "Fragrantica, read live on 18 Dec 2026 where the page was read; otherwise the Sept 2024 dataset (fra_cleaned)"},
        {"label": "Prices", "value": "Ulta (US), 18 Dec 2026, largest bottle; marketplace listings give no size, so 100 ml is assumed"},
        {"label": "build_clones.py", "value": code["build_clones.py"], "type": "code", "lang": "python"},
        {"label": "find_clone_pairs.py", "value": code["find_clone_pairs.py"], "type": "code", "lang": "python"},
        {"label": "decode_scentclones.py", "value": code["decode_scentclones.py"], "type": "code", "lang": "python"},
        {"label": "clone_pairs.txt (checked by hand)", "value": code["clone_pairs.txt"]}]
    meta_brands = [
        {"label": "What it shows", "value": f"For each copy brand in the pairs list: how its popular perfumes ({BRAND_VOTES}+ votes) score in the Sept 2024 Fragrantica dataset, and its typical Ulta price"},
        {"label": "Typical price", "value": "Median price of the brand's single-bottle Ulta marketplace listings, 18 Dec 2026 (sale price where there is one; 100 ml assumed)"},
        {"label": "build_clones.py", "value": code["build_clones.py"], "type": "code", "lang": "python"}]
    json.dump({"rows": pairs, "meta": meta_pairs}, open("clone_pairs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump({"rows": brands, "meta": meta_brands}, open("copy_brands.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(len(pairs), "pairs;", sum(p["copy_score"] is not None for p in pairs), "copies with a score;",
          sum(p["copy_usd_per_100ml"] is not None for p in pairs), "copies with a price;", len(brands), "brands")


if __name__ == "__main__":
    main(sys.argv[1])
