"""Build fragrances.json ({rows, meta}) for the dashboard from the scraped Fragrantica and Ulta data.

Inputs (all fetched 18 Dec 2026):
  results.json, live2.json  live Fragrantica pages (scrape.py)
  mapping.txt               hand-checked Fragrantica page -> Ulta product pairs
  ulta_tiles.json           Ulta brand-page products (ulta_tiles.py)
  ulta_prices.json          largest bottle and its price per product (ulta_product.py)
  clone_pairs.txt           hand-checked copies of top fragrances (for the "Copy of" column)
"""
import html
import json
import re
import unicodedata

MIN_VOTES = 1000
BASELINE_ID = "111894"  # Afnan 9PM Elixir
BASELINE = {"path": "/perfume/Afnan/9PM-Elixir-111894.html", "rating": 4.22, "votes": 2325,
            "gender": "unisex", "title": "9PM Elixir Afnan perfume - ",
            "accords": ["warm spicy", "vanilla", "aromatic", "fresh spicy", "leather"]}
HOUSE_ALIASES = {"pacorabanne": "rabanne"}


def norm(s):
    plain = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()  # Hermès -> Hermes
    return re.sub(r"[^a-z0-9]", "", plain.lower())


def split_name(title, path):
    full = re.split(r" (?:perfume|cologne) - ", html.unescape(title))[0].strip()
    want = norm(path.split("/")[2])
    want = HOUSE_ALIASES.get(want, want)
    words = full.split()
    for k in range(1, min(6, len(words))):
        if norm(" ".join(words[-k:])) == want:
            return " ".join(words[:-k]), " ".join(words[-k:])
    return full, path.split("/")[2].replace("-", " ")


def perfume_id(path):
    return re.search(r"-(\d+)\.html$", path).group(1)


def load_live():
    rows = {}
    for f in ("results.json", "live2.json"):
        for r in json.load(open(f, encoding="utf-8")):
            if r.get("rating") is not None:
                rows[perfume_id(r["path"])] = r
    rows[BASELINE_ID] = BASELINE
    return rows


def load_prices():
    tiles = {t["url"].split("?")[0]: t for t in json.load(open("ulta_tiles.json", encoding="utf-8"))}
    prices = {p["url"].split("?")[0]: p for p in json.load(open("ulta_prices.json", encoding="utf-8"))}
    out = {}
    for line in open("mapping.txt", encoding="utf-8"):
        path, frag = line.strip().split("|")
        key = "https://www.ulta.com/p/" + frag
        out[perfume_id(path)] = (tiles[key], prices[key])
    return out


def load_copies():
    """Copy's Fragrantica id -> (original, original house), from the hand-checked clone_pairs.txt."""
    out = {}
    for line in open("clone_pairs.txt", encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            f = line.split("|")
            if f[3] != "-":
                out[f[3]] = (f[1], f[2])
    return out


def build():
    live, priced, copies = load_live(), load_prices(), load_copies()
    base_accords = set(BASELINE["accords"])
    rows = []
    for pid, r in live.items():
        keep = (r["gender"] in ("men", "unisex") and r["votes"] >= MIN_VOTES
                and r["rating"] >= BASELINE["rating"]) or pid in priced
        if not keep:
            continue
        name, house = split_name(r["title"], r["path"])
        row = {"id": pid, "name": name, "house": house,
               "label": "For men" if r["gender"] == "men" else "Unisex",
               "score": r["rating"], "votes": r["votes"],
               "shared_accords": len(base_accords & set(r.get("accords", []))),
               "accords": ", ".join(r.get("accords", [])),
               "fragrantica_url": "https://www.fragrantica.com" + r["path"],
               "sold_at_ulta": pid in priced, "ulta_url": None, "ulta_name": None,
               "bottle": None, "ml": None, "ml_assumed": False, "price_usd": None,
               "usd_per_100ml": None, "best_value": False, "is_9pm_elixir": pid == BASELINE_ID,
               "copy_of": copies.get(pid, (None, None))[0], "copy_of_house": copies.get(pid, (None, None))[1]}
        if pid in priced:
            tile, p = priced[pid]
            row.update({"ulta_url": p["url"], "ulta_name": tile["title"], "ml": p["ml"],
                        "ml_assumed": bool(p.get("ml_assumed")),
                        "bottle": f"{p['ml']:.0f} ml" + (" (assumed)" if p.get("ml_assumed") else ""),
                        "price_usd": p["sale"] or p["list"], "usd_per_100ml": p["usd_per_100ml"]})
        rows.append(row)
    pr = [r for r in rows if r["usd_per_100ml"] is not None]
    for r in pr:  # best value: nothing else is both cheaper (or equal) per ml and rated higher
        r["best_value"] = not any(
            (o["usd_per_100ml"] <= r["usd_per_100ml"] and o["score"] > r["score"])
            or (o["usd_per_100ml"] < r["usd_per_100ml"] and o["score"] >= r["score"])
            for o in pr if o is not r)
    rows.sort(key=lambda r: (-r["score"], -r["votes"]))
    return rows


def main():
    rows = build()
    code = {n: open(n, encoding="utf-8").read() for n in
            ("build_dataset.py", "scrape.py", "ulta_product.py", "mapping.txt")}
    meta = [{"label": "Scores", "value": "Fragrantica perfume pages, read 18 Dec 2026 (star rating out of 5 and vote count as shown on each page)"},
            {"label": "Prices", "value": "Ulta Beauty (US) product pages, read 18 Dec 2026: list price in USD of the largest bottle; marketplace listings (Afnan, Lattafa, French Avenue) give no size, so 100 ml is assumed"},
            {"label": "Which fragrances", "value": "Fragrances linked from the 9PM Elixir page, plus the top-rated men's and unisex fragrances in a Sept 2024 Fragrantica dataset, all re-checked live; only 1,000+ votes and a score of at least 4.22"},
            {"label": "Copy of", "value": "The top-rated original a fragrance copies, when both clone lists, or a list and reviewers, say so (see the clone_pairs dataset)"},
            {"label": "clone_pairs.txt (copies, checked by hand)", "value": open("clone_pairs.txt", encoding="utf-8").read()},
            {"label": "build_dataset.py", "value": code["build_dataset.py"], "type": "code", "lang": "python"},
            {"label": "scrape.py", "value": code["scrape.py"], "type": "code", "lang": "python"},
            {"label": "ulta_product.py", "value": code["ulta_product.py"], "type": "code", "lang": "python"},
            {"label": "mapping.txt (Fragrantica page | Ulta product, checked by hand)", "value": code["mapping.txt"]}]
    json.dump({"rows": rows, "meta": meta}, open("fragrances.json", "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print(len(rows), "rows;", sum(r["sold_at_ulta"] for r in rows), "priced;",
          sum(r["best_value"] for r in rows), "best value")


if __name__ == "__main__":
    main()
