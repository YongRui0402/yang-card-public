"""建卡的速率限制(模4 application):同一來源最近 1 分鐘與 24 小時的建卡成功次數。"""

from __future__ import annotations

import hashlib
import hmac
import math
from datetime import datetime, timedelta

from app.repos.creation_logs import CreationLogRepo
from app.routes.errors import RequestRejected
from app.services.clock import Clock

PER_MINUTE_LIMIT = 5
PER_DAY_LIMIT = 50
RETENTION = timedelta(days=7)


class RateLimiter:
    def __init__(self, log: CreationLogRepo, clock: Clock, source_hash_key: str) -> None:
        self._log = log
        self._clock = clock
        self._key = source_hash_key

    def _source_hash(self, source_ip: str) -> str:
        return hmac.new(self._key.encode("utf-8"), source_ip.encode("utf-8"), hashlib.sha256).hexdigest()

    def check(self, source_ip: str) -> None:
        now = self._clock.now()
        source_hash = self._source_hash(source_ip)
        for window, limit, code in (
            (timedelta(minutes=1), PER_MINUTE_LIMIT, "RATE_LIMITED_PER_MINUTE"),
            (timedelta(days=1), PER_DAY_LIMIT, "RATE_LIMITED_PER_DAY"),
        ):
            recent = self._log.list_since(source_hash, now - window)
            if len(recent) >= limit:
                raise RequestRejected(code, retry_after=_seconds_until_free(recent[0], window, now))

    def record(self, source_ip: str) -> None:
        now = self._clock.now()
        self._log.add(self._source_hash(source_ip), now)
        self._log.delete_before(now - RETENTION)


def _seconds_until_free(earliest: datetime, window: timedelta, now: datetime) -> int:
    """到最早一筆計數離開視窗為止的秒數,至少 1。"""
    return max(1, math.ceil((earliest + window - now).total_seconds()))
