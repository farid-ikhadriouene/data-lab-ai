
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

## Sécurité

Aucune donnée sensible ni aucun secret dans GitHub.
Toute fusion de code nécessite une validation humaine.

## Démarrage de la version 0.1.0

Avec uv et Python 3.12, depuis la racine sous Windows ou Linux, exécuter

```sh
uv sync --locked
uv run --locked streamlit run app.py --server.address=127.0.0.1
```

Le tableau de bord compte les métadonnées SQLite locales. Les dix autres
pages et les deux modes présentent les fonctions prévues. Les outils
d’analyse cités plus haut font partie de la cible à terme.

![Tableau de bord avec catalogue vide](docs/dashboard.png)

[Installation et tests](docs/INSTALLATION.md) · [Architecture](docs/ARCHITECTURE.md) ·
[Feuille de route](docs/ROADMAP.md) · [Historique](docs/CHANGELOG.md)
