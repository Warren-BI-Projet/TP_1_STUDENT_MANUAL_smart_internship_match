"""Collect a small set of internship offers for personal, local use."""
import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID

import requests

API = "https://www.screeningpass.ai/api/v1/agent/jobs/"
OUTPUT = Path("data/offers/merged_offers.json")


def collect(query, city, limit):
    params = {"contract_type": "internship", "countries": "FR", "limit": limit}
    if query:
        params["query"] = query
    if city:
        params["cities"] = city
    response = requests.get(API, params=params, timeout=(10, 30))
    response.raise_for_status()
    data = response.json()
    if not isinstance(data.get("jobs"), list):
        raise ValueError("Réponse Screeningpass invalide : liste d'offres absente.")
    offers = []
    for summary in data["jobs"][:limit]:
        job_id = str(UUID(str(summary["id"])))
        detail_response = requests.get(f"{API}{job_id}/", timeout=(10, 30))
        detail_response.raise_for_status()
        job = detail_response.json()
        if not isinstance(job, dict):
            raise ValueError(f"Détail invalide pour l'offre {job_id}.")
        description = job.get("description") or job.get("description_summary") or summary.get("description_summary") or ""
        if not isinstance(description, str):
            raise ValueError(f"Description invalide pour l'offre {job_id}.")
        offers.append({
            "id": f"screeningpass_{job_id}", "source": "screeningpass",
            "title": job.get("title") or summary.get("title") or "Intitulé non précisé",
            "company": job.get("company") or summary.get("company"),
            "location": job.get("location") or summary.get("location"),
            "description": description,
            "url": job.get("url") or summary.get("url"),
            "date_posted": job.get("published_at") or summary.get("published_at"),
            "publishable": False,
        })
    return {"source": "screeningpass", "fetched_at": datetime.now(timezone.utc).isoformat(),
            "search_params": params, "offers": offers}


def main():
    parser = argparse.ArgumentParser(description="Rechercher des stages en France avec Screeningpass.")
    parser.add_argument("--query", default="informatique", help="Mots-clés (défaut : informatique).")
    parser.add_argument("--city", default="", help="Ville facultative, par exemple Paris.")
    parser.add_argument("--limit", type=int, default=5, choices=range(1, 51), metavar="1-50",
                        help="Nombre maximum d'offres (défaut : 5).")
    args = parser.parse_args()
    try:
        result = collect(args.query, args.city, args.limit)
    except (requests.RequestException, ValueError, KeyError) as error:
        parser.exit(1, f"Impossible de récupérer les offres Screeningpass : {error}\n")
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(result['offers'])} offre(s) enregistrée(s) localement dans {OUTPUT}")


if __name__ == "__main__":
    main()
