"""Draft private paragraphs using only skills backed by profile evidence."""
import json
import re
from pathlib import Path

try:
    from .match_offers import load_profile, normalize
    from .ollama_client import generate
except ImportError:
    from match_offers import load_profile, normalize
    from ollama_client import generate

SOURCE = Path("data/offers/matches_all_local.json")
OUTPUT = Path("output/cv_drafts")


def main():
    profile = load_profile()
    offers = json.loads(SOURCE.read_text(encoding="utf-8"))["offers"]
    candidates = [o for o in offers if o["coverage"] >= 0.3 and o["matched"]][:3]
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for offer in candidates:
        evidence = {s: profile[normalize(s)]["evidence"] for s in offer["matched"]}
        prompt = ("Rédige en français un paragraphe d'accroche de 3 à 4 phrases pour cette candidature. "
                  "Utilise uniquement les preuves fournies ; n'invente aucune expérience. "
                  f"Offre : {offer['title']} chez {offer.get('company') or 'cette entreprise'}. "
                  f"Missions : {offer.get('responsibilities', [])}. Preuves : {json.dumps(evidence, ensure_ascii=False)}")
        draft = generate(prompt)
        safe_id = re.sub(r"[^\w-]", "_", offer["id"])
        (OUTPUT / f"offer_{safe_id}.txt").write_text(draft + "\n", encoding="utf-8")
    print(f"{len(candidates)} brouillons à relire dans {OUTPUT}")


if __name__ == "__main__":
    main()
