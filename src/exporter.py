from typing import List
import csv
from .models import CompanyRecord


def export_csv(records: List[CompanyRecord], path: str) -> None:
	fieldnames = [
		"Company",
		"Phone",
		"Email",
		"Address",
		"Website",
		"Services",
		"Hours",
		"Facebook",
		"PositiveReview",
		"PositiveRating",
		"NegativeReview",
		"NegativeRating",
		"Rating",
		"UserRatingsTotal",
		"City",
		"Keywords",
		"Notes",
	]
	with open(path, "w", newline="", encoding="utf-8") as f:
		writer = csv.DictWriter(f, fieldnames=fieldnames)
		writer.writeheader()
		for r in records:
			writer.writerow({
				"Company": r.company,
				"Phone": r.phone or "",
				"Email": r.email or "",
				"Address": r.address or "",
				"Website": r.website or "",
				"Services": r.services or "",
				"Hours": r.hours or "",
				"Facebook": r.facebook or "",
				"PositiveReview": (r.positive_review.text if r.positive_review else ""),
				"PositiveRating": (r.positive_review.rating if r.positive_review and r.positive_review.rating is not None else ""),
				"NegativeReview": (r.negative_review.text if r.negative_review else ""),
				"NegativeRating": (r.negative_review.rating if r.negative_review and r.negative_review.rating is not None else ""),
				"Rating": r.rating if r.rating is not None else "",
				"UserRatingsTotal": r.user_ratings_total if r.user_ratings_total is not None else "",
				"City": r.city or "",
				"Keywords": ", ".join(sorted(set(r.keywords))) if r.keywords else "",
				"Notes": r.notes or "",
			})