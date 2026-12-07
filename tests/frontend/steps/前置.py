"""Given 句型(frontend dsl.md 〈Given 句型〉):每一句做完都以 ① 或 ② 確認前置狀態真的建立了,沒建好是「前置狀態建立失敗」。"""

from __future__ import annotations

import secrets
from datetime import datetime, timedelta

from behave import given

from tests.frontend.support import 卡片頁
from tests.frontend.support.世界 import TEMPLATE_IDS, VISITOR_IPS, card_row
from tests.frontend.support.伺服器 import TAIPEI, iso

FESTIVALS = {"羊年": "yang-2027"}
PREFIX = "前置狀態建立失敗:"


def taipei(text: str) -> datetime:
    """台灣時間 YYYY-MM-DD HH:MM 轉成 YYYY-MM-DDTHH:MM:00+08:00。"""
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=TAIPEI)


def same_moment(world, expected: datetime) -> None:
    actual = world.server.read_clock()
    if actual != expected:
        raise AssertionError(f"{PREFIX}GET /__test__/clock 讀回 {actual.isoformat()},應為 {expected.isoformat()}")


@given('節日 "{festival}" 的卡片失效時間是台灣時間 "{expires}",模板有:')
def step_festival_and_templates(context, festival: str, expires: str) -> None:
    server = context.world.server
    festival_id = FESTIVALS[festival]
    expected_expires = iso(taipei(expires))
    rows = server.query("SELECT name, expires_at FROM festivals WHERE festival_id = :id", id=festival_id)
    if rows != [(festival, expected_expires)]:
        raise AssertionError(f"{PREFIX}節日 {festival} 的資料是 {rows},應為 {[(festival, expected_expires)]}")
    names = [row[0] for row in server.query(
        "SELECT name FROM templates WHERE festival_id = :id ORDER BY sort_order", id=festival_id)]
    expected = [row["模板"] for row in context.table]
    if names != expected:
        raise AssertionError(f"{PREFIX}節日 {festival} 的模板依序是 {names},應為 {expected}")


@given('現在是台灣時間 "{moment}"')
def step_now_is(context, moment: str) -> None:
    world = context.world
    world.set_now(taipei(moment))
    same_moment(world, world.now)


@given("時間過了 {minutes:d} 分鐘")
def step_time_passes(context, minutes: int) -> None:
    world = context.world
    world.set_now(world.now + timedelta(minutes=minutes))
    same_moment(world, world.now)


@given('有一張用模板 "{template}" 做的卡:')
def step_card_exists(context, template: str) -> None:
    world = context.world
    row = context.table[0]
    card_id = secrets.token_urlsafe(16)
    world.server.execute(
        "INSERT INTO cards (card_id, template_id, to_name, from_name, blessing, views, removed, reply_to_card_id, created_at) "
        "VALUES (:id, :template_id, :to_name, :from_name, :blessing, 0, 0, NULL, :created_at)",
        id=card_id, template_id=TEMPLATE_IDS[template], to_name=row["給誰"], from_name=row["從誰"],
        blessing=row["祝福"], created_at=iso(world.now),
    )
    world.cards[f"{row['從誰']}給{row['給誰']}"] = card_id
    expected = (card_id, TEMPLATE_IDS[template], row["給誰"], row["從誰"], row["祝福"], 0, 0, None, iso(world.now))
    actual = card_row(world, card_id)
    if actual != expected:
        raise AssertionError(f"{PREFIX}cards 讀回 {actual},應為 {expected}")


@given('"{visitor}" 已從 "{card_name}" 的卡按了 "回一張"')
def step_pressed_reply(context, visitor: str, card_name: str) -> None:
    卡片頁.press_reply(context.world, visitor, card_name)


@given('"{visitor}" 在過去 1 分鐘內已經做了 {count:d} 張卡')
def step_made_cards_in_last_minute(context, visitor: str, count: int) -> None:
    world = context.world
    now = world.now
    before = world.server.card_count()
    context_of = world.visitor(visitor).context
    world.set_now(now - timedelta(seconds=30))
    same_moment(world, now - timedelta(seconds=30))
    for index in range(1, count + 1):
        response = context_of.request.post(
            world.url("/api/cards"),
            headers={"CF-Connecting-IP": VISITOR_IPS[visitor]},
            data={"templateId": "three-yang", "toName": f"測試收件人{index}", "fromName": visitor,
                  "blessing": "新年快樂", "turnstileToken": "XXXX.DUMMY.TOKEN.XXXX"},
        )
        if response.status != 201:
            raise AssertionError(f"{PREFIX}第 {index} 張卡的 POST /api/cards 回 {response.status},應為 201")
    world.set_now(now)
    same_moment(world, now)
    made = world.server.card_count() - before
    if made != count:
        raise AssertionError(f"{PREFIX}cards 多了 {made} 筆,應為 {count} 筆")
