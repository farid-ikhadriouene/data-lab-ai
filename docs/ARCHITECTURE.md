# Architecture 0.1.0

Les orientations DS-001 ont été confirmées par le responsable du projet.
La conformité intégrale au dossier original DS-001 reste à vérifier.

## Socle local

Python 3.12 et uv assurent le même environnement logique sous Windows et Linux.
Le verrou uv.lock conserve les versions et les empreintes des distributions.
Depuis app.py, datalab/ui affiche Streamlit en français et gère la navigation.
Les modes guidé et expert sont réservés et désactivés. datalab/config.py résout
le dossier local. Le service dashboard appelle storage/catalog, seul accès SQL.
Une erreur produit un message utilisateur et un journal limité au type d’erreur.
Aucun service payant requis. La collecte de statistiques Streamlit est désactivée.

À chaque affichage du tableau de bord, le catalogue crée si nécessaire les
tables projects, datasets, experiments et models avec identifiant, nom et date
UTC. Une transaction couvre les quatre comptages. La connexion est ensuite
fermée. SQLite reste réservé aux métadonnées. Prévoir des migrations versionnées
avant d’ajouter relations et contraintes. Usage local individuel, sans
authentification ni chiffrement intégré. Limiter l’accès au dossier par les droits système.

## Décisions pour les modules futurs

Les paquets exploration, preprocessing, features, ml, evaluation, predictions
et reporting réservent les responsabilités métier. Les entrées prioritaires
sont CSV, Excel, Parquet et XPT. Conserver les données en Parquet local.
Pour 300 variables ou davantage, projeter les colonnes utiles et limiter les
aperçus en mémoire. Le tableau de bord actuel ne lit aucun fichier de données.

Séparer entraînement et test avant tout ajustement de transformations.
Ajuster les traitements dans chaque pli d’entraînement et réserver le test
final. Tracer version des données, partitions, graine, paramètres, code et
dépendances pour reproduire une expérience. Ces garanties seront à tester
lors du développement des modules. Aucune donnée sensible dans GitHub.
Pytest et Ruff sont exécutés par GitHub Actions sur les deux systèmes.
Toute fusion exige une validation humaine.
