"""acceptance 五條旅程的 Step Definition(specs/plans/001-greeting-card/features/acceptance/greeting-card.feature)。

換法照 frontend dsl.md 與 backend dsl.md〈展開說明〉001 那一節:
- 畫面動作沿用前端共用動作(tests/frontend/support:做卡頁、卡片頁、世界)與情境結束檢查;
- LINE 預覽以 HTTP 抓卡片頁、只讀 head 區(不執行 JS);
- 回卡數、卡片存不存在讀測試伺服器的 SQLite 暫存檔;
- 站長下架以 APIRequestContext 帶 Bearer(TestServer.takedown),路人下架不帶 Authorization;
- Background 只確認 migration 寫好的節日與模板,不寫入(Q41)。

前端的 Step Definition 不 import(會在這個行程註冊前端的句型、和這裡的句型互相撞);只 import support。
測試以黑箱方式跑:不引用 app/ 的任何模組。
"""

from __future__ import annotations

import re
import secrets
from datetime import datetime, timedelta
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlsplit

from behave import given, step, then, when

from tests.frontend.support import 卡片頁, 做卡頁
from tests.frontend.support.世界 import (ABSENT_MS, TEMPLATE_IDS, VISITOR_IPS, WAIT_MS, Action, World, card_row,
                                        wait_or_stall)
from tests.frontend.support.伺服器 import PUBLIC_BASE_URL, TAIPEI, iso
from tests.frontend.support.卡片頁 import card_views, count_visible, text_of, view_posts

FESTIVALS = {"羊年": "yang-2027"}
PREFIX = "前置狀態建立失敗:"
SHARE_URL = re.compile(r"^https://yang\.test/c/[A-Za-z0-9_-]{22}$")
CRAWLER_USER_AGENT = "facebookexternalhit/1.1;line-poker/1.0"
CARD_STATES = ('#hb:visible, [data-state="removed"]:visible, [data-state="expired"]:visible, '
               '[data-state="not-found"]:visible')
OPENED = '#views:visible, .views[data-state="views-offline"]:visible'
MAKER_OR_ENDED = '#maker:visible, [data-state="ended"]:visible'
FORM_ELEMENTS = ("#tpl-picker", "#toName", "#blessing", "#fromName", "#submit")


# --- 共用 ---

def taipei(text: str) -> datetime:
    """台灣時間 YYYY-MM-DD HH:MM 轉成 +08:00 的時間點。"""
    return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=TAIPEI)


def set_clock(world: World, moment: datetime) -> None:
    world.set_now(moment)
    actual = world.server.read_clock()
    if actual != moment:
        raise AssertionError(f"GET /__test__/clock 讀回 {actual.isoformat()},應為 {moment.isoformat()}")


def api_action(world: World, sentence: str, actor: str, card_name: str | None) -> Action:
    """不經瀏覽器的動作(站長、路人):動作紀錄照樣記,沒有頁面。"""
    action = Action(sentence, actor, card_name, world.log.next_seq, world.server.card_count())
    world.actions.append(action)
    return action


def button_locator(page, button: str):
    """文字等於按鈕、看得見的 a 或 button。"""
    return page.locator("a:visible, button:visible").filter(has_text=re.compile(rf"^\s*{re.escape(button)}\s*$"))


def create_posts(world: World, action: Action):
    return world.log.since(action.start_seq, action.visitor, "POST", "/api/cards")


def names_of(card_name: str) -> tuple[str, str]:
    """卡片名稱「從誰給給誰」拆成 (從誰, 給誰)。"""
    from_name, sep, to_name = card_name.partition("給")
    assert sep, f"卡片名稱 {card_name!r} 不是「從誰給給誰」"
    return from_name, to_name


class PreviewParser(HTMLParser):
    """取出 head 區的 `<title>` 與 `<meta property="og:…">`(實體解碼後)。"""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.titles: list[str] = []
        self.og: dict[str, list[str]] = {}
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if tag == "title":
            self._in_title = True
            self.titles.append("")
        elif tag == "meta" and (attributes.get("property") or "").startswith("og:"):
            self.og.setdefault(attributes["property"], []).append(attributes.get("content") or "")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.titles[-1] += data


