"""Fetch Fragrantica perfume pages and record rating, votes, gender label, year, accords."""
import json
import re
import subprocess
import sys
import time

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
BASE = "https://www.fragrantica.com"
DELAY_S = 1.5

EXTRA = [  # well-known sweet/spicy masculine benchmarks not linked from the page
    "/perfume/Viktor-Rolf/Spicebomb-Extreme-30499.html",
    "/perfume/Yves-Saint-Laurent/La-Nuit-de-L-Homme-5521.html",
    "/perfume/Dior/Dior-Homme-Intense-2011-13016.html",
    "/perfume/Parfums-de-Marly/Herod-16939.html",
    "/perfume/Parfums-de-Marly/Layton-39314.html",
    "/perfume/Parfums-de-Marly/Pegasus-16940.html",
    "/perfume/Giorgio-Armani/Emporio-Armani-Stronger-With-You-Absolutely-62666.html",
    "/perfume/Azzaro/Wanted-by-Night-48853.html",
    "/perfume/Guerlain/L-Homme-Ideal-Eau-de-Parfum-39495.html",
    "/perfume/Jean-Paul-Gaultier/Ultra-Male-30947.html",
]


def fetch(path):
    out = subprocess.run(
        ["curl", "-s", "-L", "--max-time", "30", "-A", UA,
         "-H", "Accept-Language: en-US,en;q=0.9", "-w", "\n__HTTP__%{http_code}",
         BASE + path],
        capture_output=True)
    text = out.stdout.decode("utf-8", errors="replace")  # decode the raw bytes as UTF-8
    body, _, code = text.rpartition("\n__HTTP__")
    return code.strip(), body


def parse(path, code, t):
    row = {"path": path, "http": code}
    m = re.search(r"<title>(.*?)</title>", t, re.S)
    row["title"] = re.sub(r"\s+", " ", m.group(1)).strip() if m else None
    title = row["title"] or ""
    row["gender"] = ("unisex" if "for women and men" in title else
                     "men" if "for men" in title else
                     "women" if "for women" in title else "?")
    y = re.search(r"(\d{4})\s*$", title)
    row["year"] = int(y.group(1)) if y else None
    r = re.search(r'itemprop="ratingValue"[^>]*>([\d.]+)<', t)
    c = re.search(r'itemprop="ratingCount" content="(\d+)"', t)
    row["rating"] = float(r.group(1)) if r else None
    row["votes"] = int(c.group(1)) if c else None
    j = t.find("main accords")
    seg = t[j:j + 6000] if j >= 0 else ""
    row["accords"] = re.findall(r'<span class="truncate">([^<]+)</span>', seg)[:5]
    return row


def main(links_file, out_file):
    paths = [l.strip() for l in open(links_file, encoding="utf-8") if l.strip()]
    paths += [p for p in EXTRA if p not in paths]
    rows = []
    for i, p in enumerate(paths, 1):
        try:
            code, body = fetch(p)
            row = parse(p, code, body)
        except Exception as e:  # record and continue; one bad page shouldn't stop the run
            row = {"path": p, "error": repr(e)}
        rows.append(row)
        print(f"{i}/{len(paths)} {row.get('http')} {row.get('rating')} "
              f"{row.get('votes')} {row.get('gender')} {p}", flush=True)
        json.dump(rows, open(out_file, "w", encoding="utf-8"), indent=1)
        time.sleep(DELAY_S)
    bad = [r for r in rows if r.get("rating") is None]
    print(f"done: {len(rows)} pages, {len(bad)} without a rating", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
