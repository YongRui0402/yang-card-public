"""卡片的存取(模3 storage,L1):SQLAlchemy Core 與 SQLite。"""

from __future__ import annotations

from sqlalchemy import Engine, text

from app.domain.card import Card, Festival, Template, format_time, parse_time


class CardRepo:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def find(self, card_id: str) -> Card | None:
        with self._engine.connect() as connection:
            row = connection.execute(
                text(
                    "SELECT c.card_id, c.template_id, c.to_name, c.from_name, c.blessing, c.views, c.removed, "
                    "c.reply_to_card_id, c.created_at, t.name, t.preview_image, t.sort_order, "
                    "f.festival_id, f.name, f.expires_at "
                    "FROM cards c JOIN templates t ON t.template_id = c.template_id "
                    "JOIN festivals f ON f.festival_id = t.festival_id WHERE c.card_id = :id"
                ),
                {"id": card_id},
            ).first()
        if row is None:
            return None
        festival = Festival(row[12], row[13], parse_time(row[14]))
        template = Template(row[1], row[9], row[10], row[11], festival)
        return Card(row[0], template, row[2], row[3], row[4], row[5], bool(row[6]), row[7], parse_time(row[8]))

    def insert(self, card: Card) -> None:
        with self._engine.begin() as connection:
            connection.execute(
                text(
                    "INSERT INTO cards (card_id, template_id, to_name, from_name, blessing, views, removed, "
                    "reply_to_card_id, created_at) VALUES (:card_id, :template_id, :to_name, :from_name, :blessing, "
                    ":views, :removed, :reply_to_card_id, :created_at)"
                ),
                {
                    "card_id": card.card_id,
                    "template_id": card.template.template_id,
                    "to_name": card.to_name,
                    "from_name": card.from_name,
                    "blessing": card.blessing,
                    "views": card.views,
                    "removed": int(card.removed),
                    "reply_to_card_id": card.reply_to_card_id,
                    "created_at": format_time(card.created_at),
                },
            )

    def increment_views(self, card_id: str) -> int:
        """瀏覽數加 1 並回傳加完的值。"""
        with self._engine.begin() as connection:
            return connection.execute(
                text("UPDATE cards SET views = views + 1 WHERE card_id = :id RETURNING views"), {"id": card_id}
            ).scalar_one()

    def mark_removed(self, card_id: str) -> None:
        """removed 設成 1(已經是 1 照樣成立);資料保留。"""
        with self._engine.begin() as connection:
            connection.execute(text("UPDATE cards SET removed = 1 WHERE card_id = :id"), {"id": card_id})
