import re
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

from datalab.config import UserError


@contextmanager
def open_dataset(root: Path, project: int, relative: str) -> Iterator[pq.ParquetFile]:
    if not re.fullmatch(
        rf"datasets/{project}/[0-9a-f]{{32}}/data\.parquet", relative or ""
    ):
        raise UserError("Chemin de jeu invalide.")
    path = root.resolve() / relative
    if path.resolve() != path or not path.is_file():
        raise UserError("Parquet absent ou chemin non autorisé.")
    with pq.ParquetFile(path) as file:
        yield file


def read_columns(
    file: pq.ParquetFile, columns: list[str], limit: int = 50000
) -> pd.DataFrame:
    size = min(limit, max(1, 1000000 // len(columns)))
    batch = next(file.iter_batches(batch_size=size, columns=columns), None)
    if batch is None:
        raise UserError("Ce jeu est vide.")
    return batch.select(columns).to_pandas(
        types_mapper=pd.ArrowDtype, ignore_metadata=True
    )
