"""Given "{訪客}" 在台灣時間 "{時間}" 已經建了 {張數} 張卡"""

from __future__ import annotations

from datetime import datetime

from behave import given
from specformula.core.http import TestRequest

VISITORS = {"阿明": "203.0.113.3"}
DUMMY_TOKEN = "XXXX.DUMMY.TOKEN.XXXX"


@given('"{visitor}" 在台灣時間 "{when}" 已經建了 {count:d} 張卡')
def step_visitor_already_created(context, visitor: str, when: str, count: int) -> None:
    sf = context.sf
    before = sf.db.query("SELECT COUNT(*) FROM creation_logs")[0][0]
    sf.clock.set_mock_time(datetime.fromisoformat(when))
    for number in range(1, count + 1):
        request = TestRequest(
            method="POST",
            path="/api/cards",
            headers={"CF-Connecting-IP": [VISITORS[visitor]]},
            body={
                "templateId": "three-yang",
                "toName": f"測試收件人{number}",
                "fromName": visitor,
                "blessing": "新年快樂",
                "turnstileToken": DUMMY_TOKEN,
            },
        )
        response = sf.http.send(request)
        if response.status_code != 201:
            raise AssertionError(f"前置狀態建立失敗:第 {number} 次建卡回 {response.status_code},應為 201")
    rows = sf.db.query("SELECT source_hash, created_at FROM creation_logs ORDER BY id DESC LIMIT :n", n=count)
    after = sf.db.query("SELECT COUNT(*) FROM creation_logs")[0][0]
    expected_time = datetime.fromisoformat(when).isoformat()
    if after != before + count:
        raise AssertionError(f"前置狀態建立失敗:建卡紀錄多了 {after - before} 筆,應為 {count} 筆")
    if any(created_at != expected_time for _hash, created_at in rows) or len({h for h, _t in rows}) != 1:
        raise AssertionError("前置狀態建立失敗:新增的建卡紀錄時間或來源不一致")
