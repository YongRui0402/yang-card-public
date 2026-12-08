# 後端 DSL

> 範圍:後端(FastAPI)的建卡(含必填、字數上限、網址與聯絡方式的檢查)、記瀏覽、站長下架三個 JSON API,以及卡片頁給社群平台爬蟲讀的預覽資訊,是這個端點唯一的一份句型定義(Truth)。`specs/truth/features/backend/` 底下每一個 Feature File 用到的句型都在這裡。
> 案例 ID 以各 Feature File 的案例 ID 標籤為準,一律帶 plan 前綴(例如 `@001-US1-BE-01`);需求與研究編號也一樣,對應 `specs/plans/<NNN>-…/` 的 spec.md、research.md。介面細節的來源見「介面來源」。
> 句型分兩種:標「ISA」的是 SpecFormula `isa.yml` 宣告的指令,由 SpecFormula 執行,不另寫 Step Definition;標「手寫」的是 ISA 表達不了、要手寫 Step Definition 的句子(`specs/truth/techstack.md` 的「測試」列)。

## 介面來源

句型用到的每一項介面,都要標明依據是正式產出還是假設。正式產出(Plan 的 `plan.md` 與 `ui/` 原型,Truth 的 `contracts/`、`data/`)出來之後,把「假設」逐列對齊並改成「正式」。路徑一律從 `specs/` 寫起。

| 介面項目 | 來源 | 依據 |
|---|---|---|
| 建卡 `POST /api/cards`(summary「建立一張賀卡」)的請求欄位、`CF-Connecting-IP` 標頭、201/400/409/429 回應與 `Location` 標頭 | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `createCard` |
| 記瀏覽 `POST /api/cards/{cardId}/views`(summary「記一次瀏覽」)的 200/410 回應 | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `recordCardView` |
| 站長下架 `POST /api/admin/cards/{cardId}/takedown`(summary「站長下架一張卡」)的 `Authorization: Bearer`、200/401/403/404 回應 | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `takedownCard` 與 `securitySchemes.adminToken` |
| 錯誤碼與訊息 `TO_NAME_REQUIRED`、`FROM_NAME_REQUIRED`、`BLESSING_REQUIRED`、`TO_NAME_TOO_LONG`、`FROM_NAME_TOO_LONG`、`BLESSING_TOO_LONG`、`CONTACT_INFO_NOT_ALLOWED`、`RATE_LIMITED_PER_MINUTE`、`FESTIVAL_ENDED`、`CARD_NOT_FOUND`、`CARD_REMOVED`、`CARD_EXPIRED`、`ADMIN_CREDENTIAL_MISSING`、`ADMIN_CREDENTIAL_INVALID` | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `components.schemas.Error` 的 `x-messages` |
| 卡片頁 `GET /c/{cardId}` 的預覽資訊(`og:title`、`og:image`、`og:url`、`og:description`、`<title>`)與已被移除狀態不得含原卡文字 | 正式 | `specs/truth/contracts/card.openapi.yaml` 的 `getCardPage` 的 `x-page-states` |
| 社群平台爬蟲只讀 HTML、不執行 JS | 假設 | `specs/plans/001-greeting-card/plan.md` 端點盤點 E5 只記在盤點表,沒有規格檔;寫法見 `specs/plans/001-greeting-card/features/系統分析假設.md`「LINE 爬蟲」列 |
| 資料表 `cards`、`festivals`、`templates`、`creation_logs` 的欄位 | 正式 | `specs/truth/data/card.dbml` |
| 節日與模板由 migration 預先寫入(`yang-2027`、三個模板) | 正式 | `specs/truth/data/card.dbml` 的 `festivals`、`templates` 的 Note |
| SpecFormula 的 ISA 指令(時間控制、資料準備、API 呼叫、回應驗證、資料庫驗證)、`db_type: embedded` | 正式 | `specs/truth/techstack.md` 的「測試」列;`specs/plans/001-greeting-card/research.md` 的 R2 |
| 時鐘可由測試設定(`Clock.set_mock_time`) | 正式 | `specs/truth/design/backend.md` 的精4 |
| 假人機驗證(測試一律通過) | 正式 | `specs/truth/techstack.md` 的「後端」列(驗證器可替換,測試注入假驗證器)與量測護欄 P3 |
| `isa.yml` 的 API 規格與資料規格路徑、實體名稱對照(`賀卡` → `cards`) | 假設 | `specs/plans/001-greeting-card/features/系統分析假設.md`「isa.yml」列;techstack 只決定用 ISA,沒有寫設定 |
| 測試用的 app 工廠(注入假驗證器、可設定的時鐘、`PUBLIC_BASE_URL`、每個情境亂數產生的 `ADMIN_TOKEN` 與 `SOURCE_HASH_KEY`) | 假設 | `specs/plans/001-greeting-card/features/系統分析假設.md`「測試用 app 工廠」列;設計文件只寫了正式環境的 `create_production_app` |
| 站長憑證以 SpecFormula 變數 `站長.token` 帶入;不對的憑證以變數 `路人.token` 帶入 | 假設 | `specs/plans/001-greeting-card/features/系統分析假設.md`「站長憑證」列 |
| 步驟執行前的 `before_step` hook 把 Data Table 格子裡的內容寫法記號換成實際字元 | 假設 | `specs/plans/001-greeting-card/features/系統分析假設.md`「內容寫法的代換」列;techstack 只決定用 ISA,沒有寫換字的做法 |
| 情境結束檢查要收集每一個 HTTP 回應 | 假設 | `specs/plans/001-greeting-card/features/系統分析假設.md`「回應紀錄」列 |