def crawl_preview(context, card_name: str) -> tuple[str, PreviewParser]:
    """LINE 爬蟲:以 HTTP 抓 /c/<卡片識別碼>、不執行 JS,只讀第一個 <body 之前的 head 區。"""
    world = context.world
    request = context.playwright.request.new_context(
        base_url=world.server.origin, extra_http_headers={"User-Agent": CRAWLER_USER_AGENT})
    try:
        response = request.get(f"/c/{world.card_id(card_name)}")
        assert response.status == 200, f"社群平台抓取回 {response.status},應為 200"
        html = response.text()
    finally:
        request.dispose()
    match = re.search(r"<body", html, re.IGNORECASE)
    head = html if match is None else html[: match.start()]
    parser = PreviewParser()
    parser.feed(head)
    return head, parser


def only(values: list[str], name: str) -> str:
    assert len(values) == 1, f"head 區的 {name} 有 {len(values)} 個,應恰好 1 個"
    return values[0]


# --- Background 與時間 ---

@given('節日 "{festival}" 的卡片失效時間是台灣時間 "{expires}",模板有:')
def step_festival_and_templates(context, festival: str, expires: str) -> None:
    """只確認 migration 寫好的節日與模板,不寫入(Q41)。"""
    server = context.world.server
    festival_id = FESTIVALS[festival]
    expected_expires = iso(taipei(expires))
    rows = server.query("SELECT name, expires_at FROM festivals WHERE festival_id = :id", id=festival_id)
    if rows != [(festival, expected_expires)]:
        raise AssertionError(f"{PREFIX}節日 {festival} 的資料是 {rows},應為 {[(festival, expected_expires)]}")
    names = [row[0] for row in server.query(
        "SELECT name FROM templates WHERE festival_id = :id ORDER BY sort_order", id=festival_id)]
    expected = [row["模板"] for row in context.table]
    if names != expected:
        raise AssertionError(f"{PREFIX}節日 {festival} 的模板依序是 {names},應為 {expected}")


@given('現在是台灣時間 "{moment}"')
def step_now_is(context, moment: str) -> None:
    set_clock(context.world, taipei(moment))


@step("時間過了 {minutes:d} 分鐘")
def step_time_passes(context, minutes: int) -> None:
    world = context.world
    set_clock(world, world.now + timedelta(minutes=minutes))


@step('時間來到台灣時間 "{moment}"')
def step_time_reaches(context, moment: str) -> None:
    set_clock(context.world, taipei(moment))


# --- 前置資料 ---

@given('有一張用模板 "{template}" 做的卡:')
def step_card_exists(context, template: str) -> None:
    world = context.world
    row = context.table[0]
    card_id = secrets.token_urlsafe(16)
    world.server.execute(
        "INSERT INTO cards (card_id, template_id, to_name, from_name, blessing, views, removed, reply_to_card_id, created_at) "
        "VALUES (:id, :template_id, :to_name, :from_name, :blessing, 0, 0, NULL, :created_at)",
        id=card_id, template_id=TEMPLATE_IDS[template], to_name=row["給誰"], from_name=row["從誰"],
        blessing=row["祝福"], created_at=iso(world.now),
    )
    world.cards[f"{row['從誰']}給{row['給誰']}"] = card_id
    expected = (card_id, TEMPLATE_IDS[template], row["給誰"], row["從誰"], row["祝福"], 0, 0, None, iso(world.now))
    actual = card_row(world, card_id)
    if actual != expected:
        raise AssertionError(f"{PREFIX}cards 讀回 {actual},應為 {expected}")


@given('"{visitor}" 在過去 1 分鐘內已經做了 {count:d} 張卡')
def step_made_cards_in_last_minute(context, visitor: str, count: int) -> None:
    """速率限制只算真的建卡成功的次數:在 30 秒前真的呼叫建卡 API,再把時鐘撥回現在。"""
    world = context.world
    now = world.now
    before = world.server.card_count()
    request = world.visitor(visitor).context.request
    set_clock(world, now - timedelta(seconds=30))
    for index in range(1, count + 1):
        response = request.post(
            world.url("/api/cards"),
            headers={"CF-Connecting-IP": VISITOR_IPS[visitor]},
            data={"templateId": "three-yang", "toName": f"測試收件人{index}", "fromName": visitor,
                  "blessing": "新年快樂", "turnstileToken": "XXXX.DUMMY.TOKEN.XXXX"},
        )
        if response.status != 201:
            raise AssertionError(f"{PREFIX}第 {index} 張卡的 POST /api/cards 回 {response.status},應為 201")
    set_clock(world, now)
    made = world.server.card_count() - before
    if made != count:
        raise AssertionError(f"{PREFIX}cards 多了 {made} 筆,應為 {count} 筆")


