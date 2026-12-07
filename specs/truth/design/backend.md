# 設計文件 — backend

> 端點:backend(E2,FastAPI 單一行程,`app/`)
> 入口契約:`specs/truth/contracts/card.openapi.yaml`(循序圖的入口是它的操作,類別與操作命名沿用契約);往外呼叫的第三方契約:`specs/truth/contracts/turnstile.openapi.yaml` 的 `siteverify`
> 需求編號:`<plan>-FR-xxx`、`<plan>-NFR-xxx`,指到各次 Plan 的 spec.md;研究項寫 `<plan>-R<n>`,指到該次 Plan 的 research.md
> 記號:`[擋]` 想往設計方向改、被規則擋下
> 編號前綴:`流` 流程、`變` 變化點、`精` 初步精煉、`力` Force、`候` 候選 Problem、`模` 模組
> 命名:Python 的函式與方法用 snake_case;路由函式名是契約 operationId 的 snake_case(`getCardPage` → `get_card_page`),FastAPI 以 `operation_id=` 帶契約原文;請求與回應的欄位名照契約原文(`templateId`、`replyToCardId`)

---

## 模式對照表

| 用了什麼模式 | 解決哪個 Force | 來自哪條需求 | 現在有幾種實作 | 哪個 Scenario 用到 |
|---|---|---|---|---|

---

## 1. Ⓐ 循序圖

### 1.1 流程清單

| # | 流程 | 旅程 | 入口操作 | 種類 | 涵蓋的需求 |
|---|---|---|---|---|---|
| 流1 | 小明做卡,阿嬤打開看卡、記一次瀏覽,按回一張再建一張回卡 | @旅程1 | `createCard`、`getCardPage`、`recordCardView`、`getMakeCardPage` | 主流程 | 001-FR-002、001-FR-003、001-FR-004、001-FR-005、001-FR-006、001-FR-010、001-FR-011、001-FR-012、001-FR-014、001-FR-015、001-NFR-001、001-NFR-003、001-NFR-006、001-NFR-007、001-NFR-012 |
| 流2 | 建卡被拒:文字含網址、一分鐘內第 6 張,過一分鐘再建成功 | @旅程2、@旅程3 | `createCard` | 補充流程:主流程沒有的「檢查不過時拒絕建卡」與「速率視窗隨時間移動」 | 001-FR-014、001-NFR-006 |
| 流3 | 路人下架被拒,站長下架後卡片頁是「已被移除」、不記瀏覽 | @旅程4 | `takedownCard`、`getCardPage` | 補充流程:主流程沒有的「站長憑證、下架與已被移除狀態」 | 001-FR-016、001-FR-017、001-NFR-008 |
| 流4 | 過了失效時間:卡片頁是「已過期」,也不能再建羊年賀卡 | @旅程5 | `getCardPage`、`createCard` | 補充流程:主流程沒有的「已過期狀態與節日已結束」 | 001-FR-008、001-FR-009 |

### 1.2 關鍵情境循序圖

#### 流1:小明做卡,阿嬤打開看卡、記一次瀏覽,按回一張再建一張回卡(@旅程1)

出現的模式:無(本端點沒有套用模式;卡片狀態的分岔照 §3.3 力1 的樸素寫法,由 `Card.status` 集中判斷,見 §2 精1)

建卡(阿嬤回卡給小明,帶 `replyToCardId`;小明第一次建卡時沒有 ④):

