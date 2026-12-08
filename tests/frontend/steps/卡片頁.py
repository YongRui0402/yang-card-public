"""卡片頁的 Given、When、Then 句型(frontend dsl.md 〈Given 句型〉〈When 句型〉〈Then 句型〉)。

已打開、已拆開的做法在 support/卡片頁.py,和「已從…按了 回一張」共用;這裡是看卡.feature 用到的其餘句型:
卡片變成已被移除或已過期、拆開紅包、打開卡片,以及卡面、非官方提示、瀏覽數、按鈕、做新卡入口與不顯示卡片內容的 Then。
"""

from __future__ import annotations

import re
from datetime import datetime, timedelta
from urllib.parse import urlsplit

from behave import given, then, when

from tests.frontend.support import 卡片頁
from tests.frontend.support.世界 import ABSENT_MS, TEMPLATE_IDS, WAIT_MS, card_row, wait_or_stall
from tests.frontend.support.做卡頁 import goto
from tests.frontend.support.卡片頁 import PREFIX, card_views, count_visible, text_of, view_posts
from tests.frontend.support.伺服器 import TAIPEI

STATES = ('#hb:visible, [data-state="removed"]:visible, [data-state="expired"]:visible, '
          '[data-state="not-found"]:visible')
OPENED = '#views:visible, .views[data-state="views-offline"]:visible'


def current_card_id(page) -> str:
    """這張卡:目前的頁面網址 /c/<卡片識別碼> 的那張卡。"""
    path = urlsplit(page.url).path
    assert path.startswith("/c/"), f"目前的頁面網址是 {page.url},不是卡片頁 /c/<卡片識別碼>"
    return path[len("/c/"):]


def button_locator(page, button: str):
    """文字等於按鈕、看得見的 a 或 button。"""
    return page.locator("a:visible, button:visible").filter(has_text=re.compile(rf"^\s*{re.escape(button)}\s*$"))


# --- Given ---

@given('"{visitor}" 已打開 "{card_name}" 的卡')
def step_opened(context, visitor: str, card_name: str) -> None:
    卡片頁.open_card(context.world, visitor, card_name)


@given('"{visitor}" 已拆開 "{card_name}" 的紅包')
def step_broke_open(context, visitor: str, card_name: str) -> None:
    卡片頁.break_open(context.world, visitor, card_name)


@given('"{visitor}" 已重新整理目前的頁面')
def step_reloaded(context, visitor: str) -> None:
    卡片頁.reload_card(context.world, visitor)


@given('"{card_name}" 的卡已經 "{becomes}"')
def step_card_became(context, card_name: str, becomes: str) -> None:
    world = context.world
    card_id = world.card_id(card_name)
    if becomes == "被站長下架":
        status = world.server.takedown(card_id)
        if status != 200:
            raise AssertionError(f"{PREFIX}站長下架 {card_name} 回 {status},應為 200")
        removed = card_row(world, card_id)[6]
        if removed != 1:
            raise AssertionError(f"{PREFIX}cards.removed 是 {removed},應為 1")
    elif becomes == "過了節日的卡片失效時間":
        rows = world.server.query(
            "SELECT f.expires_at FROM cards c JOIN templates t ON t.template_id = c.template_id "
            "JOIN festivals f ON f.festival_id = t.festival_id WHERE c.card_id = :id", id=card_id)
        expected = datetime.fromisoformat(rows[0][0]).astimezone(TAIPEI) + timedelta(minutes=1)
        world.set_now(expected)
        actual = world.server.read_clock()
        if actual != expected:
            raise AssertionError(f"{PREFIX}GET /__test__/clock 讀回 {actual.isoformat()},應為 {expected.isoformat()}")
    else:
        raise AssertionError(f"{PREFIX}不認得的變成:{becomes}")


# --- When ---