# --- When:做卡 ---

@when('"{visitor}" 用模板 "{template}" 做一張卡:')
def step_make_card(context, visitor: str, template: str) -> None:
    """開做卡頁、選模板、填三欄、送出;活動已結束時做卡頁沒有表單,記下「被做卡頁擋下」就結束。"""
    world = context.world
    row = context.table[0]
    action = world.begin_action(context.step_sentence, visitor)
    page = world.visitor(visitor).new_page()
    做卡頁.goto(world, page, "/")
    wait_or_stall(action, "#maker 或 [data-state=\"ended\"] 看得見",
                  lambda: page.locator(MAKER_OR_ENDED).first.wait_for(state="visible"))
    if page.locator('[data-state="ended"]').is_visible():
        action.ended_page = True
        world.end_action(action)
        return
    wait_or_stall(action, "頁面 load 事件", lambda: page.wait_for_load_state("load"))
    做卡頁.choose_template(action, page, template)
    做卡頁.fill(action, page, "#toName", row["給誰"])
    做卡頁.fill(action, page, "#blessing", row["祝福"])
    做卡頁.fill(action, page, "#fromName", row["從誰"])
    做卡頁.submit_and_wait(action, page)
    world.end_action(action)


@when('"{visitor}" 選模板 "{template}",寫祝福 "{blessing}" 送出')
def step_choose_and_submit(context, visitor: str, template: str, blessing: str) -> None:
    world = context.world
    action = world.begin_action(context.step_sentence, visitor)
    page = world.visitor(visitor).page
    做卡頁.choose_template(action, page, template)
    做卡頁.fill(action, page, "#blessing", blessing)
    做卡頁.submit_and_wait(action, page)
    world.end_action(action)


# --- When:看卡與回一張 ---

@when('"{visitor}" 打開 "{card_name}" 的卡')
def step_open_card(context, visitor: str, card_name: str) -> None:
    """打開分享連結;正常的卡先看到紅包,拆開才看到卡面、才記瀏覽(001-FR-005、Q54),所以有紅包就拆開。"""
    world = context.world
    action = world.begin_action(context.step_sentence, visitor, card_name)
    page = world.visitor(visitor).new_page()
    做卡頁.goto(world, page, f"/c/{world.card_id(card_name)}")
    wait_or_stall(action, "頁面 load 事件", lambda: page.wait_for_load_state("load"))
    wait_or_stall(action, '#hb、[data-state="removed"]、[data-state="expired"]、[data-state="not-found"] 其中一個看得見',
                  lambda: page.locator(CARD_STATES).first.wait_for(state="visible"))
    if not action.stalled and page.locator("#hb").is_visible():
        wait_or_stall(action, "#open 可以按", lambda: page.locator("#open").click())
        wait_or_stall(action, "卡面 #card 看得見", lambda: page.locator("#card").wait_for(state="visible"))
        wait_or_stall(action, '#views 顯示數字或 .views[data-state="views-offline"] 看得見',
                      lambda: page.locator(OPENED).first.wait_for(state="visible"))
    world.end_action(action)


@when('"{visitor}" 在 "{card_name}" 的卡按 "回一張"')
def step_press_reply(context, visitor: str, card_name: str) -> None:
    world = context.world
    action = world.begin_action(context.step_sentence, visitor, card_name)
    page = world.visitor(visitor).page
    wait_or_stall(action, "#reply 可以按", lambda: page.locator("#reply").click())
    wait_or_stall(action, "#maker 看得見", lambda: page.locator("#maker").wait_for(state="visible"))
    world.end_action(action)