```mermaid
sequenceDiagram
    autonumber
    participant In as createCard
    participant Api as card_api
    participant Svc as CardService
    participant Txt as card_text
    participant TR as TemplateRepo
    participant Clk as Clock
    participant CR as CardRepo
    participant Orig as Card(原卡)
    participant RL as RateLimiter
    participant LR as CreationLogRepo
    participant HV as HumanVerifier(TurnstileVerifier)
    In->>Api: create_card(body, CF-Connecting-IP)
    Note over Api: ① body 不符 CreateCardRequest 回 INVALID_REQUEST,沒有 CF-Connecting-IP 回 SOURCE_UNKNOWN
    Api->>Svc: card = create_card(command)
    Svc->>Txt: violation = find_violation(toName, fromName, blessing)
    Note over Svc,Txt: ② 去除前後空白後依 給誰 → 從誰 → 祝福 查必填、長度,三欄都過才查網址與聯絡方式(contact_info,001-R6)
    Svc->>TR: template = find(templateId)
    Svc->>Clk: now = now()
    Note over Svc: ③ 找不到模板回 TEMPLATE_NOT_FOUND,template.festival.is_ended(now) 回 FESTIVAL_ENDED
    Svc->>CR: original = find(replyToCardId)
    Svc->>Orig: status = status(now)
    Note over Svc,Orig: ④ 找不到回 REPLY_TARGET_NOT_FOUND,REMOVED 回 REPLY_TARGET_REMOVED,EXPIRED 回 REPLY_TARGET_EXPIRED(match status,§3.3 力1)
    Svc->>RL: check(sourceIp)
    RL->>Clk: now = now()
    RL->>LR: times = list_since(sourceHash, now - 24 小時)
    Note over RL: ⑤ 最近 1 分鐘 5 筆回 RATE_LIMITED_PER_MINUTE,最近 24 小時 50 筆回 RATE_LIMITED_PER_DAY,都帶 retry_after
    Svc->>HV: result = verify(turnstileToken)
    Note over Svc,HV: ⑥ token 空白先回 HUMAN_CHECK_REQUIRED(不呼叫)。FAILED、MISCONFIGURED、UNAVAILABLE 各回對應錯誤碼,不重試
    Svc->>CR: insert(card)
    Note over Svc,CR: card_id 由 secrets 產生 128 位元亂數(22 字元),views 0,reply_to_card_id = 原卡
    Svc->>RL: record(sourceIp)
    RL->>LR: add(sourceHash, now)
    RL->>LR: delete_before(now - 7 天)
    Svc-->>Api: card
    Api-->>In: 201 cardId、shareUrl、replyToCardId,Location = shareUrl
    Note over Api: 任一步丟出 RequestRejected,由 errors.to_response 依錯誤碼回 HTTP 狀態與 x-messages 的訊息
```

打開卡片頁、記一次瀏覽,按回一張(正常狀態):

```mermaid
sequenceDiagram
    autonumber
    participant P1 as getCardPage
    participant P2 as recordCardView
    participant P3 as getMakeCardPage
    participant Pg as pages
    participant Api as card_api
    participant Svc as CardService
    participant TR as TemplateRepo
    participant CR as CardRepo
    participant Clk as Clock
    participant C as Card
    P1->>Pg: get_card_page(cardId)
    Pg->>Svc: lookup = open_card(cardId)
    Svc->>CR: card = find(cardId)
    Svc->>Clk: now = now()
    Svc->>C: status = status(now)
    Svc-->>Pg: lookup(card, status)
    Note over Pg: match status,NORMAL 輸出卡片內容、FR-015 提示、回一張連結與 og:title「從誰給給誰的節日賀卡」(§3.3 力1)
    Pg-->>P1: 200 HTML,Cache-Control no-store、X-Robots-Tag noindex、CSP
    P2->>Api: record_card_view(cardId)
    Api->>Svc: views = record_view(cardId)
    Svc->>CR: card = find(cardId)
    Svc->>C: status = status(now)
    Note over Svc: NORMAL 才加,REMOVED 回 CARD_REMOVED,EXPIRED 回 CARD_EXPIRED(§3.3 力1)
    Svc->>CR: views = increment_views(cardId)
    Api-->>P2: 200 views
    P3->>Pg: get_make_card_page(replyTo)
    Pg->>Svc: form = get_make_card_form(replyTo)
    Svc->>Clk: now = now()
    Svc->>TR: festival = current_festival()
    Svc->>TR: templates = list_templates(festival_id)
    Note over Svc,TR: ended = festival.is_ended(now);沒帶 replyTo 時到這裡就回 form
    Svc->>CR: original = find(replyTo)
    Svc->>C: status = status(now)
    Note over Svc: NORMAL 才預填 給誰 = 原卡的從誰、從誰 = 原卡的給誰,其他一律忽略 replyTo(§3.3 力1)
    Svc-->>Pg: form
    Note over Pg: 節日進行中時輸出模板、表單與 Turnstile 元件,元件的 sitekey 取自 Settings.turnstile_sitekey(001-NFR-007)
    Pg-->>P3: 200 HTML(帶 replyTo 時 X-Robots-Tag noindex)
```

#### 流3:路人下架被拒,站長下架後卡片頁是「已被移除」、不記瀏覽(@旅程4)

出現的模式:無

```mermaid
sequenceDiagram
    autonumber
    participant T as takedownCard
    participant P1 as getCardPage
    participant Adm as admin_api
    participant G as AdminGuard
    participant Svc as CardService
    participant CR as CardRepo
    participant C as Card
    participant Pg as pages
    T->>Adm: takedown_card(cardId, Authorization)
    Adm->>G: check(authorization)
    Note over G: 沒有 Bearer 回 ADMIN_CREDENTIAL_MISSING。ADMIN_TOKEN 未設定或不符回 ADMIN_CREDENTIAL_INVALID,以常數時間比較
    Adm->>Svc: takedown(cardId)
    Svc->>CR: card = find(cardId)
    Note over Svc: 找不到回 CARD_NOT_FOUND。已被移除、已過期照樣下架,狀態不分岔
    Svc->>CR: mark_removed(cardId)
    Adm-->>T: 200 cardId、status removed
    P1->>Pg: get_card_page(cardId)
    Pg->>Svc: lookup = open_card(cardId)
    Svc->>C: status = status(now)
    Note over C: removed 為真就是 REMOVED,不再看失效時間(已被移除優先,Q12)
    Svc-->>Pg: lookup(card, REMOVED)
    Note over Pg: 只輸出「這張卡已被移除」與做新卡入口,og:title「這張卡已被移除」,不帶原卡任何文字,頁面不呼叫 recordCardView
    Pg-->>P1: 200 HTML
```

