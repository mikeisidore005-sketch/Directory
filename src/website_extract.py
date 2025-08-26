import re
from typing import Optional, Tuple
import requests
from bs4 import BeautifulSoup

EMAIL_REGEX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

HEADERS = {
	"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome Safari",
}


def fetch_html(url: str) -> Optional[str]:
	try:
		resp = requests.get(url, headers=HEADERS, timeout=20)
		if resp.status_code == 200 and "text/html" in resp.headers.get("Content-Type", ""):
			return resp.text
	except Exception:
		return None
	return None


def extract_email_and_facebook(html: str) -> Tuple[Optional[str], Optional[str]]:
	if not html:
		return None, None
	soup = BeautifulSoup(html, "html.parser")
	email = None
	facebook = None
	# Try mailto links first
	for a in soup.find_all("a", href=True):
		href = a["href"]
		if href.startswith("mailto:") and not email:
			email_candidate = href.split(":", 1)[1]
			if EMAIL_REGEX.search(email_candidate):
				email = EMAIL_REGEX.search(email_candidate).group(0)
		if "facebook.com" in href and not facebook:
			facebook = href
	if not email:
		m = EMAIL_REGEX.search(soup.get_text(" "))
		if m:
			email = m.group(0)
	return email, facebook


def guess_services(html: str) -> Optional[str]:
	if not html:
		return None
	text = BeautifulSoup(html, "html.parser").get_text(" ")
	keywords = [
		"VVS",
		"rörmokare",
		"rörservice",
		"avlopp",
		"värmepump",
		"installation",
		"jour",
		"service",
		"reparation",
	]
	found = [k for k in keywords if k.lower() in text.lower()]
	if found:
		return ", ".join(sorted(set(found)))[:200]
	return None