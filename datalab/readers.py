import csv
from collections.abc import Iterator
from io import BytesIO, TextIOWrapper
from zipfile import ZipFile

import pandas as pd
import pyarrow.parquet as pq
import pyreadstat

from datalab.config import UserError, limit
from datalab.validation import validate


def workbook(filename: str, data: bytes) -> pd.ExcelFile:
    fmt = validate(filename, data)
    if fmt == "xlsx":
        with ZipFile(BytesIO(data)) as book:
            if (
                sum(i.file_size for i in book.infolist())
                > limit("MAX_MB", 50) * 10 * 1024**2
            ):
                raise UserError("Classeur décompressé trop volumineux.")
    return pd.ExcelFile(
        BytesIO(data), engine="calamine" if fmt == "xls" else "openpyxl"
    )


def collect(parts: Iterator[pd.DataFrame], maximum: int) -> pd.DataFrame:
    frames = []
    total = 0
    for part in parts:
        total += part.size
        if total > maximum:
            raise UserError("Limite de cellules dépassée.")
        frames.append(part)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def read(
    fmt: str, filename: str, data: bytes, options: dict
) -> tuple[pd.DataFrame, dict]:
    maximum = limit("MAX_CELLS", 5000000)
    source = BytesIO(data)
    labels = {}
    if fmt == "csv":
        if b"\0" in data:
            raise UserError("Contenu binaire incompatible avec CSV.")
        options.setdefault("encoding", "utf-8-sig")
        if not options.get("sep"):
            first = data.split(b"\n", 1)[0].decode(options["encoding"])
            options["sep"] = csv.Sniffer().sniff(first, delimiters=",;\t|").delimiter
        # Éviter la création implicite d'un index qui ferait perdre une colonne.
        with TextIOWrapper(
            BytesIO(data), encoding=options["encoding"], newline=""
        ) as stream:
            records = csv.reader(stream, delimiter=options["sep"], strict=True)
            width = None
            for record in records:
                if not record:
                    continue
                if width is None:
                    width = len(record)
                    if options.get("header", 0) is not None and (
                        len(set(record)) != width or any(not c.strip() for c in record)
                    ):
                        raise UserError("En-têtes CSV vides ou en double.")
                if len(record) != width:
                    raise UserError(
                        "Nombre de champs CSV irrégulier. Vérifiez le séparateur."
                    )
        with pd.read_csv(source, chunksize=5000, **options) as chunks:
            frame = collect(chunks, maximum)
    elif fmt in ("xlsx", "xls"):
        with workbook(filename, data) as book:
            options.setdefault("sheet_name", book.sheet_names[0])
            frame = pd.read_excel(book, **options)
    elif fmt == "parquet":
        with pq.ParquetFile(source) as file:
            if file.metadata.num_rows * file.metadata.num_columns > maximum:
                raise UserError("Limite de cellules dépassée.")
            frame = collect(
                (
                    batch.to_pandas(types_mapper=pd.ArrowDtype)
                    for batch in file.iter_batches(batch_size=5000)
                ),
                maximum,
            )
    else:
        frame, meta = pyreadstat.read_xport(source)
        labels = meta.column_names_to_labels
    if frame.empty or frame.size > maximum:
        raise UserError("Table vide ou limite de cellules dépassée.")
    frame.columns = frame.columns.map(str)
    if not frame.columns.is_unique or any(not c.strip() for c in frame.columns):
        raise UserError("Noms de colonnes invalides.")
    return frame, labels