### 1.3 變化點

| # | 變化點 | 樸素畫法 | 對到的 Force |
|---|---|---|---|
| 變1 | 流1、流3、流4 `pages.get_card_page`:依卡片狀態(找不到、已被移除、已過期、正常)輸出不同的內容與 Open Graph | 便利貼 `if card is None → 404 頁;elif card.removed → 已移除頁;elif now > card.template.festival.expires_at → 已過期頁;else 正常頁` | 力1 |
| 變2 | 流1、流3、流4 `CardService.record_view`:正常加 1,已被移除、已過期各回一個錯誤碼 | 便利貼 `if card.removed → CARD_REMOVED;elif now > expires_at → CARD_EXPIRED;else increment_views` | 力1 |
| 變3 | 流1 `CardService.create_card` 的④:原卡正常才放行,已被移除、已過期各回一個錯誤碼 | 便利貼 `if original.removed → REPLY_TARGET_REMOVED;elif now > expires_at → REPLY_TARGET_EXPIRED` | 力1 |
| 變4 | 流1 `CardService.get_make_card_form`:原卡正常才預填名字,其他一律忽略 `replyTo` | 便利貼 `if original and not original.removed and now <= expires_at → 預填` | 力1 |
| 變5 | 流4 `CardService.create_card` 的③與 `get_make_card_form`:節日進行中或已結束 | 便利貼 `if now > festival.expires_at → FESTIVAL_ENDED / 活動已結束頁` | 業務邏輯分支,只有進行中、已結束兩種(001-FR-009),由精1 的 `Festival.is_ended` 集中判斷,不是擴充點,不交關卡 |
| 變6 | 流1 `CardService.create_card` 的⑥:siteverify 的結果對應不同拒絕原因 | 便利貼列出 `success`、三組 `error-codes`、逾時與 5xx | 結果的分類由第三方契約固定成四類(`turnstile.openapi.yaml`),不是擴充點;由精3 萃取的 `HumanCheckResult` 承接,不交關卡 |
| 變7 | 流1、流2 `CardService.create_card`:檢查依 ①~⑥ 的固定順序,遇到第一個不過就拒絕 | 一串依序的 `if … raise RequestRejected` | 順序由契約 `createCard` 的描述固定(人機驗證放最後,因為 token 只能驗一次),沒有要依條件組合或換順序的需求,不交關卡 |

---

## 2. Ⓑ 初步精煉

