import sqlite3
from contextlib import closing
from pathlib import Path

TABLES = ("projects", "datasets", "experiments", "models")


def read_counts(root: Path) -> dict[str, int]:
    """Initialise le catalogue et compte les entrées sans charger les fichiers."""
    for folder in (*TABLES[1:], "reports"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(root / "catalog.sqlite3", autocommit=False)) as db, db:
        counts = {}
        # Identifiants issus uniquement de la liste constante interne.
        for table in TABLES:
            db.execute(f"""CREATE TABLE IF NOT EXISTS {table} (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )""")
            counts[table] = db.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        return counts
