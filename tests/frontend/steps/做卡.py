"""做卡頁的 When 與分享連結、錯誤提示的 Then(frontend dsl.md 〈When 句型〉〈Then 句型〉)。"""

from __future__ import annotations

import re

from behave import then, when

from tests.frontend.support import 做卡頁
from tests.frontend.support.世界 import ABSENT_MS, TEMPLATE_IDS, WAIT_MS, wait_or_stall
from tests.內容寫法 import expand

SHARE_URL = re.compile(r"^https://yang\.test/c/[A-Za-z0-9_-]{22}$")
FIELDS = {  # 列舉(欄位):畫面欄位與建卡回應的 field
    "收件人": ("#toName", "toName"),
    "署名": ("#fromName", "fromName"),
    "祝福": ("#blessing", "blessing"),
}
INPUTS = ("#toName", "#blessing", "#fromName")


def create_posts(world, action):
    """前一個動作期間,這位訪客送出的 POST /api/cards。"""
    return world.log.since(action.start_seq, action.visitor, "POST", "/api/cards")


# --- When ---

@when('"{visitor}" 用模板 "{template}" 做一張卡:')
def step_make_card(context, visitor: str, template: str) -> None:
    world = context.world
    row = context.table[0]
    # dsl.md 共用定義「內容寫法」:在步驟裡把格子的記號換成實際字元再填
    to_name, from_name, blessing = expand(row["給誰"]), expand(row["從誰"]), expand(row["祝福"])
    action = world.begin_action(context.step_sentence, visitor)
    action.submitted = {"to_name": to_name, "from_name": from_name, "blessing": blessing}
    page = world.visitor(visitor).new_page()
    做卡頁.goto(world, page, "/")
    wait_or_stall(action, "頁面 load 事件", lambda: page.wait_for_load_state("load"))
    做卡頁.choose_template(action, page, template)
    做卡頁.fill(action, page, "#toName", to_name)
    做卡頁.fill(action, page, "#blessing", blessing)
    做卡頁.fill(action, page, "#fromName", from_name)
    做卡頁.submit_and_wait(action, page)
    world.end_action(action)


@when('"{visitor}" 選模板 "{template}",寫祝福 "{blessing}" 送出')
def step_choose_and_submit(context, visitor: str, template: str, blessing: str) -> None:
    world = context.world
    action = world.begin_action(context.step_sentence, visitor)
    page = world.visitor(visitor).page
    做卡頁.choose_template(action, page, template)
    做卡頁.fill(action, page, "#blessing", blessing)
    做卡頁.submit_and_wait(action, page)
    world.end_action(action)


@when('"{visitor}" 打開做卡頁')
def step_open_make_page(context, visitor: str) -> None:
    world = context.world
    action = world.begin_action(context.step_sentence, visitor)
    page = world.visitor(visitor).new_page()
    做卡頁.goto(world, page, "/")
    wait_or_stall(action, '#maker 或 [data-state="ended"] 看得見',
                  lambda: page.locator('#maker:visible, [data-state="ended"]:visible').first.wait_for(state="visible"))
    world.end_action(action)


# --- Then ---

