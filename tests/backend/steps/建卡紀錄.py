"""Then 卡片 "{卡片識別碼}" 的回卡數是 {張數}、Then 建卡紀錄仍是 {張數} 筆"""

from __future__ import annotations

from behave import then


@then('卡片 "{card_id}" 的回卡數是 {count:d}')
def step_reply_count(context, card_id: str, count: int) -> None:
    actual = context.sf.db.query("SELECT COUNT(*) FROM cards WHERE reply_to_card_id = :id", id=card_id)[0][0]
    assert actual == count, f"卡片 {card_id} 的回卡數是 {actual},應為 {count}"


@then("建卡紀錄仍是 {count:d} 筆")
def step_creation_log_count(context, count: int) -> None:
    actual = context.sf.db.query("SELECT COUNT(*) FROM creation_logs")[0][0]
    assert actual == count, f"建卡紀錄是 {actual} 筆,應為 {count} 筆"