## 展開說明

只列「換了說法」的 acceptance 步驟:左欄是該次迭代 `specs/plans/<NNN>-…/features/acceptance/` 的原文,中欄是本端點的句型,右欄說明為什麼這樣換。照字面就能對上的步驟不列。整條旅程在本端點都沒有對應行為時,加一列 `@<NNN>-旅程N | 本端點沒有對應 | 原因`(`check_trace.py` 依此判定本端點不需覆蓋該旅程)。完全無法展開的步驟不寫在這裡,也不寫進 Feature File,改列在退回清單,由使用者決定要不要回 `spec-by-example`。
依迭代分開列:每次迭代一個小節,只在這次的小節加列;別次迭代的小節是那一次 acceptance 的換法紀錄,不改。

### 001 羊年賀卡

| acceptance 步驟 | 本端點的寫法 | 說明 |
|---|---|---|
| 一個 acceptance Example 裡的多個 When 與 Then | 拆成多個端點 Example:每個被驗證的面向各自一個 Rule;只留被測的那一個 When,其餘動作改成 Given | acceptance 是流程顆粒度,端點層的 Act 只有一句 |
| `現在是台灣時間 "2027-01-20 10:00"`、`時間過了 1 分鐘`、`時間來到台灣時間 "2027-04-01 00:00"` | Given `現在時間為 "{時間}"`,時間寫成 `2027-01-20T10:00:00+08:00` | ISA 的時間控制;「過了 1 分鐘」直接寫成過完之後的時間 |
| `"小明" 用模板 "羊咩咩拜年" 做一張卡:` | When `(No Actor) 建立一張賀卡, call table:`;模板寫識別碼(`yang-mimi`),訪客寫成 `H:CF-Connecting-IP` 的位址 | 後端沒有畫面,做卡就是呼叫建卡 API;訪客不登入,以來源位址區分 |
| `"小明" 拿到 "小明給阿嬤" 這張卡的分享連結` | Then `建立一張賀卡(201)回應, with table:` 驗 `cardId`、`shareUrl`、`Location` | 「拿到」是 201 回應帶著分享連結 |
| `"阿嬤" 看到模板 "羊咩咩拜年" 的卡,寫著:` | Then `應該存在一個賀卡, with table:`(建卡之後) | 後端的等價是卡片照送出的內容存下來;畫面由前端驗 |
| `"小明給阿嬤" 的卡在 LINE 的預覽標題是 "…",預覽圖是模板 "…" 的圖` | When `社群平台抓取卡片 "{卡片識別碼}" 的分享連結`,Then `預覽標題是 "{標題}"`、`預覽圖是模板 "{模板}" 的預覽圖`、`預覽連結是卡片 "{卡片識別碼}" 的分享連結` | 預覽資訊是卡片頁 HTML 裡給爬蟲讀的欄位;標題與圖可以各自錯,各一條 Rule |
| `"阿嬤" 打開 "小明給阿嬤" 的卡`、`"小明給阿嬤" 的卡瀏覽數是 1` | When `(No Actor) 記一次瀏覽, call table:`,Then `記一次瀏覽(200)回應, with table:` 與 `應該存在一個賀卡, with table:` 的 `views` | 瀏覽數只在拆開紅包時由前端呼叫記瀏覽 API 才加 1(Q54);伺服器回卡片頁時不加 |
| `"阿嬤" 在 "小明給阿嬤" 的卡按 "回一張"`、`"阿嬤" 看到做卡頁已經填好給 "小明"、從 "阿嬤"` | 本端點沒有對應 | 預填是做卡頁的畫面行為,只在前端驗 |
| `"阿嬤" 選模板 "金羊納福",寫祝福 "你也羊年快樂" 送出` | When `(No Actor) 建立一張賀卡, call table:` 帶 `replyToCardId` | 「回一張」送出就是帶著原卡識別碼建卡 |
| `"阿嬤給小明" 的卡是回覆 "小明給阿嬤" 的卡`、`"小明給阿嬤" 的卡回卡數是 1` | Then `建立一張賀卡(201)回應` 的 `replyToCardId`、`應該存在一個賀卡` 的 `replyToCardId`、`卡片 "{卡片識別碼}" 的回卡數是 {張數}` | 回覆關係存在 `cards.reply_to_card_id`,回卡數由查詢算出 |
| `卡片下方寫著 "這是使用者自製的賀卡,…"` | 本端點沒有對應 | 提示是畫面上的固定文字,只在前端驗 |
| `前一個動作被拒絕,原因是 "卡片文字不能含網址或聯絡方式"` | Then `建立一張賀卡(400)回應, with table:` 驗 `code`、`message`、`field` | 原因文字是契約錯誤碼的 `message` |
| `"郵局給親愛的用戶" 的卡不存在` | Then `應該不存在一個賀卡, with table:` | 「不存在」是資料庫裡沒有這筆 |
| `"阿明" 在過去 1 分鐘內已經做了 5 張卡` | Given `"{訪客}" 在台灣時間 "{時間}" 已經建了 {張數} 張卡`,時間寫成 1 分鐘內的時間點 | 速率限制只算真的建卡成功的次數,前置要真的呼叫建卡 API |
| `前一個動作被拒絕,原因是 "建卡太頻繁,請稍後再試"` | Then `建立一張賀卡(429)回應, with table:` | 原因取自 `RATE_LIMITED_PER_MINUTE` |
| `有一張用模板 "金羊納福" 做的卡:` | Given `準備一個賀卡, with table:`,寫明卡片識別碼、模板識別碼、瀏覽數、是否下架與建立時間 | ISA 的資料準備直接寫進資料庫 |
| `"路人" 沒有站長憑證就下架 "國稅局給全體市民" 的卡`、`前一個動作被拒絕,原因是 "沒有站長權限"` | When `(No Actor) 站長下架一張卡, call table:`,Then `站長下架一張卡(401)回應, with table:` 與 `應該存在一個賀卡` 的 `removed` 仍是 0 | 沒有站長憑證就是不帶 `Authorization`;「被拒絕」與「卡片沒變」各一條 Rule |
| `"站長" 下架 "國稅局給全體市民" 的卡` | When `(UID="$站長.token") 站長下架一張卡, call table:` | 站長以 `Authorization: Bearer` 帶站長憑證 |
| `"訪客" 看到 "這張卡已被移除" 與做新卡的入口,沒有 "回一張"`、`"阿公" 看到 "這張卡已過期" 與做新卡的入口,沒有 "回一張"` | When `(No Actor) 記一次瀏覽, call table:`,Then `記一次瀏覽(410)回應, with table:` | 畫面由前端驗;後端的等價是這兩種狀態的卡拒絕記瀏覽、回對應的原因 |
| `"國稅局給全體市民" 的卡在 LINE 的預覽標題是 "這張卡已被移除"` | When `社群平台抓取卡片 "{卡片識別碼}" 的分享連結`,Then `預覽標題是 "{標題}"` 與 `預覽資訊不含下列原卡文字:` | 001-FR-017 要求預覽不帶出原卡文字,是同一步驟跟著變的欄位 |
| `"國稅局給全體市民" 的卡瀏覽數是 1`、`"小華給阿公" 的卡瀏覽數是 1`(下架或過期之後) | Then `應該存在一個賀卡, with table:` 的 `views` 仍是 1 | 後端的等價是記瀏覽被拒絕後瀏覽數不變 |
| `"小華" 用模板 "三羊開泰" 做一張卡:`(活動結束後)、`前一個動作被拒絕,原因是 "羊年賀卡活動已結束"` | When `(No Actor) 建立一張賀卡, call table:`,Then `建立一張賀卡(409)回應, with table:` 與 `應該不存在一個賀卡, with table:` | 「被拒絕」與「卡片沒建」各一條 Rule |

