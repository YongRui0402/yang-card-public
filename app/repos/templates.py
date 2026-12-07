"""模板與節日的存取(模3 storage,L1)。"""

from __future__ import annotations

from sqlalchemy import Engine, text

from app.domain.card import Festival, Template, parse_time


class TemplateRepo:
    def __init__(self, engine: Engine) -> None:
        self._engine = engine

    def find(self, template_id: str) -> Template | None:
        with self._engine.connect() as connection:
            row = connection.execute(
                text(
                    "SELECT t.template_id, t.name, t.preview_image, t.sort_order, f.festival_id, f.name, f.expires_at "
                    "FROM templates t JOIN festivals f ON f.festival_id = t.festival_id WHERE t.template_id = :id"
                ),
                {"id": template_id},
            ).first()
        if row is None:
            return None
        festival = Festival(row[4], row[5], parse_time(row[6]))
        return Template(row[0], row[1], row[2], row[3], festival)

    def current_festival(self) -> Festival:
        """目前節日:失效時間最晚的那個,已結束也照樣回。"""
        with self._engine.connect() as connection:
            row = connection.execute(
                text("SELECT festival_id, name, expires_at FROM festivals ORDER BY expires_at DESC LIMIT 1")
            ).one()
        return Festival(row[0], row[1], parse_time(row[2]))

    def list_templates(self, festival_id: str) -> list[Template]:
        """節日底下的模板,依 sort_order 排序。"""
        with self._engine.connect() as connection:
            rows = connection.execute(
                text(
                    "SELECT t.template_id, t.name, t.preview_image, t.sort_order, f.festival_id, f.name, f.expires_at "
                    "FROM templates t JOIN festivals f ON f.festival_id = t.festival_id "
                    "WHERE f.festival_id = :id ORDER BY t.sort_order"
                ),
                {"id": festival_id},
            ).all()
        return [Template(row[0], row[1], row[2], row[3], Festival(row[4], row[5], parse_time(row[6]))) for row in rows]
