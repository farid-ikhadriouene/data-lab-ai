import logging
import sqlite3
from pathlib import Path

from datalab.storage.catalog import read_counts


def indicators(root: Path) -> dict[str, int] | None:
    try:
        return read_counts(root)
    except (OSError, sqlite3.Error) as error:
        logging.getLogger(__name__).error(
            "Catalogue inaccessible (%s)", type(error).__name__
        )
        return None
