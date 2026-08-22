"""Сохранение результата в Excel или CSV."""

from __future__ import annotations

from pathlib import Path
from typing import Sequence

import pandas as pd

from .config import OUTPUT_COLUMNS
from .models import ResultRow


def save_rows(rows: Sequence[ResultRow], output_path: str | Path) -> None:
    """
    Сохраняет строки результата в XLSX или CSV.

    Цена и место по цене сохраняются как числа.
    """
    data = [row.to_dict() for row in rows]

    df = pd.DataFrame(data, columns=OUTPUT_COLUMNS)

    # Сохраняем цену и место как числа, но допускаем пустые значения.
    df["Цена"] = df["Цена"].astype("Int64")
    df["Место по цене"] = df["Место по цене"].astype("Int64")

    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.suffix.lower() == ".xlsx":
        df.to_excel(path, index=False)
    else:
        df.to_csv(path, index=False, encoding="utf-8-sig")