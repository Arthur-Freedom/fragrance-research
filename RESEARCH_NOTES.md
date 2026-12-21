# Research notes and corrections

## Prices: Bali versus the US

The user reports Afnan 9PM Elixir 100 ml at approximately Rp400,000-500,000 in Bali. This is a user-reported local price range, not an independently checked shop quote or wholesale price.

The dashboard records USD50 from an Ulta US marketplace listing, with a 100 ml bottle size assumed because the listing did not specify it. It is a US retail reference only. It should not be presented as the price in Bali, a Shopee price, or the manufacturer's wholesale cost. Local prices can change the value ranking substantially; current comparisons cannot establish Indonesia's best value.

## Product identity

The original Afnan 9pm is commonly compared with Jean Paul Gaultier Ultra Male. 9PM Elixir is a separate fragrance. Do not transfer that clone claim to Elixir: its copy_of field is deliberately empty.

## Scope and evidence limits

The September 2024 dataset contains 24,063 perfumes with at least 26 votes. It is not a complete current census. Comparing Elixir's later 4.22 score with it is an approximate historical benchmark. The selected 136-perfume list cannot establish the absolute highest score across today's entire site.

Brand scores are medians of eligible products in the historical dataset, not proof of overall quality or cloning accuracy. Small samples and prices from one US retailer limit the comparisons.

Retail price minus estimated liquid cost is not net profit. Exact wholesale prices, manufacturing costs and clone-house profit margins were not established. Earlier percentage breakdowns were rough secondary estimates and must not be treated as verified accounts.

Retail ingredient lists differ and concentrations are unknown. They cannot certify a particular bottle's safety, absence of long-term effects or compliance. Fragrances can cause nasal irritation as well as skin reactions. Stop a fragrance that provokes symptoms; do not deliberately re-expose to diagnose an allergy. Breathing difficulty or throat swelling needs urgent medical attention.

## Four videos and comment themes

- Scent From Heaven, Al Jazeera: https://www.youtube.com/watch?v=jv69pYSm2oo . Only four comments were retrieved; too few to infer audience consensus. Brief praise and discussion of Ajmal's history.
- BBC child-labour investigation: https://www.youtube.com/watch?v=3295wEpmajo . 400 comments retrieved from about 2,645 reported. Prominent themes: low adult wages, anger at brands, concern about retaliation against families, and disagreement over whether boycotts help. Commenters' claimed bottle-cost figures were not independently verified.
- The Perfumed Perspective dupe essay: https://www.youtube.com/watch?v=UcMW8Ar6Yfs . 310 comments retrieved from about 711 reported. Themes: affordable discovery, discontinued scents, shared perfumers, disagreement about drydown similarity, and praise for the presenter. These are viewer opinions, not controlled scent comparisons.
- BBC Perfume episode 1: https://www.youtube.com/watch?v=annRzLYrRwM . 400 comments retrieved from about 1,015 reported. Themes: criticism of the Tommy Hilfiger marketing process, appreciation of Guerlain, nostalgia and reformulation complaints.

Comments were requested in top order and include replies. This is a selected sample, not a representative survey. Raw comment downloads and the entire chat transcript are not in this repository.

## What is backed up

The repository contains the dashboard HTML, structured datasets, source links, collection/build scripts, README, changelog and these notes. The hosted Claude page is a separate service; its editable service state is not a standalone website deployment here. Raw third-party pages, the full source CSV and local screenshot outputs are excluded; README documents their provenance.


## Full catalogue browser (0.5.0)

The GitHub Pages dashboard now keeps the full September 2024 factual catalogue (24,063 entries), with newer observations replacing matching numeric Fragrantica IDs. The union is 24,088 distinct perfumes, not a complete current Fragrantica census. Names from historical slugs may differ from official capitalization. Rating dates appear beside individual scores. Gender, scent-accord and score filters apply to all discovery candidates; only 13 checked in-stock local prices can be plotted or confirm a budget match. Unknown prices are not zero and do not qualify as affordable recommendations.

The user-linked workbook is an Excel file in Drive, read-only via the specified service account. Its 541 original-fragrance rows and 1,019 dupe entries are preserved in clone_sheet_catalog.json and searched separately from reviewed pairs. No original's score is copied onto an unverified dupe. Main accords indicate scent-family overlap; matching two of five is not a measured similarity percentage. The Elixir preset uses the saved 4.22 reference and explicitly sets 4.23+, men + unisex, and at least two of its five accords.

Raw source files and the service-account key remain excluded from Git. The historical factual snapshot, workbook factual listing, import script, browser code and tests are committed. GitHub Pages is the current deployment; the older ChatGPT Site is not updated.


## Rebuilt explorer and bulk prices (0.6.0)

The current page has separate full-catalogue and Indonesian-price charts. Full-catalogue default: exactly 24,088 canvas bubbles; gender/scents/search narrow points, while score thresholds highlight qualifying ones. The price graph has 326 eligible perfumes, expanded from 13 through a 737-page public catalogue read. Original research datasets and the complete workbook listing are retained. No claim is made that all 24,000 perfumes have an obtainable current Indonesian price.

Automatic price matches require compatible marketed gender and ordered variant names. A regression check specifically distinguishes Invictus EDT from Invictus Parfum, avoiding the marketing-prefix phrase “Original Parfum” being treated as a flanker name. Unmatched structured offers remain in retailer_catalogs.json for audit, without assigning a guessed fragrance ID. Scores can be old and have few votes; both facts stay visible.

The 100 ml bottle estimate is 500 days at two sprays daily only under the explicit assumption of ten sprays per ml, with no wastage. The calculator exposes all inputs.
