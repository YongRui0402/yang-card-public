"""建卡紀錄(速率限制用)的存取(模3 storage,L1)。"""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import Engine, text

from app.domain.card import format_time, parse_time


class CreationLogRepo:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def list_since(self, source_hash: str, since: datetime) -> list[datetime]:
        with self._engine.connect() as connection:
            rows = connection.execute(
                text(
                    "SELECT created_at FROM creation_logs WHERE source_hash = :source_hash AND created_at > :since "
                    "ORDER BY created_at"
                ),
                {"source_hash": source_hash, "since": format_time(since)},
            )
            return [parse_time(row[0]) for row in rows]

    def add(self, source_hash: str, created_at: datetime) -> None:
        with self._engine.begin() as connection:
            connection.execute(
                text("INSERT INTO creation_logs (source_hash, created_at) VALUES (:source_hash, :created_at)"),
                {"source_hash": source_hash, "created_at": format_time(created_at)},
            )

    def delete_before(self, before: datetime) -> None:
        with self._engine.begin() as connection:
            connection.execute(
                text("DELETE FROM creation_logs WHERE created_at < :before"), {"before": format_time(before)}
            )
