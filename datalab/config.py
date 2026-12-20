import os
from pathlib import Path


def storage_root() -> Path:
    return Path(
        os.getenv("DATALAB_HOME") or Path(__file__).resolve().parents[1] / "local"
    )
