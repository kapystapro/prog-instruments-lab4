"""Regression tests for the original catalog behavior."""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from main import parse_catalog
from test_parser import card


ROOT = Path(__file__).resolve().parents[1]


class RegressionTests(unittest.TestCase):
    def test_first_error_is_reported_in_schema_order(self):
        rows, errors = parse_catalog(card(sku="bad", price="bad"))
        self.assertEqual(rows, [])
        self.assertEqual(errors, ["Карточка 1: неверное поле sku: 'bad'"])

    def test_repeated_field(self):
        source = card().replace("</h2>", "</h2><h2>Другое название</h2>")
        rows, errors = parse_catalog(source)
        self.assertEqual(rows, [])
        self.assertEqual(errors, ["Карточка 1: поле name отсутствует или повторяется"])

    def test_rejected_card_does_not_reserve_sku(self):
        rows, errors = parse_catalog(card(price="bad") + card())
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0]["sku"], "AB-1234")
        self.assertEqual(errors, ["Карточка 1: неверное поле price: 'bad'"])

    def test_cli_and_csv_match_original_fixture(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "products.csv"
            result = subprocess.run(
                [sys.executable, str(ROOT / "main.py"), str(ROOT / "data/catalog.html"), str(output)],
                check=True,
                capture_output=True,
                text=True,
                encoding="utf-8",
            )
            self.assertEqual(result.stdout.splitlines(), [
                "Сохранено товаров: 6",
                "Ошибок: 3",
                "Карточка 7: неверное поле price: '12,5 ₽'",
                "Карточка 8: неверное поле sku: 'abc123'",
                "Карточка 9: поле availability отсутствует или повторяется",
                f"CSV: {output}",
            ])
            self.assertEqual(output.read_bytes(), (ROOT / "data/products.csv").read_bytes())


if __name__ == "__main__":
    unittest.main()
