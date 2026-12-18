"""Combine live Fragrantica rows, rank, and propose Ulta matches for review (match_review.txt)."""
import html
import json
import re

MIN_VOTES = 1000
BRAND_ALIASES = {"giorgio-armani": "armani", "paco-rabanne": "rabanne", "rabanne": "rabanne",
                 "viktor-rolf": "viktor&rolf", "dolce-gabbana": "dolce&gabbana",
                 "yves-saint-laurent": "yves saint laurent", "lattafa-perfumes": "lattafa",
                 "jean-paul-gaultier": "jean paul gaultier"}
STOP = {"eau", "de", "parfum", "toilette", "edp", "edt", "spray", "for", "men", "him", "pour",
        "homme", "the", "cologne", "fragrance", "s", "le", "la", "l", "extrait", "intense"}
KEEP_FORMS = ["parfum", "intense", "elixir", "absolu", "extreme", "eau de toilette",
              "eau de parfum", "le parfum", "edt", "edp"]


def name_of(row):
    t = html.unescape(row.get("title") or "")
    return re.split(r" (?:perfume|cologne) - ", t)[0]


def brand_slug(path):
    return path.split("/")[2].lower()


def tokens(s):
    return {w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP}


def load_live():
    rows = json.load(open("results.json", encoding="utf-8")) + json.load(open("live2.json", encoding="utf-8"))
    seen, out = set(), []
    for r in rows:
        key = r["path"].lower()
        if key in seen or r.get("rating") is None:
            continue
        seen.add(key)
        out.append(r)
    return out


def main():
    live = [r for r in load_live() if (r.get("votes") or 0) >= MIN_VOTES]
    live.sort(key=lambda r: -r["rating"])
    tiles = json.load(open("ulta_tiles.json", encoding="utf-8"))
    lines = []
    for r in live:
        if r["gender"] not in ("men", "unisex"):
            continue
        nm = name_of(r)
        b = brand_slug(r["path"])
        bname = BRAND_ALIASES.get(b, b.replace("-", " "))
        brand_tiles = [t for t in tiles if bname.split()[0] in t["brand"].lower().replace(" ", "")
                       or bname in t["brand"].lower()]
        want = tokens(nm) - tokens(bname)
        scored = sorted(((len(want & tokens(t["title"])) / max(1, len(want | tokens(t["title"]))), t)
                         for t in brand_tiles), key=lambda x: -x[0])[:3]
        lines.append(f"{r['rating']:.2f} {r['votes']:>6} {r['gender']:<6} {nm}  [{r['path']}]")
        for s, t in scored:
            if s > 0:
                lines.append(f"      {s:.2f} {t['title']} {t['prices']} {t['url']}")
    open("match_review.txt", "w", encoding="utf-8").write("\n".join(lines))
    print(len(live), "rated with enough votes;", sum(1 for r in live if r["gender"] == "men"), "men")


if __name__ == "__main__":
    main()