## 驗證層次

每個 Then 不只看回應的狀態碼。下面四層是撰寫 Step Definition 時的最低要求,各句型的「測試撰寫語意」以 ①②③ 標出它要做哪幾層;④ 不寫在句型裡,每個情境結束時一律執行。

| 層 | 驗什麼 | 抓得到的錯(舉例) |
|---|---|---|
| ① 回應 | 狀態碼相同;表上列出的每個本文欄位與標頭(`H:`)的值相同或符合限制式(`&…`);手寫句型逐字比對它負責的欄位 | 建卡成功卻回 200、`message` 不是契約的原文、`og:title` 被 HTML 跳脫兩次 |
| ② 資料庫 | 讀 SpecFormula `embedded` 的 SQLite,確認動作之後資料表真的變成該有的樣子 | 回了 201 卻沒存卡、下架回 200 但 `removed` 還是 0、回卡沒記 `reply_to_card_id` |
| ③ 沒有副作用 | 被拒絕的動作:資料表沒有多出卡片、建卡紀錄沒有多一筆、瀏覽數與下架狀態沒變 | 含網址的卡被拒絕但仍存了一筆、已下架的卡記瀏覽仍加 1 |
| ④ 情境結束檢查 | 見「情境結束檢查」:契約、伺服器例外、來源位址不外流 | 回了契約沒宣告的狀態碼、例外被吞掉只回 500、回應帶出訪客 IP |

## 測試接縫

| 接縫 | 狀態 | 用途 |
|---|---|---|
| SpecFormula `SpecFormulaRunner` + Behave 1.3,`specformula-bridge[fastapi]` 以 ASGI 在同一個行程呼叫 app | 要新增 | 執行 ISA 句型;做動作、驗 ① ② ③ |
| `isa.yml`:API 規格指向 `specs/truth/contracts/`,資料規格是 `app/db/migrations/` 的 DDL(`db_type: embedded`),實體對照 `賀卡` → `cards` | 要新增 | ISA 找操作(以 summary)與資料表 |
| 測試用 app 工廠:注入假人機驗證器(一律通過)、可由 ISA 時間控制設定的時鐘、`PUBLIC_BASE_URL=https://yang.test`、每個情境亂數產生的 `ADMIN_TOKEN` 與 `SOURCE_HASH_KEY` | 要新增 | 讓建卡不碰真的 Turnstile、時間可推進、站長憑證不寫進任何檔 |
| 回應紀錄:bridge 的 HTTP 傳輸層每次呼叫後記下一筆:發出它的步驟關鍵字(Given、When)與步驟原文、請求(方法、路徑、標頭、本文)、回應(狀態碼、標頭、本文);ISA 與手寫句型發出的都記。`Authorization` 標頭只存 `sha256` 前 8 碼,不存原值 | 要新增 | 驗 ④ E1、E3;手寫的 Then 取「前一個動作」的回應;情境失敗時印出紀錄也不會帶出站長憑證 |
| bridge 提供給手寫步驟的資源:Behave `context.sf` 上的 `db`(這個情境的 `embedded` SQLite 連線)、`http`(走上面那個傳輸層的 client)、`clock`(和 ISA 時間控制同一個測試時鐘,凍結式:`set_mock_time(t)` 收帶 `+08:00` 的 `datetime`,`now()` 回最後設定的時間)、`config`(`PUBLIC_BASE_URL`;不含 `ADMIN_TOKEN`)、`response_log`(回應紀錄)、`app_errors`(未處理例外) | 要新增 | 手寫的 Given、When、Then 與情境結束檢查共用 SpecFormula 管的同一份資料庫、時鐘與紀錄 |
| app 的未處理例外紀錄(測試用 app 工廠掛的例外處理器把例外存進清單) | 要新增 | 驗 ④ E2 |
| 每一步執行前的 `before_step` hook:依共用定義「內容寫法」把這一步 Data Table 每一格的記號換成實際字元(只改格子,不改步驟文字;Scenario Outline 的 Examples 代入後也是 Data Table 的格子),再交給 ISA 句型。句子裡的字串參數不放記號 | 要新增 | 送出空值、只有空白與超過字數上限的欄位 |
| 情境開始時把一個和站長憑證不同的亂數字串存進 SpecFormula 變數 `路人.token`;ISA 以 `(UID="$路人.token")` 帶入時,`Authorization: Bearer` 送的是這個值 | 要新增 | 驗拿錯憑證的下架 |

