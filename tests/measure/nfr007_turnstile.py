"""📏 T035 NFR-007:正式組裝的人機驗證,以 Cloudflare 官方測試金鑰量。

以 uvicorn --factory app.main:create_production_app 啟動(只換成官方測試 secret 與 sitekey),各送 3 次建卡:
- 一律通過的 secret → 201
- 一律失敗的 secret → 403 HUMAN_CHECK_FAILED
- siteverify 位址指到本機關閉的 port(見 _prod_closed_siteverify.py)→ 503 HUMAN_CHECK_UNAVAILABLE
- token 空字串 → 400 HUMAN_CHECK_REQUIRED
另照 Q75 對正式組裝打 GET、POST /__test__/clock,門檻兩者都 404。符合預期的比例門檻 100%。
只連 Turnstile 官方的 siteverify(前兩組),不連正式站。官方測試金鑰是公開的測試值,不是密鑰;仍不印出。
執行:uv run --no-sync python -m tests.measure.nfr007_turnstile
"""

from __future__ import annotations

from tests.measure._server import MeasureServer, free_port, report

# https://developers.cloudflare.com/turnstile/troubleshooting/testing/
SECRET_ALWAYS_PASS = "1x0000000000000000000000000000000AA"
SECRET_ALWAYS_FAIL = "2x0000000000000000000000000000000AA"
SITEKEY_ALWAYS_PASS = "1x00000000000000000000AA"
DUMMY_TOKEN = "XXXX.DUMMY.TOKEN.XXXX"
PROD = "app.main:create_production_app"
CLOSED = "tests.measure._prod_closed_siteverify:create_app"


def run_group(name: str, factory: str, secret: str, token: str, expect: tuple[int, str | None],
              extra: dict[str, str] | None = None, clock_probe: bool = False) -> list[dict]:
    env = {"TURNSTILE_SECRET": secret, "TURNSTILE_SITEKEY": SITEKEY_ALWAYS_PASS, **(extra or {})}
    rows = []
    with MeasureServer(factory=factory, extra_env=env, ready_path="/") as server:
        for n in range(3):
            response = server.create_card(f"192.0.2.{10 * len(name) + n}", token=token)
            code = None if response.status_code == 201 else response.json().get("code")
            rows.append({"group": name, "try": n + 1, "status": response.status_code, "code": code,
                         "ok": (response.status_code, code) == expect})
        if clock_probe:
            for method in ("GET", "POST"):
                response = server.client.request(method, "/__test__/clock",
                                                  json={"now": "2027-01-01T00:00:00+08:00"} if method == "POST" else None)
                rows.append({"group": f"{method} /__test__/clock", "status": response.status_code,
                             "ok": response.status_code == 404})
    return rows


def main() -> None:
    rows = []
    rows += run_group("通過", PROD, SECRET_ALWAYS_PASS, DUMMY_TOKEN, (201, None), clock_probe=True)
    rows += run_group("失敗", PROD, SECRET_ALWAYS_FAIL, DUMMY_TOKEN, (403, "HUMAN_CHECK_FAILED"))
    closed = f"http://127.0.0.1:{free_port()}/turnstile/v0/siteverify"
    rows += run_group("連不上", CLOSED, SECRET_ALWAYS_PASS, DUMMY_TOKEN, (503, "HUMAN_CHECK_UNAVAILABLE"),
                      extra={"MEASURE_SITEVERIFY_URL": closed})
    rows += run_group("token 空白", PROD, SECRET_ALWAYS_PASS, "", (400, "HUMAN_CHECK_REQUIRED"))
    for row in rows:
        print(row)
    ok = sum(1 for r in rows if r["ok"])
    report("T035", {"rows": rows, "ok": ok, "total": len(rows), "ratio": round(ok / len(rows), 4),
                    "threshold": 1.0, "pass": ok == len(rows)})


if __name__ == "__main__":
    main()
