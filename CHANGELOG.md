# Changelog

## 0.10.0 — 2026-12-22

- Add 736 newly priced perfumes and improve 59 previous per-100-ml prices. The in-stock sample now covers 1,905 fragrances.
- Show 33 indexed Shopee prices and seller links separately from verified listings, with filters for budget, scent profile, rating date, votes and gender.
- Include Riiffs Perfumes in the UAE brand filter. Refresh the top-2,000 price reports.

## 0.9.0 — 2026-12-21

- Exclude seven additional novelty scents by ID after reviewing the rating, longevity and sillage votes. Check the catalogue, history and price lists at build time.
- Add 1,229 seller offers and reach 1,169 perfumes with eligible prices. Keep uncertain stock condition out of price rankings.

## 0.8.2 — 2026-12-21

- Remove the requested fragrance from the catalogue, all historical snapshots and price comparisons. Keep the exclusion on refresh.

## 0.8.1 — 2026-12-21

- Open Indonesia prices with men and unisex, 4.45+, 200+ votes and a Rp1 million limit. Reset restores the same filters.

## 0.8.0 — 2026-12-21

- Add five dated score and vote snapshots, per-perfume history and change filters.
- Add quick vote minimums, fit both chart axes and let clicked bubbles keep their links open.
- Add 467 Indonesian offers, reaching 721 perfumes with eligible stock, and publish four top-2,000 price checks.

## 0.7.0 — 2026-12-21

- Merge 140,228 September 2026 Fragrantica records with dated updates and four older IDs.
- Correct Cocktail Intense, label score sources and exact vote counts, and add UAE house, release year and minimum vote filters.
- Expand Indonesian stock coverage to 570 perfumes. Keep unrated items out of score plots.


## 0.6.0 — 2026-12-21

- Completely rebuild the interface as a compact explorer with one large chart and one paginated results table.
- Draw one canvas bubble for each of all 24,088 catalogue records; separate score/vote exploration from IDR price comparison, with focus and fullscreen controls.
- Bulk-read 737 candidate product pages from three Indonesian retailers: 731 structured offers, 390 unambiguous matches. Combined coverage is 406 offers and 326 distinct in-stock priced perfumes.
- Preserve source names, sizes, stock, URLs and dates; reject ambiguous flankers and incompatible genders/concentrations.
- Add an adjustable bottle-life calculator: 100 ml at 2 sprays/day and an assumed 10 sprays/ml gives approximately 500 days.
- Retain all original research, source datasets and the 541-row clone workbook behind concise disclosures.


## 0.5.0 — 2026-12-21

- Add men/unisex/women filters, multi-accord any/all/two matching, and a higher-rated Elixir preset.
- Preserve and browse the 24,063-perfume 2024 catalogue with newer observations merged by ID, explicit rating dates and unknown IDR prices.
- Preserve and search all 541 original rows / 1,019 dupe entries from the community workbook, separate from verified comparisons.
- Filter charts and recommendations consistently; paginate large discovery lists.
- Fix stuck tooltips with pointer exit, outside click, Escape, scroll and a touch close button.
- Add a perfume-bottle favicon.


## 0.4.0 — 2026-12-21

- Put the adjustable score/price chart first, shade the matching region, and allow arbitrary score thresholds.
- Add fragrance accords, direct Fragrantica links and Shopee links to comparisons and cards.
- Prepare GitHub Pages build and deployment workflow.


## 0.3.1 — 2026-12-21

- Show saved Fragrantica men/women/unisex classifications on buying cards, shortlist rows and evidence, and include them in downloadable data.


## 0.3.0 — 2026-12-21

- Indonesia prices: 22 documented offers for 16 fragrances, with stock and evidence distinctions.
- Budget and score filters, a separate dupe route, exact bottle sizes and normalized IDR prices.
- Standalone private Site with an archive of the earlier US-price research.
- Headless desktop and phone checks for filtering, blocked/indexed listing exclusions and overflow.


## 0.2.1

- Save the user-reported Bali price, clarify US price comparisons, and preserve documentary comment themes and evidence limits in RESEARCH_NOTES.md.

## 0.2.0 — 2026-12-18

- Cheap copies of the top fragrances: 22 clones each named by two public clone lists, or one list and
  reviewers, checked by hand, with both scores, US prices per 100 ml, and review links.
- Copy brands compared: typical score, share scoring 4+, typical Ulta price per 100 ml, and what each copies.
- The main list's new "Copy of" column names the original a clone imitates (11 of the 136 fragrances).
- `make_docs.py` takes `<dataset>=<url>` pairs and writes only the datasets named.
- `harness/shoot3.js` tests the copies section; `harness/shoot2.js` scrolls the histogram into view before hovering.

## 0.1.0 — 2026-12-18

- Fragrantica scores for 136 well-rated fragrances read live, matched by hand to 47 Ulta products with
  the largest bottle's price per 100 ml; best-value picks (nothing cheaper and better rated).
- Where 9PM Elixir ranks among 24,063 perfumes (Sept 2024 dataset), by all/men's and 1,000+ votes;
  score bands and the lowest-rated perfumes with 500+ votes.
- A live random sample of Fragrantica perfume numbers, stopped after 11 when the site began refusing reads.
- The ingredients two shops list for 9PM Elixir, with a plain safety note on each.
- Score-vs-price chart sizes each circle by its vote count; every fragrance links to a Shopee search.
- Test page (`build_harness.py`) and headless screenshots (`harness/shoot*.js`).