測試以同一個 Behave 行程跑:整個 Behave 行程共用 SpecFormula 建好的一個 `embedded` SQLite 暫存檔(套用 migration),以測試用 app 工廠建立 app;SpecFormula 在每個情境結束時清空全部資料表,所以節日與模板由專案的 `before_scenario` 在每個情境開始時重新寫入;不啟動子行程、不連外網。情境結束檢查 E1~E3 掛在 Behave 的 `after_scenario`;SpecFormula 的 runner 先執行它自己的 `after_scenario`(清空資料表)才執行專案的,所以 E1~E3 要用到的資料(例如 E3 的建卡紀錄)在每個步驟結束時先留下快照,檢查讀快照;不過時先把情境標成失敗(`scenario.set_status(Status.failed)`)再丟出 `AssertionError`,Behave 的計數會把它記成 hook error;三項都跑完才回報,其中一項不過不跳過其他項。後端與前端各自用一個 Behave 行程跑自己的資料夾,兩邊的 Step Definition 不在同一個行程註冊。

`isa.yml` 用 SpecFormula 的預設寫法:時間控制 `^現在時間為 "(?P<time>[^"]+)"$`、資料準備 `^準備一個(?P<entity>…), with table:$`、API 呼叫 `^\((?:No Actor|UID="(?P<userId>\$[\w.]+)")\) (?P<summary>.+?), call table:$`、回應驗證 `^(?P<summary>.+?)\((?P<status_code>\d{3})\)回應,?\s*with table:$`、資料庫驗證 `^應該存在一個(?P<entity>…), with table:$` 與 `^應該不存在一個(?P<entity>…), with table:$`。

## 共用定義

句型參數與「測試撰寫語意」用到下面這幾個詞,意思以這裡為準。

