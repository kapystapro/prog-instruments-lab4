"""CSV export for validated product records."""

import csv
from pathlib import Path


COLUMNS = ("name", "sku", "price_rub", "availability")


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)
