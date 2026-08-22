"""Тесты фильтрации."""

import unittest

from app.filters import select_best
from app.models import RawItem


class TestFilters(unittest.TestCase):
    def test_select_only_new_allowed_and_cheapest(self) -> None:
        items = [
            RawItem(
                title="A",
                price=300,
                location="Москва",
                condition="Новое",
                url="https://www.avito.ru/moskva/a-1000001",
            ),
            RawItem(
                title="B",
                price=100,
                location="Москва",
                condition="Б/у",
                url="https://www.avito.ru/moskva/b-1000002",
            ),
            RawItem(
                title="C",
                price=200,
                location="Санкт-Петербург",
                condition="Новое",
                url="https://www.avito.ru/spb/c-1000003",
            ),
            RawItem(
                title="D",
                price=None,
                location="Москва",
                condition="Новое",
                url="https://www.avito.ru/moskva/d-1000004",
            ),
            RawItem(
                title="E",
                price=100,
                location="Москва",
                condition="Новое",
                url="https://www.avito.ru/moskva/e-1000005",
            ),
            RawItem(
                title="E duplicate",
                price=100,
                location="Москва",
                condition="Новое",
                url="https://www.avito.ru/moskva/e-1000005",
            ),
        ]

        selected = select_best(
            items,
            allow_missing_condition=False,
            allow_missing_location=False,
        )

        self.assertEqual(len(selected), 2)
        self.assertEqual(selected[0].price, 100)
        self.assertEqual(selected[0].url, "https://www.avito.ru/moskva/e-1000005")
        self.assertEqual(selected[1].price, 300)


if __name__ == "__main__":
    unittest.main()