"""「回一張」的 When 與 Then(frontend dsl.md 〈When 句型〉〈Then 句型〉)。"""

from __future__ import annotations

from urllib.parse import parse_qs, urlsplit

from behave import given, then, when

from tests.frontend.support.世界 import WAIT_MS, card_row, wait_or_stall


@when('"{visitor}" 在 "{card_name}" 的卡按 "回一張"')
def step_press_reply(context, visitor: str, card_name: str) -> None:
    world = context.world
    action = world.begin_action(context.step_sentence, visitor, card_name)
    page = world.visitor(visitor).page
    wait_or_stall(action, "#reply 可以按", lambda: page.locator("#reply").click())
    wait_or_stall(action, "#maker 看得見", lambda: page.locator("#maker").wait_for(state="visible"))
    world.end_action(action)


@then('"{visitor}" 看到做卡頁已經填好給 "{to_name}"、從 "{from_name}"')
def step_make_page_prefilled(context, visitor: str, to_name: str, from_name: str) -> None:
    world = context.world
    world.stall_check(f"預期做卡頁已經填好給 {to_name!r}、從 {from_name!r}")
    action = world.last_action
    page = world.visitor(visitor).page
    original_id = world.card_id(action.card_name)

    def check() -> None:
        assert page.locator("#maker").is_visible(), "做卡頁 #maker 看不見"
        actual_to = page.locator("#toName").input_value()
        assert actual_to == to_name, f"紅包袋上的 #toName 是 {actual_to!r},應為 {to_name!r}"
        actual_from = page.locator("#fromName").input_value()
        assert actual_from == from_name, f"卡面署名 #fromName 是 {actual_from!r},應為 {from_name!r}"
        blessing = page.locator("#blessing").input_value()
        assert blessing == "", f"#blessing 是 {blessing!r},應為空的"
        reply_to = parse_qs(urlsplit(page.url).query).get("replyTo")
        assert reply_to == [original_id], f"網址的 replyTo 是 {reply_to},應為 {[original_id]}"

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 送出的卡標明回覆 "{card_name}" 的卡')
def step_reply_recorded(context, visitor: str, card_name: str) -> None:
    world = context.world
    world.stall_check(f"預期送出的卡標明回覆 {card_name!r} 的卡")
    action = world.last_action
    page = world.visitor(visitor).page
    original_id = world.card_id(card_name)

    def check() -> None:
        assert page.locator('[data-state="created"]').is_visible(), '建成功畫面 [data-state="created"] 看不見'
        posts = world.log.since(action.start_seq, action.visitor, "POST", "/api/cards")
        assert len(posts) == 1, f"POST /api/cards 送出 {len(posts)} 次,應恰好 1 次"
        post = posts[0]
        sent = (post.request_json() or {}).get("replyToCardId")
        assert sent == original_id, f"請求本文的 replyToCardId 是 {sent!r},應為 {original_id!r}"
        assert post.status == 201, f"POST /api/cards 回 {post.status},應為 201"
        card_id = (post.response or {}).get("cardId") if isinstance(post.response, dict) else None
        assert card_id, "建卡回應沒有 cardId"
        row = card_row(world, card_id)
        assert row is not None, f"cards 找不到 {card_id}"
        assert row[7] == original_id, f"cards.reply_to_card_id 是 {row[7]!r},應為 {original_id!r}"

    world.eventually(check, WAIT_MS)


@given('"{visitor}" 已把做卡頁的 "{field}" 改成 "{value}"')
def step_changed_field(context, visitor: str, field: str, value: str) -> None:
    from tests.frontend.steps.做卡 import FIELDS, INPUTS

    world = context.world
    page = world.visitor(visitor).page
    selector, _ = FIELDS[field]
    others = {other: page.locator(other).input_value() for other in INPUTS if other != selector}
    page.locator(selector).fill(value)
    actual = page.locator(selector).input_value()
    assert actual == value, f"前置狀態建立失敗:{selector} 的值是 {actual!r},應為 {value!r}"
    for other, before in others.items():
        after = page.locator(other).input_value()
        assert after == before, f"前置狀態建立失敗:{other} 的值從 {before!r} 變成 {after!r}"