| # | 關注點 | 修改 | 觸發理由 | 處置 |
|---|---|---|---|---|
| 精1 | 封裝 + 解耦②不和朋友的朋友說話 | `Card` 開 `status(now) : CardStatus`,依「已被移除 → 已過期 → 正常」的順序回答;`Festival` 開 `is_ended(now) : boolean`,以台灣時間比較失效時間。用例不再自己讀 `removed`,也不再走 `card.template.festival.expires_at` | 看卡片頁、記瀏覽、建卡的回覆對象檢查、做卡頁的回一張四個用例,各自被迫知道下架旗標、節日的失效時間與「已被移除優先於已過期」的判斷順序(001-FR-008、001-FR-009、001-FR-017;Q12),還要和朋友的朋友(Card → Template → Festival)說話 | 已改 |
| 精2 | 解耦①去除雙向關聯 | 回卡 → 原卡只留單向:新卡記 `reply_to_card_id`;原卡不持有回卡清單、也不存回卡數,每張卡的回卡數與全站回卡率由資料庫查詢算出(Q9) | 原卡沒有任何事件要通知回卡;回卡數只在統計時用到,不在任何操作的回應裡(001-FR-012) | 已改 |
| 精3 | 萃取 | 開 `HumanVerifier.verify(token) : HumanCheckResult` 介面,結果照第三方契約分成 PASSED、FAILED、MISCONFIGURED、UNAVAILABLE 四類;`TurnstileVerifier` 實作它(3 秒逾時、不送 `remoteip`、不重試);`CardService` 只依賴介面,由 `main.create_app` 注入(測試注入 `FakeHumanVerifier`,001-R4) | 資訊量:`CardService` 被迫知道 siteverify 的請求格式、`error-codes` 怎麼歸類與逾時;依賴方向:建卡用例直接依賴第三方服務的 HTTP 細節(001-NFR-007;Q1、Q2) | 已改 |
| 精4 | 封裝 | 取得「現在」集中到 `Clock.now()`(台灣時間 UTC+8);`Clock` 照 SpecFormula bridge 的 MockClock 協定開 `set_mock_time`、`reset_time`,由 `main.create_app` 注入 `CardService` 與 `RateLimiter`,正式環境不呼叫這兩個操作 | 用例與速率限制各自呼叫系統時鐘,被迫知道時區(spec.md 邊界情況「以台灣時間為準」)與測試怎麼推進時間(001-FR-008、001-FR-009、001-NFR-006;001-R2、001-R5) | 已改 |
| 精5 | 封裝 | 速率限制集中到 `RateLimiter`:`check(source_ip)` 查同一來源最近 1 分鐘與 24 小時的建卡紀錄,達上限就帶 `retry_after`(到最早一筆離開視窗為止)拒絕;`record(source_ip)` 記一筆並刪掉 7 天前的紀錄;來源一律先以 HMAC-SHA256 轉成雜湊,原始 IP 不交給資料庫 | `CardService` 被迫知道兩個時間視窗、5 與 50 兩個上限、Retry-After 的算法與來源雜湊(001-NFR-006、001-NFR-012;001-R5) | 已改 |
| 精6 | 封裝 | 站長憑證的判斷集中到 `AdminGuard.check(authorization)`:沒有 `Authorization` 或不是 Bearer → `ADMIN_CREDENTIAL_MISSING`;`ADMIN_TOKEN` 未設定或不符 → `ADMIN_CREDENTIAL_INVALID`;以 `hmac.compare_digest` 比較;憑證值只在 `AdminGuard` 與 `Settings` 裡 | 下架的用例只需要知道「有沒有站長權限」,不該拿到憑證的值與比較方式(001-FR-016;Q11) | 已改 |
| 精7 | 萃取 | [擋] 想替卡片的三種狀態抽出狀態類別(正常、已被移除、已過期各自實作「開卡片頁」「記瀏覽」「當回覆對象」「回一張預填」),用例只呼叫目前狀態的操作,不再 match `CardStatus` | 同一個操作依卡片狀態做法不同(變1~變4;001-FR-005、001-FR-006、001-FR-008、001-FR-011、001-FR-012、001-FR-017) | 轉關卡(力1) |

---

## 3. 重新判斷關卡

### 3.1 候選 Problem 判定

| 候選 Problem | 組成 | 判定 | 證據 |
|---|---|---|---|
| 候1 | 力1(狀態模式卡的擴充性那一道沒有來源需求) | 掛著 | 缺狀態模式卡左格的擴充性「擴充新的狀態時，不必修改既有的 Card」:spec.md 沒有任何 FR、NFR 要求之後新增卡片狀態(「檢舉後自動隱藏」只寫在釐清紀錄,明定本 Plan 不做);只有狀態型一道,不組成 Problem,不套狀態模式,已列進待決問題 Q25、Q26 |

### 3.2 關卡浮現的 Force

| # | 類型 | 填滿的關鍵句型 | 來源需求 |
|---|---|---|---|
| — | — | 無 | — |

### 3.3 掛著的 Force

| # | Force | 為什麼仍掛著 |
|---|---|---|
| 力1 | Force-行為變動性(狀態型):當 Card 中處於不同的狀態下，會引起多道行為上的變化，好比 NORMAL, REMOVED 兩者狀態下的 CardService.record_view() 的行為不同，以及 NORMAL, REMOVED, EXPIRED 三者狀態下的 pages.get_card_page()、CardService.create_card() 的回覆對象檢查的行為也不同 （越多例子，代表變化越強）(001-FR-005、001-FR-006、001-FR-008、001-FR-011、001-FR-012、001-FR-017) | 狀態模式卡左格還缺擴充性一道,spec.md 找不到「會新增卡片狀態」的 FR 或 NFR;三種狀態固定,四處 `match CardStatus` 各只有三到四個分支,判斷順序已由精1 集中在 `Card.status` |
| 力2 | Force-存取控制:當 card_api、admin_api 存取 CardService 的 create_card()、takedown() 時，希望能添加額外的控制行為，好比：速率限制、人機驗證、站長權限控制(001-NFR-006、001-NFR-007、001-FR-016) | 控制已由 `RateLimiter`、`HumanVerifier`(在 `create_card` 的⑤⑥)與 `AdminGuard`(在 `admin_api`)承接(精3、精5、精6);代理人卡的「不可修改既有程式」「透明度」兩道在 spec.md 找不到對應的 NFR,湊不齊 |

---

