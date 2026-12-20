import sqlite3
import subprocess
from contextlib import closing
from hashlib import sha256
from pathlib import Path

import pandas as pd
import pyreadstat
import pytest
import xlwt
from streamlit.testing.v1 import AppTest

from datalab.services.imports import preview, save_dataset
from datalab.services.projects import save
from datalab.storage.catalog import archive, datasets, projects, read_counts


def test_migration(tmp_path: Path) -> None:
    with closing(sqlite3.connect(tmp_path / "catalog.sqlite3")) as db, db:
        for table in ("projects", "datasets", "experiments", "models"):
            db.execute(
                f"CREATE TABLE {table}(id INTEGER PRIMARY KEY,name TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
            )
            db.execute(f"INSERT INTO {table}(name) VALUES ('ancien')")
    assert list(read_counts(tmp_path).values()) == [1] * 4
    old = projects(tmp_path)[0]
    assert old["updated_at"] == old["created_at"]
    assert datasets(tmp_path)[0]["name"] == "ancien"


def test_projects(tmp_path: Path) -> None:
    key = save(tmp_path, "Alpha")
    for bad in [" alpha ", " ", "../test"]:
        with pytest.raises(ValueError):
            save(tmp_path, bad)
    save(tmp_path, "Beta", "Essai", "Mesurer", key)
    archive(tmp_path, key, True)
    assert projects(tmp_path)[0]["status"] == "archivé"
    with pytest.raises(ValueError):
        save_dataset(tmp_path, key, "A", preview("a.csv", b"x,y\n1,2"))
    archive(tmp_path, key, False)
    row = projects(tmp_path)[0]
    assert (row["name"], row["objective"], row["status"]) == (
        "Beta",
        "Mesurer",
        "actif",
    )


@pytest.mark.parametrize("fmt", ["csv", "xlsx", "xls", "xpt", "parquet"])
def test_roundtrip(tmp_path: Path, fmt: str) -> None:
    file = tmp_path / f"demo.{fmt}"
    table = pd.DataFrame({"X": [1, 2], "Y": [3, 4]})
    options = {}
    if fmt == "csv":
        table.to_csv(file, index=False, sep=";")
    elif fmt == "xlsx":
        with pd.ExcelWriter(file) as writer:
            table.head(1).to_excel(writer, index=False)
            table.to_excel(writer, sheet_name="B", index=False)
        options["sheet_name"] = "B"
    elif fmt == "xls":
        book = xlwt.Workbook()
        sheet = book.add_sheet("A")
        for i, row in enumerate([["X", "Y"], [1, 3], [2, 4]]):
            for j, value in enumerate(row):
                sheet.write(i, j, value)
        book.save(str(file))
    elif fmt == "xpt":
        pyreadstat.write_xport(table, str(file), column_labels={"X": "Mesure"})
    else:
        table.to_parquet(file, index=False)
    data = file.read_bytes()
    item = preview(file.name, data, **options)
    if fmt == "xpt":
        assert item.schema.Label.iloc[0] == "Mesure"
    project = save(tmp_path, "Projet")
    save_dataset(tmp_path, project, "Test", item)
    row = datasets(tmp_path, project)[0]
    path = tmp_path / row["path"]
    assert (path.parent / f"source.{fmt}").read_bytes() == data
    assert row["sha256"] == sha256(data).hexdigest()
    assert pd.read_parquet(path).values.tolist() == table.values.tolist()
    with pytest.raises(ValueError, match="déjà été"):
        save_dataset(tmp_path, project, "Autre", item)
    with pytest.raises(ValueError, match="nom"):
        save_dataset(tmp_path, project, "test", preview("other.csv", b"a,b\n3,5"))
    assert read_counts(tmp_path)["datasets"] == 1


def test_wide(tmp_path: Path) -> None:
    frame = pd.DataFrame({f"x{i}": range(1000) for i in range(320)})
    item = preview("large.csv", frame.to_csv(index=False).encode())
    save_dataset(tmp_path, save(tmp_path, "P"), "large", item)
    row = datasets(tmp_path, 1)[0]
    pd.testing.assert_frame_equal(pd.read_parquet(tmp_path / row["path"]), frame)


def test_profile() -> None:
    item = preview("x.csv", b"x;y\n1,2;a\n1,2;a\n;b\n;c", decimal=",")
    assert item.duplicates == 1
    assert item.schema.iloc[0].tolist() == ["x", None, "float64", 2, 50.0]


@pytest.mark.parametrize(
    "name", ["a.xls", "a.xlsx", "a.xpt", "a.parquet", "a.csv", "../a.csv", "a.exe"]
)
def test_bad_file(name: str) -> None:
    with pytest.raises(ValueError):
        preview(name, b"\x00broken")


def test_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def fail(*args: object, **kwargs: object) -> None:
        raise OSError

    monkeypatch.setattr(pd.DataFrame, "to_parquet", fail)
    with pytest.raises(OSError):
        save_dataset(tmp_path, save(tmp_path, "P"), "A", preview("a.csv", b"x,y\n1,2"))
    assert not datasets(tmp_path)
    assert not list((tmp_path / "datasets").rglob("source.*"))


def test_git() -> None:
    paths = [
        "a.xls",
        "a.XLSX",
        "a.csv",
        "a.xpt",
        "a.parquet",
        "catalog.sqlite3",
        "local/secret",
        "m.joblib",
        ".env",
        ".venv/a",
        "a.tmp",
        "a.key",
    ]
    result = subprocess.run(
        ["git", "check-ignore", "--no-index", *paths],
        capture_output=True,
        text=True,
        check=True,
    )
    assert result.stdout.splitlines() == paths


def test_ui(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATALAB_HOME", str(tmp_path))
    app = AppTest.from_file("../app.py", default_timeout=15).run()
    app.radio[0].set_value("Mes projets").run()
    app.text_input[0].set_value("Projet A")
    app.button[0].click().run()
    app.radio[0].set_value("Importation").run()
    app.file_uploader[0].set_value(("demo.csv", b"x,y\n1,2", "text/csv")).run()
    assert len(app.dataframe) == 2 and not datasets(tmp_path)
    app.button[0].click().run()
    app.radio[0].set_value("Tableau de bord").run()
    assert [m.value for m in app.metric] == ["1", "1", "0", "0"]


def test_options(monkeypatch: pytest.MonkeyPatch) -> None:
    data = "été;1,5\nhiver;2,5".encode("cp1252")
    item = preview("a.csv", data, encoding="cp1252", sep=";", decimal=",", header=None)
    assert item.frame.iloc[0].tolist() == ["été", 1.5]
    monkeypatch.setenv("DATALAB_MAX_CELLS", "3")
    with pytest.raises(ValueError, match="cellules"):
        preview("a.csv", data, encoding="cp1252", header=None)
    with pytest.raises(ValueError, match="irrégulier"):
        preview("b.csv", b"a,b\n1,2,3")


def test_limits(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATALAB_MAX_MB", "1")
    with pytest.raises(ValueError, match="volumineux"):
        preview("a.csv", b"x" * 1048577)

    def fail(*args: object) -> None:
        raise MemoryError

    monkeypatch.setattr("datalab.services.imports.read", fail)
    with pytest.raises(MemoryError):
        preview("a.csv", b"a,b\n1,2")
