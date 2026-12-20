# Import local

| Format | Lecture et vérifications |
| --- | --- |
| CSV | Pandas, séparateur détecté sur la première ligne ou sélection manuelle (virgule, point-virgule, tabulation, barre verticale). UTF-8 avec ou sans BOM, CP1252 ou Latin-1. Point ou virgule décimale. Désactiver les en-têtes pour numéroter les colonnes à partir de 0. |
| XLSX et XLS | OpenPyXL et Calamine respectivement. Choisir une feuille. La première ligne contient les noms. Vérifier les valeurs calculées, les cellules fusionnées et les types mixtes. Aucun recalcul de formule. |
| Parquet | PyArrow. Privilégier les tables plates. Les types imbriqués peuvent empêcher le calcul des doublons ou l’affichage. |
| SAS XPT | Pyreadstat lit la table et transmet les noms et labels disponibles au schéma SQLite. Les contraintes de longueur et d’encodage du fichier source subsistent. Les catalogues de formats SAS et les fichiers SAS7BDAT ne sont pas importés. |

Le CSV exige une largeur régulière. En cas d’échec de détection, choisir le
séparateur explicitement, en particulier pour une colonne unique.
Les lecteurs infèrent les types et valeurs manquantes. Des zéros initiaux
ou des chaînes comme NA peuvent changer dans la copie typée. Le fichier
source reste identique octet par octet. Aucun nettoyage ni dédoublonnage.
Dans un projet, deux noms identiques après retrait des espaces périphériques
et comparaison sans casse sont refusés. Une même empreinte SHA-256 bloque
aussi une seconde importation, même pour une autre feuille du classeur.

## Ressources

Définir DATALAB_MAX_MB (50 Mio par défaut) et DATALAB_MAX_CELLS (5 000 000)
avant lancement, en entiers positifs. Exemple PowerShell pour abaisser la
limite de taille avec `$env:DATALAB_MAX_MB = "20"`. Redémarrer Streamlit.
La taille décompressée déclarée d’un XLSX est limitée à dix fois le plafond.
Les aperçus proposent 10, 25, 50 ou 100 lignes. Les pourcentages utilisent
toutes les lignes. Les répétitions après la première occurrence sont comptées
jusqu’à un million de cellules si les types le permettent.

CSV et Parquet sont lus par lots de 5 000 lignes, puis réunis en mémoire.
Excel et XPT sont chargés avant contrôle du nombre de cellules. Le volume
décompressé et les copies intermédiaires peuvent dépasser la mémoire disponible.
Les interactions relancent la lecture sans cache partagé. Réduire ou scinder
le fichier en cas de lenteur ou de mémoire insuffisante. Une saturation du
système peut arrêter le processus avant tout message. Utiliser uniquement des
sources fiables. Aucun transfert vers un service tiers.

Essai synthétique de 1 000 × 320 en CSV avec relecture intégrale du Parquet.
Les autres formats ont été vérifiés sur de petites tables. Les plafonds de
configuration ne garantissent aucune capacité ni durée de traitement.
