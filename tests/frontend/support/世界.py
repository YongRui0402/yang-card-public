"""一個情境的世界:測試伺服器、每位訪客的 browser context、請求紀錄、動作紀錄與共用的等待。

frontend dsl.md 〈共用定義〉:訪客(第一次出現才建 context)、卡片名稱、現在、等到出現、確認沒有、動作紀錄、等不到、前置失敗。
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Callable

from playwright.sync_api import Browser, BrowserContext, Page, Playwright, Route
from playwright.sync_api import TimeoutError as PlaywrightTimeout

from tests.frontend.support.伺服器 import TAIPEI, TestServer
from tests.frontend.support.請求紀錄 import RequestLog

TURNSTILE_FAKE = (Path(__file__).resolve().parent / "turnstile_fake.js").read_text(encoding="utf-8")
WAIT_MS = 5000  # 等待畫面上限
ABSENT_MS = 1000  # 沒出現判定時間

# 列舉:訪客 → CF-Connecting-IP
VISITOR_IPS = {
    "小明": "203.0.113.1",
    "阿嬤": "203.0.113.2",
    "阿明": "203.0.113.3",
    "小華": "203.0.113.4",
    "阿公": "203.0.113.5",
    "訪客": "203.0.113.6",
    "冒充者": "203.0.113.66",
}
# 列舉:模板名稱 → templates.template_id
TEMPLATE_IDS = {"羊咩咩拜年": "yang-mimi", "金羊納福": "golden-yang", "三羊開泰": "three-yang"}

CSP_LISTENER = """
document.addEventListener('securitypolicyviolation', (event) => {
  window.__reportCsp(event.violatedDirective + ' ' + event.blockedURI);
}, true);
"""


@dataclass
class Action:
    """動作紀錄:每個 When 記下句子、訪客、卡片名稱、開始時的請求序號與 cards 筆數、結束時的請求序號與網址、等不到的條件。"""

    sentence: str
    visitor: str
    card_name: str | None
    start_seq: int
    start_cards: int
    end_seq: int | None = None
    end_url: str | None = None
    stalled: str | None = None


@dataclass
class PageRecord:
    page: Page
    page_errors: list[str] = field(default_factory=list)
    console_errors: list[tuple[str, str]] = field(default_factory=list)  # (訊息, location.url)


class Visitor:
    def __init__(self, world: "World", name: str) -> None:
        self.world = world
        self.name = name
        self.ip = VISITOR_IPS[name]
        self.context: BrowserContext = world.browser.new_context(
            reduced_motion="no-preference",
            extra_http_headers={"CF-Connecting-IP": self.ip},
        )
        self.records: list[PageRecord] = []
        self.context.route("https://challenges.cloudflare.com/**", self._fake_turnstile)
        self.context.expose_binding("__reportCsp", lambda _source, info: world.csp_violations.append(f"{name}: {info}"))
        self.context.add_init_script(CSP_LISTENER)
        world.log.attach(self.context, name)
        self.context.on("page", self._on_page)

    @staticmethod
    def _fake_turnstile(route: Route) -> None:
        route.fulfill(status=200, content_type="application/javascript", body=TURNSTILE_FAKE)

    def _on_page(self, page: Page) -> None:
        record = PageRecord(page)
        self.records.append(record)
        page.set_default_timeout(WAIT_MS)
        page.on("pageerror", lambda error: record.page_errors.append(str(error)))
        page.on(
            "console",
            lambda message: record.console_errors.append((message.text, message.location.get("url", "")))
            if message.type == "error" else None,
        )

    def new_page(self) -> Page:
        """開新頁;舊頁不關。"""
        page = self.context.new_page()
        if not any(record.page is page for record in self.records):
            self._on_page(page)
        return page

    @property
    def page(self) -> Page:
        """目前的頁面:最後開的那一頁。"""
        if not self.records:
            raise AssertionError(f"{self.name} 還沒有開過任何頁面")
        return self.records[-1].page


class World:
    def __init__(self, playwright: Playwright, browser: Browser) -> None:
        self.browser = browser
        self.server = TestServer(playwright)
        self.log = RequestLog()
        self.visitors: dict[str, Visitor] = {}
        self.cards: dict[str, str] = {}  # 卡片名稱 → 卡片識別碼
        self.now: datetime | None = None
        self.actions: list[Action] = []
        self.csp_violations: list[str] = []

    def start(self) -> None:
        self.server.start()

    def close(self) -> None:
        """回收:關閉所有 context、終止並回收子行程、刪掉暫存檔。"""
        try:
            for visitor in self.visitors.values():
                try:
                    visitor.context.close()
                except Exception:
                    pass
        finally:
            self.server.stop()

    # --- 訪客與卡片 ---
    def visitor(self, name: str) -> Visitor:
        if name not in self.visitors:
            self.visitors[name] = Visitor(self, name)
        return self.visitors[name]

    def card_id(self, card_name: str) -> str:
        if card_name not in self.cards:
            raise AssertionError(f"找不到卡片名稱 {card_name} 對應的卡片識別碼")
        return self.cards[card_name]

    def url(self, path: str) -> str:
        return self.server.origin + path

    # --- 時鐘 ---
    def set_now(self, moment: datetime) -> None:
        self.server.set_clock(moment)
        self.now = moment.astimezone(TAIPEI)

    # --- 動作紀錄 ---
    def begin_action(self, sentence: str, visitor: str, card_name: str | None = None) -> Action:
        action = Action(sentence, visitor, card_name, self.log.next_seq, self.server.card_count())
        self.actions.append(action)
        return action

    def end_action(self, action: Action) -> None:
        action.end_seq = self.log.next_seq
        visitor = self.visitors[action.visitor]
        action.end_url = visitor.page.url if visitor.records else None

    @property
    def last_action(self) -> Action:
        if not self.actions:
            raise AssertionError("這個 Then 前面沒有任何 When")
        return self.actions[-1]

    # --- 等待 ---
    def pump(self, milliseconds: int) -> None:
        """讓 Playwright 事件(請求紀錄、主控台)有機會處理,同時等待。"""
        for visitor in self.visitors.values():
            if visitor.records:
                visitor.page.wait_for_timeout(milliseconds)
                return
        time.sleep(milliseconds / 1000)

    def stall_check(self, expectation: str) -> None:
        """前一個動作等不到時,接在後面的每一個 Then 一律斷言失敗,訊息以「When 等不到」開頭。"""
        stalled = self.last_action.stalled
        if stalled:
            raise AssertionError(f"When 等不到:{stalled};{expectation}")

    def eventually(self, check: Callable[[], None], limit_ms: int = WAIT_MS, prefix: str = "") -> None:
        """等到出現:把 ①②③ 一起反覆檢查直到全部成立,超過上限仍不成立即失敗。"""
        deadline = time.monotonic() + limit_ms / 1000
        while True:
            try:
                check()
                return
            except AssertionError as error:
                last = error
            if time.monotonic() >= deadline:
                raise AssertionError(prefix + str(last))
            self.pump(100)

    def absent(self, check: Callable[[], None], limit_ms: int = ABSENT_MS) -> None:
        """確認沒有:先等沒出現判定時間,再檢查。"""
        self.pump(limit_ms)
        check()


def wait_or_stall(action: Action, condition: str, step: Callable[[], object]) -> bool:
    """做一段 When 的等待:逾時不失敗,在動作紀錄記下「等不到:<條件>」(只記第一個);回傳有沒有等到。"""
    if action.stalled:
        return False
    try:
        step()
        return True
    except PlaywrightTimeout:
        action.stalled = condition
        return False


def card_row(world: World, card_id: str) -> tuple | None:
    rows = world.server.query(
        "SELECT card_id, template_id, to_name, from_name, blessing, views, removed, reply_to_card_id, created_at "
        "FROM cards WHERE card_id = :id", id=card_id)
    return rows[0] if rows else None
