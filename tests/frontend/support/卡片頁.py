"""卡片頁的共用動作(Given「已打開」「已拆開」「已從…按了 回一張」的做法):打開、拆開、按回一張。

每一步做完都以 ① 畫面 ② 資料庫 ③ 請求紀錄確認前置狀態真的建立了;沒建好、等不到都是「前置狀態建立失敗」。
"""

from __future__ import annotations

import re
from collections.abc import Callable

from playwright.sync_api import Page
from playwright.sync_api import TimeoutError as PlaywrightTimeout

from tests.frontend.support.世界 import WAIT_MS, World, card_row

PREFIX = "前置狀態建立失敗:"


def text_of(page: Page, selector: str) -> str:
    """文字完全相同的比對基準:元素的 textContent 去掉頭尾空白。"""
    return (page.locator(selector).first.text_content() or "").strip()


def count_visible(page: Page, selector: str) -> int:
    return page.locator(f"{selector}:visible").count()


def _precondition(action: Callable[[], object], what: str) -> None:
    try:
        action()
    except PlaywrightTimeout as error:
        raise AssertionError(f"{PREFIX}{what} 在 {WAIT_MS} 毫秒內沒有出現({error.message.splitlines()[0]})") from None


def card_views(world: World, card_id: str) -> int:
    return card_row(world, card_id)[5]


def view_posts(world: World, visitor: str, card_id: str, since_seq: int):
    return world.log.since(since_seq, visitor, "POST", f"/api/cards/{card_id}/views")


def open_card(world: World, visitor_name: str, card_name: str) -> int:
    """已打開:開新頁前往 /c/<卡片識別碼>,等到紅包 #hb 出現。回傳開始前的請求序號。"""
    visitor = world.visitor(visitor_name)
    card_id = world.card_id(card_name)
    row = card_row(world, card_id)
    start_seq = world.log.next_seq
    page = visitor.new_page()
    response = page.goto(world.url(f"/c/{card_id}"))
    if response is None or response.status >= 500:
        raise AssertionError(f"{PREFIX}卡片頁打不開(HTTP {response.status if response else '無回應'})")
    _precondition(lambda: page.locator("#hb").wait_for(state="visible"), "紅包 #hb")

    def check() -> None:
        actual = text_of(page, "#hb [data-hb-to]")
        assert actual == row[2], f"紅包袋面 [data-hb-to] 是 {actual!r},應為 {row[2]!r}"
        assert count_visible(page, "#open") == 1, "「開」#open 看不見"
        assert count_visible(page, "#card") == 0, "紅包還沒拆,卡面 #card 卻看得見"
        posts = view_posts(world, visitor_name, card_id, start_seq)
        assert not posts, f"還沒拆開就送出了 {len(posts)} 次記瀏覽"

    world.eventually(check, WAIT_MS, PREFIX)
    return start_seq


def break_open(world: World, visitor_name: str, card_name: str) -> int:
    """已拆開:先已打開,再按 #open,等到卡面 #card 出現、#views 顯示數字。回傳開始前的請求序號。"""
    start_seq = open_card(world, visitor_name, card_name)
    page = world.visitor(visitor_name).page
    card_id = world.card_id(card_name)
    row = card_row(world, card_id)
    before = card_views(world, card_id)
    _precondition(lambda: page.locator("#open").click(), "按「開」#open")
    _precondition(lambda: page.locator("#card").wait_for(state="visible"), "卡面 #card")

    def check() -> None:
        for selector, expected in (("[data-card-to]", row[2]), ("[data-card-blessing]", row[4]), ("[data-card-from]", row[3])):
            actual = text_of(page, f"#card {selector}")
            assert actual == expected, f"卡面 {selector} 是 {actual!r},應為 {expected!r}"
        assert count_visible(page, "#views") == 1, "瀏覽數 #views 看不見"
        assert re.fullmatch(r"[\d,]+", text_of(page, "#views")), f"#views 顯示 {text_of(page, '#views')!r},不是數字"
        views = card_views(world, card_id)
        assert views == before + 1, f"cards.views 是 {views},應為 {before + 1}"
        posts = view_posts(world, visitor_name, card_id, start_seq)
        assert len(posts) == 1, f"記瀏覽送出了 {len(posts)} 次,應恰好 1 次"
        assert posts[0].status == 200, f"記瀏覽回 {posts[0].status},應為 200"

    world.eventually(check, WAIT_MS, PREFIX)
    return start_seq


def press_reply(world: World, visitor_name: str, card_name: str) -> None:
    """已從…按了回一張:先已拆開,再按 #reply,等到做卡頁的表單 #maker 看得見。"""
    break_open(world, visitor_name, card_name)
    page = world.visitor(visitor_name).page
    card_id = world.card_id(card_name)
    row = card_row(world, card_id)
    _precondition(lambda: page.locator("#reply").click(), "按「回一張」#reply")
    _precondition(lambda: page.locator("#maker").wait_for(state="visible"), "做卡頁的表單 #maker")

    def check() -> None:
        url = page.url
        assert url.endswith(f"/?replyTo={card_id}"), f"網址是 {url},應以 /?replyTo={card_id} 結尾"
        to_name = page.locator("#toName").input_value()
        from_name = page.locator("#fromName").input_value()
        assert to_name == row[3], f"#toName 是 {to_name!r},應為原卡的從誰 {row[3]!r}"
        assert from_name == row[2], f"#fromName 是 {from_name!r},應為原卡的給誰 {row[2]!r}"

    world.eventually(check, WAIT_MS, PREFIX)


def reload_card(world: World, visitor_name: str) -> int:
    """已重新整理目前的頁面:在這位訪客目前的卡片頁重新載入,等到紅包 #hb 出現。回傳開始前的請求序號。"""
    page = world.visitor(visitor_name).page
    card_id = page.url.rstrip("/").rsplit("/", 1)[-1]
    start_seq = world.log.next_seq
    response = page.reload()
    if response is None or response.status >= 500:
        raise AssertionError(f"{PREFIX}重新整理後卡片頁打不開(HTTP {response.status if response else '無回應'})")
    _precondition(lambda: page.locator("#hb").wait_for(state="visible"), "重新整理後的紅包 #hb")

    def check() -> None:
        assert count_visible(page, "#card") == 0, "重新整理後紅包還沒拆,卡面 #card 卻看得見"
        assert count_visible(page, "#open") == 1, "重新整理後「開」#open 看不見"
        posts = view_posts(world, visitor_name, card_id, start_seq)
        assert not posts, f"重新整理時就送出了 {len(posts)} 次記瀏覽"

    world.eventually(check, WAIT_MS, PREFIX)
    return start_seq
