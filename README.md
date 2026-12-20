
# DATA-LAB AI

## Présentation

Plateforme modulaire de Data Science et de Machine Learning.

## Agent développeur

- Agent : DEV-01
- Développement : OpenAI Codex Cloud
- Gestion des versions : GitHub
- Supervision : humaine

## Technologies

- Python
- Streamlit
- Pandas et Polars
- Scikit-learn
- Plotly
- SQLite et Parquet
- Pytest

## Objectifs

- Importer des fichiers CSV, Excel, Parquet et XPT.
- Analyser et préparer les données.
- Entraîner et comparer des modèles.
- Évaluer les performances.
- Générer et exporter des prédictions.

## État du projet

- DS-001 : conception livrée.
- DS-002 : socle 0.1.0 intégré à `main`.
- DS-003 · projets et importation 0.2.0 validée.
- DS-004 · exploration 0.3.0 en revue.

## Sécurité

Aucune donnée sensible ni aucun secret dans GitHub.
Toute fusion de code nécessite une validation humaine.

## Démarrage de la version 0.3.0

Avec uv et Python 3.12, depuis la racine sous Windows ou Linux, exécuter

```sh
uv sync --locked
uv run --locked streamlit run app.py --server.address=127.0.0.1
```

Créez un projet, vérifiez un aperçu CSV, Excel, Parquet ou SAS Transport,
puis confirmez l’import local. Le tableau de bord reflète le catalogue SQLite.
Dans Exploration, recherchez des variables, inspectez leurs distributions,
les doublons, les valeurs manquantes et les corrélations en lecture seule.
Les sept autres modules et les modes guidé et expert restent à venir.
Sauvegardez le dossier local avant la première ouverture de cette version.

[Guide utilisateur](docs/USER_GUIDE.md) · [Formats et limites](docs/DATA_IMPORT.md)

![Tableau de bord avec données synthétiques](docs/dashboard.png)

[Installation et tests](docs/INSTALLATION.md) · [Architecture](docs/ARCHITECTURE.md) ·
[Feuille de route](docs/ROADMAP.md) · [Historique](docs/CHANGELOG.md)