@then('"{visitor}" 看到 "{card_name}" 這張卡的分享連結')
def step_sees_share_link(context, visitor: str, card_name: str) -> None:
    world = context.world
    world.stall_check(f'預期看到 "{card_name}" 這張卡的分享連結')
    action = world.last_action
    page = world.visitor(visitor).page
    from_name, _, to_name = card_name.partition("給")

    def check() -> None:
        assert page.locator('[data-state="created"]').is_visible(), '建成功畫面 [data-state="created"] 看不見'
        value = page.locator("#share-url").input_value()
        assert SHARE_URL.match(value), f"#share-url 的值是 {value!r},不符 https://yang.test/c/<22 字元>"
        card_id = value.rsplit("/", 1)[1]
        rows = world.server.query("SELECT from_name, to_name FROM cards WHERE card_id = :id", id=card_id)
        assert rows == [(from_name, to_name)], f"cards 裡 {card_id} 是 {rows},應為 {[(from_name, to_name)]}"
        posts = create_posts(world, action)
        assert len(posts) == 1, f"POST /api/cards 送出 {len(posts)} 次,應恰好 1 次"
        assert posts[0].status == 201, f"POST /api/cards 回 {posts[0].status},應為 201"
        world.cards[card_name] = card_id

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 看到剛送出的這張卡的分享連結')
def step_sees_submitted_share_link(context, visitor: str) -> None:
    world = context.world
    world.stall_check("預期看到剛送出的這張卡的分享連結")
    action = world.last_action
    page = world.visitor(visitor).page
    sent = action.submitted
    expected = [(sent["to_name"].strip(), sent["from_name"].strip(), sent["blessing"].strip())]

    def check() -> None:
        assert page.locator('[data-state="created"]').is_visible(), '建成功畫面 [data-state="created"] 看不見'
        value = page.locator("#share-url").input_value()
        assert SHARE_URL.match(value), f"#share-url 的值是 {value!r},不符 https://yang.test/c/<22 字元>"
        card_id = value.rsplit("/", 1)[1]
        rows = world.server.query("SELECT to_name, from_name, blessing FROM cards WHERE card_id = :id", id=card_id)
        assert rows == expected, f"cards 裡 {card_id} 是 {rows},應為 {expected}"
        posts = create_posts(world, action)
        assert len(posts) == 1, f"POST /api/cards 送出 {len(posts)} 次,應恰好 1 次"
        assert posts[0].status == 201, f"POST /api/cards 回 {posts[0].status},應為 201"

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 看到做卡頁的模板選項:')
def step_sees_template_options(context, visitor: str) -> None:
    world = context.world
    world.stall_check("預期看到做卡頁的模板選項")
    page = world.visitor(visitor).page
    expected = [row["模板"] for row in context.table]

    def check() -> None:
        options = page.locator("#tpl-picker label.tpl-option:visible")
        names = [(options.nth(i).text_content() or "").strip() for i in range(options.count())]
        assert names == expected, f"看得見的模板選項是 {names},應依序是 {expected}"
        values = [options.nth(i).locator('input[name="templateId"]').get_attribute("value") for i in range(options.count())]
        ids = [TEMPLATE_IDS[name] for name in expected]
        assert values == ids, f"模板選項的 templateId 是 {values},應為 {ids}"

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 沒有看到分享連結')
def step_no_share_link(context, visitor: str) -> None:
    world = context.world
    world.stall_check("預期沒有看到分享連結")
    action = world.last_action
    page = world.visitor(visitor).page

    def check() -> None:
        assert not page.locator('[data-state="created"]').is_visible(), '建成功畫面 [data-state="created"] 看得見'
        assert not page.locator("#share-url").is_visible(), "分享連結 #share-url 看得見"
        assert page.locator("#maker").is_visible(), "做卡頁 #maker 看不見"
        count = world.server.card_count()
        assert count == action.start_cards, f"cards 有 {count} 筆,動作開始時是 {action.start_cards} 筆"

    world.absent(check, ABSENT_MS)


@then('"{visitor}" 看到原因 "{reason}"')
def step_sees_reason(context, visitor: str, reason: str) -> None:
    world = context.world
    world.stall_check(f"預期看到原因 {reason!r}")
    action = world.last_action
    page = world.visitor(visitor).page

    def check() -> None:
        visible = page.locator(".notice-error:visible")
        assert visible.count() == 1, f"看得見的 .notice-error 有 {visible.count()} 個,應恰好 1 個"
        actual = (visible.first.text_content() or "").strip()
        assert actual == reason, f".notice-error 的文字是 {actual!r},應為 {reason!r}"
        posts = create_posts(world, action)
        assert posts, "前一個動作沒有送出 POST /api/cards"
        message = (posts[-1].response or {}).get("message") if isinstance(posts[-1].response, dict) else None
        assert message == reason, f"建卡回應的 message 是 {message!r},應為 {reason!r}"

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 看到 "{field}" 欄被標出有錯')
def step_field_marked(context, visitor: str, field: str) -> None:
    world = context.world
    world.stall_check(f"預期 {field} 欄被標出有錯")
    action = world.last_action
    page = world.visitor(visitor).page
    selector, field_name = FIELDS[field]

    def check() -> None:
        assert page.locator(selector).get_attribute("aria-invalid") == "true", f"{selector} 的 aria-invalid 不是 true"
        for other in INPUTS:
            if other != selector:
                assert page.locator(other).get_attribute("aria-invalid") != "true", f"{other} 的 aria-invalid 是 true"
        posts = create_posts(world, action)
        assert posts, "前一個動作沒有送出 POST /api/cards"
        body = posts[-1].response if isinstance(posts[-1].response, dict) else {}
        assert body.get("field") == field_name, f"建卡回應的 field 是 {body.get('field')!r},應為 {field_name!r}"

    world.eventually(check, WAIT_MS)
