from pathlib import Path

import streamlit as st

from datalab.config import limit
from datalab.readers import workbook
from datalab.services.imports import preview, save_dataset
from datalab.services.projects import save
from datalab.storage.catalog import archive, datasets, projects
from datalab.validation import FORMATS, validate


def refresh(message: str) -> None:
    st.session_state.notice = message
    st.rerun()


def project_page(root: Path) -> None:
    with st.expander("Créer un projet"), st.form("create", clear_on_submit=False):
        name = st.text_input("Nom")
        description = st.text_area("Description")
        objective = st.text_area("Objectif métier")
        if st.form_submit_button("Créer et activer", type="primary"):
            st.session_state.active = save(root, name, description, objective)
            refresh("Projet créé et sélectionné.")
    query = st.text_input("Rechercher un projet").strip().casefold()
    rows = {
        r["id"]: r
        for r in projects(root)
        if query
        in " ".join(r[k] for k in ("name", "description", "objective")).casefold()
    }
    if not rows:
        st.info("Aucun projet trouvé.")
        return
    key = st.selectbox(
        "Consulter",
        list(rows),
        format_func=lambda i: f"{rows[i]['name']} · {rows[i]['status']} · #{i}",
    )
    row = rows[key]
    st.caption(f"Créé le {row['created_at']} · Modifié le {row['updated_at']} UTC")
    archived = row["status"] == "archivé"
    left, right = st.columns(2)
    if st.session_state.get("active") == key and not archived:
        left.success("Projet actif")
    elif not archived and left.button("Définir comme projet actif"):
        st.session_state.active = key
        refresh("Projet sélectionné.")
    if right.button("Restaurer" if archived else "Archiver", key=f"status{key}"):
        archive(root, key, not archived)
        if st.session_state.get("active") == key:
            st.session_state.active = None
        refresh("Projet restauré." if archived else "Projet archivé.")
    with st.form(f"edit{key}"):
        name = st.text_input("Nom", row["name"])
        description = st.text_area("Description", row["description"])
        objective = st.text_area("Objectif métier", row["objective"])
        if st.form_submit_button("Enregistrer les modifications"):
            save(root, name, description, objective, key)
            refresh("Modifications enregistrées.")
    st.subheader("Jeux de données associés")
    items = datasets(root, key)
    if items:
        st.dataframe(
            [
                {k: r[k] for k in ("name", "filename", "rows", "columns", "created_at")}
                for r in items
            ],
            hide_index=True,
            column_config={
                "name": "Nom",
                "filename": "Source",
                "rows": "Lignes",
                "columns": "Colonnes",
                "created_at": "Import UTC",
            },
        )
    else:
        st.caption("Aucun jeu de données associé.")


def import_page(root: Path) -> None:
    choices = {r["id"]: r["name"] for r in projects(root) if r["status"] == "actif"}
    if not choices:
        st.info("Créez ou restaurez un projet dans Mes projets pour commencer.")
        return
    active = st.session_state.get("active")
    project = st.selectbox(
        "Projet actif",
        list(choices),
        index=list(choices).index(active) if active in choices else 0,
        format_func=lambda i: f"{choices[i]} · #{i}",
    )
    st.session_state.active = project
    upload = st.file_uploader(
        "Fichier local", type=FORMATS, max_upload_size=limit("MAX_MB", 50)
    )
    if upload is None:
        return
    data = upload.getvalue()
    fmt = validate(upload.name, data)
    st.text(f"{upload.name} · {fmt.upper()} · {len(data):,} octets")
    options = {}
    if fmt == "csv":
        a, b, c, d = st.columns(4)
        sep = a.selectbox("Séparateur", ["Auto", ",", ";", "Tabulation", "|"])
        options = {
            "sep": {"Auto": None, "Tabulation": "\t"}.get(sep, sep),
            "encoding": b.selectbox("Encodage", ["utf-8-sig", "cp1252", "latin1"]),
            "decimal": c.selectbox("Décimales", [".", ","]),
            "header": 0 if d.checkbox("En-têtes", True) else None,
        }
    if fmt in ("xlsx", "xls"):
        with workbook(upload.name, data) as book:
            options["sheet_name"] = st.selectbox("Feuille", book.sheet_names)
    item = preview(upload.name, data, **options)
    rows, cols = item.frame.shape
    st.subheader(f"{rows} lignes · {cols} colonnes")
    st.caption(
        f"Lignes dupliquées · {item.duplicates if item.duplicates is not None else 'calcul non effectué'}"
    )
    n = st.selectbox("Lignes à afficher", [10, 25, 50, 100])
    st.dataframe(item.frame.head(n))
    query = st.text_input("Rechercher une variable")
    st.dataframe(
        item.schema[item.schema.Variable.str.contains(query, case=False, regex=False)],
        hide_index=True,
    )
    name = st.text_input("Nom du jeu de données", Path(upload.name).stem)
    st.warning(
        "L’enregistrement conserve le fichier original et une copie Parquet en local."
    )
    if st.button("Confirmer et enregistrer", type="primary"):
        save_dataset(root, project, name, item)
        st.success("Jeu de données enregistré dans le projet actif.")
