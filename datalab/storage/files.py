from pathlib import Path
from shutil import rmtree
from uuid import uuid4

import pandas as pd

from datalab.storage.catalog import catalog, register


def persist(
    root: Path,
    project: int,
    name: str,
    digest: str,
    metadata: tuple,
    data: bytes,
    frame: pd.DataFrame,
    fmt: str,
) -> int:
    folder = None
    try:
        with catalog(root) as db:
            relative = Path("datasets") / str(project) / uuid4().hex
            identifier = register(
                db,
                project,
                name,
                digest,
                (*metadata, (relative / "data.parquet").as_posix()),
            )
            parent = root / relative.parent
            parent.mkdir(exist_ok=True)
            if parent.resolve() != root.resolve() / relative.parent:
                raise OSError("Chemin de stockage non autorisé")
            target = root / relative
            target.mkdir()
            folder = target
            (folder / f"source.{fmt}").write_bytes(data)
            frame.to_parquet(folder / "data.parquet", engine="pyarrow", index=False)
        return identifier
    except BaseException:
        # Seul le répertoire neuf de cette transaction peut être annulé.
        if folder is not None:
            rmtree(folder)
        raise