| 詞 | 意思 |
|---|---|
| 句型參數 | 字串參數一律用雙引號包住,例如 `預覽標題是 "小明給阿嬤的羊年賀卡"`;整數參數不加引號,例如 `回卡數是 1`;Data Table 與 Examples 的格子不加引號 |
| ISA 表格 | ISA 句型的 Data Table:第一列是欄名,API 呼叫的欄名照契約的欄位名稱,`P:` 是路徑參數、`H:` 是標頭,沒有前綴的是 JSON 本文;資料準備與資料庫驗證的欄名是資料表欄位的 camelCase(`toName` 對 `to_name`);格子以 `&` 開頭是限制式(`&matches(正規式)`、`&isNull()`),其他照字面比對。比對前依契約(OpenAPI)與 DDL 的型別先把格子轉型(例如 `views` 的 `1` 轉成整數),這是 SpecFormula 的行為,不是 Step Definition 的選擇 |
| 資料欄位的格式 | 以 `specs/truth/data/card.dbml` 為準:時間欄(`cards.created_at`、`creation_logs.created_at`、`festivals.expires_at`)是台灣時間文字 `YYYY-MM-DDTHH:MM:SS+08:00`,表格的時間照這個格式寫、照字面比對;模板名稱在 `templates.name`,模板屬於哪個節日看 `templates.festival_id`;`templates.preview_image` 是以 `/static/` 開頭的站內路徑 |
| 訪客的來源位址 | 測試沒有經過 Cloudflare,每位訪客用一個文件保留位址(203.0.113.0/24)當 `CF-Connecting-IP`;ISA 表格直接寫位址,不同的位址代表不同的來源。列舉值「訪客」只列需要對照來源雜湊的阿明 |
| 內容寫法 | Data Table 與 Examples 的格子裡,`〔空〕` 是空字串、`〔半形空白〕` 是 U+0020、`〔全形空白〕` 是 U+3000、`〔Tab〕` 是 U+0009,記號可以連著寫(`〔半形空白〕〔全形空白〕` 是兩個字元);整格是「一個字×正整數」時,把那個字重複正整數次(`好×12` 是 12 個「好」、`😀×50` 是 50 個 😀、`👨‍👩‍👧×50` 是 50 個家庭 emoji),「一個字」指使用者看到的一個字(字素,含膚色與 ZWJ 組合的 emoji;以 Unicode UAX #29 擴充字素叢集為準,即 Python `regex` 的 `\X`);其他格子照字面。由 `before_step` hook 代換,ISA 收到的是實際字串 |
| 人機驗證 token | 一律寫 `XXXX.DUMMY.TOKEN.XXXX`;測試用 app 工廠注入的假驗證器對任何非空 token 都回通過,不呼叫 Cloudflare |
| 前一個動作 | 一句 Then 的前一個動作,是這個 Example 裡排在它前面、離它最近的那個 When;手寫的 Then 從回應紀錄取那個 When 發出的請求的回應 |
| 預覽資訊 | 卡片頁 HTML 的 head 區(文件開頭到第一個 `<body` 標籤之前;沒有 `<body` 就是整份文件,不要求一定寫出 `<head>` 標籤)裡的 `<title>`、每一個 `<meta property="og:…">` 與 `<meta name="description">` 的值,以 HTML 解析器取出並解碼實體後的文字;不執行 JS |
| 分享連結 | `PUBLIC_BASE_URL` + `/c/` + 卡片識別碼;測試時是 `https://yang.test/c/<卡片識別碼>` |
| 前置失敗 | Given 的檢查沒過時,丟出訊息以「前置狀態建立失敗:」開頭的 `AssertionError` 讓情境失敗,和 Then 的失敗分開回報;ISA 的 Given 讀回不符時由 SpecFormula 同樣回報 |

## 情境結束檢查

每個情境最後一律執行,任一項不過即情境失敗。

| # | 檢查 | 做法 |
|---|---|---|
| E1 | 契約 | 回應紀錄裡的每一個回應,依路徑與方法找 `specs/truth/contracts/card.openapi.yaml` 的操作:狀態碼是那個操作宣告過的;JSON 本文通過該狀態碼的 schema 驗證;錯誤回應的 `message` 等於 `components.schemas.Error.properties.code.x-messages`(`code` 對應原文的對照表)裡那個 `code` 的原文;原文含 `<節日名稱>` 時(`FESTIVAL_ENDED`),先去掉結尾的「(例如…)」,再把 `<節日名稱>` 換成目前節日(`festivals` 裡 `expires_at` 最晚那一筆)的 `name`。該狀態碼底下 `headers` 宣告的標頭裡,schema 是單值 `enum` 的(例如 `Cache-Control`、`X-Robots-Tag`)必須在而且值相等;其他宣告的標頭(`Location`、`Retry-After`)由 ① 或不驗。JSON 本文以 JSON Schema 2020-12 驗證,`$ref` 對整份契約解析,`format` 只當標註。回應不是 JSON 時只驗狀態碼與標頭 |
| E2 | 伺服器例外 | 測試用 app 工廠記下的未處理例外數為 0 |
| E3 | 來源位址不外流 | 回應紀錄裡每一個回應的本文與標頭,都不含這個情境用過的任何 `CF-Connecting-IP` 位址;`creation_logs.source_hash` 每一筆都是 64 個小寫十六進位字元,沒有一筆等於原始位址 |

## 列舉值

句型裡標為列舉的參數,只能用下表「值」欄的值。

| 參數 | 值 | 對應的請求或畫面檢查 | 對應的狀態檢查 |
|---|---|---|---|
| 訪客 | 阿明 | `CF-Connecting-IP: 203.0.113.3` | 建卡成功後 `creation_logs` 多一筆,`source_hash` 是 64 個小寫十六進位字元,不等於 `203.0.113.3`(測試不重算雜湊,也拿不到 `SOURCE_HASH_KEY`) |
| 節日 | 羊年 | — | `festivals.name` 為 `羊年`(`festival_id` 為 `yang-2027`) |
| 模板 | 羊咩咩拜年 | — | `templates.template_id` 為 `yang-mimi` |
| 模板 | 金羊納福 | — | `templates.template_id` 為 `golden-yang` |
| 模板 | 三羊開泰 | — | `templates.template_id` 為 `three-yang` |

## Given 句型

Given 也要驗:每一句做完都以 ② 確認前置狀態真的建立了,沒建好就是前置失敗。

| 句型 | Gherkin 參數 | Data Table | 預設參數 | 測試撰寫語意 | 用到它的案例 |
|---|---|---|---|---|---|
| `節日 "{節日}" 的卡片失效時間是台灣時間 "{失效時間}",模板有:` | • `節日`:列舉(節日)<br>• `失效時間`:字串,台灣時間 `YYYY-MM-DD HH:MM` | • `模板`(必填):列舉(模板),依排列順序 | 無 | 手寫。不寫入任何資料,只確認 migration 預先寫入的資料:② `festivals` 有一筆 `name` 等於節日,`expires_at` 等於失效時間轉成 `YYYY-MM-DDTHH:MM:00+08:00`;`templates` 裡 `festival_id` 等於這個節日的列依 `sort_order` 由小到大排列,`templates.name` 恰好依序等於表格每一列。不符即前置失敗 | 001-US1-BE-01、001-US1-BE-03、001-US1-BE-04、001-US1-BE-06、001-US1-BE-07、001-US1-BE-08、001-US1-BE-09、001-US1-BE-10、001-US1-BE-11、001-US1-BE-12、001-US1-BE-13、001-US1-BE-14、001-US1-BE-17、001-US1-BE-18、001-US1-BE-19、001-US1-BE-21、001-US1-BE-23、001-US1-BE-27、001-US1-BE-29、001-US1-BE-30、001-US1-BE-31、001-US1-BE-32、001-US1-BE-33、001-US1-BE-34、001-US1-BE-35、001-US1-BE-36、001-US1-BE-37、001-US1-BE-38、001-US1-BE-39、001-US1-BE-40、001-US2-BE-02、001-US2-BE-05、001-US2-BE-28、001-US3-BE-15、001-US3-BE-16、001-US3-BE-20、001-US3-BE-22、001-US3-BE-24、001-US3-BE-25、001-US3-BE-26、001-US3-BE-41、001-US3-BE-42、001-US3-BE-43 |
| `現在時間為 "{時間}"` | • `時間`:字串,台灣時間 ISO 8601 `YYYY-MM-DDTHH:MM:SS+08:00` | 不支援 | 無 | ISA 時間控制。把測試用 app 的時鐘設成這個時間並凍結(不會自己往前走,只在下一次設定時改變)(`Clock.set_mock_time`),之後的建卡、記瀏覽、速率限制與過期判斷都用它;同一個情境可以出現多次,後面的蓋過前面的。② 再讀一次時鐘,等於這個時間 | 001-US1-BE-01、001-US1-BE-03、001-US1-BE-04、001-US1-BE-06、001-US1-BE-07、001-US1-BE-08、001-US1-BE-09、001-US1-BE-10、001-US1-BE-11、001-US1-BE-12、001-US1-BE-13、001-US1-BE-14、001-US1-BE-17、001-US1-BE-18、001-US1-BE-19、001-US1-BE-21、001-US1-BE-23、001-US1-BE-27、001-US1-BE-29、001-US1-BE-30、001-US1-BE-31、001-US1-BE-32、001-US1-BE-33、001-US1-BE-34、001-US1-BE-35、001-US1-BE-36、001-US1-BE-37、001-US1-BE-38、001-US1-BE-39、001-US1-BE-40、001-US2-BE-02、001-US2-BE-05、001-US2-BE-28、001-US3-BE-15、001-US3-BE-16、001-US3-BE-20、001-US3-BE-22、001-US3-BE-24、001-US3-BE-25、001-US3-BE-26、001-US3-BE-41、001-US3-BE-42、001-US3-BE-43 |
| `準備一個賀卡, with table:` | 無 | • `cardId`(必填):卡片識別碼<br>• `templateId`(必填):模板識別碼<br>• `toName`(必填):給誰<br>• `fromName`(必填):從誰<br>• `blessing`(必填):祝福<br>• `views`(必填):瀏覽數,整數<br>• `removed`(必填):`0` 或 `1`<br>• `replyToCardId`(可選):回覆的原卡識別碼,`&isNull()` 表示沒有<br>• `createdAt`(必填):台灣時間 `YYYY-MM-DDTHH:MM:SS+08:00` | • 省略 `replyToCardId` 欄時寫入 NULL | ISA 資料準備。每一列直接寫進 `cards` 一筆,不經過 API、不做欄位檢查、不寫 `creation_logs`。② 寫入後依 `cardId` 讀回,每一欄等於表格的值 | 001-US1-BE-12、001-US1-BE-13、001-US1-BE-14、001-US1-BE-17、001-US1-BE-18、001-US1-BE-19、001-US1-BE-21、001-US1-BE-23、001-US1-BE-37、001-US1-BE-38、001-US1-BE-39、001-US1-BE-40、001-US2-BE-02、001-US2-BE-05、001-US2-BE-28、001-US3-BE-15、001-US3-BE-16、001-US3-BE-20、001-US3-BE-22、001-US3-BE-24、001-US3-BE-25、001-US3-BE-26、001-US3-BE-41、001-US3-BE-42、001-US3-BE-43 |
| `"{訪客}" 在台灣時間 "{時間}" 已經建了 {張數} 張卡` | • `訪客`:列舉(訪客)<br>• `時間`:字串,台灣時間 `YYYY-MM-DDTHH:MM:SS+08:00`<br>• `張數`:整數,1 以上 | 不支援 | 無 | 手寫。把時鐘設成這個時間;以這位訪客的 `CF-Connecting-IP` 呼叫建卡 API `張數` 次,本文依序是 `templateId` `three-yang`、`toName` `測試收件人<第幾張>`、`fromName` 訪客、`blessing` `新年快樂`、`turnstileToken` `XXXX.DUMMY.TOKEN.XXXX`;每一次都要回 201,否則前置失敗。不把時鐘改回來,由後面的 `現在時間為` 設定。② `creation_logs` 的總筆數恰好比呼叫前多了 `張數` 筆,新增的每一列 `created_at` 都等於這個時間、`source_hash` 都相同(同一個來源);不在測試裡重算雜湊 | 001-US1-BE-03、001-US1-BE-08、001-US1-BE-09 |

## When 句型

When 只負責做動作與記錄,不做判斷,同步的請求沒有回應才算步驟失敗;每一個請求與回應都由回應紀錄記下,交給 Then。

| 句型 | Gherkin 參數 | Data Table | 預設參數 | 測試撰寫語意 | 用到它的案例 |
|---|---|---|---|---|---|
| `(No Actor) 建立一張賀卡, call table:` | 無 | • `H:CF-Connecting-IP`(必填):訪客的來源位址<br>• `templateId`(必填):模板識別碼<br>• `toName`(必填):給誰<br>• `fromName`(必填):從誰<br>• `blessing`(必填):祝福<br>• `turnstileToken`(必填):一律 `XXXX.DUMMY.TOKEN.XXXX`<br>• `replyToCardId`(可選):回一張時原卡的識別碼 | 無 | ISA API 呼叫。以 summary「建立一張賀卡」找到 `createCard`,不帶 `Authorization`,把表格這一列組成請求送出(`H:` 進標頭,其餘進 JSON 本文),記下回應 | 001-US1-BE-01、001-US1-BE-03、001-US1-BE-04、001-US1-BE-06、001-US1-BE-07、001-US1-BE-08、001-US1-BE-09、001-US1-BE-10、001-US1-BE-11、001-US1-BE-27、001-US1-BE-29、001-US1-BE-30、001-US1-BE-31、001-US1-BE-32、001-US1-BE-33、001-US1-BE-34、001-US1-BE-35、001-US1-BE-36、001-US2-BE-02、001-US2-BE-05、001-US2-BE-28 |
| `(No Actor) 記一次瀏覽, call table:` | 無 | • `P:cardId`(必填):卡片識別碼 | 無 | ISA API 呼叫。以 summary「記一次瀏覽」找到 `recordCardView`,不帶 `Authorization`,送出 `POST /api/cards/{cardId}/views`,記下回應 | 001-US1-BE-17、001-US1-BE-18、001-US1-BE-19、001-US1-BE-21、001-US1-BE-23、001-US1-BE-37、001-US1-BE-38、001-US3-BE-20、001-US3-BE-22 |
| `(No Actor) 站長下架一張卡, call table:` | 無 | • `P:cardId`(必填):卡片識別碼 | 無 | ISA API 呼叫。以 summary「站長下架一張卡」找到 `takedownCard`,**不帶** `Authorization`,送出 `POST /api/admin/cards/{cardId}/takedown`,記下回應 | 001-US3-BE-24、001-US3-BE-25 |
| `(UID="$站長.token") 站長下架一張卡, call table:` | 無 | • `P:cardId`(必填):卡片識別碼 | 無 | ISA API 呼叫。取 SpecFormula 變數 `站長.token`(測試用 app 工廠在情境開始時亂數產生、同時設成 app 的 `ADMIN_TOKEN`),以 `Authorization: Bearer <站長.token>` 送出 `takedownCard`,記下回應。站長憑證的值不出現在 Feature File 與任何紀錄的輸出 | 001-US3-BE-26、001-US3-BE-43 |
| `(UID="$路人.token") 站長下架一張卡, call table:` | 無 | • `P:cardId`(必填):卡片識別碼 | 無 | ISA API 呼叫。取 SpecFormula 變數 `路人.token`(情境開始時亂數產生、和站長憑證不同),以 `Authorization: Bearer <路人.token>` 送出 `takedownCard`,記下回應 | 001-US3-BE-41、001-US3-BE-42 |
| `社群平台抓取卡片 "{卡片識別碼}" 的分享連結` | • `卡片識別碼`:字串,照原樣放進路徑 | 不支援 | • `User-Agent` 為 `facebookexternalhit/1.1;line-poker/1.0`<br>• 不跟隨轉址<br>• 不帶 `CF-Connecting-IP` | 手寫。經同一個 bridge 的 HTTP 傳輸層送出 `GET /c/{卡片識別碼}`,帶預設的 `User-Agent`,不執行任何 JS、不呼叫記瀏覽 API;記下回應(狀態碼、標頭、HTML 本文)作為這個動作的回應 | 001-US1-BE-12、001-US1-BE-13、001-US1-BE-14、001-US1-BE-39、001-US1-BE-40、001-US3-BE-15、001-US3-BE-16 |

## Then 句型

| 句型 | Gherkin 參數 | Data Table | 預設參數 | 測試撰寫語意 | 用到它的案例 |
|---|---|---|---|---|---|
| `建立一張賀卡(201)回應, with table:` | 無 | • `cardId`(可選):卡片識別碼<br>• `shareUrl`(可選):分享連結<br>• `H:Location`(可選):`Location` 標頭<br>• `replyToCardId`(可選):回覆的原卡識別碼 | 無 | ISA 回應驗證。取前一個 `建立一張賀卡` 的回應:① 狀態碼 201;表上每一欄的值相同或符合限制式 | 001-US1-BE-01、001-US1-BE-03、001-US1-BE-27、001-US1-BE-31、001-US1-BE-34、001-US2-BE-02、001-US2-BE-05、001-US2-BE-28 |
| `建立一張賀卡(400)回應, with table:` | 無 | • `code`(必填):錯誤碼<br>• `message`(必填):錯誤訊息原文<br>• `field`(可選):出錯的欄位 | 無 | ISA 回應驗證。① 狀態碼 400;`code`、`message`、`field` 與表格相同 | 001-US1-BE-07、001-US1-BE-30、001-US1-BE-32、001-US1-BE-35 |
| `建立一張賀卡(409)回應, with table:` | 無 | • `code`(必填):錯誤碼<br>• `message`(必填):錯誤訊息原文 | 無 | ISA 回應驗證。① 狀態碼 409;`code`、`message` 與表格相同 | 001-US1-BE-11 |
| `建立一張賀卡(429)回應, with table:` | 無 | • `code`(必填):錯誤碼<br>• `message`(必填):錯誤訊息原文 | 無 | ISA 回應驗證。① 狀態碼 429;`code`、`message` 與表格相同 | 001-US1-BE-09 |
| `記一次瀏覽(200)回應, with table:` | 無 | • `views`(必填):加完之後的瀏覽數,整數 | 無 | ISA 回應驗證。① 狀態碼 200;`views` 等於表格 | 001-US1-BE-17、001-US1-BE-18、001-US1-BE-19、001-US1-BE-37、001-US1-BE-38 |
| `記一次瀏覽(410)回應, with table:` | 無 | • `code`(必填):錯誤碼<br>• `message`(必填):錯誤訊息原文 | 無 | ISA 回應驗證。① 狀態碼 410;`code`、`message` 與表格相同 | 001-US3-BE-22、001-US1-BE-23 |
| `站長下架一張卡(200)回應, with table:` | 無 | • `cardId`(必填):卡片識別碼<br>• `status`(必填):卡片現在的狀態 | 無 | ISA 回應驗證。① 狀態碼 200;`cardId`、`status` 與表格相同 | 001-US3-BE-26 |
| `站長下架一張卡(401)回應, with table:` | 無 | • `code`(必填):錯誤碼<br>• `message`(必填):錯誤訊息原文 | 無 | ISA 回應驗證。① 狀態碼 401;`code`、`message` 與表格相同 | 001-US3-BE-25 |
| `站長下架一張卡(403)回應, with table:` | 無 | • `code`(必填):錯誤碼<br>• `message`(必填):錯誤訊息原文 | 無 | ISA 回應驗證。① 狀態碼 403;`code`、`message` 與表格相同(帶了站長憑證但不符) | 001-US3-BE-42 |
| `站長下架一張卡(404)回應, with table:` | 無 | • `code`(必填):錯誤碼<br>• `message`(必填):錯誤訊息原文 | 無 | ISA 回應驗證。① 狀態碼 404;`code`、`message` 與表格相同 | 001-US3-BE-43 |
| `應該存在一個賀卡, with table:` | 無 | • `cardId`(可選):卡片識別碼<br>• `templateId`(可選):模板識別碼<br>• `toName`(可選):給誰<br>• `fromName`(可選):從誰<br>• `blessing`(可選):祝福<br>• `views`(可選):瀏覽數,整數<br>• `removed`(可選):`0` 或 `1`<br>• `replyToCardId`(可選):回覆的原卡識別碼,`&isNull()` 表示沒有<br>• `createdAt`(可選):台灣時間 `YYYY-MM-DDTHH:MM:SS+08:00` | 無 | ISA 資料庫驗證。② `cards` 裡恰好有一筆列的每一欄都等於表格(或符合限制式);找不到或多於一筆即失敗 | 001-US1-BE-04、001-US1-BE-17、001-US1-BE-18、001-US1-BE-19、001-US1-BE-21、001-US1-BE-37、001-US1-BE-38、001-US1-BE-39、001-US2-BE-05、001-US2-BE-28、001-US3-BE-20、001-US3-BE-24、001-US3-BE-26、001-US3-BE-41 |
| `應該不存在一個賀卡, with table:` | 無 | • `cardId`(可選):卡片識別碼<br>• `templateId`(可選):模板識別碼<br>• `toName`(可選):給誰<br>• `fromName`(可選):從誰<br>• `blessing`(可選):祝福<br>• `views`(可選):瀏覽數,整數<br>• `removed`(可選):`0` 或 `1`<br>• `replyToCardId`(可選):回覆的原卡識別碼,`&isNull()` 表示沒有<br>• `createdAt`(可選):台灣時間 `YYYY-MM-DDTHH:MM:SS+08:00` | 無 | ISA 資料庫驗證。③ `cards` 裡沒有任何一筆列的每一欄都等於表格 | 001-US1-BE-06、001-US1-BE-08、001-US1-BE-10 |
| `卡片 "{卡片識別碼}" 的回卡數是 {張數}` | • `卡片識別碼`:字串<br>• `張數`:整數 | 不支援 | 無 | 手寫。② `SELECT COUNT(*) FROM cards WHERE reply_to_card_id = 卡片識別碼` 等於張數(`specs/truth/data/card.dbml` 的 `cards` Note 寫的回卡數算法) | 001-US2-BE-05、001-US2-BE-28 |
| `建卡紀錄仍是 {張數} 筆` | • `張數`:整數,0 以上 | 不支援 | 無 | 手寫。③ `creation_logs` 的總筆數等於張數:每個情境開始時資料表是空的(上一個情境結束時已清空),張數就是這個情境裡建卡成功的次數;被拒絕的建卡不寫紀錄(`specs/truth/data/card.dbml` 的 `creation_logs.created_at`「只有建卡成功才寫入」),所以多一筆就是被拒絕的請求也算進了速率限制 | 001-US1-BE-08、001-US1-BE-29、001-US1-BE-33、001-US1-BE-36 |
| `預覽標題是 "{標題}"` | • `標題`:字串 | 不支援 | 無 | 手寫。取前一個動作(`社群平台抓取卡片`)的回應:① 狀態碼 200;head 區裡恰好一個 `<meta property="og:title">`,解碼後的 `content` 完全等於標題;head 區裡恰好一個 `<title>`,文字也完全等於標題 | 001-US1-BE-12、001-US1-BE-40、001-US3-BE-15 |
| `預覽圖是模板 "{模板}" 的預覽圖` | • `模板`:列舉(模板) | 不支援 | 無 | 手寫。取前一個動作的回應:① 狀態碼 200;head 區裡恰好一個 `<meta property="og:image">`,`content` 等於 `PUBLIC_BASE_URL` 接上這個模板在 `templates.preview_image` 的路徑,而且以 `https://` 開頭 | 001-US1-BE-13 |
| `預覽連結是卡片 "{卡片識別碼}" 的分享連結` | • `卡片識別碼`:字串 | 不支援 | 無 | 手寫。取前一個動作的回應:① 狀態碼 200;head 區裡恰好一個 `<meta property="og:url">`,`content` 等於這張卡的分享連結 | 001-US1-BE-14 |
| `預覽資訊不含下列原卡文字:` | 無 | • `文字`(必填):每列一段原卡的文字 | 無 | 手寫。取前一個動作的回應:① 狀態碼 200;預覽資訊的每一個值(解碼後),以及解碼前的整段 head 區原文,都不含表格任何一列的文字 | 001-US3-BE-16 |
