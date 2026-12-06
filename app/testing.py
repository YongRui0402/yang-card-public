"""測試用 app 工廠:和正式相同的路由,但注入假人機驗證器、可設定的時鐘、亂數的 ADMIN_TOKEN 與 SOURCE_HASH_KEY,
並把未處理的例外存進清單。正式的 create_production_app 不含這些。"""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass, field

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.db.migrate import make_engine, migrate
from app.main import create_app
from app.services.clock import Clock
from app.settings import Settings
from app.verify.human import FakeHumanVerifier

PUBLIC_BASE_URL = "https://yang.test"
# Cloudflare 官方測試 sitekey(可見元件,一律通過),見 turnstile.openapi.yaml 的 x-test-keys
TEST_SITEKEY = "1x00000000000000000000AA"


@dataclass
class TestApp:
    __test__ = False  # 不是 pytest 的測試類別

    app: FastAPI
    clock: Clock
    verifier: FakeHumanVerifier
    errors: list[BaseException] = field(default_factory=list)


def build_test_app(database_url: str, *, clock: Clock | None = None, admin_token: str | None = None,
                   source_hash_key: str | None = None, apply_migrations: bool = True, wal: bool = True) -> TestApp:
    """建立測試用 app。admin_token 與 source_hash_key 沒給時各自亂數產生,不寫進任何檔案、不印出。"""
    settings = Settings(
        database_url=database_url,
        public_base_url=PUBLIC_BASE_URL,
        source_hash_key=source_hash_key or secrets.token_urlsafe(32),
        admin_token=admin_token or secrets.token_urlsafe(32),
        turnstile_secret=None,
        turnstile_sitekey=TEST_SITEKEY,
    )
    engine = make_engine(database_url, wal=wal)
    if apply_migrations:
        migrate(engine)
    the_clock = clock or Clock()
    verifier = FakeHumanVerifier()
    app = create_app(settings, the_clock, verifier, engine)
    result = TestApp(app=app, clock=the_clock, verifier=verifier)

    @app.exception_handler(Exception)
    async def _record(_request: Request, error: Exception) -> JSONResponse:
        result.errors.append(error)
        return JSONResponse(status_code=500, content={"code": "INTERNAL_ERROR"})

    return result


def create_test_app() -> FastAPI:
    """uvicorn --factory app.testing:create_test_app 用:DATABASE_URL 由環境變數給,工廠自己套 migration。"""
    return build_test_app(os.environ["DATABASE_URL"]).app
