import sqlite3
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

from datalab.config import UserError

TABLES = ("projects", "datasets", "experiments", "models")
ADDITIONS = {
    "projects": [
        "description TEXT DEFAULT ''",
        "objective TEXT DEFAULT ''",
        "updated_at TEXT",
        "status TEXT NOT NULL DEFAULT 'actif'",
    ],
    "datasets": [
        "project_id INTEGER REFERENCES projects(id)",
        "filename TEXT",
        "format TEXT",
        "size INTEGER",
        "sha256 TEXT",
        "rows INTEGER",
        "columns INTEGER",
        "path TEXT",
        "schema_json TEXT",
        "options TEXT",
    ],
}


@contextmanager
def catalog(root: Path) -> Iterator[sqlite3.Connection]:
    for folder in (*TABLES[1:], "reports"):
        (root / folder).mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(root / "catalog.sqlite3")) as db, db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
        version = db.execute("PRAGMA user_version").fetchone()[0]
        if version > 1:
            raise sqlite3.DatabaseError("Version incompatible")
        if version == 0:
            for table in TABLES:
                db.execute(f"""CREATE TABLE IF NOT EXISTS {table} (
                    id INTEGER PRIMARY KEY,
                    name TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )""")
                for field in ADDITIONS.get(table, []):
                    db.execute(f"ALTER TABLE {table} ADD COLUMN {field}")
            db.execute("UPDATE projects SET updated_at=created_at")
            db.execute("CREATE UNIQUE INDEX source_hash ON datasets(project_id,sha256)")
            db.execute("PRAGMA user_version=1")
        yield db


def read_counts(root: Path) -> dict[str, int]:
    with catalog(root) as db:
        return {
            t: db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in TABLES
        }


def projects(root: Path) -> list[sqlite3.Row]:
    with catalog(root) as db:
        return db.execute("SELECT * FROM projects ORDER BY id DESC").fetchall()


def datasets(root: Path, project: int | None = None) -> list[sqlite3.Row]:
    with catalog(root) as db:
        if project is None:
            return db.execute(
                "SELECT name,created_at FROM datasets ORDER BY id DESC LIMIT 5"
            ).fetchall()
        return db.execute(
            "SELECT * FROM datasets WHERE project_id=? ORDER BY id DESC", (project,)
        ).fetchall()


def available(
    db: sqlite3.Connection,
    name: str,
    *,
    project: int | None = None,
    exclude: int | None = None,
) -> None:
    rows = (
        db.execute("SELECT name FROM projects WHERE id IS NOT ?", (exclude,))
        if project is None
        else db.execute("SELECT name FROM datasets WHERE project_id=?", (project,))
    )
    if any(row[0].strip().casefold() == name.casefold() for row in rows):
        raise UserError("Ce nom est déjà utilisé.")


def save_project(
    root: Path, name: str, description: str, objective: str, identifier: int | None
) -> int:
    with catalog(root) as db:
        available(db, name, exclude=identifier)
        if identifier is None:
            return db.execute(
                "INSERT INTO projects(name,description,objective,updated_at) VALUES(?,?,?,CURRENT_TIMESTAMP)",
                (name, description, objective),
            ).lastrowid
        if not db.execute(
            "UPDATE projects SET name=?,description=?,objective=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
            (name, description, objective, identifier),
        ).rowcount:
            raise UserError("Projet introuvable.")
        return identifier


def archive(root: Path, identifier: int, archived: bool) -> None:
    with catalog(root) as db:
        if not db.execute(
            "UPDATE projects SET status=?,updated_at=CURRENT_TIMESTAMP WHERE id=?",
            ("archivé" if archived else "actif", identifier),
        ).rowcount:
            raise UserError("Projet introuvable.")


def register(
    db: sqlite3.Connection, project: int, name: str, digest: str, metadata: tuple
) -> int:
    if not db.execute(
        "SELECT id FROM projects WHERE id=? AND status='actif'", (project,)
    ).fetchone():
        raise UserError("Sélectionnez un projet non archivé.")
    if db.execute(
        "SELECT id FROM datasets WHERE project_id=? AND sha256=?", (project, digest)
    ).fetchone():
        raise UserError("Ce fichier a déjà été importé dans ce projet.")
    available(db, name, project=project)
    return db.execute(
        """INSERT INTO datasets(project_id,name,sha256,filename,format,size,rows,columns,schema_json,options,path)
        VALUES(?,?,?,?,?,?,?,?,?,?,?)""",
        (project, name, digest, *metadata),
    ).lastrowid
