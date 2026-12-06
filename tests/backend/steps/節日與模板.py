"""Given 節日 "{節日}" 的卡片失效時間是台灣時間 "{失效時間}",模板有:"""

from __future__ import annotations

from behave import given

FESTIVALS = {"羊年": "yang-2027"}


@given('節日 "{festival}" 的卡片失效時間是台灣時間 "{expires}",模板有:')
def step_festival_and_templates(context, festival: str, expires: str) -> None:
    festival_id = FESTIVALS[festival]
    expected_expires = expires.replace(" ", "T") + ":00+08:00"
    rows = context.sf.db.query(
        "SELECT name, expires_at FROM festivals WHERE festival_id = :festival_id", festival_id=festival_id
    )
    if rows != [(festival, expected_expires)]:
        raise AssertionError(f"前置狀態建立失敗:節日 {festival} 的資料是 {rows},應為 {[(festival, expected_expires)]}")
    names = [row[0] for row in context.sf.db.query(
        "SELECT name FROM templates WHERE festival_id = :festival_id ORDER BY sort_order", festival_id=festival_id
    )]
    expected = [row["模板"] for row in context.table]
    if names != expected:
        raise AssertionError(f"前置狀態建立失敗:節日 {festival} 的模板依序是 {names},應為 {expected}")
