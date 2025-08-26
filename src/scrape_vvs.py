import argparse
import os
from typing import List

from .config import GOOGLE_MAPS_API_KEY
from .regions import VASTMANLAND_CITIES
from .google_places import search_city_with_keywords
from .website_extract import fetch_html, extract_email_and_facebook, guess_services
from .directories import build_directory_urls
from .exporter import export_csv

DEFAULT_KEYWORDS = [
	"VVS",
	"Rörmokare",
	"Rör",
	"VVS-service",
	"VVS firma",
	"VVS installation",
]


def run(cities: List[str], keywords: List[str], out_path: str, limit_per_city: int) -> None:
	if not GOOGLE_MAPS_API_KEY:
		raise SystemExit("GOOGLE_MAPS_API_KEY is not set. Put it in .env or your environment.")
	all_records = []
	for city in cities:
		records = search_city_with_keywords(city, keywords)
		if limit_per_city:
			records = records[:limit_per_city]
		for rec in records:
			if rec.website:
				html = fetch_html(rec.website)
				email, fb = extract_email_and_facebook(html or "")
				rec.email = rec.email or email
				rec.facebook = rec.facebook or fb
				rec.services = rec.services or guess_services(html or "")
			dirs = build_directory_urls(rec.company, city)
			rec.directories = dirs
			rec.notes = ", ".join([f"ratsit: {dirs['ratsit']}", f"hitta: {dirs['hitta']}", f"eniro: {dirs['eniro']}"])[:1000]
			all_records.append(rec)
	export_csv(all_records, out_path)
	print(f"Exported {len(all_records)} companies to {out_path}")


def main():
	parser = argparse.ArgumentParser(description="Scrape VVS companies in Västmanland using Google Places API")
	parser.add_argument("--out", default="vvs_vastmanland.csv", help="Output CSV path")
	parser.add_argument("--cities", default=",".join(VASTMANLAND_CITIES), help="Comma-separated list of cities")
	parser.add_argument("--keywords", default=",".join(DEFAULT_KEYWORDS), help="Comma-separated search keywords")
	parser.add_argument("--limit-per-city", type=int, default=0, help="Optional cap of results per city (0 = no cap)")
	args = parser.parse_args()
	cities = [c.strip() for c in args.cities.split(",") if c.strip()]
	keywords = [k.strip() for k in args.keywords.split(",") if k.strip()]
	run(cities, keywords, args.out, args.limit_per_city)


if __name__ == "__main__":
	main()