Live GitHub Pages dashboard: https://arthur-freedom.github.io/fragrance-research/

# Bali fragrance finder

The GitHub Pages link above is the current dashboard. The earlier private Sites publication is an older version.

## Browse and filter — 0.5.0

The main browser merges `historical_catalog.json` (24,063 perfumes, September 2024, 26+ votes) with the newer researched shortlist by numeric Fragrantica ID. Newer observations win. This preserves the historical data without pretending every score is current. Gender and exact scent-accord filters apply to discovery results, priced recommendations and chart points. Select any/all/at-least-two accords. The Elixir preset chooses its five saved accords, requires at least two, selects men + unisex, and sets a score above its saved 4.22. This is scent-family overlap, not a measured similarity percentage.

Only checked local prices enter the budget chart. The full catalogue also lists unknown-price candidates explicitly, separately counted from budget-confirmed matches. Select “Checked Indonesian prices only” for a strict budget shortlist. Results render in batches of 40; all matching data remains available. Rating dates appear per row. The preserved 2024 data is not a complete present-day census.

`clone_sheet_catalog.json` preserves all 541 original-fragrance rows / 1,019 dupe entries from the linked Excel workbook, downloaded read-only through the requested Google service account. The expandable spreadsheet browser searches original, house and dupe text. These community claims supply no ratings, accord data or local prices and are not automatically treated as verified clone pairs.

The historical source is `PullenN9163/scentiq/datasets/raw/fragrantica_fra_perfumes.zip`; the factual snapshot retains names, brands, gender, ratings, vote counts, main accords and original URLs. No review prose is reproduced. The source workbook is linked in the downloaded snapshot metadata. `import_catalog.py <csv> <xlsx>` rebuilds both snapshot files (requires openpyxl for the workbook). Raw downloads and service-account credentials are not committed.

Tooltips support pointer travel to links, close on pointer exit, outside click, scroll or Escape, and have a close button on touch devices. The page uses `favicon.svg` for a perfume-bottle tab icon.

## Indonesia comparison

`indonesia_offers.json` records the seller, exact size, stock status, price, link and evidence level. `python -X utf8 -I build_indonesia.py` generates `indonesia_prices.json` and the standalone `dist/` site from `page/indonesia.html`. Ratings are saved Fragrantica observations from 18 December 2026; prices were checked 21 December 2026. Neither is a live feed.

The default target is 4.50+ with both bottle cost and normalized cost capped at Rp1 million. A separate dupe view pauses the score threshold explicitly. Only page/collector evidence with an in-stock claim enters rankings; indexed Shopee offers, preorders and unknown stock remain visible as evidence. Shipping to Bali is excluded. Seller authenticity claims do not independently authenticate bottles. Similarity percentages and unsupported original-price savings are not invented.

Install dependencies with `npm ci`, build with `npm run build`, then run `npm run check:indonesia` in headless Chromium. Set `PLAYWRIGHT_BROWSERS_PATH` if browsers are stored outside the default location. Inspect the generated screenshots. Sites uses `.openai/hosting.json` and packages generated `dist/`. The GitHub repository preserves source and data; rebuild the site from them.

The old Claude artifact cannot be edited with the currently available connector. Its research is preserved as `dist/research.html`, clearly marked as archived US-dollar comparisons.

---

# fragrance-research

