# fragrance-research

The scripts and data behind the dashboard **"9PM Elixir: where it ranks, and what beats it for the price"**
(a private Claude artifact: https://claude.ai/artifact/Pw2LEc9t8kU6kGZ1QibrZ2).

The dashboard answers four questions about Afnan 9PM Elixir (Fragrantica score 4.22, 18 Dec 2026):

1. **Where does it rank?** Against all 24,063 Fragrantica perfumes with 26+ votes (Sept 2024 dataset): above 82.8%.
2. **What scores higher for the same money?** 136 well-rated fragrances re-checked live, 47 with a price.
3. **Is it safe?** The ingredient lists two shops publish, with a plain safety note per ingredient.
4. **How low do scores go?** Score bands, and the lowest-rated perfumes with 500+ votes.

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
| **Dashboard data** | `build_dataset.py` | `results.json`, `live2.json`, `mapping.txt`, `ulta_*.json` | `fragrances.json` |
| Score spread | `build_bins.py <csv> score_bins.json` | Kaggle `fra_cleaned.csv` (not committed) | `score_bins.json` |
| Lowest rated | `build_low.py <csv> low_examples.json` | same | `low_examples.json` |
| Live random sample | `sampler.py <n> sample.json <delay>`, then `build_sample.py sample.json random_sample.json` | Fragrantica | `random_sample.json` |
| Ingredients | `build_ingredients.py ingredients.json` | lists typed in from Ulta and Beauty Booth | `ingredients.json` |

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
```

`build_harness.py` wraps the page in a stand-in for the dashboard runtime (`harness/harness.html`, with
every dataset inlined). `harness.html?fail=<dataset>` makes that dataset fail to load. The stand-in also
records, in `window.__faults`, any write outside a drawing. The shoot scripts render at 1100 and 400 px
in headless Chromium, print what the page shows, and save PNGs to `harness/`. **Look at the PNGs.**

### Publish

1. Upload the changed data files to the artifact (Claude's `upload_asset`); note each `/_blob/<id>`.
2. `MSYS_NO_PATHCONV=1 python -X utf8 -I make_docs.py <bins url> <low url> <sample url>` writes the store
   documents into `page/`. **In Git Bash, keep `MSYS_NO_PATHCONV=1`**: without it, `/_blob/...` turns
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