# --- When:下架 ---

@when('"{actor}" 沒有站長憑證就下架 "{card_name}" 的卡')
def step_takedown_without_credential(context, actor: str, card_name: str) -> None:
    """不帶 Authorization 呼叫站長下架;回應記在動作紀錄,由後面的 Then 判斷。"""
    world = context.world
    action = api_action(world, context.step_sentence, actor, card_name)
    request = context.playwright.request.new_context(base_url=world.server.origin)
    try:
        response = request.post(f"/api/admin/cards/{world.card_id(card_name)}/takedown")
        action.http_status = response.status
        try:
            action.http_body = response.json()
        except Exception:
            action.http_body = None
    finally:
        request.dispose()
    action.end_seq = world.log.next_seq


@when('"站長" 下架 "{card_name}" 的卡')
def step_admin_takedown(context, card_name: str) -> None:
    """站長以 Authorization: Bearer 帶站長憑證下架(憑證不印、不寫進紀錄)。"""
    world = context.world
    action = api_action(world, context.step_sentence, "站長", card_name)
    action.http_status = world.server.takedown(world.card_id(card_name))
    action.end_seq = world.log.next_seq
    if action.http_status != 200:
        raise AssertionError(f"站長下架 {card_name} 回 {action.http_status},應為 200")


# --- Then:做卡結果 ---

@then('"{visitor}" 拿到 "{card_name}" 這張卡的分享連結')
def step_gets_share_link(context, visitor: str, card_name: str) -> None:
    """① 建成功畫面顯示分享連結 ② cards 有這張卡 ③ POST /api/cards 恰好一次、回 201。"""
    world = context.world
    world.stall_check(f'預期拿到 "{card_name}" 這張卡的分享連結')
    action = world.last_action
    page = world.visitor(visitor).page
    from_name, to_name = names_of(card_name)

    def check() -> None:
        assert page.locator('[data-state="created"]').is_visible(), '建成功畫面 [data-state="created"] 看不見'
        value = page.locator("#share-url").input_value()
        assert SHARE_URL.match(value), f"#share-url 的值是 {value!r},不符 https://yang.test/c/<22 字元>"
        card_id = value.rsplit("/", 1)[1]
        rows = world.server.query("SELECT from_name, to_name FROM cards WHERE card_id = :id", id=card_id)
        assert rows == [(from_name, to_name)], f"cards 裡 {card_id} 是 {rows},應為 {[(from_name, to_name)]}"
        posts = create_posts(world, action)
        assert len(posts) == 1, f"POST /api/cards 送出 {len(posts)} 次,應恰好 1 次"
        assert posts[0].status == 201, f"POST /api/cards 回 {posts[0].status},應為 201"
        world.cards[card_name] = card_id

    world.eventually(check, WAIT_MS)


@then('前一個動作被拒絕,原因是 "{reason}"')
def step_rejected(context, reason: str) -> None:
    world = context.world
    world.stall_check(f"預期前一個動作被拒絕,原因是 {reason!r}")
    action = world.last_action

    if getattr(action, "http_status", None) is not None:
        # 不經瀏覽器的動作(路人下架):回應的狀態碼與 message,卡片沒被下架
        def check_api() -> None:
            assert 400 <= action.http_status < 500, f"回 {action.http_status},應為 4xx"
            message = action.http_body.get("message") if isinstance(action.http_body, dict) else None
            assert message == reason, f"回應的 message 是 {message!r},應為 {reason!r}"
            removed = card_row(world, world.card_id(action.card_name))[6]
            assert removed == 0, f"cards.removed 是 {removed},應仍是 0"

        check_api()
        return

    page = world.visitor(action.visitor).page
    if getattr(action, "ended_page", False):
        # 活動已結束:做卡頁顯示原因、沒有表單,也沒有送出建卡
        def check_ended() -> None:
            title = page.locator('[data-state="ended"] h1')
            assert title.is_visible(), '[data-state="ended"] 的標題看不見'
            actual = (title.text_content() or "").strip()
            assert actual == reason, f"活動已結束的標題是 {actual!r},應為 {reason!r}"
            for selector in FORM_ELEMENTS:
                assert not page.locator(selector).first.is_visible(), f"做卡的表單元素 {selector} 看得見"
            posts = create_posts(world, action)
            assert not posts, f"送出了 {len(posts)} 次 POST /api/cards"
            count = world.server.card_count()
            assert count == action.start_cards, f"cards 有 {count} 筆,動作開始時是 {action.start_cards} 筆"

        world.absent(check_ended, ABSENT_MS)
        return

    def check_ui() -> None:
        visible = page.locator(".notice-error:visible")
        assert visible.count() == 1, f"看得見的 .notice-error 有 {visible.count()} 個,應恰好 1 個"
        actual = (visible.first.text_content() or "").strip()
        assert actual == reason, f".notice-error 的文字是 {actual!r},應為 {reason!r}"
        posts = create_posts(world, action)
        assert len(posts) == 1, f"POST /api/cards 送出 {len(posts)} 次,應恰好 1 次"
        assert posts[0].status is not None and 400 <= posts[0].status < 500, f"POST /api/cards 回 {posts[0].status},應為 4xx"
        message = posts[0].response.get("message") if isinstance(posts[0].response, dict) else None
        assert message == reason, f"建卡回應的 message 是 {message!r},應為 {reason!r}"

    world.eventually(check_ui, WAIT_MS)


