import pandas as pd
import pyarrow as pa

from datalab.config import UserError


def kind(dtype: pa.DataType) -> str:
    if (
        pa.types.is_nested(dtype)
        or pa.types.is_binary(dtype)
        or pa.types.is_large_binary(dtype)
    ):
        return "Non prise en charge"
    if (
        pa.types.is_integer(dtype)
        or pa.types.is_floating(dtype)
        or pa.types.is_decimal(dtype)
    ):
        return "Numérique"
    if pa.types.is_temporal(dtype):
        return "Temporelle"
    return "Catégorielle"


def finite(series: pd.Series) -> pd.Series:
    values = series.astype("float64")
    return values.where(values.abs() < float("inf"))


def statistics(values: pd.Series) -> dict[str, float]:
    clean = values.dropna()
    if clean.empty:
        return {}
    q1, median, q3 = clean.quantile([0.25, 0.5, 0.75])
    margin = 1.5 * (q3 - q1)
    low, high = q1 - margin, q3 + margin
    return {
        "Effectif fini": len(clean),
        "Moyenne": clean.mean(),
        "Écart-type": clean.std(),
        "Minimum": clean.min(),
        "Q1": q1,
        "Médiane": median,
        "Q3": q3,
        "Maximum": clean.max(),
        "Borne basse": low,
        "Borne haute": high,
        "Atypiques": int((~clean.between(low, high)).sum()),
    }


def frequencies(series: pd.Series) -> pd.Series:
    return series.dropna().astype("string").value_counts()


def correlation(frame: pd.DataFrame) -> pd.DataFrame:
    return frame.apply(finite).corr(min_periods=2)


def duplicates(frame: pd.DataFrame) -> int:
    if any(
        isinstance(t, pd.ArrowDtype) and pa.types.is_nested(t.pyarrow_dtype)
        for t in frame.dtypes
    ):
        raise UserError("Comparaison indisponible pour les types imbriqués.")
    return int(frame.duplicated().sum())
