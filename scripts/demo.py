"""Build an isolated dashboard with clearly fictional data, without network access."""
import json
import shutil
from pathlib import Path

from match_offers import build_output, score_offer

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "output" / "demo"


def main():
    profile = {
        "python": {"skill": "Python", "level": 4, "evidence": "Projet fictif"},
        "sql": {"skill": "SQL", "level": 3, "evidence": "Cours fictif"},
    }
    samples = [
        {"id": "demo_1", "title": "Stage développement Python (exemple)",
         "company": "Entreprise fictive Alpha", "location": "Paris",
         "required_skills": ["Python", "SQL", "Git"]},
        {"id": "demo_2", "title": "Stage analyse de données (exemple)",
         "company": "Entreprise fictive Beta", "location": "Lyon",
         "required_skills": ["Python", "Power BI"]},
        {"id": "demo_3", "title": "Stage informatique (exemple)",
         "company": "Entreprise fictive Gamma", "location": "À distance",
         "required_skills": []},
    ]
    offers = [{**offer, "source": "demo", **score_offer(profile, offer["required_skills"])}
              for offer in samples]
    offers.sort(key=lambda offer: offer["score"], reverse=True)
    data = {**build_output(offers, profile), "is_demo": True}

    (DESTINATION / "data").mkdir(parents=True, exist_ok=True)
    for name in ("app.js", "style.css"):
        shutil.copyfile(ROOT / "docs" / name, DESTINATION / name)
    html = (ROOT / "docs" / "index.html").read_text(encoding="utf-8")
    html = html.replace("<head>", '<head>\n  <meta name="app-mode" content="demo">', 1)
    (DESTINATION / "index.html").write_text(html, encoding="utf-8")
    (DESTINATION / "data" / "matches.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Démonstration créée dans output/demo. Lancez :")
    print("python -m http.server 8001 --directory output/demo")
    print("Puis ouvrez http://localhost:8001")


if __name__ == "__main__":
    main()
