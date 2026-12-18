"""Find copy -> original candidates: two public clone lists, matched to the 2024 Fragrantica dataset.

Usage: find_clone_pairs.py <fra_cleaned.csv> <clone sheet csv> <scentclones.json>
Writes clone_candidates.txt (not committed): every original with 1,000+ votes, its listed copies, and
which lists name each copy. Pairs are then checked by hand into clone_pairs.txt.
"""
import csv
import difflib
import json
import re
import sys
import unicodedata

KAGGLE, GSHEET, SC = sys.argv[1:4]

BRAND = {  # list spelling -> Fragrantica brand slug
    "ysl": "yves-saint-laurent", "armani": "giorgio-armani", "armani prive": "giorgio-armani",
    "kilian": "by-kilian", "initio": "initio-parfums-prives", "carolina herrara": "carolina-herrera",
    "dolce & gabbana": "dolce-gabbana", "christian dior": "dior", "paco rabanne": "paco-rabanne",
    "memo": "memo-paris", "bdk": "bdk-parfums", "viktor & rolf": "viktor-rolf", "jpg": "jean-paul-gaultier",
    "lattafa": "lattafa-perfumes", "al haramain": "al-haramain-perfumes", "khadlaj": "khadlaj-perfumes",
    "fa paris": "fragrance-world", "kayali": "kayali-fragrances", "pdm": "parfums-de-marly",
    "mfk": "maison-francis-kurkdjian", "tom ford": "tom-ford", "creed": "creed", "dior": "dior",
    "chanel": "chanel", "gucci": "gucci", "prada": "prada", "versace": "versace", "givenchy": "givenchy",
    "valentino": "valentino", "azzaro": "azzaro", "mugler": "mugler", "hermes": "hermes", "bvlgari": "bvlgari",
    "louis vuitton": "louis-vuitton", "lv": "louis-vuitton", "xerjoff": "xerjoff", "nishane": "nishane",
    "amouage": "amouage", "roja": "roja-dove", "roja dove": "roja-dove", "le labo": "le-labo",
    "byredo": "byredo", "montale": "montale", "mancera": "mancera", "parfums de marly": "parfums-de-marly",
    "jean paul gaultier": "jean-paul-gaultier", "maison francis kurkdjian": "maison-francis-kurkdjian",
    "tiziana terenzi": "tiziana-terenzi", "stephane humbert lucas": "stephane-humbert-lucas-777",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", s)


def load_kaggle():
    rows = []
    with open(KAGGLE, encoding="cp1252", newline="") as f:
        for r in csv.DictReader(f, delimiter=";"):
            rows.append({"brand": r["Brand"], "slug": r["Perfume"], "n": norm(r["Perfume"]),
                         "gender": r["Gender"], "score": float(r["Rating Value"].replace(",", ".")),
                         "votes": int(r["Rating Count"]), "url": r["url"], "year": r["Year"]})
    return rows


KG = load_kaggle()
BY_BRAND = {}
for r in KG:
    BY_BRAND.setdefault(r["brand"], []).append(r)


def brand_slug(name):
    k = name.strip().lower()
    if k in BRAND:
        return BRAND[k]
    slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFKD", k).encode("ascii", "ignore").decode()).strip("-")
    if slug in BY_BRAND:
        return slug
    cands = [b for b in BY_BRAND if b.startswith(slug) or slug.startswith(b)]
    return max(cands, key=lambda b: len(BY_BRAND[b])) if cands else slug


def find(brand, name):
    """Best Kaggle row for a perfume name within a brand, or None; returns (row, similarity)."""
    pool = BY_BRAND.get(brand_slug(brand), [])
    want = norm(name)
    if not want or not pool:
        return None, 0
    best, best_s = None, 0
    for r in pool:
        s = difflib.SequenceMatcher(None, want, r["n"]).ratio()
        if r["n"] == want:
            s = 1.01
        if s > best_s or (abs(s - best_s) < 1e-9 and best and r["votes"] > best["votes"]):
            best, best_s = r, s
    return best, best_s


def split_house(full, houses):
    """'Lattafa Asad' -> ('Lattafa', 'Asad') using the known house names, longest first."""
    for h in sorted(houses, key=len, reverse=True):
        if full.lower().startswith(h.lower() + " "):
            return h, full[len(h) + 1:]
    return "", full


def gsheet_pairs():
    out = []
    with open(GSHEET, encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))[1:]
    for brand, orig, dupes in rows:
        for line in dupes.splitlines():
            if "," not in line:
                continue
            name, house = line.rsplit(",", 1)
            out.append({"src": "sheet", "o_brand": brand.strip(), "o_name": orig.strip(),
                        "c_house": house.strip(), "c_name": name.strip()})
    return out


