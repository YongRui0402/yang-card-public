"""卡片文字的檢查:必填、長度與網址或聯絡方式(模1 card domain);長度以字素計(research R10)。"""

from __future__ import annotations

from dataclasses import dataclass

import regex

from app.domain.contact_info import contains_contact_info

FIELDS = (
    ("toName", "TO_NAME", 12),
    ("fromName", "FROM_NAME", 12),
    ("blessing", "BLESSING", 50),
)


@dataclass(frozen=True)
class FieldViolation:
    field: str
    code: str


def grapheme_count(text: str) -> int:
    return len(regex.findall(r"\X", text))


def find_violation(to_name: str, from_name: str, blessing: str) -> FieldViolation | None:
    """依給誰 → 從誰 → 祝福的順序,每欄先查必填、再查長度;三欄都過了才依同樣順序查網址與聯絡方式。傳入的值已去除前後空白。"""
    values = (to_name, from_name, blessing)
    for (field, prefix, limit), value in zip(FIELDS, values):
        if not value:
            return FieldViolation(field, f"{prefix}_REQUIRED")
        if grapheme_count(value) > limit:
            return FieldViolation(field, f"{prefix}_TOO_LONG")
    for (field, _prefix, _limit), value in zip(FIELDS, values):
        if contains_contact_info(value):
            return FieldViolation(field, "CONTACT_INFO_NOT_ALLOWED")
    return None
