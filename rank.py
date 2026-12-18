"""Rank scraped Fragrantica pages: men's, rated above the baseline, enough votes."""
import json
import re
import sys

BASELINE_RATING = 4.22
MIN_VOTES = 1000


def accords_of(html_file):
    t = open(html_file, encoding="utf-8", errors="replace").read()
    j = t.find("main accords")
    return re.findall(r'<span class="truncate">([^<]+)</span>', t[j:j + 6000])[:5]


def name_of(row):
    title = row.get("title") or row["path"]
    return re.split(r" (?:perfume|cologne) - ", title)[0]


def main(results_file, base_html):
    base = accords_of(base_html)
    print("9PM Elixir accords:", base)
    rows = json.load(open(results_file, encoding="utf-8"))
    ok = [r for r in rows if r.get("rating") is not None]
    print(f"pages {len(rows)}, rated {len(ok)}, failed {len(rows) - len(ok)}")
    for g in ("men", "unisex"):
        hits = [r for r in ok if r["gender"] == g and r["rating"] > BASELINE_RATING
                and r["votes"] >= MIN_VOTES]
        hits.sort(key=lambda r: (-r["rating"], -r["votes"]))
        print(f"\n== {g}: {len(hits)} above {BASELINE_RATING} with >= {MIN_VOTES} votes ==")
        for r in hits:
            shared = [a for a in r["accords"] if a in base]
            print(f"{r['rating']:.2f} {r['votes']:>6} {len(shared)}/5 {name_of(r)}"
                  f" | {', '.join(r['accords'])} | {r['path']}")
    thin = [r for r in ok if r["gender"] == "men" and r["rating"] > BASELINE_RATING
            and r["votes"] < MIN_VOTES]
    print(f"\n== men, above {BASELINE_RATING} but < {MIN_VOTES} votes: {len(thin)} ==")
    for r in sorted(thin, key=lambda r: -r["rating"]):
        print(f"{r['rating']:.2f} {r['votes']:>6} {name_of(r)}")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
