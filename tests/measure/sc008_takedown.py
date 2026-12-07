"""📏 T034 SC-008、NFR-008:站長下架後立刻生效(本機範圍)。

建 1 張卡,先以訪客與爬蟲 User-Agent 各打開一次;站長下架後立刻以 3 個不同來源與爬蟲 User-Agent 再打開,
記下每次是否是「這張卡已被移除」、是否帶 Cache-Control: no-store、head 區與本文是否不含原卡文字。門檻 100%。
Cloudflare 快取未量,上線後由使用者確認(量測護欄 P2)。
執行:uv run --no-sync python -m tests.measure.sc008_takedown
"""

from __future__ import annotations

import html
import re
from datetime import datetime

from tests.measure._server import TAIPEI, MeasureServer, report

CRAWLER_UA = "facebookexternalhit/1.1;line-poker/1.0"
BROWSER_UA = "Mozilla/5.0 (Linux; Android 14) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130 Mobile Safari/537.36 Line/14.0"
CARD = {"to_name": "全體市民", "from_name": "財政部國稅局", "blessing": "退稅通知請洽專人辦理"}


def fetch(server: MeasureServer, card_id: str, ua: str, ip: str | None) -> dict:
    headers = {"User-Agent": ua}
    if ip:
        headers["CF-Connecting-IP"] = ip
    response = server.client.get(f"/c/{card_id}", headers=headers, follow_redirects=False)
    text = response.text
    title = re.search(r"<title>(.*?)</title>", text, re.S)
    og = re.search(r'<meta property="og:title" content="([^"]*)"', text)
    decoded = html.unescape(text)
    leaked = [v for v in CARD.values() if v in decoded]
    return {
        "status": response.status_code,
        "title": html.unescape(title.group(1).strip()) if title else None,
        "og_title": html.unescape(og.group(1)) if og else None,
        "cache_control": response.headers.get("Cache-Control"),
        "leaked": leaked,
    }


def main() -> None:
    with MeasureServer() as server:
        server.set_clock(datetime(2027, 1, 25, 9, 0, 0, tzinfo=TAIPEI))
        created = server.create_card("198.51.100.50", **CARD)
        assert created.status_code == 201, created.text
        card_id = created.json()["cardId"]
        before = [fetch(server, card_id, BROWSER_UA, "198.51.100.60"), fetch(server, card_id, CRAWLER_UA, None)]
        takedown_status = server.takedown(card_id)
        after = [fetch(server, card_id, BROWSER_UA, f"198.51.100.{n}") for n in (71, 72, 73)]
        after.append(fetch(server, card_id, CRAWLER_UA, None))
    print("下架前:", before)
    print("站長下架狀態碼:", takedown_status)
    for row in after:
        print("下架後:", row)
    ok = [r for r in after if r["title"] == "這張卡已被移除" and r["og_title"] == "這張卡已被移除"
          and (r["cache_control"] or "").find("no-store") >= 0 and not r["leaked"]]
    ratio = len(ok) / len(after)
    report("T034", {"before_titles": [r["title"] for r in before], "takedown_status": takedown_status,
                    "after": after, "ok_ratio": ratio, "threshold": 1.0,
                    "note": "只量本機;Cloudflare 快取未量,上線後由使用者確認",
                    "pass": takedown_status == 200 and ratio == 1.0})


if __name__ == "__main__":
    main()
