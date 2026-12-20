import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from datalab.config import UserError
from datalab.readers import read
from datalab.storage.files import persist
from datalab.validation import valid_name, validate


@dataclass
class Preview:
    filename: str
    data: bytes
    fmt: str
    options: dict
    frame: pd.DataFrame
    schema: pd.DataFrame
    duplicates: int | None


def preview(filename: str, data: bytes, **options: object) -> Preview:
    fmt = validate(filename, data)
    try:
        frame, labels = read(fmt, filename, data, options)
    except (MemoryError, UserError):
        raise
    except Exception as exc:
        raise UserError(
            "Lecture impossible. Vérifiez le format, les paramètres, le contenu et les limites de volume."
        ) from exc
    missing = frame.isna().sum()
    schema = pd.DataFrame(
        {
            "Variable": frame.columns.tolist(),
            "Label": [labels.get(c) for c in frame],
            "Type": frame.dtypes.astype(str).tolist(),
            "Manquantes": missing.tolist(),
            "% manquantes": (100 * missing / len(frame)).round(2).tolist(),
        }
    )
    duplicates = None
    if frame.size <= 1000000:
        try:
            duplicates = int(frame.duplicated().sum())
        except TypeError:
            pass
    return Preview(filename, data, fmt, options, frame, schema, duplicates)


def save_dataset(root: Path, project: int, name: str, item: Preview) -> int:
    validate(item.filename, item.data)
    metadata = (
        item.filename,
        item.fmt,
        len(item.data),
        *item.frame.shape,
        item.schema.to_json(orient="records"),
        json.dumps(item.options),
    )
    return persist(
        root,
        project,
        valid_name(name),
        hashlib.sha256(item.data).hexdigest(),
        metadata,
        item.data,
        item.frame,
        item.fmt,
    )
