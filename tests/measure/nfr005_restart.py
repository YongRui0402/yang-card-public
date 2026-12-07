"""📏 T033 NFR-005:服務重啟不遺失卡片。

Uvicorn 子行程建 3 張卡(並記一次瀏覽),終止並回收子行程後用同一個 SQLite 暫存檔重新啟動,
記下三張卡的卡片頁是否都還是正常狀態、瀏覽數是否不變;遺失筆數門檻 0。
執行:uv run --no-sync python -m tests.measure.nfr005_restart
"""

from __future__ import annotations

import re
import shutil
from datetime import datetime

from tests.measure._server import TAIPEI, MeasureServer, report

NOW = datetime(2027, 1, 20, 8, 0, 0, tzinfo=TAIPEI)


def page_state(server: MeasureServer, card_id: str) -> tuple[int, str]:
    response = server.client.get(f"/c/{card_id}")
    title = re.search(r"<title>(.*?)</title>", response.text, re.S)
    return response.status_code, (title.group(1).strip() if title else "")


def main() -> None:
    first = MeasureServer().start()
    workdir = first.workdir
    try:
        first.set_clock(NOW)
        cards = []
        for i, (to, frm) in enumerate([("阿嬤", "小明"), ("阿公", "小華"), ("二舅", "阿明")]):
            response = first.create_card(f"198.51.100.{i + 1}", to_name=to, from_name=frm)
            assert response.status_code == 201, response.text
            card_id = response.json()["cardId"]
            first.client.post(f"/api/cards/{card_id}/views")
            cards.append(card_id)
        before = {c: (page_state(first, c), first.query("SELECT views FROM cards WHERE card_id=:c", c=c)[0][0]) for c in cards}
        first.stop(keep_db=True)
        second = MeasureServer(workdir=workdir)
        second._admin_token = first._admin_token
        second._source_hash_key = first._source_hash_key
        second.start()
        try:
            second.set_clock(NOW)
            after = {}
            for c in cards:
                rows = second.query("SELECT views FROM cards WHERE card_id=:c", c=c)
                after[c] = (page_state(second, c), rows[0][0] if rows else None)
        finally:
            second.stop(keep_db=True)
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
    lost = sum(1 for c in cards if after[c][1] is None or after[c][0][0] != 200)
    changed_views = sum(1 for c in cards if after[c][1] != before[c][1])
    for c in cards:
        print("重啟前", before[c], "重啟後", after[c])
    report("T033", {"cards": 3, "lost": lost, "views_changed": changed_views,
                    "before": {c: before[c] for c in cards}, "after": {c: after[c] for c in cards},
                    "threshold": "遺失 0、瀏覽數不變", "pass": lost == 0 and changed_views == 0})


if __name__ == "__main__":
    main()