## 4. 類別圖

### 4.1 模1 card domain

```mermaid
classDiagram
    class Card {
        <<新增>>
        +card_id String
        +template Template
        +to_name String
        +from_name String
        +blessing String
        +views int
        +removed boolean
        +reply_to_card_id String
        +created_at DateTime
        +status(DateTime now) CardStatus
    }
    class CardStatus {
        <<新增 enumeration>>
        NORMAL
        REMOVED
        EXPIRED
    }
    class Template {
        <<新增>>
        +template_id String
        +name String
        +preview_image String
        +sort_order int
        +festival Festival
    }
    class Festival {
        <<新增>>
        +festival_id String
        +name String
        +expires_at DateTime
        +is_ended(DateTime now) boolean
    }
    class FieldViolation {
        <<新增>>
        +field String
        +code String
    }
    class card_text {
        <<新增 module>>
        +find_violation(String to_name, String from_name, String blessing) FieldViolation
    }
    class contact_info {
        <<新增 module>>
        +contains_contact_info(String text) boolean
    }
    Card --> Template : template
    Card ..> CardStatus
    Template --> Festival : festival
    card_text ..> FieldViolation
    card_text ..> contact_info
```

- `Card.status(now)`:`removed` 為真回 REMOVED;否則 `template.festival.is_ended(now)` 為真回 EXPIRED;否則 NORMAL(Q12)。「找不到」不是 `Card` 的狀態,由 `CardRepo.find` 回 `None` 表示
- `Card.reply_to_card_id` 沒有回覆時是 `None`;`Card` 不持有回卡(精2)
- `card_text.find_violation` 收的是已去除前後空白的值,沒有違規回 `None`;字數以使用者看到的字(grapheme)計,一個 emoji 含膚色與 ZWJ 組合算一個字(001-FR-004)。`code` 是契約的 `TO_NAME_REQUIRED`、`BLESSING_TOO_LONG`、`CONTACT_INFO_NOT_ALLOWED` 這類值,`field` 是 `toName`、`fromName`、`blessing`
- `contact_info.contains_contact_info` 照 001-R6 的正規化與五類比對;`card_text` 與 `contact_info` 是只有純函式的 Python 模組,不建類別

### 4.2 模2 human check

```mermaid
classDiagram
    class HumanVerifier {
        <<新增 interface>>
        +verify(String token) HumanCheckResult
    }
    class HumanCheckResult {
        <<新增 enumeration>>
        PASSED
        FAILED
        MISCONFIGURED
        UNAVAILABLE
    }
    class TurnstileVerifier {
        <<新增>>
        +verify(String token) HumanCheckResult
    }
    class FakeHumanVerifier {
        <<新增>>
        +verify(String token) HumanCheckResult
        +set_result(HumanCheckResult result) void
    }
    TurnstileVerifier ..|> HumanVerifier
    FakeHumanVerifier ..|> HumanVerifier
    HumanVerifier ..> HumanCheckResult
```

- `HumanVerifier` 是 `typing.Protocol`;`TurnstileVerifier` 以 `httpx` 呼叫 `siteverify`,四類結果照 `turnstile.openapi.yaml` 的①~④歸類(逾時、連線失敗、HTTP 5xx、`internal-error`、回應看不懂都是 UNAVAILABLE);`TURNSTILE_SECRET` 未設定視同 MISCONFIGURED
- `FakeHumanVerifier` 只給測試注入(techstack 量測護欄 P3),預設回 PASSED,情境要「不通過」時以 `set_result` 改

### 4.3 模3 storage

```mermaid
classDiagram
    class CardRepo {
        <<新增>>
        +find(String card_id) Card
        +insert(Card card) void
        +increment_views(String card_id) int
        +mark_removed(String card_id) void
    }
    class TemplateRepo {
        <<新增>>
        +current_festival() Festival
        +list_templates(String festival_id) List~Template~
        +find(String template_id) Template
    }
    class CreationLogRepo {
        <<新增>>
        +list_since(String source_hash, DateTime since) List~DateTime~
        +add(String source_hash, DateTime created_at) void
        +delete_before(DateTime before) void
    }
    class Card
    class Template
    class Festival
    CardRepo ..> Card
    TemplateRepo ..> Template
    TemplateRepo ..> Festival
```

- 以 SQLAlchemy Core 存取 SQLite(001-R3);表與欄位由 S7 data-plan 定,沿用這裡的名稱:卡片(`Card`)、模板(`Template`)、節日(`Festival`)、建卡紀錄(`CreationLogRepo` 存的 `(source_hash, created_at)`)
- `CardRepo.find`、`TemplateRepo.find` 找不到(含識別碼格式不符)回 `None`;`CardRepo.find` 讀卡時一併帶出模板與所屬節日,讓 `Card.status` 不必再查資料庫
- `increment_views` 以一句 `UPDATE … SET views = views + 1 … RETURNING views` 加 1 並回傳加完的值
- `current_festival` 回 `expires_at` 最晚的那一個節日(Q40),已結束也照樣回,做卡頁是否顯示「活動已結束」由 `Festival.is_ended` 判斷;本 Plan 只有羊年一個

