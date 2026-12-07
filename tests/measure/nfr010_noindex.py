"""📏 T037 NFR-010:卡片不被搜尋引擎收錄、不被列出。

對正常、已被移除、已過期、找不到四種卡片頁與帶 replyTo 的做卡頁,記下 X-Robots-Tag 與 HTML 的 robots meta 是否都是 noindex;
對 GET /api/cards、/c/、/sitemap.xml 記下是否都沒有列出任何卡片。門檻 100%。
已過期:節日 yang-2027 於 2027-03-31T23:59:00+08:00 失效,時鐘設到 2027-04-01 再打開。
執行:uv run --no-sync python -m tests.measure.nfr010_noindex
"""

from __future__ import annotations

import re
from datetime import datetime

from tests.measure._server import TAIPEI, MeasureServer, report

ROBOTS_META = re.compile(r'<meta\s+name="robots"\s+content="([^"]*)"', re.I)


def noindex_check(response) -> dict:
    header = response.headers.get("X-Robots-Tag") or ""
    meta = ROBOTS_META.search(response.text)
    meta_value = meta.group(1) if meta else ""
    return {"status": response.status_code, "x_robots_tag": header, "meta_robots": meta_value,
            "ok": "noindex" in header.lower() and "noindex" in meta_value.lower()}


def main() -> None:
    with MeasureServer() as server:
        server.set_clock(datetime(2027, 2, 1, 10, 0, 0, tzinfo=TAIPEI))
        ids = []
        for n in range(3):
            response = server.create_card(f"198.51.100.{200 + n}")
            assert response.status_code == 201, response.text
            ids.append(response.json()["cardId"])
        normal, removed, expired = ids
        assert server.takedown(removed) == 200
        pages = {}
        pages["正常"] = noindex_check(server.client.get(f"/c/{normal}"))
        pages["已被移除"] = noindex_check(server.client.get(f"/c/{removed}"))
        pages["找不到"] = noindex_check(server.client.get("/c/AAAAAAAAAAAAAAAAAAAAAA"))
        pages["做卡頁 replyTo"] = noindex_check(server.client.get(f"/?replyTo={normal}"))
        listings = {}
        for path in ("/api/cards", "/c/", "/sitemap.xml"):
            response = server.client.get(path, follow_redirects=False)
            leaked = [c for c in ids if c in response.text]
            listings[path] = {"status": response.status_code, "listed_card_ids": len(leaked), "ok": not leaked}
        server.set_clock(datetime(2027, 4, 1, 0, 5, 0, tzinfo=TAIPEI))
        response = server.client.get(f"/c/{expired}")
        pages["已過期"] = {**noindex_check(response), "state_expired": 'data-state="expired"' in response.text}
    for name, row in {**pages, **listings}.items():
        print(name, row)
    checks = list(pages.values()) + list(listings.values())
    ok = sum(1 for c in checks if c["ok"])
    report("T037", {"pages": pages, "listings": listings, "ok": ok, "total": len(checks),
                    "ratio": round(ok / len(checks), 4), "threshold": 1.0,
                    "pass": ok == len(checks) and pages["已過期"]["state_expired"]})


if __name__ == "__main__":
    main()
