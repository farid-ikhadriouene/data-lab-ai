import os
from pathlib import Path


def storage_root() -> Path:
    return Path(
        os.getenv("DATALAB_HOME") or Path(__file__).resolve().parents[1] / "local"
    )


def limit(key: str, default: int) -> int:
    value = os.getenv("DATALAB_" + key, str(default))
    if not value.isdecimal() or len(value) > 12 or int(value) < 1:
        raise UserError(f"Vérifiez DATALAB_{key} (entier positif).")
    return int(value)


class UserError(ValueError):
    """Message français sans données du fichier, affichable dans Streamlit."""
