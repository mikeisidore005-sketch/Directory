import urllib.parse


def build_directory_urls(company: str, city: str) -> dict:
	q = urllib.parse.quote_plus(f"{company} {city}")
	return {
		"ratsit": f"https://www.ratsit.se/fritextsok/resultat/{q}",
		"hitta": f"https://www.hitta.se/sök?vad={q}",
		"eniro": f"https://www.eniro.se/sök?what={q}",
	}