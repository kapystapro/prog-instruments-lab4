"""Command-line interface for catalog processing."""

import argparse
from pathlib import Path

from .export import write_csv
from .parser import parse_catalog


def main() -> None:
    parser = argparse.ArgumentParser(description="Извлечение товаров из HTML в CSV")
    parser.add_argument("input", nargs="?", type=Path, default=Path("data/catalog.html"))
    parser.add_argument("output", nargs="?", type=Path, default=Path("data/products.csv"))
    args = parser.parse_args()
    rows, errors = parse_catalog(args.input.read_text(encoding="utf-8"))
    write_csv(args.output, rows)
    print(f"Сохранено товаров: {len(rows)}")
    print(f"Ошибок: {len(errors)}")
    for error in errors:
        print(error)
    print(f"CSV: {args.output}")
