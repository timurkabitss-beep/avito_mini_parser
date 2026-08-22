"""Разбор HTML-страниц с объявлениями."""

from __future__ import annotations

import re
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from .config import (
    ALLOWED_LOCATION_PATTERNS,
    CARD_SELECTORS,
    CONDITION_SELECTORS,
    LINK_SELECTORS,
    LOCATION_SELECTORS,
    PRICE_SELECTORS,
    TITLE_SELECTORS,
)
from .models import RawItem
from .utils import clean_text, parse_price


def first_text(card, selectors: list[str]) -> str:
    """
    Возвращает первый найденный текст по списку CSS-селекторов.
    Для meta-тегов берёт атрибут content.
    """
    for selector in selectors:
        element = card.select_one(selector)

        if not element:
            continue

        value = element.get("content") or element.get_text(" ", strip=True)
        value = clean_text(value)

        if value:
            return value

    return ""


def extract_title(card) -> str:
    """
    Достаёт заголовок объявления.
    """
    if card.has_attr("data-title"):
        return clean_text(card.get("data-title"))

    for selector in TITLE_SELECTORS:
        element = card.select_one(selector)

        if not element:
            continue

        title = clean_text(element.get_text(" ", strip=True))

        if title:
            return title

    return ""


def extract_url(card, base_url: str) -> str:
    """
    Достаёт ссылку на объявление и делает её абсолютной.
    """
    for selector in LINK_SELECTORS:
        element = card.select_one(selector)

        if element and element.get("href"):
            return urljoin(base_url, str(element.get("href")))

    if card.has_attr("data-url"):
        return urljoin(base_url, str(card.get("data-url")))

    return ""


def extract_location(card) -> str:
    """
    Достаёт город или регион объявления.
    """
    if card.has_attr("data-location"):
        return clean_text(card.get("data-location"))

    location = first_text(card, LOCATION_SELECTORS)

    if location:
        return location

    text = card.get_text(" ", strip=True)

    for pattern in ALLOWED_LOCATION_PATTERNS:
        match = re.search(pattern, text, re.IGNORECASE)

        if match:
            return clean_text(match.group(0))

    return ""


def extract_condition(card) -> str:
    """
    Достаёт состояние товара.
    """
    if card.has_attr("data-condition"):
        return clean_text(card.get("data-condition"))

    condition = first_text(card, CONDITION_SELECTORS)

    if condition:
        return condition

    text = card.get_text(" ", strip=True)

    match = re.search(
        r"(?:Состояние|Condition|state)[:\s]+([A-Za-zА-Яа-яЁё0-9\/\-\s]+?)(?:\s{2,}|[,;]|$)",
        text,
        re.IGNORECASE,
    )

    if match:
        return clean_text(match.group(1))

    return ""


def parse_items(html_text: str, base_url: str) -> list[RawItem]:
    """
    Достаёт карточки объявлений из HTML.
    """
    soup = BeautifulSoup(html_text, "html.parser")

    cards = []

    for selector in CARD_SELECTORS:
        found = soup.select(selector)

        if found:
            cards = found
            break

    items: list[RawItem] = []

    for card in cards:
        title = extract_title(card)
        url = extract_url(card, base_url)

        price_text = first_text(card, PRICE_SELECTORS)

        if not price_text:
            meta_price = card.select_one('meta[itemprop="price"]')

            if meta_price and meta_price.get("content"):
                price_text = clean_text(str(meta_price.get("content")))

        price = parse_price(price_text)
        location = extract_location(card)
        condition = extract_condition(card)

        if not title and not url:
            continue

        items.append(
            RawItem(
                title=title,
                price=price,
                location=location,
                condition=condition,
                url=url,
            )
        )

    return items