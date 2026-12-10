"""Extract product records from the fixed HTML catalog format."""

import argparse
import csv
import re
from decimal import Decimal
from html import unescape
from pathlib import Path


CARD = re.compile(
    r'<article\b[^>]*\bclass\s*=\s*["\']product["\'][^>]*>'
    r'(?P<body>.*?)</article\s*>',
    re.IGNORECASE | re.DOTALL,
)
FIELDS = {
    "name": re.compile(r'<h2\b[^>]*>(.*?)</h2\s*>', re.I | re.S),
    "sku": re.compile(r'<span\b[^>]*\bclass\s*=\s*["\']sku["\'][^>]*>(.*?)</span\s*>', re.I | re.S),
    "price": re.compile(r'<span\b[^>]*\bclass\s*=\s*["\']price["\'][^>]*>(.*?)</span\s*>', re.I | re.S),
    "availability": re.compile(r'<span\b[^>]*\bclass\s*=\s*["\']availability["\'][^>]*>(.*?)</span\s*>', re.I | re.S),
}
TAG = re.compile(r'<[^>]+>')
SPACE = re.compile(r'\s+')
VALIDATORS = {
    "name": re.compile(r'[^<>\r\n]{1,120}'),
    "sku": re.compile(r'[A-Z]{2}-[0-9]{4}'),
    "price": re.compile(r'(?P<rubles>[0-9]+|[0-9]{1,3}(?: [0-9]{3})+)(?:,(?P<kopecks>[0-9]{2}))?\s*₽'),
    "availability": re.compile(r'В наличии|Нет в наличии', re.I),
}
COLUMNS = ("name", "sku", "price_rub", "availability")


def clean_text(value: str) -> str:
    """Remove inline tags, decode HTML entities and normalize whitespace."""
    return SPACE.sub(" ", unescape(TAG.sub("", value))).strip()


def parse_catalog(source: str) -> tuple[list[dict[str, str]], list[str]]:
    """Return valid rows and diagnostics for rejected product cards."""
    rows: list[dict[str, str]] = []
    errors: list[str] = []
    seen: set[str] = set()
    for number, card in enumerate(CARD.finditer(source), 1):
        values: dict[str, str] = {}
        for field, pattern in FIELDS.items():
            matches = pattern.findall(card.group("body"))
            if len(matches) != 1:
                errors.append(f"Карточка {number}: поле {field} отсутствует или повторяется")
                break
            value = clean_text(matches[0])
            if VALIDATORS[field].fullmatch(value) is None:
                errors.append(f"Карточка {number}: неверное поле {field}: {value!r}")
                break
            values[field] = value
        else:
            if values["sku"] in seen:
                errors.append(f"Карточка {number}: повтор артикула {values['sku']}")
                continue
            price = Decimal(values["price"].replace("₽", "").replace(" ", "").replace(",", "."))
            rows.append({
                "name": values["name"],
                "sku": values["sku"],
                "price_rub": f"{price:.2f}",
                "availability": values["availability"].capitalize(),
            })
            seen.add(values["sku"])
    if not rows and not errors:
        errors.append("Карточки товаров не найдены")
    return rows, errors


def write_csv(path: Path, rows: list[dict[str, str]]) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=COLUMNS, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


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


if __name__ == "__main__":
    main()
