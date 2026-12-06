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
