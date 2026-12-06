"""acceptance 的 Behave 環境:沿用前端的測試接縫(frontend dsl.md 〈測試接縫〉)。

一個 Behave 行程只開一個 Chromium;每個情境一個測試伺服器子行程與暫存 SQLite、每位訪客一個 browser context;
情境結束檢查 E1~E4 掛在 after_scenario,回收放在 finally。這些都直接引用前端的 hooks,不另寫一份。
acceptance 自己的 Step Definition 在 steps/旅程.py,和前端的 Step Definition 不在同一個行程註冊。
"""

from __future__ import annotations

from tests.frontend.environment import after_all, after_scenario, before_all, before_scenario, before_step

__all__ = ["before_all", "after_all", "before_scenario", "before_step", "after_scenario"]
