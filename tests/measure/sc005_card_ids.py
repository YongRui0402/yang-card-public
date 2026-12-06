"""📏 T031 SC-005、NFR-001:卡片識別碼不重複、不可推算。

連續建 1,000 張卡(每張不同 CF-Connecting-IP,避開速率限制),記下重複數(門檻 0)、是否全是 22 個 URL 安全字元,
以及相鄰兩張的共同前綴長度與「字元差」分布(門檻:看不出遞增關係)。
執行:uv run --no-sync python -m tests.measure.sc005_card_ids
"""

from __future__ import annotations

import re
import statistics
from collections import Counter
from datetime import datetime

from tests.measure._server import TAIPEI, MeasureServer, report

N = 1000
ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_"
PATTERN = re.compile(r"^[A-Za-z0-9_-]{22}$")


def as_int(card_id: str) -> int:
    value = 0
    for ch in card_id:
        value = value * 64 + ALPHABET.index(ch)
    return value


def common_prefix(a: str, b: str) -> int:
    n = 0
    for x, y in zip(a, b):
        if x != y:
            break
        n += 1
    return n


def main() -> None:
    with MeasureServer() as server:
        server.set_clock(datetime(2027, 1, 15, 12, 0, 0, tzinfo=TAIPEI))
        ids = []
        for i in range(N):
            ip = f"10.{(i >> 16) & 255}.{(i >> 8) & 255}.{i & 255}"
            response = server.create_card(ip)
            assert response.status_code == 201, (i, response.status_code, response.text[:200])
            ids.append(response.json()["cardId"])
    duplicates = sum(c - 1 for c in Counter(ids).values() if c > 1)
    bad_format = [x for x in ids if not PATTERN.match(x)]
    prefixes = [common_prefix(a, b) for a, b in zip(ids, ids[1:])]
    diffs = [as_int(b) - as_int(a) for a, b in zip(ids, ids[1:])]
    increasing = sum(1 for d in diffs if d > 0)
    prefix_dist = dict(sorted(Counter(prefixes).items()))
    # 隨機 22 字元(64 進位):相鄰兩張共同前綴的期望約 1/63;遞增 ID 會有很長的共同前綴、差值幾乎都同號
    print("前 3 個識別碼(示意):", ids[:3])
    print("相鄰共同前綴長度分布:", prefix_dist)
    print("相鄰差值為正的比例:", increasing / len(diffs))
    result = {
        "n": N, "duplicates": duplicates, "bad_format": len(bad_format),
        "prefix_len_distribution": prefix_dist, "prefix_len_max": max(prefixes),
        "prefix_len_mean": round(statistics.mean(prefixes), 4),
        "positive_diff_ratio": round(increasing / len(diffs), 4),
    }
    no_trend = result["prefix_len_max"] <= 3 and 0.4 <= result["positive_diff_ratio"] <= 0.6
    result.update({"threshold": "重複 0、格式全對、看不出遞增(前綴 ≤3、正差比例 0.4~0.6)",
                   "pass": duplicates == 0 and not bad_format and no_trend})
    report("T031", result)


if __name__ == "__main__":
    main()
