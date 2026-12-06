"""卡片頁的 Given 句型(frontend dsl.md 〈Given 句型〉):已拆開。做法在 support/卡片頁.py,和「已從…按了 回一張」共用。"""

from __future__ import annotations

from behave import given

from tests.frontend.support import 卡片頁


@given('"{visitor}" 已拆開 "{card_name}" 的紅包')
def step_broke_open(context, visitor: str, card_name: str) -> None:
    卡片頁.break_open(context.world, visitor, card_name)
