"""Тесты парсера."""

import unittest

from app.parser import parse_items

TEST_HTML = """
<article class="item-card" data-condition="Новое" data-location="Москва">
    <h3 class="title">
        <a href="/moskva/zapchasti/test-1000001">Test item</a>
    </h3>
    <div class="price">1 000 ₽</div>
    <div class="location">Москва</div>
    <div class="condition">Новое</div>
</article>
"""


class TestParser(unittest.TestCase):
    def test_parse_items(self) -> None:
        items = parse_items(TEST_HTML, "https://www.avito.ru/moskva_i_mo")

        self.assertEqual(len(items), 1)
        self.assertEqual(items[0].title, "Test item")
        self.assertEqual(items[0].price, 1000)
        self.assertEqual(items[0].location, "Москва")
        self.assertEqual(items[0].condition, "Новое")
        self.assertEqual(
            items[0].url,
            "https://www.avito.ru/moskva/zapchasti/test-1000001",
        )


if __name__ == "__main__":
    unittest.main()