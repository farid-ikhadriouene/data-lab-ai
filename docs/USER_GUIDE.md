# Premiers pas

1. [Démarrez Streamlit](INSTALLATION.md). Dans **Mes projets**, ouvrez
   **Créer un projet**. Choisissez un nom unique, décrivez le contexte et
   indiquez l’objectif métier. Cliquez sur **Créer et activer**.
2. Recherchez un mot du nom, de la description ou de l’objectif. Sélectionnez
   le projet à consulter. Vous pouvez modifier sa fiche, le définir comme
   actif ou l’archiver. Un projet archivé reste consultable et comptabilisé.
   Cliquez sur **Restaurer** pour autoriser de nouveaux imports.
3. Dans **Importation**, vérifiez le projet actif avant de choisir un fichier.
   Réglez les [options du format](DATA_IMPORT.md). Vérifiez les accents,
   les dimensions, les types, les valeurs manquantes et les premières lignes.
   Recherchez une variable par fragment de nom.
4. Donnez un nom au jeu et cliquez sur **Confirmer et enregistrer**.
   Pour renoncer, retirez le fichier avant de confirmer. En cas de doublon,
   consultez les jeux associés dans **Mes projets**.
5. Le **Tableau de bord** affiche les totaux et jusqu’à cinq éléments récents
   de chaque catégorie active. Après redémarrage, sélectionnez à nouveau
   votre projet si nécessaire.

## Exemple synthétique

![Fiche projet](projects.png)

![Aperçu avant confirmation](import.png)

## Explorer un jeu enregistré

Ouvrez **Exploration**, choisissez le projet puis le jeu. Le projet actif est
proposé par défaut. Les projets archivés restent consultables. Tapez une partie
du nom d’une variable pour filtrer les choix sans tenir compte de la casse.
Le tableau donne le type, la famille, le nombre et le pourcentage de valeurs
manquantes sur toutes les lignes à l’import.

- **Aperçu** affiche jusqu’à 200 lignes et 30 variables. Cliquez sur un
  en-tête pour trier cet extrait.
- **Distribution** présente pour les nombres un histogramme et une boîte à
  moustaches. Les calculs utilisent les valeurs finies en double précision
  (arrondis possibles pour les grands entiers et décimaux). L’écart-type
  d’échantillon exige deux observations. Les quartiles sont interpolés
  linéairement. Avec IQR = Q3 − Q1, les valeurs strictement hors de
  [Q1 − 1,5 × IQR, Q3 + 1,5 × IQR] sont signalées à titre indicatif.
  Aucune ligne n’est supprimée.
- Pour les catégories, booléens et dates, consultez le nombre de modalités
  et les 20 plus fréquentes en tableau et en barres. Les pourcentages portent
  sur toutes les valeurs renseignées. Pour un code numérique, cochez
  **Traiter comme catégories**. Les types imbriqués ne sont pas analysés.
- **Corrélations** calcule Pearson sur 2 à 20 variables numériques.
  Chaque paire utilise ses propres lignes finies communes. Une constante
  ou moins de deux observations donne un coefficient indéfini.
- **Cible** permet de choisir une variable et d’examiner sa distribution.
  Ce choix est facultatif et ne lance aucun entraînement.
- **Compter les doublons** compare toutes les colonnes, même après recherche.
  Chaque répétition après la première compte une fois, y compris si les
  valeurs manquantes sont aux mêmes positions.

Les calculs sur Parquet utilisent au maximum les 50 000 premières lignes
et un million de cellules par lecture. Pour 320 colonnes, le contrôle des
doublons couvre au plus 3 125 lignes. Un avertissement précise la couverture
partielle. Un extrait ordonné peut être biaisé et masquer des répétitions.
