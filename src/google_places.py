import time
import requests
from typing import Dict, Iterable, List, Optional, Tuple
from ratelimit import limits, sleep_and_retry
import backoff

from .config import GOOGLE_MAPS_API_KEY
from .models import CompanyRecord, ReviewSnippet

PLACES_TEXTSEARCH_URL = "https://maps.googleapis.com/maps/api/place/textsearch/json"
PLACES_DETAILS_URL = "https://maps.googleapis.com/maps/api/place/details/json"

# Respectful basic rate limit
@sleep_and_retry
@limits(calls=8, period=1)
def _get(url: str, params: Dict) -> requests.Response:
	return requests.get(url, params=params, timeout=20)


def _backoff_hdlr(details):
	return


@backoff.on_exception(backoff.expo, (requests.RequestException,), max_time=60)
def _safe_get(url: str, params: Dict) -> Dict:
	resp = _get(url, params)
	resp.raise_for_status()
	return resp.json()


def text_search_places(query: str) -> Iterable[Dict]:
	params = {
		"query": query,
		"key": GOOGLE_MAPS_API_KEY,
	}
	while True:
		data = _safe_get(PLACES_TEXTSEARCH_URL, params)
		for result in data.get("results", []):
			yield result
		next_token = data.get("next_page_token")
		if not next_token:
			break
		time.sleep(2)
		params["pagetoken"] = next_token


def fetch_place_details(place_id: str) -> Optional[Dict]:
	fields = [
		"place_id",
		"name",
		"formatted_phone_number",
		"formatted_address",
		"website",
		"opening_hours/weekday_text",
		"rating",
		"user_ratings_total",
		"reviews",
	]
	params = {
		"place_id": place_id,
		"key": GOOGLE_MAPS_API_KEY,
		"fields": ",".join(fields),
	}
	data = _safe_get(PLACES_DETAILS_URL, params)
	if data.get("status") == "OK":
		return data.get("result")
	return None


def select_reviews(reviews: List[Dict]) -> Tuple[Optional[ReviewSnippet], Optional[ReviewSnippet]]:
	positive = None
	negative = None
	for rev in reviews or []:
		try:
			r = float(rev.get("rating", 0))
		except Exception:
			r = 0
		snippet = ReviewSnippet(
			text=(rev.get("text") or "").strip(),
			rating=r,
			author_name=rev.get("author_name"),
		)
		if r >= 4 and not positive and snippet.text:
			positive = snippet
		if r <= 2 and not negative and snippet.text:
			negative = snippet
		if positive and negative:
			break
	return positive, negative


def map_result_to_company(result: Dict, city: str, keyword: str) -> CompanyRecord:
	place_id = result["place_id"]
	name = result.get("name", "").strip()
	address = result.get("formatted_address")
	rating = result.get("rating")
	user_ratings_total = result.get("user_ratings_total")
	company = CompanyRecord(
		place_id=place_id,
		company=name,
		address=address,
		rating=rating,
		user_ratings_total=user_ratings_total,
		city=city,
		keywords=[keyword],
	)
	return company


def enrich_with_details(company: CompanyRecord) -> CompanyRecord:
	details = fetch_place_details(company.place_id)
	if not details:
		return company
	company.phone = details.get("formatted_phone_number") or company.phone
	company.website = details.get("website") or company.website
	if details.get("opening_hours", {}).get("weekday_text"):
		company.hours = "; ".join(details["opening_hours"]["weekday_text"])[:1000]
	company.rating = details.get("rating") or company.rating
	company.user_ratings_total = details.get("user_ratings_total") or company.user_ratings_total
	pos, neg = select_reviews(details.get("reviews") or [])
	company.positive_review = pos
	company.negative_review = neg
	return company


def search_city_with_keywords(city: str, keywords: List[str]) -> List[CompanyRecord]:
	records_by_place: Dict[str, CompanyRecord] = {}
	for kw in keywords:
		query = f"{kw} {city} Sweden"
		for result in text_search_places(query):
			# Skip if not in Sweden or not relevant; rely on city keyword and category
			place_id = result.get("place_id")
			if not place_id:
				continue
			if place_id not in records_by_place:
				records_by_place[place_id] = map_result_to_company(result, city, kw)
			else:
				records_by_place[place_id].keywords.append(kw)
	# Enrich with details
	final_records: List[CompanyRecord] = []
	for rec in records_by_place.values():
		final_records.append(enrich_with_details(rec))
	return final_records