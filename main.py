"""Точка входа приложения."""

from __future__ import annotations

import argparse
import logging
import time

from app.config import (
    DEFAULT_FIXTURES_DIR,
    DEFAULT_OUTPUT,
    DELAY_SECONDS,
    REQUEST_TIMEOUT,
)
from app.exporter import save_rows
from app.service import get_tasks, process_task


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Мини-парсер объявлений Avito для тестового задания."
    )

    parser.add_argument(
        "--offline",
        action="store_true",
        help="Использовать сохранённые HTML-файлы вместо запросов к Avito.",
    )

    parser.add_argument(
        "--fixtures-dir",
        default=DEFAULT_FIXTURES_DIR,
        help="Папка с сохранёнными HTML-файлами. Файлы должны называться по артикулам.",
    )

    parser.add_argument(
        "--output",
        default=DEFAULT_OUTPUT,
        help="Файл результата: result.xlsx или result.csv.",
    )

    parser.add_argument(
        "--timeout",
        type=float,
        default=REQUEST_TIMEOUT,
        help="Таймаут HTTP-запроса в секундах.",
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=DELAY_SECONDS,
        help="Пауза между запросами к Avito в live-режиме.",
    )

    parser.add_argument(
        "--allow-missing-condition",
        action="store_true",
        help=(
            "Разрешить объявления без явно указанного состояния. "
            "Используйте только если поисковый URL заранее отфильтрован по новому состоянию."
        ),
    )

    parser.add_argument(
        "--strict-location",
        action="store_true",
        help="Требовать явного указания региона в карточке объявления.",
    )

    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Включить подробный вывод отладочных сообщений.",
    )

    return parser.parse_args()


def configure_logging(verbose: bool) -> None:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    )


def main() -> None:
    args = parse_args()
    configure_logging(args.verbose)

    logger = logging.getLogger("avito_parser.main")

    tasks = get_tasks()
    rows = []

    for index, task in enumerate(tasks):
        logger.info("Обрабатываю артикул: %s", task.article)

        rows.extend(
            process_task(
                task=task,
                offline=args.offline,
                fixtures_dir=args.fixtures_dir,
                timeout=args.timeout,
                allow_missing_condition=args.allow_missing_condition,
                strict_location=args.strict_location,
            )
        )

        if not args.offline and args.delay > 0 and index < len(tasks) - 1:
            time.sleep(args.delay)

    save_rows(rows, args.output)

    ok_count = sum(1 for row in rows if row.status == "ок")
    not_found_count = sum(1 for row in rows if row.status == "не найдено")
    error_count = sum(1 for row in rows if row.status == "ошибка")

    logger.info("Готово. Всего строк: %s", len(rows))
    logger.info("Найдено объявлений: %s", ok_count)
    logger.info("Статусов «не найдено»: %s", not_found_count)
    logger.info("Статусов «ошибка»: %s", error_count)
    logger.info("Результат сохранён в: %s", args.output)


if __name__ == "__main__":
    main()