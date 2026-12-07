"""📏 T035 專用的 uvicorn 工廠:正式組裝 create_production_app,只把 siteverify 位址換成 MEASURE_SITEVERIFY_URL
(本機一個沒人聽的 port),量「Turnstile 連不上」時的回應。其餘組裝與正式完全相同;不給正式環境用。"""

from __future__ import annotations

import os

from fastapi import FastAPI

import app.verify.turnstile as turnstile
from app.main import create_production_app


def create_app() -> FastAPI:
    turnstile.SITEVERIFY_URL = os.environ["MEASURE_SITEVERIFY_URL"]
    return create_production_app()
