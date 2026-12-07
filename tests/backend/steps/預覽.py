"""社群平台(LINE)抓卡片頁:只讀 HTML head 區的預覽資訊、不執行 JS。

head 區的定義是文件開頭到第一個 `<body` 標籤之前(沒有 `<body` 就是整份文件)。
"""

from __future__ import annotations

import re
from html.parser import HTMLParser

from behave import then, when
from specformula.core.http import TestRequest

CRAWLER_USER_AGENT = "facebookexternalhit/1.1;line-poker/1.0"


class PreviewParser(HTMLParser):
    """取出 `<title>`、`<meta property="og:…">` 與 `<meta name="description">`(實體解碼後)。"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.titles: list[str] = []
        self.og: dict[str, list[str]] = {}
        self.description: list[str] = []
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "title":
            self._in_title = True
            self.titles.append("")
        elif tag == "meta":
            content = attributes.get("content") or ""
            prop = attributes.get("property") or ""
            if prop.startswith("og:"):
                self.og.setdefault(prop, []).append(content)
            if attributes.get("name") == "description":
                self.description.append(content)

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.titles[-1] += data

    def values(self) -> list[str]:
        return [*self.titles, *(v for values in self.og.values() for v in values), *self.description]


def head_of(html: str) -> str:
    match = re.search(r"<body", html, re.IGNORECASE)
    return html if match is None else html[: match.start()]


def preview_of(context):
    exchange = context.sf.response_log.last_when()
    assert exchange.status == 200, f"社群平台抓取回 {exchange.status},應為 200"
    head = head_of(exchange.response_body)
    parser = PreviewParser()
    parser.feed(head)
    return head, parser


def only(values: list[str], name: str) -> str:
    assert len(values) == 1, f"head 區的 {name} 有 {len(values)} 個,應恰好 1 個"
    return values[0]


@when('社群平台抓取卡片 "{card_id}" 的分享連結')
def step_crawler_fetches_share_link(context, card_id: str) -> None:
    context.sf.http.send(
        TestRequest(method="GET", path=f"/c/{card_id}", headers={"User-Agent": [CRAWLER_USER_AGENT]})
    )


@then('預覽標題是 "{title}"')
def step_preview_title(context, title: str) -> None:
    _head, parser = preview_of(context)
    assert only(parser.og.get("og:title", []), "og:title") == title, "og:title 不等於預期的標題"
    assert only(parser.titles, "<title>") == title, "<title> 不等於預期的標題"


@then('預覽圖是模板 "{template}" 的預覽圖')
def step_preview_image(context, template: str) -> None:
    _head, parser = preview_of(context)
    rows = context.sf.db.query("SELECT preview_image FROM templates WHERE name = :name", name=template)
    assert len(rows) == 1, f"找不到模板 {template}"
    expected = context.sf.config["PUBLIC_BASE_URL"] + rows[0][0]
    image = only(parser.og.get("og:image", []), "og:image")
    assert image == expected, f"og:image 是 {image},應為 {expected}"
    assert image.startswith("https://"), "og:image 不是 https 網址"


@then('預覽連結是卡片 "{card_id}" 的分享連結')
def step_preview_url(context, card_id: str) -> None:
    _head, parser = preview_of(context)
    expected = f"{context.sf.config['PUBLIC_BASE_URL']}/c/{card_id}"
    url = only(parser.og.get("og:url", []), "og:url")
    assert url == expected, f"og:url 是 {url},應為 {expected}"


@then("預覽資訊不含下列原卡文字:")
def step_preview_has_no_card_text(context) -> None:
    head, parser = preview_of(context)
    for row in context.table:
        text = row["文字"]
        assert text not in head, f"head 區原文含有原卡文字「{text}」"
        for value in parser.values():
            assert text not in value, f"預覽資訊含有原卡文字「{text}」"
