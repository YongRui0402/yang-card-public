"""組裝(模4 application):create_app 注入設定、時鐘與人機驗證器;create_production_app 給 uvicorn --factory 用。"""

from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from app.db.migrate import make_engine, migrate
from app.repos.cards import CardRepo
from app.repos.creation_logs import CreationLogRepo
from app.repos.templates import TemplateRepo
from app.routes import admin_api, card_api, errors, pages
from app.services.card_service import CardService
from app.services.clock import Clock
from app.services.rate_limiter import RateLimiter
from app.settings import Settings
from app.verify.human import HumanVerifier
from app.verify.turnstile import TurnstileVerifier


def create_app(settings: Settings, clock: Clock, verifier: HumanVerifier) -> FastAPI:
    """組裝:資料庫連線依 settings.database_url 建立(不套 migration,由呼叫的工廠決定);時鐘與人機驗證器由外面注入。"""
    engine = make_engine(settings.database_url)
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    rate_limiter = RateLimiter(CreationLogRepo(engine), clock, settings.source_hash_key)
    app.state.settings = settings
    app.state.engine = engine
    app.state.card_service = CardService(CardRepo(engine), TemplateRepo(engine), rate_limiter, verifier, clock)
    errors.register(app)
    app.include_router(card_api.router)
    app.include_router(admin_api.router)
    app.include_router(pages.router)
    app.mount("/static", StaticFiles(directory=Path(__file__).resolve().parent / "static"), name="static")
    return app


def create_production_app() -> FastAPI:
    """正式環境(uvicorn --factory):設定從環境變數讀,缺少必要設定就拒絕啟動;啟動時套用 migration。"""
    settings = Settings.from_env()
    app = create_app(settings, Clock(), TurnstileVerifier(settings.turnstile_secret))
    migrate(app.state.engine)
    return app
