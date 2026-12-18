"""Parse Ulta brand-page product tiles into ulta_tiles.json."""
import glob, html, json, re
tiles = {}
for f in glob.glob("ulta/*.html"):
    t = open(f, encoding="utf-8", errors="replace").read()
    parts = t.split('data-test="products-list-item"')[1:]
    for seg in parts:
        seg = seg[:12000]
        href = re.search(r'href="(https://www\.ulta\.com/p/[^"]+)"', seg)
        brand = re.search(r'ProductCardBody--brandName"><p[^>]*>([^<]+)<', seg)
        title = re.search(r'ProductCardBody--title"><p[^>]*>([^<]+)<', seg)
        prices = re.findall(r'\$\d[\d,]*\.\d\d', seg)
        sizes = re.search(r'>(\d+) sizes<', seg)
        if not (href and title):
            continue
        url = html.unescape(href.group(1))
        tiles[url.split("?")[0]] = {
            "url": url, "brand": html.unescape(brand.group(1)) if brand else "",
            "title": html.unescape(title.group(1)), "prices": prices[:4],
            "n_sizes": int(sizes.group(1)) if sizes else 1, "file": f}
json.dump(list(tiles.values()), open("ulta_tiles.json", "w", encoding="utf-8"), indent=1)
print(len(tiles), "products")
