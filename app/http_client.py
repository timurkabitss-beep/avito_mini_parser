"""HTTP-клиент для получения страниц."""

from __future__ import annotations

import logging

import requests

from .config import HEADERS

logger = logging.getLogger(__name__)


def fetch_html(url: str, timeout: float) -> str:
    """
    Загружает HTML-страницу по URL.

    Не обходит CAPTCHA, авторизацию или блокировки.
    Если Avito возвращает 401/403/429, будет вызвана ошибка.
    """
    logger.debug("HTTP GET: %s", url)

    response = requests.get(url, headers=HEADERS, timeout=timeout)

    if response.status_code in {401, 403, 429}:
        raise PermissionError(f"Avito вернул HTTP {response.status_code}")

    response.raise_for_status()
    return response.text