### 4.4 模4 application

```mermaid
classDiagram
    class main {
        <<新增 module>>
        +create_app(Settings settings, Clock clock, HumanVerifier verifier) FastAPI
        +create_production_app() FastAPI
    }
    class Settings {
        <<新增>>
        +admin_token String
        +turnstile_secret String
        +turnstile_sitekey String
        +source_hash_key String
        +public_base_url String
        +database_url String
        +from_env() Settings
        +share_url(String card_id) String
    }
    class pages {
        <<新增 module>>
        +get_make_card_page(String replyTo) HTMLResponse
        +get_card_page(String cardId) HTMLResponse
        +make_card_headers(String reply_to) Dict
        +page_context(CardLookup lookup, Settings settings) Dict
    }
    class testing {
        <<新增 module>>
        +build_test_app(String database_url) TestApp
        +mount_clock_endpoints(TestApp test_app) void
        +create_test_app() FastAPI
    }
    class TestApp {
        <<新增>>
        +app FastAPI
        +clock Clock
        +verifier FakeHumanVerifier
        +errors List~BaseException~
    }
    class card_api {
        <<新增 module>>
        +create_card(CreateCardRequest body, String cf_connecting_ip) JSONResponse
        +record_card_view(String cardId) JSONResponse
    }
    class admin_api {
        <<新增 module>>
        +takedown_card(String cardId, String authorization) JSONResponse
    }
    class errors {
        <<新增 module>>
        +register(FastAPI app) void
        +to_response(RequestRejected error) JSONResponse
    }
    class CreateCardRequest {
        <<新增>>
        +templateId String
        +toName String
        +fromName String
        +blessing String
        +turnstileToken String
        +replyToCardId String
    }
    class AdminGuard {
        <<新增>>
        +check(String authorization) void
    }
    class CardService {
        <<新增>>
        +get_make_card_form(String reply_to) MakeCardForm
        +open_card(String card_id) CardLookup
        +create_card(CreateCardCommand command) Card
        +record_view(String card_id) int
        +takedown(String card_id) void
    }
    class CreateCardCommand {
        <<新增>>
        +template_id String
        +to_name String
        +from_name String
        +blessing String
        +turnstile_token String
        +reply_to_card_id String
        +source_ip String
    }
    class MakeCardForm {
        <<新增>>
        +festival Festival
        +ended boolean
        +templates List~Template~
        +prefill_to_name String
        +prefill_from_name String
        +reply_to_card_id String
    }
    class CardLookup {
        <<新增>>
        +card Card
        +status CardStatus
    }
    class RequestRejected {
        <<新增>>
        +code String
        +field String
        +retry_after int
        +festival_name String
    }
    class RateLimiter {
        <<新增>>
        +check(String source_ip) void
        +record(String source_ip) void
    }
    class Clock {
        <<新增>>
        +now() DateTime
        +set_mock_time(DateTime time) void
        +reset_time() void
    }
    class Card
    class CardStatus
    class Template
    class Festival
    class card_text
    class HumanVerifier
    class FakeHumanVerifier
    class CardRepo
    class TemplateRepo
    class CreationLogRepo
    main ..> Settings
    main ..> CardService : 建立並注入
    main ..> RateLimiter : 建立並注入
    main ..> errors
    testing ..> main : create_app
    testing ..> Settings
    testing ..> Clock
    testing ..> FakeHumanVerifier
    testing ..> TestApp
    TestApp --> Clock : clock
    TestApp --> FakeHumanVerifier : verifier
    pages ..> CardService
    pages ..> Settings
    card_api ..> CardService
    card_api ..> CreateCardRequest
    card_api ..> CreateCardCommand
    admin_api ..> AdminGuard : 每次請求建立
    admin_api ..> CardService
    errors ..> RequestRejected
    AdminGuard ..> RequestRejected
    CardService --> CardRepo : cards
    CardService --> TemplateRepo : templates
    CardService --> RateLimiter : rate_limiter
    CardService --> HumanVerifier : verifier
    CardService --> Clock : clock
    CardService ..> CreateCardCommand
    CardService ..> MakeCardForm
    CardService ..> CardLookup
    CardService ..> RequestRejected
    CardService ..> card_text
    CardService ..> Card
    RateLimiter --> CreationLogRepo : log
    RateLimiter --> Clock : clock
    RateLimiter ..> RequestRejected
    MakeCardForm --> Festival
    MakeCardForm --> Template
    CardLookup --> Card
    CardLookup --> CardStatus
```

