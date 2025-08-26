# Directory
Website directory for local business all built by ai (Test)
Specifically for test 
product spcs

## Västmanland VVS Scraper

This tool uses the Google Places API to collect VVS (plumbing) companies across Västmanland, Sweden cities, enriches data from company websites (email, Facebook, services), and exports to CSV including one positive and one negative review snippet when available.

### Setup

1. Python 3.10+
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Configure your API key:

- Copy `.env.example` to `.env` and set `GOOGLE_MAPS_API_KEY`, or export it in your shell.

### Run

```bash
python3 -m src.scrape_vvs --out vvs_vastmanland.csv
```

Optional flags:

- `--cities`: Comma-separated city list (default: Västmanland cities)
- `--keywords`: Comma-separated keywords (default includes: VVS, Rörmokare, Rör, VVS-service, VVS firma, VVS installation)
- `--limit-per-city`: Limit number of companies per city (0 = no cap)

### Output CSV Columns

- Company, Phone, Email, Address, Website, Services, Hours, Facebook, PositiveReview, NegativeReview, Rating, UserRatingsTotal, City, Keywords, Notes

Notes column contains quick links to Ratsit, Hitta and Eniro search results for each company.

### Scope

- Only Västmanland Sweden areas by default (Västerås, Köping, Arboga, Sala, Fagersta, Hallstahammar, Surahammar, Norberg, Skinnskatteberg, Kungsör).
- Respects basic rate limits and uses backoff on transient errors.

### Disclaimer

- Directory sites (Ratsit.se, Hitta.se, Eniro.se) may restrict scraping; this tool only links to search result pages for manual review and does not scrape their data.
- Google Places API usage is billed by Google; ensure your key has access and quotas.
