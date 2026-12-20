import logging

import streamlit as st

from datalab.config import UserError, storage_root
from datalab.services.dashboard import indicators
from datalab.storage.catalog import datasets, projects
from datalab.ui.exploration import exploration_page
from datalab.ui.workspace import import_page, project_page

PAGES = {
    "Tableau de bord": "Vue d’ensemble de votre espace local",
    "Mes projets": "Créer et organiser vos projets",
    "Importation": "Importer des fichiers CSV, Excel, Parquet ou XPT",
    "Exploration": "Examiner les distributions et les valeurs manquantes",
    "Prétraitement": "Nettoyer et transformer vos données",
    "Feature engineering": "Construire et sélectionner des variables",
    "Machine Learning": "Entraîner et comparer des modèles",
    "Évaluation": "Mesurer les performances",
    "Prédictions": "Appliquer un modèle à de nouvelles observations",
    "Rapports": "Documenter et exporter vos analyses",
    "Paramètres": "Personnaliser votre espace de travail",
}
METRICS = {
    "projects": ("Projets", "folder_open"),
    "datasets": ("Jeux de données", "database"),
    "experiments": ("Expériences", "science"),
    "models": ("Modèles", "account_tree"),
}


def dashboard() -> None:
    counts = indicators(storage_root())
    if counts is None:
        st.error(
            "Catalogue indisponible. Vérifiez le dossier de stockage et les droits d’écriture."
        )
        return
    for column, (key, (label, icon)) in zip(
        st.columns(4), METRICS.items(), strict=True
    ):
        column.metric(f":material/{icon}: {label}", counts[key], border=True)
    st.subheader("Votre espace de travail")
    with st.container(border=True):
        st.badge(
            "SQLite · Stockage local", icon=":material/check_circle:", color="green"
        )
        if not any(counts.values()):
            st.write("Votre catalogue est vide.")
            st.caption(
                "Les indicateurs se mettront à jour dès l’enregistrement de vos premières métadonnées."
            )
    for col, title, rows in zip(
        st.columns(2),
        ("Projets récents", "Jeux de données récents"),
        (projects(storage_root())[:5], datasets(storage_root())),
        strict=True,
    ):
        col.subheader(title)
        for row in rows:
            col.text(f"{row['name']} · {row['created_at']} UTC")
        if not rows:
            col.caption("Aucun enregistrement.")
    st.caption("Expériences et modèles · à venir")


def render() -> None:
    st.set_page_config(
        page_title="DATA-LAB AI", page_icon=":material/science:", layout="wide"
    )
    with st.sidebar:
        st.header(":material/science: DATA-LAB AI")
        st.caption("ATELIER DATA SCIENCE  /  0.3.0")
        page = st.radio("Navigation", list(PAGES))
        st.divider()
        st.caption("Modes à venir")
        st.segmented_control(
            "Mode", ["Guidé", "Expert"], disabled=True, label_visibility="collapsed"
        )
    st.title(page)
    st.caption(PAGES[page])
    if "notice" in st.session_state:
        st.success(st.session_state.pop("notice"))
    try:
        if page == "Tableau de bord":
            dashboard()
        elif page == "Mes projets":
            project_page(storage_root())
        elif page == "Importation":
            import_page(storage_root())
        elif page == "Exploration":
            exploration_page(storage_root())
        else:
            st.info("Module à venir", icon=":material/schedule:")
    except MemoryError:
        st.error("Mémoire insuffisante. Réduisez le volume du fichier.")
    except Exception as exc:  # noqa: BLE001
        logging.getLogger(__name__).error(
            "Opération impossible (%s)", type(exc).__name__
        )
        st.error(
            str(exc)
            if isinstance(exc, UserError)
            else "Opération impossible. Vérifiez le format des données, l’espace libre et les droits du dossier local."
        )
