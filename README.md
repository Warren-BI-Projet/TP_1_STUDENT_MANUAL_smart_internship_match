# Smart Internship Match

Projet de recherche de stage utilisant Screeningpass et Ollama. Le dépôt contient le pipeline, un score explicable, un tableau de bord et un suivi des candidatures conservé dans le navigateur.

## Essayer sans compte ni installation d'IA

Depuis la racine du projet, avec Python 3.10 ou plus :

```text
python scripts/demo.py
python -m http.server 8001 --directory output/demo
```

Ouvrir `http://localhost:8001`. Les offres, les entreprises et le profil sont fictifs ; aucun appel réseau ni compte n'est nécessaire pour préparer cette démonstration. Son suivi est distinct du suivi normal du navigateur. Les fichiers générés se trouvent dans `output/demo`, sans modifier les données réelles ou le tableau de bord de `docs`. Arrêter le serveur avec `Ctrl+C`.

## Préparer le projet

1. Installer Python 3.10+ et `pip install -r requirements.txt`.
2. Copier `data/profile/my_skills.example.csv` vers `data/profile/my_skills.csv`, puis saisir **vos** compétences réelles : `skill,level,evidence`. Niveau de 1 à 5, preuve concrète obligatoire pour qu'une compétence soit comptée comme acquise. Ce fichier est ignoré par Git.
3. Par défaut, l'analyse utilise Ollama Cloud. Créer une clé dans [Ollama](https://ollama.com/settings/keys), puis définir `OLLAMA_API_KEY` dans le terminal. Le modèle utilisé par défaut est `gpt-oss:120b` ; `OLLAMA_MODEL` permet d'en choisir un autre disponible dans le cloud. Les offres et, lors de la rédaction, les preuves du profil sont transmises à Ollama pour traitement. L'accès cloud peut être soumis à des quotas ou à facturation selon le compte.
   Pour utiliser à nouveau un modèle local, installer Ollama et `llama3.2`, puis définir `OLLAMA_MODE=local` dans l'environnement.
4. L'accès à la recherche et aux détails de [Screeningpass](https://www.screeningpass.ai/documentation/) ne nécessite pas de clé API. La collecte requiert une connexion Internet.

## Exécuter

Depuis la racine du projet :

```text
python scripts/fetch_screeningpass.py --query informatique --limit 5
python scripts/extract_offers.py
python scripts/match_offers.py
python scripts/draft_cv.py
python -m http.server 8000 --directory output/dashboard
```

Ouvrir `http://localhost:8000`. Ajouter par exemple `--city Paris` pour limiter la recherche à une ville ; `--limit` accepte de 1 à 50 offres (cinq par défaut). Le détail de chaque offre est récupéré avant son analyse par Ollama. Les résultats sont enregistrés dans `output/dashboard`, ignoré par Git. Ce serveur est local : il ne met pas encore le site en ligne. Relire chaque extraction et chaque brouillon avant utilisation. Un profil vide produit des scores nuls jusqu'à sa saisie.

Sur la page GitHub Pages, le champ « Charger mes résultats » permet d'ouvrir `output/dashboard/data/matches.json` dans le navigateur, sans envoyer ce fichier au serveur. Il faut le sélectionner à nouveau après un rechargement. GitHub Pages est un hébergement statique : la collecte et l'analyse ne se lancent pas sur le site et ce fichier ne s'actualise pas automatiquement.

L'ancien connecteur France Travail reste disponible via `python scripts/fetch_offers.py` puis `python scripts/merge_offer_sources.py`, sous réserve d'un accès à l'API. Celui-ci est actuellement restreint : [demande d'accès](https://francetravail.io/contact).

## Score de correspondance

Les noms des compétences sont comparés après normalisation Unicode, des espaces et de la casse. Les doublons dans une offre ne comptent qu'une fois. Une compétence est acquise uniquement si le profil contient une preuve non vide. `coverage` = nombre de compétences acquises / nombre de compétences requises distinctes. `score` = `coverage × (0,7 + 0,3 × niveau moyen / 5)`. Une offre sans compétence extraite reçoit un score nul ; ce score ne permet pas de juger sa pertinence et demande une lecture manuelle. Le score reste entre 0 et 1. Les différences de libellé sémantique (par exemple « PowerBI » et « Power BI ») nécessitent encore une revue humaine.

## Confidentialité et publication

Les offres Screeningpass, les brouillons, les résultats intermédiaires et le fichier de profil restent locaux. Le suivi du tableau de bord utilise `localStorage`, avec un bouton d'export JSON. Les offres France Travail marquées publiables peuvent être écrites dans `docs/data/matches.json`. **Attention : ce fichier contient alors les scores, les compétences correspondantes et leurs niveaux agrégés : ces informations sur le profil deviennent publiques s'il est publié.** Les preuves saisies dans le profil et les candidatures ne sont pas incluses. La page doit être servie par HTTP pour charger les données.

Le workflow hebdomadaire existant concerne uniquement France Travail : il nécessite les secrets `FRANCETRAVAIL_CLIENT_ID` et `FRANCETRAVAIL_CLIENT_SECRET` et commite le fichier brut `data/offers/raw_offers.json`, visible si le dépôt est public. Screeningpass s'exécute localement et ses offres ne sont pas incluses dans le tableau de bord GitHub Pages.

Pour vérifier les fonctions Python : `python -m unittest discover -s tests -v`.

## Suivi

Le bouton « Lancer le contrôle » signale les candidatures au statut « Envoyée » depuis plus de 10 jours. Lancer le contrôle à deux dates différentes pendant le projet et consigner les résultats dans le rapport. Aucun résultat réel n'est présumé ici.