@then('"{card_name}" 的卡不存在')
def step_card_absent(context, card_name: str) -> None:
    """① 沒有分享連結 ② cards 沒有這組從誰、給誰 ③ cards 筆數和動作開始時相同。"""
    world = context.world
    world.stall_check(f"預期 {card_name!r} 的卡不存在")
    action = world.last_action
    page = world.visitor(action.visitor).page
    from_name, to_name = names_of(card_name)

    def check() -> None:
        assert not page.locator("#share-url").is_visible(), "分享連結 #share-url 看得見"
        rows = world.server.query("SELECT card_id FROM cards WHERE from_name = :f AND to_name = :t",
                                  f=from_name, t=to_name)
        assert not rows, f"cards 裡有 {len(rows)} 張 {card_name} 的卡"
        count = world.server.card_count()
        assert count == action.start_cards, f"cards 有 {count} 筆,動作開始時是 {action.start_cards} 筆"

    world.absent(check, ABSENT_MS)


# --- Then:LINE 預覽 ---

@then('"{card_name}" 的卡在 LINE 的預覽標題是 "{title}",預覽圖是模板 "{template}" 的圖')
def step_preview_title_and_image(context, card_name: str, title: str, template: str) -> None:
    world = context.world
    _head, parser = crawl_preview(context, card_name)
    assert only(parser.og.get("og:title", []), "og:title") == title, f"og:title 不是 {title!r}"
    assert only(parser.titles, "<title>") == title, f"<title> 不是 {title!r}"
    rows = world.server.query("SELECT preview_image FROM templates WHERE name = :name", name=template)
    assert len(rows) == 1, f"找不到模板 {template}"
    expected = PUBLIC_BASE_URL + rows[0][0]
    image = only(parser.og.get("og:image", []), "og:image")
    assert image == expected, f"og:image 是 {image},應為 {expected}"


@then('"{card_name}" 的卡在 LINE 的預覽標題是 "{title}"')
def step_preview_title(context, card_name: str, title: str) -> None:
    """標題之外,預覽資訊不帶出原卡文字(001-FR-017)。"""
    world = context.world
    head, parser = crawl_preview(context, card_name)
    assert only(parser.og.get("og:title", []), "og:title") == title, \
        f"og:title 是 {parser.og.get('og:title')},應為 {title!r}"
    assert only(parser.titles, "<title>") == title, f"<title> 是 {parser.titles},應為 {title!r}"
    row = card_row(world, world.card_id(card_name))
    for text in (row[2], row[3], row[4]):
        assert text not in head, f"head 區含有原卡文字 {text!r}"


# --- Then:看卡 ---

