import csv
import tempfile
import unittest
from pathlib import Path

from main import clean_text, parse_catalog, write_csv


def card(sku="AB-1234", price="1 250,50 ₽", name="Товар", availability="В наличии"):
    return (
        f'<article class="product"><h2>{name}</h2>'
        f'<span class="sku">{sku}</span><span class="price">{price}</span>'
        f'<span class="availability">{availability}</span></article>'
    )


class CatalogTests(unittest.TestCase):
    def test_fixture(self):
        source = (Path(__file__).resolve().parents[1] / "data/catalog.html").read_text(encoding="utf-8")
        rows, errors = parse_catalog(source)
        self.assertEqual(len(rows), 6)
        self.assertEqual(len(errors), 3)

    def test_prices(self):
        for price, expected in [("899 ₽", "899.00"), ("1&nbsp;250,50 ₽", "1250.50"), ("3999,00 ₽", "3999.00")]:
            with self.subTest(price=price):
                rows, errors = parse_catalog(card(price=price))
                self.assertFalse(errors)
                self.assertEqual(rows[0]["price_rub"], expected)

    def test_invalid_prices(self):
        for price in ["12,5 ₽", "1 20 ₽", "-500 ₽", "500 USD", "100 ₽ extra"]:
            with self.subTest(price=price):
                rows, errors = parse_catalog(card(price=price))
                self.assertFalse(rows)
                self.assertIn("price", errors[0])

    def test_invalid_sku(self):
        rows, errors = parse_catalog(card(sku="abc123"))
        self.assertFalse(rows)
        self.assertIn("sku", errors[0])

    def test_invalid_availability(self):
        rows, errors = parse_catalog(card(availability="Неизвестно"))
        self.assertFalse(rows)
        self.assertIn("availability", errors[0])

    def test_missing_field(self):
        rows, errors = parse_catalog(card().replace('<span class="availability">В наличии</span>', ""))
        self.assertFalse(rows)
        self.assertIn("availability", errors[0])

    def test_duplicate_sku(self):
        rows, errors = parse_catalog(card() + card())
        self.assertEqual(len(rows), 1)
        self.assertIn("повтор артикула", errors[0])

    def test_html_cleanup(self):
        self.assertEqual(clean_text("  Кабель <b>USB</b>&nbsp;&amp;  адаптер "), "Кабель USB & адаптер")

    def test_no_cards(self):
        rows, errors = parse_catalog("<p>Пустая страница</p>")
        self.assertFalse(rows)
        self.assertTrue(errors)

    def test_csv(self):
        rows, _ = parse_catalog(card(name="Товар; аксессуар"))
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "result.csv"
            write_csv(path, rows)
            with path.open(encoding="utf-8-sig", newline="") as file:
                self.assertEqual(list(csv.DictReader(file, delimiter=";")), rows)


if __name__ == "__main__":
    unittest.main()
