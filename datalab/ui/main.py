import streamlit as st

from datalab.config import storage_root
from datalab.services.dashboard import indicators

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
        st.markdown("**À venir** · Création de projets et importation de données")


def render() -> None:
    st.set_page_config(
        page_title="DATA-LAB AI", page_icon=":material/science:", layout="wide"
    )
    with st.sidebar:
        st.header(":material/science: DATA-LAB AI")
        st.caption("ATELIER DATA SCIENCE  /  0.1.0")
        page = st.radio("Navigation", list(PAGES))
        st.divider()
        st.caption("Modes à venir")
        st.segmented_control(
            "Mode", ["Guidé", "Expert"], disabled=True, label_visibility="collapsed"
        )
    st.title(page)
    st.caption(PAGES[page])
    if page == "Tableau de bord":
        dashboard()
    else:
        st.info("Module à venir", icon=":material/schedule:")
