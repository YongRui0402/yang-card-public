"""卡片、模板與節日(模1 card domain,L0):不依賴任何 I/O。"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum

TAIPEI = timezone(timedelta(hours=8))


def format_time(value: datetime) -> str:
    """台灣時間 ISO 8601 文字,到秒、固定 +08:00(plan.md Q39)。"""
    return value.astimezone(TAIPEI).replace(microsecond=0).isoformat()


def parse_time(text: str) -> datetime:
    return datetime.fromisoformat(text)


class CardStatus(Enum):
    NORMAL = "normal"
    REMOVED = "removed"
    EXPIRED = "expired"


@dataclass(frozen=True)
class Festival:
    festival_id: str
    name: str
    expires_at: datetime

    def is_ended(self, now: datetime) -> bool:
        return now > self.expires_at


@dataclass(frozen=True)
class Template:
    template_id: str
    name: str
    preview_image: str
    sort_order: int
    festival: Festival


@dataclass(frozen=True)
class Card:
    card_id: str
    template: Template
    to_name: str
    from_name: str
    blessing: str
    views: int
    removed: bool
    reply_to_card_id: str | None
    created_at: datetime

    def status(self, now: datetime) -> CardStatus:
        """已被移除優先於已過期(plan.md Q12)。"""
        if self.removed:
            return CardStatus.REMOVED
        if self.template.festival.is_ended(now):
            return CardStatus.EXPIRED
        return CardStatus.NORMAL
