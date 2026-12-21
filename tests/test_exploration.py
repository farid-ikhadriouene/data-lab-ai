from pathlib import Path

import pandas as pd
import pyarrow as pa
import pytest
from streamlit.testing.v1 import AppTest

from datalab.config import UserError
from datalab.exploration.profile import (
    correlation,
    duplicates,
    finite,
    frequencies,
    kind,
    statistics,
)
from datalab.services.imports import preview, save_dataset
from datalab.services.projects import save
from datalab.storage.catalog import datasets
from datalab.storage.exploration import open_dataset, read_columns


def test_profiles() -> None:
    values = finite(pd.Series([1, 2, 3, 4, 50, None, float("inf")]))
    result = statistics(values)
    assert result["Atypiques"] == 1 and result["Borne haute"] == 7
    assert statistics(values.tail(2)) == {}
    assert statistics(pd.Series([3, 3]))["Atypiques"] == 0
    assert frequencies(pd.Series(["a", "a", None, "b"])).to_dict() == {"a": 2, "b": 1}
    matrix = correlation(pd.DataFrame({"a": values, "b": -values, "c": 1}))
    assert matrix.loc["a", "b"] == pytest.approx(-1)
    assert pd.isna(matrix.loc["a", "c"])
    assert kind(pa.bool_()) == "Catégorielle"
    assert kind(pa.timestamp("ms")) == "Temporelle"
    assert kind(pa.list_(pa.int64())) == "Non prise en charge"
    assert duplicates(pd.DataFrame({"x": [1, 1, 1], "y": [None, None, "b"]})) == 1


def test_projection(tmp_path: Path) -> None:
    project = save(tmp_path, "Large")
    frame = pd.DataFrame({f"x{i}": range(3200) for i in range(320)})
    item = preview("large.parquet", frame.to_parquet(index=False))
    save_dataset(tmp_path, project, "Large", item)
    path = datasets(tmp_path, project)[0]["path"]
    with open_dataset(tmp_path, project, path) as file:
        assert read_columns(file, ["x319", "x0"], 200).shape == (200, 2)
        assert read_columns(file, list(frame)).shape == (3125, 320)
    for invalid in [
        "../secret",
        path.replace("datasets/1/", "datasets/2/"),
        path.replace(path.split("/")[2], "f" * 32),
    ]:
        with pytest.raises(UserError), open_dataset(tmp_path, project, invalid):
            pytest.fail()


def test_explore(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DATALAB_HOME", str(tmp_path))
    project = save(tmp_path, "Projet")
    save_dataset(
        tmp_path,
        project,
        "Essai",
        preview("a.csv", b"x,y,g\n1,2,a\n1,2,a\n2,4,b\n3,,b\n"),
    )
    files = {
        p: p.read_bytes() for p in (tmp_path / "datasets").rglob("*") if p.is_file()
    }
    app = AppTest.from_file("../app.py", default_timeout=15).run()
    app.radio[0].set_value("Exploration").run()
    assert app.dataframe[-1].value.shape == (4, 3)
    app.button[0].click().run()
    assert app.metric[0].value == "1"
    for mode in ["Distribution", "Corrélations", "Cible"]:
        app.radio[0].set_value(mode).run()
        assert not app.error and not app.exception
        if mode == "Cible":
            app.selectbox[-1].set_value("g").run()
            assert not app.error and list(app.dataframe[-1].value["Effectif"]) == [2, 2]
        else:
            assert len(app.dataframe) == 2
    app.text_input[0].set_value("G").run()
    assert len(app.dataframe[0].value) == 1
    assert len(files) == 2 and all(p.read_bytes() == data for p, data in files.items())
