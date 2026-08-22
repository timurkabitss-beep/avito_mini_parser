"""Модели данных."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class ArticleTask:
    article: str
    name: str
    query: str


@dataclass(frozen=True)
class RawItem:
    title: str
    price: Optional[int]
    location: str
    condition: str
    url: str


@dataclass(frozen=True)
class ResultRow:
    article: str
    query: str
    title: str = ""
    price: Optional[int] = None
    location: str = ""
    condition: str = ""
    url: str = ""
    rank: Optional[int] = None
    checked_at: str = ""
    status: str = ""

    @classmethod
    def ok(
        cls,
        article: str,
        query: str,
        item: RawItem,
        rank: int,
        checked_at: str,
    ) -> ResultRow:
        return cls(
            article=article,
            query=query,
            title=item.title,
            price=item.price,
            location=item.location or "Москва и Московская область",
            condition=item.condition,
            url=item.url,
            rank=rank,
            checked_at=checked_at,
            status="ок",
        )

    @classmethod
    def not_found(cls, article: str, query: str, checked_at: str) -> ResultRow:
        return cls(
            article=article,
            query=query,
            checked_at=checked_at,
            status="не найдено",
        )

    @classmethod
    def error(cls, article: str, query: str, checked_at: str) -> ResultRow:
        return cls(
            article=article,
            query=query,
            checked_at=checked_at,
            status="ошибка",
        )

    def to_dict(self) -> dict[str, object]:
        return {
            "Артикул": self.article,
            "Поисковый запрос": self.query,
            "Заголовок": self.title,
            "Цена": self.price,
            "Город/регион": self.location,
            "Состояние": self.condition,
            "Ссылка": self.url,
            "Место по цене": self.rank,
            "Дата и время проверки": self.checked_at,
            "Статус": self.status,
        }