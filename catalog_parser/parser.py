"""Extract and validate product cards."""

from decimal import Decimal
from html import unescape

from .patterns import CARD, FIELD_SPECS, SPACE, TAG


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
        for spec in FIELD_SPECS:
            field = spec.name
            matches = spec.extractor.findall(card.group("body"))
            if len(matches) != 1:
                errors.append(f"Карточка {number}: поле {field} отсутствует или повторяется")
                break
            value = clean_text(matches[0])
            if spec.validator.fullmatch(value) is None:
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
