"""Фильтрация и отбор объявлений."""

from __future__ import annotations

import re
from typing import Iterable

from .config import (
    ALLOWED_LOCATION_PATTERNS,
    BAD_CONDITION_PATTERNS,
    NEW_CONDITION_PATTERNS,
    TOP_N,
)
from .models import RawItem
from .utils import clean_text, make_key


def is_allowed_location(location: str, allow_missing: bool) -> bool:
    """
    Проверка, что объявление относится к Москве и Московской области.

    Если регион в карточке отсутствует, поведение зависит от allow_missing.
    """
    loc = clean_text(location).lower()

    if not loc:
        return allow_missing

    return any(
        re.search(pattern, loc, re.IGNORECASE)
        for pattern in ALLOWED_LOCATION_PATTERNS
    )


def is_new_condition(condition: str, allow_missing: bool) -> bool:
    """
    Проверка, что состояние товара — новое.

    Если состояние отсутствует, поведение зависит от allow_missing.
    """
    cond = clean_text(condition).lower()

    if not cond:
        return allow_missing

    if any(re.search(pattern, cond, re.IGNORECASE) for pattern in BAD_CONDITION_PATTERNS):
        return False

    return any(
        re.search(pattern, cond, re.IGNORECASE)
        for pattern in NEW_CONDITION_PATTERNS
    )


def deduplicate(items: Iterable[RawItem]) -> list[RawItem]:
    """
    Удаляет дубли объявлений.
    """
    seen: set[str] = set()
    unique_items: list[RawItem] = []

    for item in items:
        key = make_key(item.url, item.title, item.price)

        if key in seen:
            continue

        seen.add(key)
        unique_items.append(item)

    return unique_items


def select_best(
    items: Iterable[RawItem],
    allow_missing_condition: bool,
    allow_missing_location: bool,
) -> list[RawItem]:
    """
    Отбирает подходящие объявления:

    - только новое состояние;
    - только Москва и Московская область;
    - только объявления с числовой ценой;
    - без дублей;
    - сортировка по возрастанию цены;
    - не более TOP_N объявлений.
    """
    unique_items = deduplicate(items)
    suitable: list[RawItem] = []

    for item in unique_items:
        # Объявления без числовой цены не участвуют в выборе самых дешёвых.
        if item.price is None:
            continue

        if not is_new_condition(item.condition, allow_missing_condition):
            continue

        if not is_allowed_location(item.location, allow_missing_location):
            continue

        suitable.append(item)

    suitable.sort(key=lambda item: (item.price, item.title or "", item.url))

    return suitable[:TOP_N]