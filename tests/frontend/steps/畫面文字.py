"""畫面上的標題與表單有沒有出現的 Then(frontend dsl.md 〈Then 句型〉)。"""

from __future__ import annotations

from behave import then

from tests.frontend.support.世界 import ABSENT_MS, WAIT_MS

FORM_ELEMENTS = ("#tpl-picker", "#toName", "#blessing", "#fromName", "#submit")


@then('"{visitor}" 看到 "{heading}"')
def step_sees_heading(context, visitor: str, heading: str) -> None:
    world = context.world
    world.stall_check(f"預期看到標題 {heading!r}")
    page = world.visitor(visitor).page

    def check() -> None:
        visible = page.locator("h1:visible")
        assert visible.count() == 1, f"看得見的 h1 有 {visible.count()} 個,應恰好 1 個"
        actual = (visible.first.text_content() or "").strip()
        assert actual == heading, f"h1 的文字是 {actual!r},應為 {heading!r}"

    world.eventually(check, WAIT_MS)


@then('"{visitor}" 沒有看到做卡的表單')
def step_no_form(context, visitor: str) -> None:
    world = context.world
    world.stall_check("預期沒有看到做卡的表單")
    page = world.visitor(visitor).page

    def check() -> None:
        for selector in FORM_ELEMENTS:
            assert not page.locator(selector).first.is_visible(), f"做卡的表單元素 {selector} 看得見"

    world.absent(check, ABSENT_MS)
