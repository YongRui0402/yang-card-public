-- 0001_init:羊.tw 賀卡的資料表,照 specs/truth/data/card.dbml 手寫(plan.md Q43)。
-- 型別只用 text 與 integer;時間欄存台灣時間 ISO 8601 文字 YYYY-MM-DDTHH:MM:SS+08:00(Q39);
-- 外鍵寫在 CREATE TABLE 裡,每條連線要開 PRAGMA foreign_keys = ON 才會執行;文字主鍵也要寫 NOT NULL。
-- 同一份 DDL 也是 SpecFormula 的資料規格(tests/backend/isa.yml),所以每個陳述句以分號結尾、註解獨立一行。

CREATE TABLE festivals (
    festival_id TEXT PRIMARY KEY NOT NULL,
    name TEXT NOT NULL,
    expires_at TEXT NOT NULL
);

CREATE INDEX idx_festivals_expires_at ON festivals (expires_at);

CREATE TABLE templates (
    template_id TEXT PRIMARY KEY NOT NULL,
    festival_id TEXT NOT NULL,
    name TEXT NOT NULL,
    preview_image TEXT NOT NULL,
    sort_order INTEGER NOT NULL,
    FOREIGN KEY (festival_id) REFERENCES festivals (festival_id) ON DELETE RESTRICT
);

CREATE UNIQUE INDEX uq_templates_festival_sort_order ON templates (festival_id, sort_order);

CREATE UNIQUE INDEX uq_templates_festival_name ON templates (festival_id, name);

CREATE TABLE cards (
    card_id TEXT PRIMARY KEY NOT NULL,
    template_id TEXT NOT NULL,
    to_name TEXT NOT NULL,
    from_name TEXT NOT NULL,
    blessing TEXT NOT NULL,
    views INTEGER NOT NULL DEFAULT 0,
    removed INTEGER NOT NULL DEFAULT 0,
    reply_to_card_id TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (template_id) REFERENCES templates (template_id) ON DELETE RESTRICT,
    FOREIGN KEY (reply_to_card_id) REFERENCES cards (card_id) ON DELETE RESTRICT
);

CREATE INDEX idx_cards_reply_to_card_id ON cards (reply_to_card_id);

CREATE TABLE creation_logs (
    id INTEGER PRIMARY KEY,
    source_hash TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE INDEX idx_creation_logs_source_hash_created_at ON creation_logs (source_hash, created_at);

CREATE INDEX idx_creation_logs_created_at ON creation_logs (created_at);

-- 節日與模板由網站預先放好(Q41):羊年與三個模板;預覽圖照 Q57 放在 app/static/og/。
INSERT INTO festivals (festival_id, name, expires_at) VALUES ('yang-2027', '羊年', '2027-03-31T23:59:00+08:00');

INSERT INTO templates (template_id, festival_id, name, preview_image, sort_order) VALUES ('yang-mimi', 'yang-2027', '羊咩咩拜年', '/static/og/yang-mimi.png', 1);

INSERT INTO templates (template_id, festival_id, name, preview_image, sort_order) VALUES ('golden-yang', 'yang-2027', '金羊納福', '/static/og/golden-yang.png', 2);

INSERT INTO templates (template_id, festival_id, name, preview_image, sort_order) VALUES ('three-yang', 'yang-2027', '三羊開泰', '/static/og/three-yang.png', 3);
