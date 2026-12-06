"""用例(模4 application):建卡。檢查順序照 card.openapi.yaml 的 createCard:欄位 → 模板與節日 → 原卡 → 速率限制 → 人機驗證。"""

from __future__ import annotations

import secrets
from dataclasses import dataclass

from sqlalchemy import text

from app.domain.card import Card, CardStatus, Festival, Template, parse_time
from app.domain.card_text import find_violation
from app.repos.cards import CardRepo
from app.repos.templates import TemplateRepo
from app.routes.errors import RequestRejected
from app.services.clock import Clock
from app.services.rate_limiter import RateLimiter
from app.verify.human import HumanCheckResult, HumanVerifier

HUMAN_CHECK_ERRORS = {
    HumanCheckResult.FAILED: "HUMAN_CHECK_FAILED",
    HumanCheckResult.MISCONFIGURED: "HUMAN_CHECK_MISCONFIGURED",
    HumanCheckResult.UNAVAILABLE: "HUMAN_CHECK_UNAVAILABLE",
}


@dataclass(frozen=True)
class CardLookup:
    card: Card | None
    status: CardStatus | None


@dataclass(frozen=True)
class MakeCardForm:
    """做卡頁要顯示的內容:目前節日、是否已結束、節日底下的模板(依排列順序),以及「回一張」預填的名字。"""

    festival: Festival
    ended: bool
    templates: list[Template]
    prefill_to_name: str | None = None
    prefill_from_name: str | None = None
    reply_to_card_id: str | None = None


@dataclass(frozen=True)
class CreateCardCommand:
    template_id: str
    to_name: str
    from_name: str
    blessing: str
    turnstile_token: str
    reply_to_card_id: str | None
    source_ip: str


class CardService:
    def __init__(self, cards: CardRepo, templates: TemplateRepo, rate_limiter: RateLimiter,
                 verifier: HumanVerifier, clock: Clock) -> None:
        self._cards = cards
        self._templates = templates
        self._rate_limiter = rate_limiter
        self._verifier = verifier
        self._clock = clock

    def create_card(self, command: CreateCardCommand) -> Card:
        if not command.source_ip:
            raise RequestRejected("SOURCE_UNKNOWN")
        to_name, from_name, blessing = (value.strip() for value in (command.to_name, command.from_name, command.blessing))
        violation = find_violation(to_name, from_name, blessing)
        if violation is not None:
            raise RequestRejected(violation.code, field=violation.field)
        template = self._templates.find(command.template_id)
        if template is None:
            raise RequestRejected("TEMPLATE_NOT_FOUND")
        now = self._clock.now()
        if template.festival.is_ended(now):
            raise RequestRejected("FESTIVAL_ENDED", festival_name=template.festival.name)
        if command.reply_to_card_id is not None:
            self._check_reply_target(command.reply_to_card_id, now)
        self._rate_limiter.check(command.source_ip)
        self._check_human(command.turnstile_token)
        card = Card(
            card_id=secrets.token_urlsafe(16),
            template=template,
            to_name=to_name,
            from_name=from_name,
            blessing=blessing,
            views=0,
            removed=False,
            reply_to_card_id=command.reply_to_card_id,
            created_at=now,
        )
        self._cards.insert(card)
        self._rate_limiter.record(command.source_ip)
        return card

    def get_make_card_form(self, reply_to: str | None) -> MakeCardForm:
        """做卡頁:目前節日(expires_at 最晚的那個)與它的模板;帶 replyTo 且原卡是正常狀態才預填對調的名字,否則一律忽略。"""
        now = self._clock.now()
        festival, templates = self._current_festival_templates()
        form = MakeCardForm(festival=festival, ended=festival.is_ended(now), templates=templates)
        if not reply_to:
            return form
        original = self._cards.find(reply_to)
        if original is None or original.status(now) is not CardStatus.NORMAL:
            return form
        return MakeCardForm(festival=festival, ended=form.ended, templates=templates,
                            prefill_to_name=original.from_name, prefill_from_name=original.to_name,
                            reply_to_card_id=original.card_id)

    def _current_festival_templates(self) -> tuple[Festival, list[Template]]:
        # TemplateRepo 還沒有 current_festival / list_templates(設計文件 §4.3 有、app/repos/ 不在這個 phase 的任務範圍),
        # 先用同一條連線在這裡查;待 app/repos/templates.py 補上這兩個方法後改呼叫它們(已列入待決問題)
        with self._templates._engine.connect() as connection:
            rows = connection.execute(text(
                "SELECT t.template_id, t.name, t.preview_image, t.sort_order, f.festival_id, f.name, f.expires_at "
                "FROM templates t JOIN festivals f ON f.festival_id = t.festival_id "
                "WHERE f.festival_id = (SELECT festival_id FROM festivals ORDER BY expires_at DESC LIMIT 1) "
                "ORDER BY t.sort_order"
            )).all()
        first = rows[0]
        festival = Festival(first[4], first[5], parse_time(first[6]))
        return festival, [Template(row[0], row[1], row[2], row[3], festival) for row in rows]

    def open_card(self, card_id: str) -> CardLookup:
        card = self._cards.find(card_id)
        if card is None:
            return CardLookup(None, None)
        return CardLookup(card, card.status(self._clock.now()))

    def record_view(self, card_id: str) -> int:
        """只有正常狀態的卡才加瀏覽數;找不到、已被移除與已過期各丟對應的錯誤碼,瀏覽數不變。"""
        lookup = self.open_card(card_id)
        if lookup.card is None:
            raise RequestRejected("CARD_NOT_FOUND")
        if lookup.status is CardStatus.REMOVED:
            raise RequestRejected("CARD_REMOVED")
        if lookup.status is CardStatus.EXPIRED:
            raise RequestRejected("CARD_EXPIRED")
        return self._cards.increment_views(card_id)

    def takedown(self, card_id: str) -> None:
        """下架:找不到丟 CARD_NOT_FOUND;已被移除或已過期的卡再下架照樣成立,狀態不變。"""
        if self._cards.find(card_id) is None:
            raise RequestRejected("CARD_NOT_FOUND")
        self._cards.mark_removed(card_id)

    def _check_reply_target(self, card_id: str, now) -> None:
        original = self._cards.find(card_id)
        if original is None:
            raise RequestRejected("REPLY_TARGET_NOT_FOUND")
        status = original.status(now)
        if status is CardStatus.REMOVED:
            raise RequestRejected("REPLY_TARGET_REMOVED")
        if status is CardStatus.EXPIRED:
            raise RequestRejected("REPLY_TARGET_EXPIRED")

    def _check_human(self, token: str) -> None:
        if not token:
            raise RequestRejected("HUMAN_CHECK_REQUIRED")
        result = self._verifier.verify(token)
        if result is not HumanCheckResult.PASSED:
            raise RequestRejected(HUMAN_CHECK_ERRORS[result])
