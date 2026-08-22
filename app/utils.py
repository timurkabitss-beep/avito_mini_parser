"""Вспомогательные утилиты."""

from __future__ import annotations

import hashlib
import html as html_lib
import re
from datetime import datetime, timezone
from typing import Optional
from urllib.parse import urlparse


def now_iso() -> str:
    """
    Возвращает текущую дату и время проверки в локальном часовом поясе.
    """
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def clean_text(value: Optional[str]) -> str:
    """
    Убирает лишние пробелы и HTML-экранирование.
    """
    if not value:
        return ""

    text = html_lib.unescape(str(value))
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def parse_price(value: Optional[str]) -> Optional[int]:
    """
    Преобразует цену из текста в число.

    Примеры:
        "3 200 ₽" -> 3200
        "1 234,56 руб." -> 1234
        "Цена по запросу" -> None
    """
    if value is None:
        return None

    text = str(value)
    text = text.replace("\u20bd", "").replace("₽", "")
    text = text.replace("руб.", "").replace("р.", "")

    match = re.search(
        r"\d{1,3}(?:[\s\u00a0\u2009]\d{3})+(?:[.,]\d+)?|\d+(?:[.,]\d+)?",
        text,
    )

    if not match:
        return None

    digits = match.group(0)
    digits = re.sub(r"[\s\u00a0\u2009]", "", digits)
    digits = re.split(r"[.,]", digits, maxsplit=1)[0]

    try:
        return int(digits)
    except ValueError:
        return None


def canonical_url(url: str) -> str:
    """
    Приводит ссылку к каноническому виду без GET-параметров.
    """
    if not url:
        return ""

    parsed = urlparse(url)

    if not parsed.scheme or not parsed.netloc:
        return url

    return f"{parsed.scheme}://{parsed.netloc}{parsed.path}".rstrip("/")


def make_key(url: str, title: str, price: Optional[int]) -> str:
    """
    Создаёт ключ уникальности объявления.

    Сначала пытаемся использовать ID из ссылки Avito,
    затем канонический URL, затем хэш заголовка и цены.
    """
    cu = canonical_url(url)

    if cu:
        match = re.search(r"-(\d{5,})(?:/|\?|$)", cu)
        if match:
            return f"id:{match.group(1)}"
        return f"url:{cu}"

    raw = f"{title}|{price}"
    return "hash:" + hashlib.sha1(raw.encode("utf-8")).hexdigest()