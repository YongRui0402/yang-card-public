"""📏 T036 NFR-009:使用者文字一律當純文字。

以 Playwright(Chromium)在測試用 app 工廠建 5 張三欄含 HTML 標籤與實體字元、但不含網址的卡,打開並拆開每張卡,記下:
卡面三欄的子節點是否都是文字節點、畫面文字是否等於原文、有沒有任何腳本執行(alert 對話框、頁面錯誤)或 CSP 違規、
og:title 解碼後是否等於原文組成的標題,以及做卡頁「回一張」預填欄的值是否等於原文。門檻 100%。
Turnstile 的網域一律攔下(不外連)。
執行:uv run --no-sync python -m tests.measure.nfr009_plain_text
"""

from __future__ import annotations

import html
import re
from datetime import datetime

from playwright.sync_api import sync_playwright

from tests.measure._server import TAIPEI, MeasureServer, report

CASES = [
    ("<b>阿嬤</b>", "小明&amp;", "<script>alert(1)</script>新年快樂"),
    ("<i>阿公</i>", "A&B<小華>", "<img src=x onerror=alert(2)>羊年行大運"),
    ("&lt;二舅&gt;", "<s>阿明</s>", "<svg onload=alert(3)>平安喜樂"),
    ("\"'阿姨'\"", "<u>表弟</u>", "</p><h1>大標</h1>身體健康 & 萬事如意"),
    ("<!--x-->爸", "{{7*7}}", "<style>body{display:none}</style>吉祥如意"),
]
INIT = """
window.__csp = [];
document.addEventListener('securitypolicyviolation', e => window.__csp.push(e.violatedDirective + ' ' + e.blockedURI));
"""
FIELDS = {"to": "[data-card-to]", "from": "[data-card-from]", "blessing": "[data-card-blessing]"}


def main() -> None:
    rows = []
    with MeasureServer() as server, sync_playwright() as pw:
        server.set_clock(datetime(2027, 1, 28, 20, 0, 0, tzinfo=TAIPEI))
        browser = pw.chromium.launch()
        try:
            for i, (to, frm, blessing) in enumerate(CASES):
                created = server.create_card(f"198.51.100.{100 + i}", to_name=to, from_name=frm, blessing=blessing,
                                             template_id=["yang-mimi", "golden-yang", "three-yang"][i % 3])
                if created.status_code != 201:
                    rows.append({"case": i + 1, "created": created.status_code, "code": created.json().get("code"), "ok": False})
                    continue
                card_id = created.json()["cardId"]
                context = browser.new_context(extra_http_headers={"CF-Connecting-IP": f"198.51.100.{150 + i}"})
                context.route("https://challenges.cloudflare.com/**", lambda route: route.abort())
                context.add_init_script(INIT)
                page = context.new_page()
                dialogs, page_errors = [], []
                page.on("dialog", lambda d: (dialogs.append(d.message), d.dismiss()))
                page.on("pageerror", lambda e: page_errors.append(str(e)))
                response = page.goto(f"{server.origin}/c/{card_id}")
                raw = response.text()
                og = re.search(r'<meta property="og:title" content="([^"]*)"', raw)
                og_title = html.unescape(og.group(1)) if og else None
                page.locator("#open").click()
                page.locator("#card").wait_for(state="visible", timeout=10000)
                page.wait_for_timeout(500)
                fields = {}
                for key, sel in FIELDS.items():
                    fields[key] = page.eval_on_selector(sel, "el => ({text: el.textContent, onlyText: "
                                                             "Array.from(el.childNodes).every(n => n.nodeType === 3)})")
                csp = page.evaluate("window.__csp")
                # 回一張:做卡頁預填(名字對調)
                page.goto(f"{server.origin}/?replyTo={card_id}")
                page.locator("#toName").wait_for(state="attached", timeout=10000)
                prefill = {"toName": page.input_value("#toName"), "fromName": page.input_value("#fromName")}
                csp += page.evaluate("window.__csp")
                context.close()
                checks = {
                    "only_text_nodes": all(f["onlyText"] for f in fields.values()),
                    "text_equal": fields["to"]["text"] == to and fields["from"]["text"] == frm
                                  and fields["blessing"]["text"] == blessing,
                    "no_script": not dialogs and not page_errors,
                    "no_csp_violation": not csp,
                    "og_title_equal": og_title == f"{frm}給{to}的羊年賀卡",
                    "prefill_equal": prefill == {"toName": frm, "fromName": to},
                }
                rows.append({"case": i + 1, "created": 201, **checks, "dialogs": dialogs, "page_errors": page_errors,
                             "csp": csp, "og_title": og_title, "ok": all(checks.values())})
        finally:
            browser.close()
    for row in rows:
        print(row)
    passed = sum(1 for r in rows if r["ok"])
    report("T036", {"cases": len(CASES), "passed": passed, "ratio": passed / len(CASES), "threshold": 1.0,
                    "rows": rows, "pass": passed == len(CASES)})


if __name__ == "__main__":
    main()
