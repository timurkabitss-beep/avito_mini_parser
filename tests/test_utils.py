"""Тесты утилит."""

import unittest

from app.utils import canonical_url, make_key, parse_price


class TestUtils(unittest.TestCase):
    def test_parse_price_with_spaces_and_currency(self) -> None:
        self.assertEqual(parse_price("3 200 ₽"), 3200)

    def test_parse_price_with_decimal(self) -> None:
        self.assertEqual(parse_price("1 234,56 руб."), 1234)

    def test_parse_price_without_digits(self) -> None:
        self.assertIsNone(parse_price("Цена по запросу"))

    def test_canonical_url_removes_query(self) -> None:
        url = "https://www.avito.ru/moskva/zapchasti/item-123456?utm_source=x"
        self.assertEqual(
            canonical_url(url),
            "https://www.avito.ru/moskva/zapchasti/item-123456",
        )

    def test_make_key_prefers_avito_id(self) -> None:
        key = make_key(
            "https://www.avito.ru/moskva/zapchasti/item-1234567",
            "Title",
            100,
        )
        self.assertEqual(key, "id:1234567")


if __name__ == "__main__":
    unittest.main()