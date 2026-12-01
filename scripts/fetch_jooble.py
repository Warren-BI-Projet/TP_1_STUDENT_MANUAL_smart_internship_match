"""Search the French Jooble API and prepare offers for the local pipeline."""
import hashlib
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from urllib.parse import quote, urlsplit

import requests

API = "https://fr.jooble.org/api/"
INTERNSHIP = re.compile(r"\b(stage|stagiaire|internship|intern)\b", re.IGNORECASE)
APPRENTICESHIP = re.compile(r"\b(alternance|apprentissage|apprenti(?:e)?)\b", re.IGNORECASE)


class TextExtractor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.parts = []

    def handle_data(self, data):
        self.parts.append(data)


def plain_text(value):
    parser = TextExtractor()
    parser.feed(str(value or ""))
    return " ".join(" ".join(parser.parts).split())


def collect(api_key, query="stage informatique", location="France", limit=5):
    key = api_key.strip()
    if not key:
        raise ValueError("Clé Jooble manquante.")
    if not 1 <= limit <= 50:
        raise ValueError("La limite doit être comprise entre 1 et 50.")
    # Jooble's API puts the key in the URL: never print its URL or request errors.
    try:
        response = requests.post(API + quote(key, safe=""), json={
            "keywords": query, "location": location, "page": "1", "ResultOnPage": 50,
        }, timeout=(10, 30))
    except requests.RequestException:
        raise RuntimeError("Connexion à Jooble impossible ; vérifiez votre réseau.") from None
    if not response.ok:
        raise RuntimeError(f"Jooble a répondu HTTP {response.status_code}. Vérifiez la clé française et le quota.")
    try:
        data = response.json()
    except ValueError:
        raise RuntimeError("Réponse Jooble illisible.") from None
    if not isinstance(data, dict) or not isinstance(data.get("jobs"), list):
        raise RuntimeError("Réponse Jooble invalide : liste d'offres absente.")
    offers, seen = [], set()
    for job in data["jobs"]:
        if not isinstance(job, dict):
            continue
        title, kind = plain_text(job.get("title")), plain_text(job.get("type"))
        if not INTERNSHIP.search(f"{title} {kind}") or APPRENTICESHIP.search(f"{title} {kind}"):
            continue
        link = str(job.get("link") or "").strip()
        if key in link or urlsplit(link).scheme not in ("http", "https"):
            link = ""
        identity = str(job.get("id") or hashlib.sha256(f"{title}|{link}".encode()).hexdigest()[:20])
        if identity in seen:
            continue
        seen.add(identity)
        offers.append({"id": "jooble_" + identity, "source": "jooble", "title": title,
                       "company": plain_text(job.get("company")), "location": plain_text(job.get("location")),
                       "description": plain_text(job.get("snippet")), "description_is_excerpt": True,
                       "url": link, "date_posted": job.get("updated"), "publishable": True})
        if len(offers) >= limit:
            break
    return {"source": "jooble", "fetched_at": datetime.now(timezone.utc).isoformat(),
            "search_params": {"keywords": query, "location": location, "limit": limit}, "offers": offers}
