from pathlib import Path

from datalab.config import UserError, limit

FORMATS = ["csv", "xls", "xlsx", "parquet", "xpt"]


def valid_name(value: str) -> str:
    name = value.strip()
    if (
        not name
        or len(name) > 160
        or not value.isprintable()
        or name in (".", "..")
        or any(c in name for c in '/\\:*?"<>|')
    ):
        raise UserError(
            "Nom invalide (1 à 160 caractères, sans chemin ni caractère réservé)."
        )
    return name


def validate(filename: str, data: bytes) -> str:
    fmt = Path(filename).suffix.lower()[1:]
    if valid_name(filename) != filename or fmt not in FORMATS:
        raise UserError("Nom ou extension de fichier invalide.")
    if not data or len(data) > limit("MAX_MB", 50) * 1024**2:
        raise UserError("Fichier vide ou trop volumineux.")
    return fmt
