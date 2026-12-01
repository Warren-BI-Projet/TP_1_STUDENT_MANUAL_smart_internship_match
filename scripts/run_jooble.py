"""Run Jooble and Ollama locally; optionally publish reviewed results to Pages."""
import argparse
import getpass
import json
import os
import subprocess
import sys
from pathlib import Path

from fetch_jooble import collect
import extract_offers
import match_offers


def publish():
    # Do not include unrelated staged changes in the publication commit.
    branch = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True, check=True).stdout.strip()
    if branch != "main":
        raise RuntimeError("Publication arrêtée : placez-vous sur la branche main.")
    if subprocess.run(["git", "diff", "--cached", "--quiet"]).returncode != 0:
        raise RuntimeError("Publication arrêtée : des fichiers sont déjà dans l'index Git.")
    path = "docs/data/matches.json"
    subprocess.run(["git", "add", "--", path], check=True)
    if subprocess.run(["git", "diff", "--cached", "--quiet", "--", path]).returncode != 0:
        subprocess.run(["git", "commit", "-m", "Update Jooble internship matches", "--", path], check=True)
    subprocess.run(["git", "push", "origin", "main"], check=True)
    print("Envoi terminé. GitHub Pages actualisera le site après son déploiement.")


def main():
    parser = argparse.ArgumentParser(description="Collecter et analyser des stages Jooble avec Ollama local.")
    parser.add_argument("--query", default="stage informatique", help="Mots-clés recherchés.")
    parser.add_argument("--location", default="France", help="Ville ou région (défaut : France).")
    parser.add_argument("--limit", type=int, default=5, choices=range(1, 51), metavar="1-50")
    parser.add_argument("--publish", action="store_true", help="Publier les résultats et scores sur GitHub Pages.")
    args = parser.parse_args()
    key = os.getenv("JOOBLE_API_KEY") or getpass.getpass("Clé API Jooble France (saisie masquée) : ")
    try:
        result = collect(key, args.query, args.location, args.limit)
        if not result["offers"]:
            raise RuntimeError("Aucun stage identifié dans la première page. Essayez d'autres mots-clés ou un autre lieu.")
        if not Path("data/profile/my_skills.csv").is_file():
            raise RuntimeError("Profil absent : copiez data/profile/my_skills.example.csv vers my_skills.csv puis complétez-le.")
        print(f"{len(result['offers'])} stage(s) trouvé(s). Les descriptions Jooble sont des extraits.", flush=True)
        extract_offers.SOURCE.parent.mkdir(parents=True, exist_ok=True)
        extract_offers.SOURCE.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
        os.environ["OLLAMA_MODE"] = "local"
        extract_offers.main()
        match_offers.main(publish_jooble=args.publish)
        if args.publish:
            print("Publication des offres et des scores sur le site public.", flush=True)
            publish()
        else:
            print("Pour le site, importez output/dashboard/data/matches.json, ou relancez avec --publish.")
    except (RuntimeError, ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"Arrêt : {error}\n")


if __name__ == "__main__":
    main()