@then('"{visitor}" 看到模板 "{template}" 的卡,寫著:')
def step_sees_card(context, visitor: str, template: str) -> None:
    world = context.world
    world.stall_check(f"預期看到模板 {template!r} 的卡")
    page = world.visitor(visitor).page
    row = context.table[0]
    template_class = f"tpl-{TEMPLATE_IDS[template]}"

    def check() -> None:
        assert page.locator("#card").is_visible(), "卡面 #card 看不見"
        assert page.locator("#card").evaluate("(el, name) => !!el.closest('.' + name)", template_class), \
            f"卡面 #card 和它的上層都沒有 class {template_class}"
        for selector, column in (("[data-card-to]", "給誰"), ("[data-card-from]", "從誰"), ("[data-card-blessing]", "祝福")):
            actual = text_of(page, f"#card {selector}")
            assert actual == row[column], f"卡面 {selector} 是 {actual!r},應為 {row[column]!r}"
        assert not page.locator("#hb").is_visible(), "紅包 #hb 還看得見"
        card_id = urlsplit(page.url).path.removeprefix("/c/")
        stored = card_row(world, card_id)
        assert stored is not None, f"cards 找不到 {card_id}"
        assert (stored[1], stored[2], stored[3], stored[4]) == (TEMPLATE_IDS[template], row["給誰"], row["從誰"], row["祝福"]), \
            f"cards 裡 {card_id} 是 {stored[1:5]}"

    world.eventually(check, WAIT_MS)


@then('卡片下方寫著 "{notice}"')
def step_notice_below_card(context, notice: str) -> None:
    world = context.world
    world.stall_check(f"預期卡片下方寫著 {notice!r}")
    page = world.visitor(world.last_action.visitor).page

    def check() -> None:
        visible = page.locator(".safety-notice:visible")
        assert visible.count() == 1, f"看得見的 .safety-notice 有 {visible.count()} 個,應恰好 1 個"
        actual = (visible.first.text_content() or "").strip()
        assert actual == notice, f".safety-notice 的文字是 {actual!r},應為 {notice!r}"
        notice_box = visible.first.bounding_box()
        card_box = page.locator("#card").bounding_box()
        assert notice_box and card_box, "取不到 .safety-notice 或卡面 #card 的位置"
        assert notice_box["y"] >= card_box["y"] + card_box["height"], \
            f".safety-notice 的上緣 {notice_box['y']} 高於卡面的下緣 {card_box['y'] + card_box['height']}"

    world.eventually(check, WAIT_MS)


@then('"{card_name}" 的卡瀏覽數是 {count:d}')
def step_views(context, card_name: str, count: int) -> None:
    """② cards.views;前一個動作打開這張卡時:看到卡面就 ① 畫面顯示 ③ 記瀏覽恰好一次,沒卡面(已被移除、已過期)就沒記瀏覽。"""
    world = context.world
    world.stall_check(f"預期 {card_name!r} 的卡瀏覽數是 {count}")
    action = world.last_action
    card_id = world.card_id(card_name)
    opened_here = action.card_name == card_name and action.visitor in world.visitors
    page = world.visitor(action.visitor).page if opened_here else None

    if opened_here and page.locator("#card").is_visible():
        def check_opened() -> None:
            assert count_visible(page, "#views") == 1, "瀏覽數 #views 看不見"
            assert text_of(page, "#views") == str(count), f"#views 顯示 {text_of(page, '#views')!r},應為 {count}"
            views = card_views(world, card_id)
            assert views == count, f"cards.views 是 {views},應為 {count}"
            posts = view_posts(world, action.visitor, card_id, action.start_seq)
            assert len(posts) == 1, f"記瀏覽送出了 {len(posts)} 次,應恰好 1 次"
            body = posts[0].response if isinstance(posts[0].response, dict) else {}
            assert body.get("views") == count, f"記瀏覽的回應 views 是 {body.get('views')!r},應為 {count}"

        world.eventually(check_opened, WAIT_MS)
        return

    def check_unchanged() -> None:
        views = card_views(world, card_id)
        assert views == count, f"cards.views 是 {views},應為 {count}"
        if opened_here:
            posts = view_posts(world, action.visitor, card_id, action.start_seq)
            assert not posts, f"這次打開送出了 {len(posts)} 次記瀏覽"

    world.absent(check_unchanged, ABSENT_MS)


