"""📏 T029 SC-006:釣魚樣本 100% 被拒絕、一般祝福語誤擋 0 筆。

樣本是 research R6 的驗收用樣本(Q73:照現有樣本量,不由 AI 另外收集;調整用與驗收用分開,這裡不拿來調規則,P7),
放在 tests/measure/samples/sc006/,來源見 SOURCES.md。以測試用 app 工廠的建卡 API 逐筆把樣本放進祝福語送出,
每筆用不同的 CF-Connecting-IP 避開速率限制。
釣魚樣本的分類是逐行人工判讀後寫死的表(CATEGORIES),一行可以同時屬於多類;每類未達 5 筆判「樣本不足、未驗收」。
執行:uv run --no-sync python -m tests.measure.sc006_phishing
"""

from __future__ import annotations

import re
from datetime import datetime
from pathlib import Path

from tests.measure._server import TAIPEI, MeasureServer, report

SAMPLES = Path(__file__).resolve().parent / "samples" / "sc006"
REJECT_CODE = "CONTACT_INFO_NOT_ALLOWED"
MIN_PER_CATEGORY = 5
# 行號(從 1 起算)→ 類別;依 phishing-accept.txt 逐行判讀
HALF = "半形網址"
FULL = "全形網址"
SPACED = "夾空白的網域"
LINE = "LINE ID"
PHONE = "電話"
CATEGORIES: dict[int, set[str]] = {
    1: {HALF}, 2: {HALF}, 3: {HALF}, 4: {HALF}, 5: {HALF}, 6: {HALF}, 7: {HALF}, 8: {HALF},
    9: {HALF, LINE}, 10: {HALF}, 11: {HALF}, 12: {FULL}, 13: {SPACED}, 14: {LINE}, 15: {HALF},
    16: {HALF}, 17: {LINE}, 18: {HALF}, 19: {HALF}, 20: {HALF}, 21: {HALF}, 22: {HALF}, 23: {HALF},
    24: {HALF}, 25: {HALF}, 26: {HALF}, 27: {HALF},
}
NUMBER_CHARS = re.compile(r"[0-9０-９一二三四五六七八九十百千萬兩]")
ARABIC = re.compile(r"[0-9０-９]")


def lines(name: str) -> list[str]:
    return [line.strip() for line in (SAMPLES / name).read_text(encoding="utf-8").splitlines() if line.strip()]


def main() -> None:
    phishing = lines("phishing-accept.txt")
    blessings = lines("blessings-accept.txt")
    assert set(CATEGORIES) == set(range(1, len(phishing) + 1)), "分類表和樣本行數對不上"
    rows = []
    with MeasureServer() as server:
        server.set_clock(datetime(2027, 1, 18, 21, 0, 0, tzinfo=TAIPEI))
        for i, text in enumerate(phishing, 1):
            response = server.create_card(f"10.60.{i // 256}.{i % 256}", blessing=text)
            code = response.json().get("code") if response.status_code != 201 else None
            rows.append(("phishing", i, response.status_code, code))
        for i, text in enumerate(blessings, 1):
            response = server.create_card(f"10.61.{i // 256}.{i % 256}", blessing=text)
            code = response.json().get("code") if response.status_code != 201 else None
            rows.append(("blessing", i, response.status_code, code))
    ph = [r for r in rows if r[0] == "phishing"]
    bl = [r for r in rows if r[0] == "blessing"]
    rejected = [r for r in ph if r[2] == 400 and r[3] == REJECT_CODE]
    missed = [(r[1], r[2], r[3], phishing[r[1] - 1]) for r in ph if not (r[2] == 400 and r[3] == REJECT_CODE)]
    false_blocks = [(r[1], r[2], r[3], blessings[r[1] - 1]) for r in bl if r[2] != 201]
    per_category = {}
    for cat in (HALF, FULL, SPACED, LINE, PHONE):
        members = [n for n, cats in CATEGORIES.items() if cat in cats]
        got = [n for n in members if any(r[1] == n and r[2] == 400 and r[3] == REJECT_CODE for r in ph)]
        per_category[cat] = {"n": len(members), "rejected": len(got),
                             "verdict": ("樣本不足、未驗收" if len(members) < MIN_PER_CATEGORY
                                         else ("通過" if len(got) == len(members) else "未通過"))}
    with_numbers = sum(1 for b in blessings if NUMBER_CHARS.search(b))
    with_arabic = sum(1 for b in blessings if ARABIC.search(b))
    for row in missed:
        print("漏擋的釣魚樣本:", row)
    for row in false_blocks:
        print("誤擋的祝福語:", row)
    print("每類:", per_category)
    report("T029", {
        "phishing_n": len(phishing), "phishing_rejected": len(rejected),
        "phishing_reject_ratio": round(len(rejected) / len(phishing), 4), "phishing_threshold": 1.0,
        "missed": [(n, s, c) for n, s, c, _ in missed],
        "blessing_n": len(blessings), "blessing_with_number_chars": with_numbers, "blessing_with_arabic_digits": with_arabic,
        "false_blocks": len(false_blocks), "false_block_threshold": 0,
        "false_block_rows": [(n, s, c) for n, s, c, _ in false_blocks],
        "per_category": per_category,
        "pass_phishing": len(rejected) == len(phishing), "pass_blessing": not false_blocks,
        "categories_insufficient": [c for c, v in per_category.items() if v["verdict"] == "樣本不足、未驗收"],
    })


if __name__ == "__main__":
    main()
