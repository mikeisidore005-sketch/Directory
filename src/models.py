from dataclasses import dataclass, field
from typing import Optional, List, Dict


@dataclass
class ReviewSnippet:
	text: str
	rating: Optional[float] = None
	author_name: Optional[str] = None


@dataclass
class CompanyRecord:
	place_id: str
	company: str
	phone: Optional[str] = None
	email: Optional[str] = None
	address: Optional[str] = None
	website: Optional[str] = None
	services: Optional[str] = None
	hours: Optional[str] = None
	facebook: Optional[str] = None
	rating: Optional[float] = None
	user_ratings_total: Optional[int] = None
	positive_review: Optional[ReviewSnippet] = None
	negative_review: Optional[ReviewSnippet] = None
	city: Optional[str] = None
	keywords: List[str] = field(default_factory=list)
	directories: Dict[str, str] = field(default_factory=dict)
	notes: Optional[str] = None