@then('"{visitor}" 看到 "{heading}" 與做新卡的入口,沒有 "回一張"')
def step_sees_message_page(context, visitor: str, heading: str) -> None:
    """已被移除、已過期:① 標題、做一張新的連到 /、沒有回一張、不顯示原卡文字(001-FR-008、001-FR-017)。"""
    world = context.world
    world.stall_check(f"預期看到 {heading!r} 與做新卡的入口")
    action = world.last_action
    page = world.visitor(visitor).page
    row = card_row(world, world.card_id(action.card_name))

    def check_shown() -> None:
        visible = page.locator("h1:visible")
        assert visible.count() == 1, f"看得見的 h1 有 {visible.count()} 個,應恰好 1 個"
        actual = (visible.first.text_content() or "").strip()
        assert actual == heading, f"h1 的文字是 {actual!r},應為 {heading!r}"
        entry = button_locator(page, "做一張新的")
        assert entry.count() == 1, f"看得見、文字是「做一張新的」的連結有 {entry.count()} 個,應恰好 1 個"
        href = urlsplit(entry.first.evaluate("el => el.href"))
        assert (href.path, href.query) == ("/", ""), f"「做一張新的」連到 {href.path}?{href.query},應為 /"

    world.eventually(check_shown, WAIT_MS)

    def check_hidden() -> None:
        assert button_locator(page, "回一張").count() == 0, "看得見文字是「回一張」的 a 或 button"
        assert not page.locator("#reply").first.is_visible(), "#reply 看得見"
        shown = page.locator("body").inner_text()
        for text in (row[2], row[3], row[4]):
            assert text not in shown, f"頁面看得見的文字含原卡文字 {text!r}"
            assert text not in page.title(), f"document.title 含原卡文字 {text!r}"

    world.absent(check_hidden, ABSENT_MS)


# --- Then:回一張 ---

@then('"{visitor}" 看到做卡頁已經填好給 "{to_name}"、從 "{from_name}"')
def step_make_page_prefilled(context, visitor: str, to_name: str, from_name: str) -> None:
    world = context.world
    world.stall_check(f"預期做卡頁已經填好給 {to_name!r}、從 {from_name!r}")
    action = world.last_action
    page = world.visitor(visitor).page
    original_id = world.card_id(action.card_name)

    def check() -> None:
        assert page.locator("#maker").is_visible(), "做卡頁 #maker 看不見"
        actual_to = page.locator("#toName").input_value()
        assert actual_to == to_name, f"#toName 是 {actual_to!r},應為 {to_name!r}"
        actual_from = page.locator("#fromName").input_value()
        assert actual_from == from_name, f"#fromName 是 {actual_from!r},應為 {from_name!r}"
        reply_to = parse_qs(urlsplit(page.url).query).get("replyTo")
        assert reply_to == [original_id], f"網址的 replyTo 是 {reply_to},應為 {[original_id]}"

    world.eventually(check, WAIT_MS)


@then('"{reply_name}" 的卡是回覆 "{card_name}" 的卡')
def step_is_reply(context, reply_name: str, card_name: str) -> None:
    """② cards.reply_to_card_id 是原卡 ③ 建卡請求本文帶著 replyToCardId。"""
    world = context.world
    action = world.last_action
    original_id = world.card_id(card_name)
    reply_id = world.card_id(reply_name)
    row = card_row(world, reply_id)
    assert row is not None, f"cards 找不到 {reply_name}"
    assert row[7] == original_id, f"cards.reply_to_card_id 是 {row[7]!r},應為 {original_id!r}"
    posts = create_posts(world, action)
    assert len(posts) == 1, f"前一個動作的 POST /api/cards 送出 {len(posts)} 次,應恰好 1 次"
    sent = (posts[0].request_json() or {}).get("replyToCardId")
    assert sent == original_id, f"建卡請求本文的 replyToCardId 是 {sent!r},應為 {original_id!r}"


@then('"{card_name}" 的卡回卡數是 {count:d}')
def step_reply_count(context, card_name: str, count: int) -> None:
    world = context.world
    actual = world.server.query("SELECT COUNT(*) FROM cards WHERE reply_to_card_id = :id",
                                id=world.card_id(card_name))[0][0]
    assert actual == count, f"{card_name} 的回卡數是 {actual},應為 {count}"