The scripts and data behind the dashboard **"9PM Elixir: where it ranks, and what beats it for the price"**
(a private Claude artifact: https://claude.ai/artifact/Pw2LEc9t8kU6kGZ1QibrZ2).

The dashboard answers five questions about Afnan 9PM Elixir (Fragrantica score 4.22, 18 Dec 2026):

1. **Where does it rank?** Against all 24,063 Fragrantica perfumes with 26+ votes (Sept 2024 dataset): above 82.8%.
2. **What scores higher for the same money?** 136 well-rated fragrances re-checked live, 47 with a price.
3. **Is it safe?** The ingredient lists two shops publish, with a plain safety note per ingredient.
4. **How low do scores go?** Score bands, and the lowest-rated perfumes with 500+ votes.
5. **Which cheap brands copy the best fragrances?** 22 hand-checked clone pairs and 8 clone houses compared;
   the main list's "Copy of" column names the original a clone imitates.

## The pipeline

Run everything from this folder with `python -X utf8 -I <script>` (`-I` keeps downloaded files from
shadowing modules; `-X utf8` because `-I` ignores `PYTHONIOENCODING`, and names like Hermès print as `�`).

| Step | Script | Reads | Writes |
|---|---|---|---|
| Read Fragrantica pages | `scrape.py links.txt results.json` | `links.txt` (pages linked from 9PM Elixir's page, plus benchmarks) | `results.json` |
| Retry rate-limited pages | `retry.py`, `live2.py cand.txt` | `cand.txt` (top-rated candidates from the 2024 dataset) | `results.json`, `live2.json` |
| Ulta products | `ulta_tiles.py` | `ulta/*.html` (Ulta brand pages, not committed) | `ulta_tiles.json` |
| Ulta prices | `ulta_product.py price_urls.txt` | `price_urls.txt` | `ulta_prices.json` |
| Match and review | `match.py`, `rank.py` | the above | `match_review.txt` (checked by hand into `mapping.txt`) |
| **Dashboard data** | `build_dataset.py` | `results.json`, `live2.json`, `mapping.txt`, `ulta_*.json`, `clone_pairs.txt` | `fragrances.json` |
| Score spread | `build_bins.py <csv> score_bins.json` | Kaggle `fra_cleaned.csv` (not committed) | `score_bins.json` |
| Lowest rated | `build_low.py <csv> low_examples.json` | same | `low_examples.json` |
| Live random sample | `sampler.py <n> sample.json <delay>`, then `build_sample.py sample.json random_sample.json` | Fragrantica | `random_sample.json` |
| Ingredients | `build_ingredients.py ingredients.json` | lists typed in from Ulta and Beauty Booth | `ingredients.json` |
| Clone list 1 | download the shared Google Sheet as CSV (`/export?format=csv`) | | `raw/clones/gsheet.csv` |
| Clone list 2 | `decode_scentclones.py raw/clones/scentclones.html raw/clones/scentclones.json` | ScentClones' Master Fragrance Clone Spreadsheet page (`scentclones.com/?p=2724`) | `raw/clones/scentclones.json` |
| Clone candidates | `find_clone_pairs.py <csv> raw/clones/gsheet.csv raw/clones/scentclones.json` | both lists + Kaggle csv | `clone_candidates.txt` (checked by hand into `clone_pairs.txt`) |
| Clone prices | `ulta_product.py clone_price_urls.txt clone_prices.json` | `clone_price_urls.txt` | `clone_prices.json` |
| **Copies data** | `build_clones.py <csv>` | `clone_pairs.txt`, live scores, Kaggle csv, `mapping.txt`, `ulta_*.json`, `clone_prices.json`, `ulta_tiles.json` | `clone_pairs.json`, `copy_brands.json` |

Each data file is `{rows, meta}`, and `meta` holds the code that made it, so the dashboard's
Sources panel shows how every number was produced.

**Not committed:** other sites' pages (Fragrantica, Ulta, shops) and the Kaggle dataset.
The dataset is "fragrantica-com-fragrance-dataset" (`fra_cleaned.csv`, `;`-separated, decimal comma,
cp1252), mirrored at GitHub `PullenN9163/scentiq` → `datasets/raw/fragrantica_fra_perfumes.zip`.
Unzip it into `dataset/fra/`.

## The dashboard page

`page/index.html` is the dashboard's page. It follows the Claude "Data" dashboard rules: it opens with
`<meta name="dash-one-writer">`, everything the data decides is drawn inside `data-draw` elements by
`dash.draw`, and every number carries a `data-source` mark.

### Test it before publishing

```
npm install
python -X utf8 -I build_harness.py
node harness/shoot.js
node harness/shoot2.js
node harness/shoot3.js
```

`build_harness.py` wraps the page in a stand-in for the dashboard runtime (`harness/harness.html`, with
every dataset inlined). `harness.html?fail=<dataset>` makes that dataset fail to load. The stand-in also
records, in `window.__faults`, any write outside a drawing. The shoot scripts render at 1100 and 400 px
in headless Chromium, print what the page shows, and save PNGs to `harness/`. **Look at the PNGs.**

### Publish

1. Upload the changed data files to the artifact (Claude's `upload_asset`); note each `/_blob/<id>`.
2. `MSYS_NO_PATHCONV=1 python -X utf8 -I make_docs.py <dataset>=<url> ...` (e.g. `clone_pairs=/_blob/<id>`)
   writes the store documents into `page/`, only for the datasets you name. **In Git Bash, keep `MSYS_NO_PATHCONV=1`**: without it, `/_blob/...` turns
   into `C:/Program Files/Git/_blob/...`.
3. Read the live `files/index.html` first: someone may have edited the page with the pencil since.
4. Write the documents with `db_write_files`, passing `ifVersion`.

## Traps

- **Fragrantica limits automated reading.** About 95 pages at 1.5 s apart gives HTTP 429, and the limit
  remembers. After roughly 250–300 pages in a day it answered **403 on every page**, a block on the home
  connection. Budget about 250 pages a day, and treat 403 as blocked, never as "no perfume".
  `sampler.py` stops on it.
- **Shopee and Tokopedia can't be read by script.** Shopee's search API answers `error 90309999`, and both
  search pages are empty shells filled in by JavaScript. Prices stay US$ from Ulta, labelled as a
  guide, with a Shopee search link per fragrance.
- **Ulta marketplace listings** (Afnan, Lattafa, French Avenue) state no bottle size, so 100 ml is assumed.
- **Scores drift down as votes come in.** Afnan 9pm went from 4.50 (6,865 votes, 2024) to 4.32 (19,568, 2026).
- **Indonesia's BPOM registry is readable.** GET `cekbpom.pom.go.id/all-produk?query=X` for a cookie and the
  `csrf-token` meta, then POST `/produk-dt/all` (form: `draw`, `start`, `length`, `query`) with `X-CSRF-TOKEN`.
- **Fragrantica's "This perfume reminds me of" list** is drawn by JavaScript (`<similar-perfumes-new>`), so
  it isn't in the page a script reads. Clone pairs come from two public clone lists instead, plus reviews.
- **A copy counts** only when both clone lists name it, or one list and a reviewer do; every pair is checked
  by hand. The fuzzy matcher makes real mistakes (it paired Lattafa "Ramz Silver" with "Ra'ed Silver").
  ScentClones' "match %" is not used: it is an Amazon-affiliate site.
- **Reddit (302/403), FragranceNet ("not available in your region" from Indonesia) and Shopify `.json`
  endpoints (429)** can't be read by script. Niche prices stay a range in the Notes, not data.
- **`harness/shoot2.js` hovers the histogram only after scrolling it into view.** Before that fix the tooltip
  check printed `none` even on a working page, because an earlier screenshot had scrolled the chart away.

Research context, the Bali price correction and video comment summaries: see [RESEARCH_NOTES.md](RESEARCH_NOTES.md).
