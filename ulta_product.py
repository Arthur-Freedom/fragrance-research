"""For each Ulta product URL, find the largest size and its list price.

Usage: ulta_product.py <urls file> [out file, default ulta_prices.json]
"""
import json
import re
import subprocess
import sys
import time

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36")
DELAY_S = 2
ASSUMED_MARKETPLACE_ML = 100  # standard bottle for Afnan/Lattafa/Armaf/French Avenue
# Bottles are sold in nominal ml; the oz label is a rounded conversion.
NOMINAL_ML = {"1": 30, "1.0": 30, "1.6": 50, "1.7": 50, "2": 60, "2.0": 60, "2.5": 75,
              "2.7": 80, "3": 90, "3.0": 90, "3.3": 100, "3.4": 100, "3.38": 100,
              "4": 120, "4.2": 125, "5": 150, "5.0": 150, "6.7": 200, "6.8": 200, "10": 300}


def fetch(url):
    out = subprocess.run(["curl", "-s", "-L", "--max-time", "30", "-A", UA, url],
                         capture_output=True, text=True, encoding="utf-8", errors="replace")
    return out.stdout


def to_ml(size):
    m = re.search(r"([\d.]+)\s*(oz|ml)", size or "", re.I)
    if not m:
        return None
    num, unit = m.group(1), m.group(2).lower()
    if unit == "ml":
        return float(num)
    return float(NOMINAL_ML.get(num, round(float(num) * 29.5735)))


def variants(page):
    for m in re.finditer(r'<script type="application/ld\+json"[^>]*>(.*?)</script>', page, re.S):
        try:
            data = json.loads(m.group(1))
        except ValueError:
            continue
        if isinstance(data, dict) and data.get("@type") == "ProductGroup":
            return [(v.get("size"), v.get("sku"), v.get("url")) for v in data.get("hasVariant", [])]
    return []


def selected_price(page):
    m = re.search(r'"variantLabel":(null|"[^"]*"),"productId":"[^"]*","productListPrice":"\$([\d,.]+)",'
                  r'"productSalePrice":(null|"\$[\d,.]+")', page)
    if not m:
        return None
    sale = None if m.group(3) == "null" else float(m.group(3).strip('"$').replace(",", ""))
    size = None if m.group(1) == "null" else m.group(1).strip('"')
    marketplace = '"productType":"3P"' in page
    return {"size": size, "list": float(m.group(2).replace(",", "")), "sale": sale,
            "marketplace": marketplace}


def largest(url):
    page = fetch(url)
    vs = [(s, sku, u) for s, sku, u in variants(page) if to_ml(s)]
    if vs:
        size, sku, vurl = max(vs, key=lambda v: to_ml(v[0]))
        if sku and f"sku={sku}" not in url:
            time.sleep(DELAY_S)
            page = fetch(vurl or re.sub(r"sku=\d+", f"sku={sku}", url))
    p = selected_price(page)
    if not p:
        return {"url": url, "error": "no price found"}
    if p["size"] is None:  # single-size products: use the page's one stated size, if unique
        found = set(re.findall(r"(?i)\b(\d+(?:\.\d+)?)\s*(?:fl\.?\s*)?oz\b", page))
        if len(found) == 1:
            p["size"] = found.pop() + " oz"
    ml = to_ml(p["size"])
    assumed = False
    if ml is None and p["marketplace"]:
        ml, assumed = ASSUMED_MARKETPLACE_ML, True  # marketplace pages carry no size
    price = p["sale"] or p["list"]
    return {"url": url, "size": p["size"], "ml": ml, "ml_assumed": assumed,
            "list": p["list"], "sale": p["sale"],
            "usd_per_100ml": round(price / ml * 100, 2) if ml else None}


def main(urls_file, out_file="ulta_prices.json"):
    urls = [l.strip() for l in open(urls_file, encoding="utf-8") if l.strip()]
    out = []
    for i, u in enumerate(urls, 1):
        try:
            row = largest(u)
        except Exception as e:  # record and keep going; one page must not stop the run
            row = {"url": u, "error": repr(e)}
        out.append(row)
        json.dump(out, open(out_file, "w", encoding="utf-8"), indent=1)
        print(i, len(urls), row.get("size"), row.get("list"), row.get("sale"),
              row.get("usd_per_100ml"), row.get("error", ""), u, flush=True)
        time.sleep(DELAY_S)


if __name__ == "__main__":
    main(*sys.argv[1:3])
