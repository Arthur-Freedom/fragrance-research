Live GitHub Pages dashboard: https://arthur-freedom.github.io/fragrance-research/

# Bali fragrance finder

The GitHub Pages link above is the current dashboard. The earlier private Sites publication is an older version.

## Explorer 0.10.0

The dashboard opens on Indonesia prices with men and unisex fragrances, a minimum rating of 4.45 and at least 200 votes. Both the bottle and the price per 100 ml must fit Rp1 million. Reset restores these filters in the current tab. All perfumes shares the score, vote and gender filters and ignores prices.

Choose **Rating date** to switch the plot, results and vote minimum to any of five snapshots. The default is each perfume's latest saved pair. Release year, name, profile and IDR offers remain attached to the perfume. An older snapshot includes only perfumes rated in that file. The arrow compares with the most recent later rating for the same ID. Open **History** on a result for every available score and vote count. Changes use rounded cumulative ratings. These comparisons cannot reveal individual votes, explain a trend or establish manipulation.

| Archive or reading | Rated IDs displayed | Source |
| --- | ---: | --- |
| Sep 2024 | 24,063 | [Fragrantica.com Fragrance Dataset](https://www.kaggle.com/datasets/olgagmiufana1/fragrantica-com-fragrance-dataset), 26+ votes |
| Oct 2025 | 2,794 | [Wilson Anthony W, v4](https://www.kaggle.com/datasets/wilsonanthony/fragrantica-perfumes/versions/4), partial |
| Jun 2026 | 114,647 | [LeDecanteur, v1](https://www.kaggle.com/datasets/ledecanteur/fragrantica-perfumes/versions/1) |
| Sep 2026 | 121,224 | [LeDecanteur, v3](https://www.kaggle.com/datasets/ledecanteur/fragrantica-perfumes/versions/3) |
| Dec 2026 | 228 | Saved pages (18 Dec) plus one reader observation (21 Dec) |

Archive dates are release months. The exact capture day for each exported record is unknown. There are 114,478 IDs with at least two observations. The 2025 release has no stated licence in the Kaggle metadata. Only aggregate numerical facts by ID are retained here. The seven source workbooks, comments and usernames are excluded. Rows without a score and three conflicting IDs are omitted from that archive. June and September pairs are kept independently, including the 228 IDs updated in December. The dashboard archive uses the same noncommercial share-alike terms described below for the adapted data.

To rebuild the history, install openpyxl, place the original Kaggle downloads for Wilson v4, LeDecanteur v1 and v3 at `raw/oct.zip`, `raw/june.zip` and `raw/db.zip`, then run `python -X utf8 -I build_rating_history.py`. The output `rating_history.json.gz` maps archive month to Fragrantica ID to [score, votes]. It is fetched separately so that a failed history request leaves the latest catalogue available. Data snapshots are committed for offline builds.

### Catalogue review

To screen for novelty scents that could distort a shopping shortlist, we checked the 675 entries with a latest score of at least 4.45 and at least 100 votes after the original SpongeBob exclusion. The wider review includes some perfumes below the dashboard's 200-vote default. The September 2026 [LeDecanteur export](https://www.kaggle.com/datasets/ledecanteur/fragrantica-perfumes) supplies the distribution of ratings, longevity and sillage (how far the scent carries). One perfume on the shortlist, Zara Tonka Temptation, had only 86 votes in that archive. Its higher December reading was used in the shortlist.

We looked for an unusually large share of maximum responses in all three polls, using 80% in each as a review threshold, with at least 30 responses per poll. The three denominators differ. This is a subjective screen. Scores alone cannot establish that anyone voted as a joke or that a product is fake. Only the specific IDs in `catalog_exclusions.json` are excluded when the catalogue is regenerated. No brand or children's category is blocked.

| Additional entries omitted | Highest responses for rating, longevity, sillage | Context |
| --- | --- | --- |
| Gary, Patrick, Mr. Krabs, Squidward | 82–91%, 82–86%, 81–83% | [NYLON on Gary](https://www.nylon.com/life/spongebob-gary-perfume-gourmand-nostalgic-scents) and [collectors on the series](https://www.reddit.com/r/fragranceswap/comments/1pexzgv/wtb_spongebob_cologne_34oz_bottle/) |
| Air-Val Spiderman | 91%, 89%, 85% | [Collector discussion](https://www.reddit.com/r/fragranceclones/comments/1izdvds/) |
| Dora and Boots | 92%, 94%, 95% | [Fragrance review on the exaggerated performance jokes](https://fragranxe.com/fragrance/dora-and-boots-by-dora-the-explorer). There is also [genuine praise](https://shopping.yahoo.com/beauty/fragrance/articles/hear-favorite-skin-scent-dora-142000726.html) for the scent. |
| MSCHF Smells Like WD-40 | 91%, 89%, 88% | [Highsnobiety on the meme behind the release](https://www.highsnobiety.com/p/mschf-wd-40-cologne-fragrance/) |

[Louis Vuitton Pur Ambre](https://eu.louisvuitton.com/eng-e1/products/pur-ambre-nvprod5190154v/LP0371) also met the statistical threshold. It was retained because we found insufficient evidence that it was a fragrance meme. All unexcluded score and vote pairs are unchanged.

### Price coverage

The December 21–22 scan added 1,209 matched retailer listings, of which 1,073 were marked in stock. That covers 736 previously unpriced fragrances and lowers the best recorded per-100-ml price for 59 others. We compared 1,791 new bottle records from [C&F](https://cnfstore.com/), [Rumah Parfum](https://rumahparfum.com/) and [Tuesbelle Scent](https://www.tuesbellescent.com/) and reviewed missed matches from older sources. We used product offers in IDR at C&F, the selling price with a positive stock count at Rumah Parfum, and in-stock new bottles with consistent size and price across eligible listings at Tuesbelle. The scan excluded samples, damaged items, testers and ambiguous volumes. Seller claims can change. Fawwaz reported all 362 products out of stock, so we left it out.

Run `python -I price_extension.py` to reproduce `additional_offers.json` from the saved observations in `price_listings.json`, earlier retailers, the existing matcher and reviewed URL decisions in `price_review.json`. The dashboard keeps 33 indexed Shopee bottle prices in `shopee_references.json` separate. Open **Shopee prices to verify** above the results to see matches for the active filters, ordered by price per 100 ml. The index was read December 21 and some listings were cached months earlier. Voucher prices are flagged. The site blocked a direct stock check. These references can overlap checked listings and never enter the price chart, shortlist or coverage counts.

The previous pass checked 1,842 additional Indonesian seller records with a stated size and price, from [Zervinco](https://www.zervinco.com/), [BEYOUTEE](https://beyoutee.id/shop/), [Asba Jaya Berkah](https://asbajayaberkah.com/) and [Butiqque](https://www.butiqque.com/). We also rechecked unmatched records from earlier passes. This produced 1,229 additional offers, including 706 eligible in-stock listings, for 448 newly priced perfumes and 20 lower best prices for previously priced perfumes. [Butiqque's terms](https://www.butiqque.com/blogs/12) describe possible older and display inventory. Its prices appear only for reference, outside the shortlist and price rankings. The stock labels are seller claims on 21 December 2026. They do not establish current availability or authenticity.

Run `python -X utf8 -I retail_match.py` to regenerate `batch_offers.json` from the tracked seller observations in `retail_batch.json`, the two earlier retailer files and URL decisions in `batch_review.json`. The matcher skips existing offers and uses brand, fragrance, concentration and marketed gender to resolve variants. Some seller titles are incomplete or use the same name for multiple editions. Confirm the product and condition on the seller's page. No unmatched item is assigned a price.

The earlier pass compared 2,880 seller records including 963 from Gallery Parfum, Parfum Asli, Multi Parfum and Love by Winni. These are public product structured data and WooCommerce product listings checked on 21 Dec 2026. `match_local.py` uses only the dated retail facts in `local_retailers.json` and `expanded_retailers.json`, the previous URL assignments and explicitly reviewed name matches from `reviewed_matches.json`. It excludes ambiguous editions, sets, decants and missing or atypical sizes. Automated matching may still confuse variants. Only positive IDR prices with a checked size and eligible in-stock status qualify. Confirm the variant and stock on the seller page before ordering.

`price_coverage.csv` shows all 2,000 rows for each of four lists, including missing prices. Each list is sorted by latest saved score descending, then votes descending and numeric Fragrantica ID ascending. An unmatched entry has no eligible match in the sampled stores. A store elsewhere may carry it. We did not independently search every bottle across the web. These are seller prices in Indonesia. Shopee searches and unverified offers stay out of the rankings.

| Minimum votes | Eligible price among top 2,000 |
| ---: | ---: |
| 0 | 1 |
| 100 | 122 |
| 500 | 235 |
| 1,000 | 288 |

8,791 perfumes have 5.00 in the saved data. The first 2,000 by raw score have just 2–40 votes apiece. High vote thresholds change the selection dramatically. The lists overlap.

To update the existing seller comparison, run `python match_local.py`, `python retail_match.py`, `python price_extension.py`, `python price_coverage.py`, `python build_indonesia.py`, `python price_coverage.py`, then `npm run build` to copy the updated CSV. The standalone site builds directly from tracked files without importing external archives.

### Full catalogue


The main page uses 140,224 records. 121,228 have votes and can be plotted. Clear the score field with minimum votes set to zero to browse unrated perfumes. The table and chart show the observation source and date. The UAE collection is a curated house filter covering originals and dupes. Its 2025–26 subset uses release years.

### Data and attribution

[LeDecanteur, Fragrantica Perfumes](https://www.kaggle.com/datasets/ledecanteur/fragrantica-perfumes) · September 2026 release · [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). The adapted catalogue and derived rating data are distributed under the same licence. Fields were selected, scores rounded to two decimals, top five accords retained and records merged by numeric ID. This project is independent of Fragrantica.

Place the September 20 release zip in raw/db.zip, then run python refresh_catalog.py to regenerate catalog.json.gz. Its 140,228 IDs include 228 updated observations. 227 use December 18 saved page data and Cocktail Intense uses the reader-reported December 21 score and vote count (4.38, 674). The September export had 4.38 from 632 votes. Eight individually excluded IDs are omitted from the dashboard, comparison history and ranking lists. Four additional historical IDs remain dated September 2024. The archive retains original snapshots. In the previous 2024 file, 206 perfumes with scores of at least 4.50 subsequently fell below that cutoff.

### Indonesian prices

The December 21–22 snapshot combines indonesia_offers.json, bulk_offers.json, expanded_offers.json, local_offers.json, batch_offers.json, additional_offers.json and shopee_references.json. The additional 1,917 structured seller observations in expanded_retailers.json include previously checked pages and unmatched listings. Run python match_expanded.py to rebuild the extra price matches. The original bulk_prices.py covers the first three stores only. The saved expanded observations include Bakul Parfum, Golden Gift, Qammaris, Puri Parfum and FRAG. C&F was added in the December 21–22 scan. Matching is automated by normalized brand and product name, marketed gender and size. Check the seller link for the precise variant. Prices and availability are saved observations and can change.

3,769 observations across 2,431 IDs give 1,905 distinct perfumes with at least one eligible in-stock seller listing, including 26 without votes. The explorer uses the lowest per-100-ml offer for each perfume and checks the bottle price against the same limit. Shopee search links do not establish a price. Shipping is excluded. Unmatched perfumes retain unknown prices.

### Other retained tools and data

The collapsed bottle-life calculator uses `bottle_ml × sprays_per_ml ÷ sprays_per_day`. Its default 10 sprays/ml is an explicit assumption, not a universal atomizer specification. At 100 ml and two sprays daily the result is about 500 days / 16.4 months. All three inputs can be changed.

`clone_sheet_catalog.json` preserves all **541 original-fragrance rows / 1,019 dupe entries** from the user-linked Excel workbook, downloaded read-only with the specified Google service account. It is searched separately from reviewed clone pairs; the sheet provides no ratings, accords or local prices. No original's rating is assigned to its dupe.

The original dashboard is still at `research.html`, built from unchanged `page/index.html` and its original datasets, including the ingredients, distribution, reviewed clone pairs and US prices. US prices are not converted into Indonesian offers. The current page links the original Claude artifact and source workbook.

`import_catalog.py <csv> <xlsx>` rebuilds the historical and workbook factual snapshots (openpyxl is needed only for that import). The historical source is `PullenN9163/scentiq/datasets/raw/fragrantica_fra_perfumes.zip`. Raw downloads and service-account credentials are not committed.

### Build and check

`npm ci`, then `npm run build` and `npm run check:indonesia`. The headless check serves `dist/` locally, checks 121,228 plotted ratings, pinned chart links, two-axis focus, dated score comparisons, vote presets, filters, price limits, date labels, pagination, fullscreen, tooltip dismissal, the calculator, workbook lookup and historical-load failure. It saves desktop/phone PNGs under `harness/`; inspect them. Use `PLAYWRIGHT_BROWSERS_PATH` and optionally `PLAYWRIGHT_MODULE` for a non-default local browser/module location. GitHub Pages rebuilds and deploys on pushes to `main`. The old ChatGPT Site is not updated.

## Indonesia comparison

`indonesia_offers.json` records the seller, exact size, stock status, price, link and evidence level. `python -X utf8 -I build_indonesia.py` generates `indonesia_prices.json` and the standalone `dist/` site from `page/indonesia.html`. Ratings are dated Fragrantica observations from multiple archives and saved pages, and prices were checked 21 December 2026. Neither is a live feed.

Only page/collector evidence with an in-stock claim enters rankings; indexed Shopee offers, preorders and unknown stock remain visible as evidence. Shipping to Bali is excluded. Seller authenticity claims do not independently authenticate bottles. Similarity percentages and unsupported original-price savings are not invented.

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
