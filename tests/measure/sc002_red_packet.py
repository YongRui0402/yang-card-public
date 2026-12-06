"""📏 T028 SC-002、NFR-004:模擬 4G 下,從開始導覽到看見寫著收件人的紅包的時間(門檻 2,000 ms)。只代表本機。

Q72:Playwright Chromium 以 CDP 套 DevTools「Slow 4G」預設、停用快取,三個模板的卡片頁各量 5 次,取最大值和 2 秒比較。
Slow 4G 的數值照 devtools-frontend front_end/core/sdk/NetworkManager.ts 的 Slow4GConditions(main 分支,2026-12-07 讀):
download 1.6*1000*1000/8*.9、upload 750*1000/8*.9(bytes/s)、latency 150*3.75(ms)。沒有另外節流 CPU。
每次量測都開新的 browser context(冷快取)。量的是頁內的 performance.now()(以導覽開始為原點),
在樣式表都載入、已有首次繪製、[data-hb-to] 看得見(有非零大小、visibility 不是 hidden)且文字等於收件人的第一個 frame;Python 端的牆鐘時間另記作對照。
Turnstile 的網域一律攔下,外連請求另記。
執行:uv run --no-sync python -m tests.measure.sc002_red_packet
"""

from __future__ import annotations

import statistics
from datetime import datetime
import time

from playwright.sync_api import sync_playwright

from tests.measure._server import TAIPEI, MeasureServer, report

SLOW_4G = {"offline": False, "downloadThroughput": 1.6 * 1000 * 1000 / 8 * .9,
           "uploadThroughput": 750 * 1000 / 8 * .9, "latency": 150 * 3.75}
TEMPLATES = ["yang-mimi", "golden-yang", "three-yang"]
RUNS = 5
THRESHOLD_MS = 2000
TO_NAME = "阿嬤"
# 只在 requestAnimationFrame 檢查(畫面被樣式表擋住時不會有 frame):樣式表都載入、已有首次繪製(FCP)、
# [data-hb-to] 有大小且文字是收件人,記下 max(performance.now(), FCP)
INIT = """
(() => {
  const want = %s;
  const check = () => {
    if (window.__hbVisibleAt !== undefined) return;
    const el = document.querySelector('[data-hb-to]');
    const sheets = Array.from(document.querySelectorAll('link[rel="stylesheet"]'));
    const fcp = performance.getEntriesByName('first-contentful-paint')[0];
    if (el && fcp && sheets.every(l => l.sheet)) {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      const visible = r.width > 0 && r.height > 0 && cs.visibility !== 'hidden';
      if (visible && el.textContent === want) {
        window.__hbVisibleAt = Math.max(performance.now(), fcp.startTime);
        window.__hbResources = performance.getEntriesByType('resource').map(e => e.name.split('/').pop());
        return;
      }
    }
    requestAnimationFrame(check);
  };
  requestAnimationFrame(check);
})();
""" % ('"' + TO_NAME + '"')


def main() -> None:
    rows = []
    external = []
    with MeasureServer() as server, sync_playwright() as pw:
        server.set_clock(datetime(2027, 1, 30, 19, 0, 0, tzinfo=TAIPEI))
        cards = {}
        for i, template in enumerate(TEMPLATES):
            response = server.create_card(f"198.51.100.{240 + i}", template_id=template, to_name=TO_NAME)
            assert response.status_code == 201, response.text
            cards[template] = response.json()["cardId"]
        browser = pw.chromium.launch()
        try:
            for template in TEMPLATES:
                for run in range(1, RUNS + 1):
                    context = browser.new_context(viewport={"width": 390, "height": 844}, is_mobile=True,
                                                  extra_http_headers={"CF-Connecting-IP": f"198.51.100.{run}"})
                    context.route("https://challenges.cloudflare.com/**", lambda route: route.abort())
                    context.add_init_script(INIT)
                    page = context.new_page()
                    page.on("request", lambda r: external.append(r.url)
                            if not r.url.startswith(server.origin) and not r.url.startswith("data:") else None)
                    cdp = context.new_cdp_session(page)
                    cdp.send("Network.enable")
                    cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
                    cdp.send("Network.emulateNetworkConditions", SLOW_4G)
                    started = time.perf_counter()
                    page.goto(f"{server.origin}/c/{cards[template]}", wait_until="commit")
                    # 頁面的 CSP 不允許 unsafe-eval,wait_for_function 會被擋;改由 Python 經 CDP 輪詢
                    deadline = time.perf_counter() + 30
                    while page.evaluate("window.__hbVisibleAt") is None:
                        assert time.perf_counter() < deadline, "30 秒內沒看見寫著收件人的紅包"
                        page.wait_for_timeout(20)
                    wall_ms = (time.perf_counter() - started) * 1000
                    in_page = page.evaluate("window.__hbVisibleAt")
                    transferred = page.evaluate(
                        "performance.getEntriesByType('navigation').concat(performance.getEntriesByType('resource'))"
                        ".reduce((s, e) => s + (e.transferSize || 0), 0)")
                    resources = page.evaluate("window.__hbResources")
                    rows.append({"template": template, "run": run, "in_page_ms": round(in_page, 1),
                                 "wall_ms": round(wall_ms, 1), "bytes_at_end": transferred, "resources_before": resources})
                    context.close()
        finally:
            browser.close()
    for row in rows:
        print(row)
    in_page = [r["in_page_ms"] for r in rows]
    per_template = {t: max(r["in_page_ms"] for r in rows if r["template"] == t) for t in TEMPLATES}
    worst = max(in_page)
    report("T028", {"network": "DevTools Slow 4G(1.44 Mbps 下、0.675 Mbps 上、562.5 ms)、停用快取、無 CPU 節流",
                    "runs": len(rows), "max_ms": worst, "median_ms": round(statistics.median(in_page), 1),
                    "max_wall_ms": max(r["wall_ms"] for r in rows), "per_template_max_ms": per_template,
                    "external_requests": sorted(set(external)), "threshold_ms": THRESHOLD_MS,
                    "note": "只代表本機", "pass": worst <= THRESHOLD_MS})


if __name__ == "__main__":
    main()
