"""📏 T030 SC-007、NFR-006:同一來源每分鐘 5 張、每天 50 張的上限。

同一個 CF-Connecting-IP:同一分鐘內送 6 張,記下第 6 張是否 429;再以時鐘每次前進 2 分鐘送到第 51 張成功計數之後,
記下超過每天上限的那一張是否 429。門檻:超過上限的請求 100% 被拒絕。
執行:uv run --no-sync python -m tests.measure.sc007_rate_limit
"""

from __future__ import annotations

from datetime import datetime, timedelta

from tests.measure._server import TAIPEI, MeasureServer, report

START = datetime(2027, 1, 10, 10, 0, 0, tzinfo=TAIPEI)
IP = "203.0.113.7"


def main() -> None:
    with MeasureServer() as server:
        now = START
        server.set_clock(now)
        minute = [server.create_card(IP) for _ in range(6)]
        minute_codes = [r.status_code for r in minute]
        sixth = minute[5]
        print("同一分鐘 6 張的狀態碼:", minute_codes, "第 6 張 code:", sixth.json().get("code"))
        succeeded = sum(1 for c in minute_codes if c == 201)
        daily_reject = None
        attempts = 0
        while succeeded < 51 and attempts < 200:
            now += timedelta(minutes=2)
            server.set_clock(now)
            response = server.create_card(IP)
            attempts += 1
            if response.status_code == 201:
                succeeded += 1
            else:
                daily_reject = (succeeded + 1, response.status_code, response.json().get("code"))
                break
        print("每天上限:成功", succeeded, "張後的下一張:", daily_reject)
        over_limit = [(6, sixth.status_code, sixth.json().get("code"))]
        if daily_reject:
            over_limit.append(daily_reject)
        rejected = [x for x in over_limit if x[1] == 429]
        ratio = len(rejected) / 2
        report("T030", {
            "minute_codes": minute_codes, "sixth_code": sixth.json().get("code"),
            "sixth_retry_after": sixth.headers.get("Retry-After"),
            "daily_successes_before_reject": succeeded, "daily_reject": daily_reject,
            "over_limit_rejected_ratio": ratio, "threshold": 1.0, "pass": ratio == 1.0 and succeeded == 50,
        })


if __name__ == "__main__":
    main()