@when('"{visitor}" 拆開紅包')
def step_break_open(context, visitor: str) -> None:
    world = context.world
    action = world.begin_action(context.step_sentence, visitor)
    page = world.visitor(visitor).page
    wait_or_stall(action, "#open 可以按", lambda: page.locator("#open").click())
    wait_or_stall(action, "卡面 #card 看得見", lambda: page.locator("#card").wait_for(state="visible"))
    wait_or_stall(action, '#views 顯示數字或 .views[data-state="views-offline"] 看得見',
                  lambda: page.locator(OPENED).first.wait_for(state="visible"))
    world.end_action(action)


@when('"{visitor}" 打開 "{card_name}" 的卡')
def step_open_card(context, visitor: str, card_name: str) -> None:
    world = context.world
    action = world.begin_action(context.step_sentence, visitor, card_name)
    page = world.visitor(visitor).new_page()
    goto(world, page, f"/c/{world.card_id(card_name)}")
    wait_or_stall(action, "頁面 load 事件", lambda: page.wait_for_load_state("load"))
    wait_or_stall(action, '#hb、[data-state="removed"]、[data-state="expired"]、[data-state="not-found"] 其中一個看得見',
                  lambda: page.locator(STATES).first.wait_for(state="visible"))
    world.end_action(action)


@when('"{visitor}" 打開卡片識別碼 "{card_id}" 的分享連結')
def step_open_card_id(context, visitor: str, card_id: str) -> None:
    world = context.world
    action = world.begin_action(context.step_sentence, visitor)
    page = world.visitor(visitor).new_page()
    goto(world, page, f"/c/{card_id}")
    wait_or_stall(action, "頁面 load 事件", lambda: page.wait_for_load_state("load"))
    wait_or_stall(action, '#hb、[data-state="removed"]、[data-state="expired"]、[data-state="not-found"] 其中一個看得見',
                  lambda: page.locator(STATES).first.wait_for(state="visible"))
    world.end_action(action)


# --- Then ---

@then('"{visitor}" 看到模板 "{template}" 的卡,寫著:')
def step_sees_card(context, visitor: str, template: str) -> None:
    world = context.world
    world.stall_check(f"預期看到模板 {template!r} 的卡")
    page = world.visitor(visitor).page
    row = context.table[0]
    template_class = f"tpl-{TEMPLATE_IDS[template]}"

    def check() -> None:
        assert page.locator("#card").is_visible(), "卡面 #card 看不見"
        assert page.locator("#card").evaluate("(el, name) => !!el.closest('.' + name)", template_class), \
            f"卡面 #card 和它的上層都沒有 class {template_class}"
        for selector, column in (("[data-card-to]", "給誰"), ("[data-card-from]", "從誰"), ("[data-card-blessing]", "祝福")):
            actual = text_of(page, f"#card {selector}")
            assert actual == row[column], f"卡面 {selector} 是 {actual!r},應為 {row[column]!r}"
        assert not page.locator("#hb").is_visible(), "紅包 #hb 還看得見"

    world.eventually(check, WAIT_MS)


