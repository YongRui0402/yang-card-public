"""做卡頁的共用動作:開頁、選模板、填欄位、等 token、送出、等結果。When 只做動作與記錄,等不到不失敗,記在動作紀錄。"""

from __future__ import annotations

import re

from playwright.sync_api import Page

from tests.frontend.support.世界 import Action, World, wait_or_stall

TOKEN_FIELD = '#turnstile input[name="cf-turnstile-response"]'
TOKEN_READY = "() => { const el = document.querySelector('#turnstile input[name=\"cf-turnstile-response\"]'); return !!(el && el.value); }"
RESULT = '[data-state="created"]:visible, .notice-error:visible'


def goto(world: World, page: Page, path: str) -> None:
    """頁面打不開(連線被拒、HTTP 5xx)是步驟失敗,不算等不到。"""
    response = page.goto(world.url(path))
    if response is None or response.status >= 500:
        raise AssertionError(f"頁面 {path} 打不開(HTTP {response.status if response else '無回應'})")


def choose_template(action: Action, page: Page, template: str) -> None:
    pattern = re.compile(rf"^\s*{re.escape(template)}\s*$")
    wait_or_stall(action, f"模板 {template} 的選項", lambda: page.locator("#tpl-picker label").filter(has_text=pattern).click())


def fill(action: Action, page: Page, selector: str, value: str) -> None:
    wait_or_stall(action, f"{selector} 可以填寫", lambda: page.locator(selector).fill(value))


def submit_and_wait(action: Action, page: Page) -> None:
    """等假 Turnstile 給出 token 後按 #submit;等到 created 或任一個 .notice-error 看得見。"""
    wait_or_stall(action, f"{TOKEN_FIELD} 有值", lambda: page.wait_for_function(TOKEN_READY))
    wait_or_stall(action, "#submit 可以按", lambda: page.locator("#submit").click())
    wait_or_stall(action, '[data-state="created"] 或任一個 .notice-error 看得見', lambda: page.locator(RESULT).first.wait_for(state="visible"))
