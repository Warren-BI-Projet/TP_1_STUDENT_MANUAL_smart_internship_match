# Smart Internship Match

Projet de recherche de stage utilisant Jooble et Ollama. Le dépôt contient le pipeline, un score explicable, un tableau de bord et un suivi des candidatures conservé dans le navigateur.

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
3. Installer Ollama et le modèle `llama3.2` (`ollama pull llama3.2`), puis démarrer Ollama. Le lancement Jooble utilise ce modèle local par défaut. Pour en choisir un autre, définir `OLLAMA_MODEL`.
4. Obtenir une clé API pour la France auprès de [Jooble](https://fr.jooble.org/api/about). Les clés sont propres à chaque pays. Ne pas mettre la clé dans un fichier suivi par Git.

## Exécuter

Depuis la racine du projet :

```powershell
python scripts/run_jooble.py --limit 5
```

La clé Jooble est demandée sans écho et conservée uniquement pendant l'exécution ; il est aussi possible de définir `JOOBLE_API_KEY` dans le terminal. Ajouter `--location Paris` ou modifier la recherche avec `--query "stage data"`. La recherche utilise une seule page Jooble et conserve les titres ou types qui indiquent explicitement un stage ; relire les annonces, car Jooble ne fournit qu'un extrait de description. L'analyse locale peut ralentir la machine et prendre plusieurs minutes. Un profil vide produit des scores nuls jusqu'à sa saisie.

Le résultat est enregistré dans `output/dashboard/data/matches.json`. On peut le charger sur la page GitHub Pages avec « Charger mes résultats », ou ouvrir le tableau local avec `python -m http.server 8000 --directory output/dashboard` puis `http://localhost:8000`.

Pour publier les résultats directement sur GitHub Pages depuis votre machine, lancer plutôt :

```powershell
python scripts/run_jooble.py --limit 5 --publish
```

Cette commande calcule les résultats, écrit `docs/data/matches.json`, puis crée un commit et l'envoie sur `main`. Elle nécessite Git et un accès en écriture au dépôt. **Les offres, scores et compétences correspondantes deviendront publics** ; les preuves et le fichier de profil ne sont pas publiés. Utilisez l'option uniquement si les conditions applicables à votre clé Jooble autorisent l'affichage des offres. Vérifier les extraits et scores avant diffusion.

Le mode Ollama Cloud reste disponible pour les scripts d'extraction et de rédaction exécutés séparément : définir `OLLAMA_API_KEY`, et éventuellement `OLLAMA_MODEL` ; ces scripts utilisent le cloud par défaut. Les offres et, pour la rédaction, les preuves du profil sont alors transmises à Ollama. Les quotas ou frais dépendent du compte.

Sur la page GitHub Pages, le champ « Charger mes résultats » permet d'ouvrir `output/dashboard/data/matches.json` dans le navigateur, sans envoyer ce fichier au serveur. Il faut le sélectionner à nouveau après un rechargement. GitHub Pages est un hébergement statique : la collecte et l'analyse ne se lancent pas sur le site et ce fichier ne s'actualise pas automatiquement.

L'ancien connecteur France Travail reste disponible via `python scripts/fetch_offers.py` puis `python scripts/merge_offer_sources.py`, sous réserve d'un accès à l'API. Celui-ci est actuellement restreint : [demande d'accès](https://francetravail.io/contact).

## Score de correspondance

Les noms des compétences sont comparés après normalisation Unicode, des espaces et de la casse. Les doublons dans une offre ne comptent qu'une fois. Une compétence est acquise uniquement si le profil contient une preuve non vide. `coverage` = nombre de compétences acquises / nombre de compétences requises distinctes. `score` = `coverage × (0,7 + 0,3 × niveau moyen / 5)`. Une offre sans compétence extraite reçoit un score nul ; ce score ne permet pas de juger sa pertinence et demande une lecture manuelle. Le score reste entre 0 et 1. Les différences de libellé sémantique (par exemple « PowerBI » et « Power BI ») nécessitent encore une revue humaine.

## Confidentialité et publication

Les offres Screeningpass, les brouillons, les résultats intermédiaires et le fichier de profil restent locaux. Le suivi du tableau de bord utilise `localStorage`, avec un bouton d'export JSON. Les offres Jooble peuvent être publiées par l'option explicite `--publish` ; les offres France Travail marquées publiables peuvent également être écrites dans `docs/data/matches.json`. **Ce fichier contient les scores, les compétences correspondantes et leurs niveaux agrégés : ces informations sur le profil deviennent publiques s'il est publié.** Les preuves saisies dans le profil et les candidatures ne sont pas incluses. La page doit être servie par HTTP pour charger les données.

Le workflow hebdomadaire existant concerne uniquement France Travail : il nécessite les secrets `FRANCETRAVAIL_CLIENT_ID` et `FRANCETRAVAIL_CLIENT_SECRET` et commite le fichier brut `data/offers/raw_offers.json`, visible si le dépôt est public. Screeningpass s'exécute localement et ses offres ne sont pas incluses dans le tableau de bord GitHub Pages.

Pour vérifier les fonctions Python : `python -m unittest discover -s tests -v`.

## Suivi

Le bouton « Lancer le contrôle » signale les candidatures au statut « Envoyée » depuis plus de 10 jours. Lancer le contrôle à deux dates différentes pendant le projet et consigner les résultats dans le rapport. Aucun résultat réel n'est présumé ici.
