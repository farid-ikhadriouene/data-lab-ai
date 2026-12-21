import json
from pathlib import Path

import pandas as pd
import streamlit as st

from datalab.exploration.profile import (
    correlation,
    duplicates,
    finite,
    frequencies,
    kind,
    statistics,
)
from datalab.storage.catalog import datasets, projects
from datalab.storage.exploration import open_dataset, read_columns


def distribution(series: pd.Series, numeric: bool) -> None:
    if numeric:
        values = finite(series)
        summary = statistics(values)
        if not summary:
            st.info("Aucune valeur numérique finie.")
            return
        st.dataframe(pd.DataFrame([summary]), hide_index=True)
        st.caption(
            "Valeurs atypiques indicatives hors des bornes de Tukey (1,5 × IQR)."
        )
        data = values.dropna().rename("Valeur").to_frame()
        left, right = st.columns(2)
        left.vega_lite_chart(
            data,
            {
                "mark": "bar",
                "encoding": {
                    "x": {
                        "field": "Valeur",
                        "type": "quantitative",
                        "bin": {"maxbins": 30},
                    },
                    "y": {"aggregate": "count", "title": "Effectif"},
                },
            },
            width="stretch",
        )
        right.vega_lite_chart(
            data,
            {
                "mark": {"type": "boxplot", "extent": 1.5},
                "encoding": {"x": {"field": "Valeur", "type": "quantitative"}},
            },
            width="stretch",
        )
    else:
        counts = frequencies(series)
        if counts.empty:
            st.info("Aucune valeur renseignée.")
            return
        st.caption(
            f"{len(counts)} modalités · 20 premières au maximum · hors valeurs manquantes"
        )
        table = counts.head(20).rename_axis("Modalité").reset_index(name="Effectif")
        table["%"] = 100 * table["Effectif"] / counts.sum()
        st.dataframe(table, hide_index=True)
        st.bar_chart(table, x="Modalité", y="Effectif", horizontal=True)


def coverage(actual: int, total: int) -> None:
    if actual < total:
        st.warning(
            f"Analyse partielle sur les {actual} premières lignes sur {total}. L’ordre peut biaiser les résultats."
        )
    else:
        st.caption(f"Analyse sur les {total} lignes.")


def exploration_page(root: Path) -> None:
    choices = {p["id"]: p["name"] for p in projects(root)}
    if not choices:
        st.info("Créez un projet puis importez un jeu de données.")
        return
    active = st.session_state.get("active")
    project = st.selectbox(
        "Projet",
        list(choices),
        index=list(choices).index(active) if active in choices else 0,
        format_func=choices.get,
    )
    items = {d["id"]: d for d in datasets(root, project)}
    if not items:
        st.info("Aucun jeu dans ce projet.")
        return
    identifier = st.selectbox(
        "Jeu de données",
        list(items),
        format_func=lambda i: items[i]["name"],
        key=f"jeu-{project}",
    )
    item = items[identifier]
    with open_dataset(root, project, item["path"]) as file:
        total = file.metadata.num_rows
        types = {f.name: kind(f.type) for f in file.schema_arrow}
        st.subheader(f"{total} lignes · {len(types)} variables")
        query = st.text_input(
            "Rechercher une variable", key=f"filtre-{identifier}"
        ).casefold()
        names = [name for name in types if query in name.casefold()]
        profile = (
            pd.DataFrame(json.loads(item["schema_json"]))
            .set_index("Variable")
            .loc[names]
        )
        profile.insert(0, "Famille", [types[n] for n in names])
        st.caption("Valeurs manquantes sur le jeu complet à l’import")
        st.dataframe(profile)
        if st.button("Compter les doublons sur toutes les colonnes"):
            rows = read_columns(file, list(types))
            coverage(len(rows), total)
            st.metric("Lignes répétées après la première occurrence", duplicates(rows))
        usable = [n for n in names if types[n] != "Non prise en charge"]
        if not usable:
            st.info("Aucune variable compatible avec cette recherche.")
            return
        mode = st.radio(
            "Analyse",
            ["Aperçu", "Distribution", "Corrélations", "Cible"],
            horizontal=True,
        )
        if mode == "Aperçu":
            selected = st.multiselect(
                "Variables", usable, default=usable[:10], max_selections=30
            )
            if selected:
                st.caption("200 premières lignes au maximum")
                st.dataframe(read_columns(file, selected, 200), hide_index=True)
        elif mode == "Corrélations":
            numeric = [n for n in usable if types[n] == "Numérique"]
            selected = st.multiselect(
                "Variables numériques", numeric, default=numeric[:6], max_selections=20
            )
            if len(selected) < 2:
                st.info("Sélectionnez au moins deux variables numériques.")
                return
            frame = read_columns(file, selected)
            coverage(len(frame), total)
            st.caption(
                "Pearson par paires finies · résultat absent si variance nulle ou effectif insuffisant"
            )
            st.dataframe(correlation(frame))
        else:
            target = mode == "Cible"
            name = st.selectbox(
                "Variable cible" if target else "Variable",
                usable,
                index=None if target else 0,
                key=f"{mode}-{identifier}",
            )
            if name is not None:
                series = read_columns(file, [name])[name]
                coverage(len(series), total)
                numeric = types[name] == "Numérique" and not st.checkbox(
                    "Traiter comme catégories"
                )
                distribution(series, numeric)
