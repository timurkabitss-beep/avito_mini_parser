"""Сервисный слой: обработка артикулов."""

from __future__ import annotations

import logging
from pathlib import Path
from urllib.parse import quote

from .config import ARTICLES, EXTRA_QUERY, REGION_PATH, SEARCH_URL_TEMPLATE
from .filters import select_best
from .http_client import fetch_html
from .models import ArticleTask, ResultRow
from .parser import parse_items
from .utils import now_iso

logger = logging.getLogger(__name__)


def get_tasks() -> list[ArticleTask]:
    """
    Возвращает список артикулов для обработки.
    """
    return [
        ArticleTask(article=article, name=name, query=article)
        for article, name in ARTICLES.items()
    ]


def build_search_url(query: str) -> str:
    """
    Формирует поисковый URL Avito.

    Регион задаётся через REGION_PATH.
    Дополнительные параметры можно передать через EXTRA_QUERY.
    """
    url = SEARCH_URL_TEMPLATE.format(region=REGION_PATH, query=quote(query))

    extra = EXTRA_QUERY.strip().lstrip("&")

    if extra:
        url = f"{url}&{extra}"

    return url


def read_fixture(article: str, fixtures_dir: str | Path) -> str:
    """
    Читает сохранённый HTML-файл для артикула.
    """
    path = Path(fixtures_dir) / f"{article}.html"

    if not path.exists():
        raise FileNotFoundError(f"Не найден файл фикстуры: {path}")

    return path.read_text(encoding="utf-8")


def process_task(
    task: ArticleTask,
    offline: bool,
    fixtures_dir: str | Path,
    timeout: float,
    allow_missing_condition: bool,
    strict_location: bool,
) -> list[ResultRow]:
    """
    Обрабатывает один артикул:

    - получает HTML;
    - парсит объявления;
    - фильтрует;
    - возвращает строки результата.
    """
    checked_at = now_iso()

    try:
        if offline:
            html_text = read_fixture(task.article, fixtures_dir)
            base_url = f"https://www.avito.ru/{REGION_PATH}"
        else:
            search_url = build_search_url(task.query)
            html_text = fetch_html(search_url, timeout)
            base_url = search_url

        items = parse_items(html_text, base_url)

        selected = select_best(
            items,
            allow_missing_condition=allow_missing_condition,
            allow_missing_location=not strict_location,
        )

        if not selected:
            logger.info("Артикул %s: подходящих объявлений не найдено", task.article)
            return [ResultRow.not_found(task.article, task.query, checked_at)]

        return [
            ResultRow.ok(
                article=task.article,
                query=task.query,
                item=item,
                rank=rank,
                checked_at=checked_at,
            )
            for rank, item in enumerate(selected, start=1)
        ]

    except Exception:
        logger.exception("Ошибка обработки артикула: %s", task.article)
        return [ResultRow.error(task.article, task.query, checked_at)]