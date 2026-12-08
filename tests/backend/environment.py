"""後端 BDD 的 Behave 環境:SpecFormula bridge 啟動、每個情境的測試用 app、`context.sf` 資源與情境結束檢查。

SpecFormulaRunner 先跑 SpecFormula 自己的 hook,再跑這裡的同名 hook:
SpecFormula 每個情境前後都把所有資料表清空,所以節日與模板的預先資料要在 before_scenario 重新寫入。
"""

from __future__ import annotations

import secrets
import shutil
import tempfile
from pathlib import Path
from types import SimpleNamespace

import yaml

from behave.model_core import Status
from fastapi.testclient import TestClient
from sqlalchemy import text
from specformula.bridge import SpecFormulaBridge
from specformula.bridge.web.fastapi import FastApiHttpClientAdapter
from specformula.testcontainer import create_registrar

from app.testing import PUBLIC_BASE_URL, build_test_app
from app.services.clock import Clock
from tests.backend.support.回應紀錄 import RecordingHttpClient
from tests.backend.support.情境結束檢查 import check_contract, check_no_exceptions, check_source_not_leaked
from tests.內容寫法 import expand_table

HERE = Path(__file__).resolve().parent
ISA_PATH = HERE / "isa.yml"
MIGRATIONS = HERE.parents[1] / "app" / "db" / "migrations"
SEED_SQL = MIGRATIONS / "0001_init.sql"

CLOCK = Clock()
RECORDER = RecordingHttpClient()
CURRENT = SimpleNamespace(admin_token="", stranger_token="")

def prepare_isa(workdir: Path) -> Path:
    """isa.yml 的路徑改成絕對路徑,資料規格的資料夾換成放了 migration 與實體對照檔的暫存資料夾。"""
    raw = yaml.safe_load(ISA_PATH.read_text(encoding="utf-8"))
    api = raw["config"]["api"]
    api["resource_path"] = api["project_path"] = str((HERE / api["resource_path"]).resolve())
    data = workdir / "data"
    data.mkdir()
    for sql in (HERE / raw["config"]["data"]["source"][0]["resource_path"]).resolve().glob("*.sql"):
        shutil.copy(sql, data / sql.name)
    shutil.copy(HERE / "entity_to_table_mapping.yml", data / "entity_to_table_mapping.yml")
    for source in raw["config"]["data"]["source"]:
        source["resource_path"] = source["project_path"] = str(data)
    path = workdir / "isa.yml"
    path.write_text(yaml.safe_dump(raw, allow_unicode=True), encoding="utf-8")
    return path


WORKDIR = tempfile.TemporaryDirectory(prefix="yang-card-isa-")
bridge = SpecFormulaBridge()
SpecFormulaBridge.set_instance(bridge)
bridge.isa_path = prepare_isa(Path(WORKDIR.name))
bridge.mock_clock = CLOCK
bridge.http_client = RECORDER
# ISA 的 (UID="$變數") 解出的值就是要送的憑證:$站長.token 是站長憑證,$路人.token 是拿錯的憑證
bridge.use_token_producer(lambda token: token)
bridge.bootstrap(create_registrar())


class Db:
    """這個情境的 embedded SQLite;每次查詢開一條新連線。"""

    def query(self, sql: str, **params):
        with bridge.get_connection("primary") as connection:
            return [tuple(row) for row in connection.execute(text(sql), params)]

    def execute(self, sql: str, **params) -> None:
        with bridge.get_connection("primary") as connection:
            connection.execute(text(sql), params)
            connection.commit()


def _seed_statements() -> list[str]:
    """migration 裡預先寫入節日與模板的 INSERT。"""
    return [
        line.strip().rstrip(";")
        for line in SEED_SQL.read_text(encoding="utf-8").splitlines()
        if line.strip().upper().startswith("INSERT INTO")
    ]


def before_scenario(context, scenario) -> None:
    db = Db()
    with bridge.get_connection("primary") as connection:
        for statement in _seed_statements():
            connection.exec_driver_sql(statement)
        connection.commit()
    CURRENT.admin_token = secrets.token_urlsafe(32)
    CURRENT.stranger_token = secrets.token_urlsafe(32)
    test_app = build_test_app(
        bridge.db_sources[0].connection_url,
        clock=CLOCK,
        admin_token=CURRENT.admin_token,
        apply_migrations=False,
    )
    # 未處理例外由 app 記進 test_app.errors 並回 500,不讓 TestClient 直接丟出,才能交給 E2 檢查;不跟隨轉址
    adapter = FastApiHttpClientAdapter(test_app.app)
    adapter.client = TestClient(test_app.app, raise_server_exceptions=False, follow_redirects=False)
    RECORDER.begin_scenario(adapter)
    runtime = context._sf_context.runtime
    runtime.state.put_object("站長.token", CURRENT.admin_token)
    runtime.state.put_object("路人.token", CURRENT.stranger_token)
    context.sf = SimpleNamespace(
        db=db,
        http=RECORDER,
        clock=CLOCK,
        config={"PUBLIC_BASE_URL": PUBLIC_BASE_URL},
        response_log=RECORDER.log,
        app_errors=test_app.errors,
        test_app=test_app,
        source_hashes=[],
        festival_name=None,
        source_addresses=set(),
    )


def after_step(context, step) -> None:
    sf = getattr(context, "sf", None)
    if sf is None:
        return
    # SpecFormula 在情境結束時先清空資料表,所以 E3 要看的資料每一步結束時先留一份
    sf.source_hashes = [row[0] for row in sf.db.query("SELECT source_hash FROM creation_logs")]
    latest = sf.db.query("SELECT name FROM festivals ORDER BY expires_at DESC LIMIT 1")
    sf.festival_name = latest[0][0] if latest else sf.festival_name


def before_step(context, step) -> None:
    # dsl.md 共用定義「內容寫法」:ISA 句型沒有自己的 Step Definition,記號在這裡換成實際字元;
    # 句型此刻已經匹配完、參數已經擷取好,所以只改 Data Table 的格子,不改步驟文字
    expand_table(step.table)
    RECORDER.set_step(step.step_type, f"{step.keyword} {step.name}")


def after_scenario(context, scenario) -> None:
    sf = getattr(context, "sf", None)
    if sf is None:
        return
    exchanges = list(sf.response_log.exchanges)
    problems = [
        *check_contract(exchanges, sf.festival_name),
        *check_no_exceptions(sf.app_errors),
        *check_source_not_leaked(exchanges, sf.source_hashes),
    ]
    sf.test_app.app.state.engine.dispose()
    context.sf = None
    if problems:
        scenario.set_status(Status.failed)
        raise AssertionError("情境結束檢查不過:\n" + "\n".join(problems))
