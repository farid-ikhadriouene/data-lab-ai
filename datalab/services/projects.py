from pathlib import Path

from datalab.config import UserError
from datalab.storage.catalog import save_project
from datalab.validation import valid_name


def save(
    root: Path,
    name: str,
    description: str = "",
    objective: str = "",
    identifier: int | None = None,
) -> int:
    if any(len(s) > 4000 or "\0" in s for s in (description, objective)):
        raise UserError("Description ou objectif invalide (4 000 caractères maximum).")
    return save_project(
        root, valid_name(name), description.strip(), objective.strip(), identifier
    )
