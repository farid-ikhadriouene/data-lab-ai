import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from datalab.services.dashboard import indicators
from datalab.storage.catalog import read_counts
from datalab.ui.main import PAGES


def test_catalog(tmp_path: Path) -> None:
    assert read_counts(tmp_path) == {
        "projects": 0,
        "datasets": 0,
        "experiments": 0,
        "models": 0,
    }
    for folder in ("datasets", "experiments", "models", "reports"):
        assert (tmp_path / folder).is_dir()
    with closing(sqlite3.connect(tmp_path / "catalog.sqlite3")) as db, db:
        db.execute("INSERT INTO projects(name) VALUES (?)", ("Test",))
    assert read_counts(tmp_path)["projects"] == 1


def test_navigation(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATALAB_HOME", str(tmp_path))
    app = AppTest.from_file("../app.py").run()
    assert not app.exception
    assert app.title[0].value == "Tableau de bord"
    assert [metric.value for metric in app.metric] == ["0"] * 4
    assert len(PAGES) == 11
    for page in list(PAGES)[1:]:
        app.sidebar.radio[0].set_value(page).run()
        assert not app.exception
        assert app.title[0].value == page
        if page not in ("Mes projets", "Importation", "Exploration"):
            assert "à venir" in app.info[0].value
        else:
            assert not app.error
    app.sidebar.radio[0].set_value("Tableau de bord").run()
    assert len(app.metric) == 4


def test_unavailable(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    file = tmp_path / "file"
    file.touch()
    assert indicators(file) is None
    monkeypatch.setenv("DATALAB_HOME", str(file))
    app = AppTest.from_file("../app.py").run()
    assert not app.exception and not app.metric
    assert "indisponible" in app.error[0].value
