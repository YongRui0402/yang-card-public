"""取得「現在」(台灣時間 UTC+8);測試以 set_mock_time 凍結時間,正式環境不呼叫它。"""

from __future__ import annotations

from datetime import datetime

from app.domain.card import TAIPEI


class Clock:
    def __init__(self) -> None:
        self._frozen: datetime | None = None

    def now(self) -> datetime:
        if self._frozen is not None:
            return self._frozen
        return datetime.now(TAIPEI).replace(microsecond=0)

    def set_mock_time(self, when: datetime) -> None:
        if when.tzinfo is None:
            when = when.replace(tzinfo=TAIPEI)
        self._frozen = when.astimezone(TAIPEI).replace(microsecond=0)

    def reset_time(self) -> None:
        self._frozen = None