- 路由函式名是 operationId 的 snake_case,FastAPI 以 `operation_id=` 帶契約原文;每個路由函式只呼叫 `CardService` 的一個操作(`getMakeCardPage` → `get_make_card_form`、`getCardPage` → `open_card`、`createCard` → `create_card`、`recordCardView` → `record_view`、`takedownCard` → `takedown`)
- `card_api.create_card`:`CF-Connecting-IP` 在 FastAPI 宣告成選填,沒有就丟 `SOURCE_UNKNOWN`(Q8);`CreateCardRequest` 驗不過(含 `replyToCardId` 不符 `CardId` 格式)由 `errors.register` 掛的處理器回 400 `INVALID_REQUEST`,不回 FastAPI 預設的 422;路徑上的 `cardId` 不在路由驗格式,格式不符由 `CardRepo.find` 回 `None`,照找不到處理
- `CardService.create_card` 依契約的 ②~⑥ 順序檢查(①在 `card_api`),遇到第一個不過就丟 `RequestRejected`;`turnstileToken` 空白時在⑥的開頭丟 `HUMAN_CHECK_REQUIRED`,不呼叫驗證器;建卡成功才 `rate_limiter.record`
- `CardService.open_card` 找不到時回 `CardLookup(card=None, status=None)`;`pages.get_card_page` 依 `status` 選頁面與 Open Graph,找不到回 404 頁
- `errors.to_response` 依錯誤碼對到契約的 HTTP 狀態(400、401、403、404、409、410、429、500、503)與 `x-messages` 的訊息;`FESTIVAL_ENDED` 的訊息用 `festival_name` 組成「羊年賀卡活動已結束」;429 帶 `Retry-After`
- `shareUrl`、`og:url`、`og:image` 的主機取自 `Settings.public_base_url`,不取請求的 `Host` 標頭;`Settings.share_url(card_id)` 組出分享連結 `<public_base_url>/c/<card_id>`,`card_api.create_card` 與 `pages.page_context` 都用它
- `pages.make_card_headers(reply_to)` 組做卡頁的回應標頭:帶 `replyTo` 才送 `X-Robots-Tag: noindex`;`pages.page_context(lookup, settings)` 依 `CardLookup` 的狀態決定卡片頁的標題、描述、預覽圖與分享連結,只有正常的卡帶出卡面內容,已被移除、已過期與找不到不帶原卡文字
- `Settings.from_env()` 讀環境變數 `ADMIN_TOKEN`、`TURNSTILE_SECRET`、`TURNSTILE_SITEKEY`、`SOURCE_HASH_KEY`、`PUBLIC_BASE_URL`、`DATABASE_URL`;`ADMIN_TOKEN` 未設定時是 `None`,`AdminGuard` 一律回憑證不符(Q11)
- `AdminGuard` 不由 `main` 建立:`admin_api.takedown_card` 每次請求以 `create_app` 收到的 `Settings.admin_token` 建立一個 `AdminGuard` 再呼叫 `check`
- `Settings.turnstile_sitekey` 是 Turnstile 前端元件的 sitekey(公開值,隨環境而變),正式模式必填,缺少時由部署的啟動檢查拒絕啟動(Q23);`pages.get_make_card_page` 從 `create_app` 收到的 `Settings` 取出它交給做卡頁範本,範本只在節日進行中輸出 Turnstile 元件時用到(001-NFR-007);測試建 `Settings` 時用 `turnstile.openapi.yaml` 的測試 sitekey(techstack 量測護欄 P3)
- `main.create_app` 除了掛路由,也掛載 `/static`(`app/static/`,E1 前端的靜態檔,見 §5.1)
- `main.create_production_app()` 以 `Settings.from_env()`、`Clock()`、`TurnstileVerifier` 呼叫 `create_app`,給 `uvicorn --factory app.main:create_production_app` 用;測試以 `create_app(settings, clock, FakeHumanVerifier())` 建 app,`clock` 交給 SpecFormula bridge 推進時間
- 測試組裝在 `app/testing.py`:`build_test_app(database_url, …)` 以測試用 `Settings`(測試 sitekey、亂數的 `ADMIN_TOKEN` 與 `SOURCE_HASH_KEY`)、`Clock` 與 `FakeHumanVerifier` 呼叫 `create_app`、套 migration,回傳 `TestApp`(app、clock、verifier 與未處理例外的清單),後端 Behave 直接呼叫它;`create_test_app()` 從環境變數讀設定後呼叫 `build_test_app`,再以 `mount_clock_endpoints` 掛 `GET`、`POST /__test__/clock`(讀回與設定時鐘),給前端與量測以 `uvicorn --factory app.testing:create_test_app` 啟動。只有測試組裝掛時鐘端點,正式的 `create_production_app` 不掛,打這兩條路徑回 404(T035 量過)

