"""📏 T032 NFR-006:每天 50 張上限,5 個不同來源各送到上限加 1 張(時鐘每次前進 2 分鐘)。

記下每個來源第 51 張的狀態碼與是否 RATE_LIMITED_PER_DAY;門檻:5 個來源都被拒絕。
執行:uv run --no-sync python -m tests.measure.nfr006_daily
"""

from __future__ import annotations

from datetime import datetime, timedelta

from tests.measure._server import TAIPEI, MeasureServer, report

START = datetime(2027, 1, 12, 9, 0, 0, tzinfo=TAIPEI)
SOURCES = [f"203.0.113.{n}" for n in (21, 22, 23, 24, 25)]


def main() -> None:
    with MeasureServer() as server:
        now = START
        results = {}
        for n in range(1, 52):
            now += timedelta(minutes=2)
            server.set_clock(now)
            for ip in SOURCES:
                response = server.create_card(ip)
                if n <= 50 and response.status_code != 201:
                    results.setdefault(ip, {})["early_reject"] = (n, response.status_code, response.json().get("code"))
                if n == 51:
                    results.setdefault(ip, {})["51st"] = (response.status_code, response.json().get("code"))
        for ip in SOURCES:
            print(ip, results.get(ip))
        rejected = sum(1 for ip in SOURCES if results.get(ip, {}).get("51st") == (429, "RATE_LIMITED_PER_DAY")
                       and "early_reject" not in results.get(ip, {}))
        report("T032", {"per_source": {ip: results.get(ip) for ip in SOURCES}, "rejected_sources": rejected,
                        "threshold": 5, "pass": rejected == 5})


if __name__ == "__main__":
    main()
