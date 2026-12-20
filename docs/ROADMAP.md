# Feuille de route

La conformité intégrale au dossier original DS-001 reste à vérifier.
Les étapes ci-dessous reprennent les orientations confirmées.

## DS-002 · Socle intégré à `main`

Application locale modulaire en français, Python 3.12, uv, Streamlit séparé
des services et SQLite pour les métadonnées. Navigation et emplacements
guidé et expert. Pytest et Ruff dans GitHub Actions sous Windows et Linux.
Exclure les données sensibles de GitHub et obtenir un accord humain avant fusion.

## DS-003 · 0.2.0 en revue

Gestion des projets, archivage réversible et imports locaux avec confirmation.
Aperçus et profils par variable, catalogue migré, source originale et Parquet.
Test de restitution d’un CSV synthétique de 1 000 lignes et 320 colonnes.

## Étapes ultérieures

Activer progressivement les parcours guidé et expert. Ajouter exploration,
prétraitement, création de variables et apprentissage avec tests de prévention
des fuites. Versionner partitions, graines, paramètres et dépendances pour
reproduire les expériences avant évaluation, prédictions et rapports.
