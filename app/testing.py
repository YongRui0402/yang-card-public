"""測試用 app 工廠:和正式相同的路由,但注入假人機驗證器、可設定的時鐘、亂數的 ADMIN_TOKEN 與 SOURCE_HASH_KEY,
並把未處理的例外存進清單。正式的 create_production_app 不含這些。"""

from __future__ import annotations

import os
import secrets
from dataclasses import dataclass, field

from datetime import datetime

from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse

from app.db.migrate import migrate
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
                   source_hash_key: str | None = None, apply_migrations: bool = True,
                   public_base_url: str | None = None) -> TestApp:
    """建立測試用 app。admin_token 與 source_hash_key 沒給時各自亂數產生,不寫進任何檔案、不印出。"""
    settings = Settings(
        database_url=database_url,
        public_base_url=public_base_url or PUBLIC_BASE_URL,
        source_hash_key=source_hash_key or secrets.token_urlsafe(32),
        admin_token=admin_token or secrets.token_urlsafe(32),
        turnstile_secret=None,
        turnstile_sitekey=TEST_SITEKEY,
    )
    the_clock = clock or Clock()
    verifier = FakeHumanVerifier()
    app = create_app(settings, the_clock, verifier)
    if apply_migrations:
        migrate(app.state.engine)
    result = TestApp(app=app, clock=the_clock, verifier=verifier)

    @app.exception_handler(Exception)
    async def _record(_request: Request, error: Exception) -> JSONResponse:
        result.errors.append(error)
        return JSONResponse(status_code=500, content={"code": "INTERNAL_ERROR"})

    return result


def mount_clock_endpoints(test_app: TestApp) -> None:
    """測試用時鐘端點(frontend dsl.md 測試接縫):POST 設定時鐘回 204,GET 讀回現在;只有測試用工廠掛,正式的 create_production_app 沒有。"""
    clock = test_app.clock

    @test_app.app.get("/__test__/clock")
    def get_clock() -> JSONResponse:
        return JSONResponse({"now": clock.now().isoformat()})

    @test_app.app.post("/__test__/clock")
    async def set_clock(request: Request) -> Response:
        body = await request.json()
        clock.set_mock_time(datetime.fromisoformat(body["now"]))
        return Response(status_code=204)


def create_test_app() -> FastAPI:
    """uvicorn --factory app.testing:create_test_app 用:設定從環境變數讀(DATABASE_URL 必要;PUBLIC_BASE_URL、ADMIN_TOKEN、
    SOURCE_HASH_KEY 沒給時用預設或亂數),工廠自己套 migration,並掛測試用時鐘端點。"""
    test_app = build_test_app(
        os.environ["DATABASE_URL"],
        admin_token=os.environ.get("ADMIN_TOKEN") or None,
        source_hash_key=os.environ.get("SOURCE_HASH_KEY") or None,
        public_base_url=os.environ.get("PUBLIC_BASE_URL") or None,
    )
    mount_clock_endpoints(test_app)
    return test_app.app
