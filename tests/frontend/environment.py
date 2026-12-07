"""前端 BDD 的 Behave 環境(frontend dsl.md 〈測試接縫〉):

一個 Behave 行程只開一個 Chromium;每個情境一個測試伺服器子行程與暫存 SQLite、每位訪客一個 browser context。
情境結束檢查 E1~E4 掛在 after_scenario,不論前面步驟成敗都執行,不過時丟出 AssertionError 讓情境失敗;
回收(關閉 context、終止並回收子行程、刪掉暫存檔)放在 finally。測試程式不引用 app/ 的任何模組。
"""

from __future__ import annotations

from behave.model_core import Status
from playwright.sync_api import sync_playwright

from tests.frontend.support.世界 import World
from tests.frontend.support.情境結束檢查 import run_all


def before_all(context) -> None:
    context.playwright = sync_playwright().start()
    context.browser = context.playwright.chromium.launch()


def after_all(context) -> None:
    try:
        context.browser.close()
    finally:
        context.playwright.stop()


def before_scenario(context, scenario) -> None:
    context.world = None
    world = World(context.playwright, context.browser)
    context.world = world
    world.start()


def before_step(context, step) -> None:
    context.step_sentence = f"{step.keyword} {step.name}"


def after_scenario(context, scenario) -> None:
    world = context.world
    context.world = None
    if world is None:
        return
    try:
        problems = run_all(world)
    finally:
        world.close()
    if problems:
        scenario.set_status(Status.failed)
        raise AssertionError("情境結束檢查不過:\n" + "\n".join(problems))
