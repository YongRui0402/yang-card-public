"""資料庫連線與 migration:編號的 .sql 檔,app 啟動時依序套用(照 specs/truth/data/card.dbml 的 Project Note)。"""

from __future__ import annotations

from pathlib import Path

from sqlalchemy import Engine, create_engine, event, text

MIGRATIONS_DIR = Path(__file__).resolve().parent / "migrations"


def make_engine(database_url: str, *, wal: bool = True) -> Engine:
    """建立 SQLite 的 Engine;每條連線都開外鍵,wal 為真時改用 WAL 模式。"""
    engine = create_engine(database_url)

    @event.listens_for(engine, "connect")
    def _on_connect(dbapi_connection, _record) -> None:
        cursor = dbapi_connection.cursor()
        try:
            cursor.execute("PRAGMA foreign_keys = ON")
            if wal:
                cursor.execute("PRAGMA journal_mode = WAL")
        finally:
            cursor.close()

    return engine


def statements(sql: str) -> list[str]:
    """把一個 .sql 檔切成陳述句:整行註解略過,以分號結尾的那一行結束一句。"""
    found: list[str] = []
    lines: list[str] = []
    for line in sql.splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("--"):
            continue
        lines.append(line)
        if stripped.endswith(";"):
            found.append("\n".join(lines))
            lines = []
    if lines:
        found.append("\n".join(lines))
    return found


def migrate(engine: Engine) -> None:
    """依檔名順序套用還沒套用過的 migration,套用過的版本記在 schema_migrations。"""
    with engine.begin() as connection:
        connection.execute(text("CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY NOT NULL)"))
        applied = {row[0] for row in connection.execute(text("SELECT version FROM schema_migrations"))}
        for path in sorted(MIGRATIONS_DIR.glob("*.sql")):
            if path.name in applied:
                continue
            for statement in statements(path.read_text(encoding="utf-8")):
                connection.exec_driver_sql(statement)
            connection.execute(text("INSERT INTO schema_migrations (version) VALUES (:version)"), {"version": path.name})
