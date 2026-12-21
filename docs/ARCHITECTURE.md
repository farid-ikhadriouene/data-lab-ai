# Architecture 0.3.0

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

## Catalogue et fichiers

Le premier accès ouvre une transaction SQLite BEGIN IMMEDIATE. Le schéma
DS-002 (user_version 0) passe à 1 par création des tables absentes et ajout
de colonnes, sans remplacement de table. Les projets conservent leurs identifiants
et dates UTC. Le statut initial est actif, la dernière modification reprend
la création, la description et l’objectif sont vides. Les anciens datasets
restent comptés avec project_id NULL. Aucune association arbitraire.
Les expériences et modèles restent inchangés. Une version supérieure est refusée.

Le catalogue contrôle les noms sous verrou et impose une clé étrangère projet
et un index unique (project_id, sha256). Les métadonnées comprennent aussi
nom de source, format, octets, dimensions, schéma JSON avec labels et valeurs
manquantes, options JSON et chemin relatif du Parquet. created_at date l’import.
Les quatre comptages partagent une transaction. Le tableau de bord ne charge
aucun fichier utilisateur.

Le module ui/workspace appelle services/projects et services/imports.
validation filtre les noms et tailles, readers interprète les octets,
storage/files écrit dans datasets/<id projet>/<UUID du jeu>/ les fichiers
source.<extension> et data.parquet. Le chemin relie cet UUID à la clé entière
du catalogue. Le nom fourni ne sert jamais de chemin. La transaction est
validée après les deux écritures. En cas d’exception, SQLite annule la ligne
et le service retire uniquement le répertoire neuf de la tentative.
Une interruption brutale ou un échec du nettoyage peut laisser des fichiers
orphelins. Comparer les chemins au catalogue sur une sauvegarde avant toute
intervention manuelle. Aucune purge au démarrage.

Usage individuel sans authentification ni chiffrement intégré. Protéger le
dossier par les droits système. La sélection active est propre à la session.

## Décisions pour les modules futurs

Les paquets preprocessing, features, ml, evaluation, predictions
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

## Exploration en lecture seule

ui/exploration liste les projets et les jeux via le catalogue SQLite. Le profil
des manquants reprend schema_json. storage/exploration vérifie le chemin relatif
DS-003, son projet et sa résolution locale avant ouverture du Parquet avec PyArrow.
Un gestionnaire de contexte ferme le fichier à chaque exécution. Aucun cache
partagé, aucune écriture de données, aucune migration supplémentaire.

Le premier lot projeté limite le coût des interactions. Seule la comparaison
des lignes demande toutes les colonnes. Le plafond en cellules ne garantit pas
un plafond en octets, notamment pour les textes longs. exploration/profile
regroupe les calculs pandas indépendants de Streamlit. Les graphiques utilisent
Vega-Lite intégré à Streamlit. Aucune nouvelle dépendance.