---

## 5. Ⓓ 軟體架構

### 5.1 模組表

| # | 模組 | 程式位置 | Level | 改變原因 | 內含類別 |
|---|---|---|---|---|---|
| 模1 | card domain | `app/domain/` | L0 | 核心競爭力:卡片的狀態判斷(正常、已被移除、已過期,已被移除優先)、節日是否結束、欄位必填與長度、防釣魚文字規則;不依賴 I/O(001-FR-003、001-FR-004、001-FR-008、001-FR-009、001-FR-014、001-FR-017) | Card、CardStatus、Template、Festival、FieldViolation、card_text、contact_info |
| 模2 | human check | `app/verify/` | L1 | 豐富的選項:人機驗證的實作可以抽換,正式環境用 Turnstile、測試用假驗證器(001-NFR-007;001-R4) | HumanVerifier、HumanCheckResult、TurnstileVerifier、FakeHumanVerifier |
| 模3 | storage | `app/repos/`、`app/db/`(含連線與 migration 的 `migrate.py`、migration 檔的 `migrations/`) | L1 | 豐富的選項:資料存放的實作(SQLite + SQLAlchemy Core),換資料庫只動這個模組(001-NFR-005、001-NFR-012;001-R3) | CardRepo、TemplateRepo、CreationLogRepo |
| 模4 | application | `app/routes/`、`app/services/`、`app/main.py`、`app/settings.py`、`app/testing.py` | L3 | 應用:這個網站的 HTTP 介面(頁面、API、錯誤碼與訊息、站長憑證)、建卡、看卡、記瀏覽、下架的用例流程與檢查順序、速率限制、時鐘與組裝(001-FR-002、001-FR-005、001-FR-006、001-FR-010~001-FR-012、001-FR-015~001-FR-017、001-NFR-001、001-NFR-006~001-NFR-010、001-NFR-012) | main、Settings、pages、card_api、admin_api、errors、CreateCardRequest、AdminGuard、CardService、CreateCardCommand、MakeCardForm、CardLookup、RequestRejected、RateLimiter、Clock、testing、TestApp |

- 抽象放在較穩定的模組:`HumanVerifier` 與 `HumanCheckResult` 在 L1 的 human check,由同模組的 `TurnstileVerifier`、`FakeHumanVerifier` 實作,L3 的 `CardService` 只依賴介面;`CardStatus` 在 L0 的 card domain
- 頁面範本(`app/templates/`)與靜態檔(`app/static/`)屬 E1 前端,不在本表;`pages` 只決定用哪一份範本、交給它哪些值

### 5.2 依賴方向檢查

| 依賴 | 方向 | 結果 |
|---|---|---|
| 模4 -> 模1(用例與頁面用 Card、CardStatus、Template、Festival、card_text) | 指向較穩定的一方 | 過 |
| 模4 -> 模2(CardService 依賴 HumanVerifier,main 建立 TurnstileVerifier) | 指向較穩定的一方 | 過;只有 `main` 認識具體的驗證器(001-NFR-007) |
| 模4 -> 模3(CardService、RateLimiter 呼叫各 Repo) | 指向較穩定的一方 | 過 |
| 模3 -> 模1(Repo 讀寫 Card、Template、Festival) | 指向較穩定的一方 | 過 |
| 模1 -> 其他模組 | 無 | 過;domain 不 import 任何其他模組與 I/O 套件 |
| 模2 -> 其他模組 | 無 | 過 |
| 循環 | 無 | 過 |

### 5.3 模擬需求變化

| 改變原因 | 模擬的需求變化 | 動到的模組 | 結果 |
|---|---|---|---|
| 核心競爭力 | 祝福上限從 50 個字改成 80 個字 | 模1(`card_text`) | 過 |
| 豐富的選項(模2) | 人機驗證改用另一家服務 | 模2 新增一個 `HumanVerifier` 實作;模4 的 `main.create_production_app` 改一行組裝 | 過(模4 是選用實作的那一方,屬預期) |
| 豐富的選項(模3) | SQLite 換成 PostgreSQL | 模3(Repo 與 migration) | 過 |
| 應用 | 站長憑證改用 `X-Admin-Token` 標頭送 | 模4(`AdminGuard`、`admin_api`) | 過 |

---

## 6. 模式紀錄

本次沒有套用模式:候1(力1,卡片狀態依操作做法不同)缺狀態模式卡的擴充性那一道而掛著,已列進待決問題 Q25、Q26;力2(存取控制)湊不齊代理人卡左格而掛著。§2 精1~精6 都是初步精煉,不是模式。
