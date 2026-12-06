"""情境結束檢查 E1~E4(frontend dsl.md 〈情境結束檢查〉):每個情境最後一律執行,四項都跑完才回報,任一項不過即情境失敗。"""

from __future__ import annotations

import re
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from tests.frontend.support.世界 import World

CONTRACT = Path(__file__).resolve().parents[3] / "specs" / "truth" / "contracts" / "card.openapi.yaml"
CARD_PATH = re.compile(r"^/c/[A-Za-z0-9_-]{22}$")
FAILED_TO_LOAD = "Failed to load resource"
CARD_FIELDS = ("[data-card-to]", "[data-card-blessing]", "[data-card-from]")
_OPERATIONS: list[tuple[str, re.Pattern, set[int]]] | None = None


def declared_operations() -> list[tuple[str, re.Pattern, set[int]]]:
    """契約每個操作:(方法, 路徑 regex, responses 宣告過的狀態碼)。"""
    global _OPERATIONS
    if _OPERATIONS is None:
        spec = yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))
        found = []
        for path, item in spec["paths"].items():
            pattern = re.compile("^" + re.sub(r"\{[^}]+\}", "[^/]+", path) + "$")
            for method, operation in item.items():
                if method in ("get", "post", "put", "delete", "patch"):
                    found.append((method.upper(), pattern, {int(code) for code in operation["responses"]}))
        _OPERATIONS = found
    return _OPERATIONS


def _declared(world: World, url: str) -> bool:
    entry = world.log.find_url(url)
    if entry is None or entry.status is None:
        return False
    return any(method == entry.method and pattern.match(entry.path) and entry.status in statuses
               for method, pattern, statuses in declared_operations())


def check_console_errors(world: World) -> list[str]:
    """E1:pageerror 與 console error 為 0;「Failed to load resource」對回請求紀錄,狀態碼是契約為該操作宣告過的不算。"""
    problems = []
    for visitor in world.visitors.values():
        for record in visitor.records:
            for error in record.page_errors:
                problems.append(f"E1 {visitor.name} 的頁面有未處理的例外:{error}")
            for text, url in record.console_errors:
                if FAILED_TO_LOAD in text and _declared(world, url):
                    continue
                problems.append(f"E1 {visitor.name} 的主控台有錯誤:{text}({url})")
    return problems


def check_external_requests(world: World) -> list[str]:
    """E2:每一個 http、https 請求的主機都是測試伺服器;被假元件攔下的 challenges.cloudflare.com 不算。"""
    problems = []
    for entry in world.log.entries:
        parts = urlsplit(entry.url)
        if parts.scheme not in ("http", "https"):
            continue
        if parts.netloc in (world.server.host, "challenges.cloudflare.com"):
            continue
        problems.append(f"E2 對外請求:{entry.visitor} 送出 {entry.method} {entry.url}")
    return problems


def check_csp(world: World) -> list[str]:
    """E3:CSP 違規數為 0。"""
    return [f"E3 CSP 違規:{violation}" for violation in world.csp_violations]


def check_card_text_nodes(world: World) -> list[str]:
    """E4:還開著、網址是 /c/<卡片識別碼> 的頁面,#card 裡卡面三個欄位的子節點都是文字節點。"""
    problems = []
    for visitor in world.visitors.values():
        for record in visitor.records:
            page = record.page
            if page.is_closed() or not CARD_PATH.match(urlsplit(page.url).path):
                continue
            for selector in CARD_FIELDS:
                bad = page.evaluate(
                    """(selector) => {
                        const el = document.querySelector('#card ' + selector);
                        if (!el) return 0;
                        return Array.from(el.childNodes).filter((node) => node.nodeType !== 3).length;
                    }""",
                    selector,
                )
                if bad:
                    problems.append(f"E4 {visitor.name} 的卡片頁 {selector} 底下有 {bad} 個不是文字節點的子節點")
    return problems


def run_all(world: World) -> list[str]:
    """E1~E4 都跑完,回傳全部問題。"""
    problems: list[str] = []
    for check in (check_console_errors, check_external_requests, check_csp, check_card_text_nodes):
        problems.extend(check(world))
    return problems
