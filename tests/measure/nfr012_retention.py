"""📏 T038 NFR-012:來源位址只存雜湊、不超過 7 天、不顯示。

3 個來源各建 1 張卡,時鐘前進 7 天又 1 分鐘後再建 1 張,記下 creation_logs 裡 7 天前的筆數(門檻 0)、
creation_logs 與 cards 的每一欄是否都不含原始位址(門檻 0 筆)、做卡頁與卡片頁的 HTML 是否不含原始位址(門檻 0 頁)。
執行:uv run --no-sync python -m tests.measure.nfr012_retention
"""

from __future__ import annotations

from datetime import datetime, timedelta

from tests.measure._server import TAIPEI, MeasureServer, report

START = datetime(2027, 1, 5, 10, 0, 0, tzinfo=TAIPEI)
IPS = ["198.51.100.11", "198.51.100.12", "198.51.100.13"]
LATER_IP = "198.51.100.14"


def main() -> None:
    with MeasureServer() as server:
        server.set_clock(START)
        cards = []
        for ip in IPS:
            response = server.create_card(ip)
            assert response.status_code == 201, response.text
            cards.append(response.json()["cardId"])
        before_logs = server.query("SELECT COUNT(*) FROM creation_logs")[0][0]
        later = START + timedelta(days=7, minutes=1)
        server.set_clock(later)
        response = server.create_card(LATER_IP)
        assert response.status_code == 201, response.text
        cards.append(response.json()["cardId"])
        cutoff = (later - timedelta(days=7)).isoformat()
        logs = server.query("SELECT source_hash, created_at FROM creation_logs")
        old = [row for row in logs if row[1] < cutoff]
        rows = logs + server.query("SELECT * FROM cards")
        all_ips = IPS + [LATER_IP]
        db_leaks = sum(1 for row in rows if any(ip in str(v) for v in row for ip in all_ips))
        pages = [server.client.get("/", headers={"CF-Connecting-IP": IPS[0]}).text]
        pages += [server.client.get(f"/c/{c}", headers={"CF-Connecting-IP": IPS[0]}).text for c in cards]
        page_leaks = sum(1 for p in pages if any(ip in p for ip in all_ips))
        hash_ok = all(len(row[0]) == 64 and all(ch in "0123456789abcdef" for ch in row[0]) for row in logs)
    print("前進前紀錄數:", before_logs, "前進後紀錄數:", len(logs), "7 天前的:", len(old))
    report("T038", {"logs_before": before_logs, "logs_after": len(logs), "older_than_7d": len(old),
                    "db_rows_with_ip": db_leaks, "pages_checked": len(pages), "pages_with_ip": page_leaks,
                    "source_hash_hex64": hash_ok, "threshold": "7 天前 0 筆、資料庫 0 筆、頁面 0 頁",
                    "pass": len(old) == 0 and db_leaks == 0 and page_leaks == 0 and hash_ok})


if __name__ == "__main__":
    main()