CLONE_HOUSES = ["Lattafa", "Armaf", "Afnan", "Maison Alhambra", "French Avenue", "Fragrance World",
                "Rasasi", "Al Haramain", "Paris Corner", "Swiss Arabian", "Zimaya", "Orientica",
                "Arabian Oud", "Ard Al Zaafaran", "Khadlaj", "Al Rehab", "Zara", "Dossier", "Alexandria",
                "Rayhaan", "Jo Milano", "Emir", "Pendora", "Nusuk", "Ajmal", "Club de Nuit", "FA Paris",
                "Al Wataniah", "Milestone", "Dua", "Oil Perfumery", "Gulf Orchid", "Asdaaf", "Aurora",
                "Riiffs", "Maison Asrar", "Rue Broca", "Fragrance One", "Ahmed Al Maghribi"]
ORIG_HOUSES = sorted(set(BRAND) | {"Creed", "Dior", "Chanel", "Kilian", "Tom Ford", "YSL", "Xerjoff",
                                   "Parfums de Marly", "Initio", "Amouage", "Nishane", "JPG"},
                     key=len, reverse=True)


def sc_pairs():
    out = []
    for d in json.load(open(SC, encoding="utf-8")):
        ch, cn = split_house(d.get("name", ""), CLONE_HOUSES)
        oh, on = split_house(d.get("inspo", ""), [h.title() if h.islower() else h for h in ORIG_HOUSES])
        out.append({"src": "scentclones", "o_brand": oh, "o_name": on or d.get("inspo", ""),
                    "c_house": ch, "c_name": cn, "match": d.get("match")})
    return out


MIN_SIM = 0.8  # name similarity needed to accept a dataset match; every match is still checked by hand
SAME_HOUSE = {"lataffa": "lattafa", "luciannolattafa": "lattafa", "lattafaperfumes": "lattafa",
              "fragrancewolrd": "fragranceworld", "faparis": "fragranceworld", "frenchavenue": "fragranceworld",
              "haramain": "alharamain", "alharamainperfumes": "alharamain", "khadlajperfumes": "khadlaj"}


def copy_key(p):
    h = norm(p["c_house"])
    return SAME_HOUSE.get(h, h), norm(p["c_name"])


def main():
    pairs = gsheet_pairs() + sc_pairs()
    groups = {}
    for p in pairs:
        o, o_sim = find(p["o_brand"], p["o_name"]) if p["o_brand"] else (None, 0)
        if not o or o_sim < MIN_SIM or o["votes"] < 1000:
            continue
        c, c_sim = find(p["c_house"], p["c_name"]) if p["c_house"] else (None, 0)
        g = groups.setdefault(o["url"], {"o": o, "copies": {}})
        k = copy_key(p)
        e = g["copies"].setdefault(k, {"name": p["c_house"] + " " + p["c_name"], "lists": set(), "c": None})
        e["lists"].add(p["src"])
        if c and c_sim >= MIN_SIM:
            e["c"] = c
    with open("clone_candidates.txt", "w", encoding="utf-8") as f:
        for g in sorted(groups.values(), key=lambda g: -g["o"]["score"]):
            o = g["o"]
            f.write(f"{o['score']:.2f} {o['votes']} {o['gender']} {o['url']}\n")
            for e in g["copies"].values():
                c = e["c"]
                seen = f"{c['url']} {c['score']:.2f} {c['votes']}" if c else "-"
                f.write(f"    [{'both lists' if len(e['lists']) > 1 else next(iter(e['lists']))}] {e['name']} | {seen}\n")
    both = sum(len(e["lists"]) > 1 for g in groups.values() for e in g["copies"].values())
    print(len(pairs), "listed pairs;", len(groups), "originals with 1,000+ votes;", both, "copies named by both lists")


if __name__ == "__main__":
    main()