@then('卡片下方寫著 "{notice}"')
def step_notice_below_card(context, notice: str) -> None:
    world = context.world
    world.stall_check(f"預期卡片下方寫著 {notice!r}")
    page = world.visitor(world.last_action.visitor).page

    def check() -> None:
        visible = page.locator(".safety-notice:visible")
        assert visible.count() == 1, f"看得見的 .safety-notice 有 {visible.count()} 個,應恰好 1 個"
        actual = (visible.first.text_content() or "").strip()
        assert actual == notice, f".safety-notice 的文字是 {actual!r},應為 {notice!r}"
        notice_box = visible.first.bounding_box()
        card_box = page.locator("#card").bounding_box()
        assert notice_box and card_box, "取不到 .safety-notice 或卡面 #card 的位置"
        assert notice_box["y"] >= card_box["y"] + card_box["height"], \
            f".safety-notice 的上緣 {notice_box['y']} 高於卡面的下緣 {card_box['y'] + card_box['height']}"

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 看到這張卡的瀏覽數是 {count:d}')
def step_sees_views(context, visitor: str, count: int) -> None:
    world = context.world
    world.stall_check(f"預期看到這張卡的瀏覽數是 {count}")
    action = world.last_action
    page = world.visitor(visitor).page

    def check() -> None:
        assert count_visible(page, "#views") == 1, "瀏覽數 #views 看不見"
        actual = text_of(page, "#views")
        assert actual == str(count), f"#views 顯示 {actual!r},應為 {count}"
        card_id = current_card_id(page)
        views = card_views(world, card_id)
        assert views == count, f"cards.views 是 {views},應為 {count}"
        posts = view_posts(world, visitor, card_id, action.start_seq)
        assert len(posts) == 1, f"記瀏覽送出了 {len(posts)} 次,應恰好 1 次"
        body = posts[0].response if isinstance(posts[0].response, dict) else {}
        assert body.get("views") == count, f"記瀏覽的回應 views 是 {body.get('views')!r},應為 {count}"

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 看到可以按的 "{button}"')
def step_sees_button(context, visitor: str, button: str) -> None:
    world = context.world
    world.stall_check(f"預期看到可以按的 {button!r}")
    page = world.visitor(visitor).page

    def check() -> None:
        found = button_locator(page, button)
        assert found.count() == 1, f"看得見、文字是 {button!r} 的 a 或 button 有 {found.count()} 個,應恰好 1 個"
        assert found.first.is_enabled(), f"{button!r} 被停用"
        if button == "回一張":
            assert found.first.evaluate("el => el.matches('a#reply')"), "「回一張」不是 a#reply"
            href = urlsplit(found.first.evaluate("el => el.href"))
            expected = f"/?replyTo={current_card_id(page)}"
            assert f"{href.path}?{href.query}" == expected, f"#reply 的 href 是 {href.path}?{href.query},應為 {expected}"

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 看到做新卡的入口')
def step_sees_new_card_entry(context, visitor: str) -> None:
    world = context.world
    world.stall_check("預期看到做新卡的入口")
    page = world.visitor(visitor).page

    def check() -> None:
        found = button_locator(page, "做一張新的")
        assert found.count() == 1, f"看得見、文字是「做一張新的」的連結有 {found.count()} 個,應恰好 1 個"
        href = urlsplit(found.first.evaluate("el => el.href"))
        assert (href.path, href.query) == ("/", ""), f"「做一張新的」連到 {href.path}?{href.query},應為 /"

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 沒有看到 "{button}"')
def step_no_button(context, visitor: str, button: str) -> None:
    world = context.world
    world.stall_check(f"預期沒有看到 {button!r}")
    page = world.visitor(visitor).page

    def check() -> None:
        assert button_locator(page, button).count() == 0, f"看得見文字是 {button!r} 的 a 或 button"
        if button == "回一張":
            assert not page.locator("#reply").first.is_visible(), "#reply 看得見"

    world.absent(check, ABSENT_MS)


@then('"{visitor}" 沒有看到下列卡片文字:')
def step_no_card_text(context, visitor: str) -> None:
    world = context.world
    world.stall_check("預期沒有看到卡片文字")
    page = world.visitor(visitor).page
    texts = [row["文字"] for row in context.table]

    def check() -> None:
        shown = page.locator("body").inner_text()
        title = page.title()
        for text in texts:
            assert text not in shown, f"頁面看得見的文字含 {text!r}"
            assert text not in title, f"document.title 含 {text!r}"

    world.absent(check, ABSENT_MS)


@then('"{card_name}" 的卡瀏覽數仍是 {count:d},這次打開沒有記瀏覽')
def step_views_unchanged(context, card_name: str, count: int) -> None:
    world = context.world
    world.stall_check(f"預期 {card_name!r} 的卡瀏覽數仍是 {count}")
    action = world.last_action
    card_id = world.card_id(card_name)

    def check() -> None:
        posts = view_posts(world, action.visitor, card_id, action.start_seq)
        assert not posts, f"這次打開送出了 {len(posts)} 次記瀏覽"
        views = card_views(world, card_id)
        assert views == count, f"cards.views 是 {views},應為 {count}"

    world.absent(check, ABSENT_MS)
