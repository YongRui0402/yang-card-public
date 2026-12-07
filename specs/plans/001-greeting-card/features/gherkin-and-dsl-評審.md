# Gherkin 與 DSL 評審:specs/truth/features

- 日期:2026-12-07
- 範圍:specs/truth/features/backend/建卡.feature、specs/truth/features/backend/卡片預覽.feature、specs/truth/features/backend/瀏覽數.feature、specs/truth/features/backend/下架.feature、specs/truth/features/backend/dsl.md、specs/truth/features/frontend/做卡.feature、specs/truth/features/frontend/看卡.feature、specs/truth/features/frontend/回一張.feature、specs/truth/features/frontend/dsl.md
- 追溯來源:無(這個專案沒有測試計畫;旅程追溯對照 specs/plans/001-greeting-card/features/acceptance/greeting-card.feature 與 truth-changes.md)
- 專案憲法:無

## 判定

**✅ 可以開始寫 Step Definition**:第一輪必修 9 項、建議 12 項;第二輪試寫又判出必修 15 項。兩輪的必修都已經改進評審對象,目前沒有未修的必修。

- **G1(B1)**:使用者選了 (a)。新增 `constitution/dsl-refine/feature.md`〈後端端點的步驟可以直接寫 SpecFormula ISA 句型〉,依本 Skill〈憲法的條文照著判〉改照條文判:後端 ISA 步驟裡的技術字眼都在條文容許的範圍內,手寫句子與前端仍只用業務語言,所以不再是問題。
- **G2~G9**:已照「修法」欄改進兩份 dsl.md。
- **建議項**:G11~G21 已改。G17 在 BE-08 多加一句 `建卡紀錄仍是 5 筆`;G10 不改(選 (a) 之後,重抄的表正是那條 Rule 要驗的內容)。
- **第二輪的必修**(G22~G36,見〈第二輪試寫〉)也都改完了。

改完之後,`check_gherkin_dsl.py`、`check_dsl.py`、`check_field_inventory.py`、`check_truth_changes.py --require-ch-coverage` 與 `check_trace.py` 都通過。

沒有再跑第三輪試寫,原因是:第二輪判出的每一項,都只是 dsl.md 少寫一句定義,不是結構問題;剩下的不確定處留到 `/bdd` Red 寫實際的 Step Definition 時驗證。

## 腳本檢查

`check_gherkin_dsl.py` 共檢查步驟 298 句、句型 55 個。

| 標準 | 嚴重度 | 項數 |
|---|---|---|
| 解析 | 必修 | 0 |
| D1 | 必修 | 0 |
| D2 | 必修 | 0 |
| D3 | 必修 | 0 |
| D4 | 必修 | 0 |
| B3 | 建議 | 0 |
| B7 | 建議 | 0 |
| A7 | 建議 | 0 |

## 問題

| ID | 標準 | 嚴重度 | 位置 | 摘要 | 修法 |
|---|---|---|---|---|---|
| G1 | B1 | 必修 | specs/truth/features/backend/建卡.feature:17-22、30-33、41-44、53、68-71、84、96-99、109、122-125、134、146-149;瀏覽數.feature:19-22、51、75-79;下架.feature:20、31-35、42-45 | 後端的 When 與回應的 Then 是 SpecFormula 的 ISA 句子,步驟裡出現 `(No Actor)`、`(201)回應`、`H:CF-Connecting-IP`、`cardId`、`code`、`RATE_LIMITED_PER_MINUTE`、`&matches(^…{22}$)`,共 51 處。PM 讀不出這些步驟在驗什麼,也沒辦法判斷驗得對不對 | 二選一:(a) 用 `/constitution` 為 `dsl-refine/feature` 寫一條取代 B1 的條文,只容許後端端點用 ISA 句型,並指定技術字眼的範圍(狀態碼、契約欄位名、錯誤碼、`H:` 標頭、限制式)。Feature File 不改,評審改照條文判。(b) 把後端改寫成業務句子,例如 `"小明" 用模板 "羊咩咩拜年" 做一張卡`、`前一個動作被拒絕,原因是 "…"`,由手寫的 Step Definition 去呼叫 SpecFormula 的 API 呼叫與資料庫驗證;ISA「不寫 Step Definition」的好處就沒了 |
| G2 | C2 | 必修 | specs/truth/features/backend/dsl.md:132 `"{訪客}" 在台灣時間 "{時間}" 已經建了 {張數} 張卡`、dsl.md:117 列舉「訪客」 | ② 要用測試自己算出的 HMAC-SHA256 找出這位訪客的 `source_hash`,但沒寫 key 與位址怎麼編碼。產品用另一種編碼(例如 key 先做 base64 解碼)時,照規格正確的系統在 BE-03(建卡.feature:39)、BE-08、BE-09 的前置就會失敗 | 改成「`creation_logs` 的總筆數恰好多了 `張數` 筆,新增的列 `created_at` 都等於這個時間」,不在測試裡重算雜湊。這樣測試也不必拿到 `SOURCE_HASH_KEY`。列舉「訪客」那一欄改成「`source_hash` 是 64 個小寫十六進位字元,不等於原始位址」 |
| G3 | C9(試寫) | 必修 | specs/truth/features/frontend/dsl.md:73 測試接縫「測試伺服器」 | 要從標準輸出解析 Uvicorn 的 port,但 Uvicorn 的啟動訊息寫在 stderr。照字面做會等不到 port,所有前端 Example(FE-01~29)在正確的系統上都失敗。「就緒」的條件也沒有定義 | 改成「測試行程先向作業系統要一個空的 port,以 `--port <N>` 啟動;就緒條件是 10 秒內 `GET /__test__/clock` 回 200,逾時就讓情境失敗」 |
| G4 | C2 | 必修 | specs/truth/features/frontend/dsl.md 測試接縫的時鐘端點、`現在是台灣時間 "{時間}"` | ② 要「`GET /__test__/clock` 讀回相同」,但沒寫回應格式,也沒說比字串還是比時間點。伺服器回 UTC 或帶毫秒時,照字串比對,正確的系統在每個 Example 的 Given 都會前置失敗 | 定義 `GET /__test__/clock` 回 `{"now": "YYYY-MM-DDTHH:MM:SS+08:00"}`,比對時把兩邊都解析成時間點再比相等。同一句寫進 `specs/plans/001-greeting-card/features/系統分析假設.md` 的「測試用時鐘端點」 |
| G5 | C9(試寫) | 必修 | specs/truth/features/frontend/dsl.md 測試接縫「Turnstile 假元件」,以及 `用模板…做一張卡:`、`選模板…送出` 的「等假 Turnstile 給出 token」 | 原型註明是 interaction-only、元件放在 `#turnstile`,但沒寫頁面怎麼載入 Turnstile(隱式的 `.cf-turnstile`、`turnstile.render(...)` 加 callback,或 `?onload=`)。假的 `api.js` 只模擬其中一種時,實作選了另一種的正確系統,在 FE-01~08、FE-27~28 拿不到 token,全部失敗。「給出 token」也沒有可以觀察的狀態 | 寫明頁面固定用 `api.js?render=explicit` 加上 `turnstile.render('#turnstile', {callback, 'error-callback'})`,假元件只模擬 `render`、`reset`、`getResponse`。「給出 token」定義成表單裡的 `input[name="cf-turnstile-response"]` 有值(或另定一個 `data-human-check="ok"` 之類的屬性),並把它加進介面來源表 |
| G6 | C7 | 必修 | specs/truth/features/frontend/dsl.md `"{卡片名稱}" 的卡瀏覽數仍是 {次數},這次打開沒有記瀏覽` | 句型要「沒出現判定時間 1000 毫秒」,③ 卻只看「前一個動作期間」的請求,兩者的時間窗互相矛盾。照字面只看到動作結束時,錯誤的系統在畫面顯示之後才晚送記瀏覽請求,FE-25、FE-26 仍會通過 | 寫明 ③ 的範圍是「從前一個動作開始,到這個 Then 的 1000 毫秒等完為止」,在共用定義裡加一條「確認沒有的時間窗」,其他「確認沒有」的 Then 共用 |
| G7 | C2 | 必修 | specs/truth/features/frontend/dsl.md:166 `"{訪客}" 看到 "{欄位}" 欄被標出有錯` | 「另外兩欄為 `false`」沒寫是哪兩欄,也沒寫屬性不存在算不算。照 ARIA,沒有這個屬性就等於 false;要求屬性值字面上是 `"false"` 的寫法,會讓正確的系統在 FE-05 失敗 | 改成「`#toName`、`#fromName` 的 `aria-invalid` 不是 `true`(沒有這個屬性也算)」,以列舉值寫出另外兩欄 |
| G8 | C2 | 必修 | specs/truth/features/frontend/dsl.md 介面來源「建卡成功」與 `"{訪客}" 看到 "{卡片名稱}" 這張卡的分享連結` | 沒寫 `#share-url` 是什麼元素。原型是 `<input readonly>`,用文字內容比對時讀到的是空字串,正確的系統在 FE-01~03 會失敗 | 介面來源寫明「`#share-url` 是 `<input readonly>`,比對它的 `value`」 |
| G9 | C4 | 必修 | specs/truth/features/frontend/dsl.md `"{訪客}" 已拆開 "{卡片名稱}" 的紅包`、`"{訪客}" 已從 "{卡片名稱}" 的卡按了 "回一張"`(含「已打開」的內容) | Given 的 ① 沒有寫等待上限,也沒說要不要等到畫面出現;「做卡頁載入」也沒有對應的元素。不等就斷言時,動畫還沒跑完的正確系統在 FE-14~16、FE-25~29 會前置失敗,而且時好時壞 | 在預設參數補「等待畫面上限 5000 毫秒」,語意寫明 Given 的 ① 同樣是「等到出現」,上限到了仍沒出現就前置失敗。「做卡頁載入」定義成 `#maker` 看得見 |
| G10 | B4 | 建議 | specs/truth/features/backend/建卡.feature 的 Rule「建卡成功時,必須存下送出的模板與文字」 | When 的 call table 已經列出 `templateId`、`toName`、`fromName`、`blessing`,`應該存在一個賀卡` 又抄一次 | 這條 Rule 驗的正是「存下的等於送出的」,重抄有它的道理;若選 G1(b),可以改成 `存下的卡和送出的內容相同`,不必再抄一張表 |
| G11 | C9 | 建議 | specs/truth/features/backend/dsl.md 測試接縫 | 手寫的步驟從哪裡拿到 SpecFormula 管的資料庫、HTTP client、時鐘、設定與例外清單,沒有寫;情境結束檢查要在 SpecFormula 清掉暫存 SQLite 之前跑,也沒有寫;「前置失敗」用什麼機制回報,同樣沒有寫 | 補一列「bridge 提供給手寫步驟的資源」(可以沿用試寫的 `context.sf.db/http/clock/config/response_log/app_errors`,標「要新增」);寫明 E1~E3 掛在 `after_scenario`,而且在 SpecFormula 清理之前執行;前置失敗以「前置狀態建立失敗:」開頭 |
| G12 | C2 | 建議 | specs/truth/features/backend/dsl.md:129、131、158、159、162 | 時間欄只寫「台灣時間 ISO 8601」;模板名稱在哪一欄、`preview_image` 長什麼樣子,也都沒寫。這些 `card.dbml` 都定了(`created_at` 是 `YYYY-MM-DDTHH:MM:SS+08:00` 的文字、`templates.name`、`templates.festival_id`、`preview_image` 以 `/static/` 開頭),但 dsl.md 沒有指過去 | 在共用定義加一條「資料欄位的格式以 `specs/truth/data/card.dbml` 為準」,並寫明時間欄照字面比對 `YYYY-MM-DDTHH:MM:SS+08:00` |
| G13 | C4 | 建議 | specs/truth/features/backend/dsl.md `準備一個賀卡, with table:`、`社群平台抓取卡片 … 的分享連結`、`預覽標題是` | 省略 `replyToCardId` 時寫入什麼值;爬蟲要不要跟隨轉址、要不要帶 `CF-Connecting-IP`;`<title>` 可以有幾個。這三點都沒寫 | 預設參數補上「省略時是 NULL」「不跟隨轉址、不帶 CF-Connecting-IP」;語意補上「`<title>` 恰好一個」 |
| G14 | C5 | 建議 | specs/truth/features/backend/dsl.md:79 回應紀錄 | 沒寫紀錄怎麼分辨是 Given 還是 When 發出的,也沒寫 `Authorization` 怎麼存。紀錄如果存了站長憑證原值,情境失敗時就可能把它印出來 | 每筆紀錄加上「發出它的步驟關鍵字」;寫明 `Authorization` 只存 `sha256` 的前 8 碼,不存原值(資安) |
| G15 | C8 | 建議 | specs/truth/features/backend/dsl.md:164 `預覽資訊不含下列原卡文字:` | 「也不含它們 HTML 跳脫後的寫法」:預覽資訊的定義是解碼後的值,跳脫寫法本身也有無限多種 | 改成「解碼前的原始 `<head>` 與解碼後的每一個值,都不含表格的文字」;中文文字跳脫後不變,不必列舉各種跳脫寫法 |
| G16 | C5 | 建議 | specs/truth/features/backend/dsl.md:107 E1;ISA 的回應與資料庫驗證 | E1 沒寫 `x-messages` 的結構,也沒寫「值相同」的期望值從哪裡取;ISA 表格的字串怎麼跟整數欄位、JSON 數字比對,同樣沒寫 | 寫明「期望值取標頭 schema 的單值 `enum`」「`x-messages` 是 code 對應原文的對照表」;另寫一句「ISA 依 OpenAPI 與 DDL 的型別先轉型再比對(SpecFormula 的行為)」 |
| G17 | C6 | 建議 | specs/truth/features/backend/建卡.feature BE-08 的 `應該不存在一個賀卡` | ③ 只確認 `cards` 沒有多出第 6 張。被擋下的請求如果仍寫進 `creation_logs`(`card.dbml` 規定只有建卡成功才寫入),沒有任何檢查抓得到 | 在 `應該不存在一個賀卡` 的語意(或另一個手寫的 Then)補上「`creation_logs` 的筆數和動作前相同」 |
| G18 | C2 | 建議 | specs/truth/features/frontend/dsl.md 測試接縫「直接讀寫資料庫」「測試伺服器」,以及 `有一張用模板 "{模板}" 做的卡:` | 前端 dsl.md 一樣沒有指到 `card.dbml`(時間格式、`blessing` 欄名、`templates.name`、卡片怎麼關聯到節日);`DATABASE_URL` 的格式與誰跑 migration,也沒寫 | 加一條同 G12 的共用定義;寫明 `DATABASE_URL=sqlite:///<絕對路徑>`,由 `create_test_app` 啟動時跑 migration |
| G19 | C9 | 建議 | specs/truth/features/frontend/dsl.md:77 請求紀錄、:93 動作紀錄、:94 等不到 | 請求紀錄沒說包不包含回應的 JSON,但多個 Then 的 ③ 要讀 `message`、`field`、`views`、`cardId`;動作紀錄沒有「動作開始前的 `cards` 筆數」;「讀這筆動作紀錄的 Then」範圍也不明 | 請求紀錄寫明存回應的 JSON;動作紀錄加上 `cards` 筆數;「等不到」改成「接在這個 When 之後的每一個 Then」 |
| G20 | C5 | 建議 | specs/truth/features/frontend/dsl.md `看到這張卡的瀏覽數是`、`拆開紅包`、`打開…的卡`,以及「目前的頁面、卡片頁、做卡頁」 | 這幾點都沒有定義:「這張卡」是哪一張、一位訪客開了好幾頁時哪一頁才是「目前」、`views-offline` 與「找不到」的選擇器。現有 Example 的每位訪客在 Then 時都只有一頁要看,所以不影響結果 | 共用定義加「目前的頁面 = 這位訪客最後開的那一頁(頁內導覽仍算同一頁)」「這張卡 = 目前的頁面網址 `/c/<識別碼>` 的那張」;介面來源補上 `views-offline` 與 `[data-state="not-found"]` |
| G21 | C9 | 建議 | specs/truth/features/frontend/dsl.md 情境結束檢查 E1~E4 與測試接縫 | 以下幾點都沒寫:E1 會不會把 4xx 資源的「Failed to load resource」算成錯誤(契約定已移除、已過期頁回 200,現有 Example 不受影響);E3 在頁內導覽後怎麼保住紀錄;E2 遇到 `data:`/`blob:` 怎麼辦;E4 檢查哪些頁;檢查掛在哪個 hook;瀏覽器開幾次;設定時鐘與下架用哪個 client、站長憑證從哪裡取 | 寫明:E1 收 `pageerror` 與頁面腳本的 `console.error`;E3 以 `expose_binding` 即時回報;E2 略過非 http(s);E4 檢查還開著的頁;檢查放在 `after_scenario`,回收放在 finally;每個 Behave 行程只開一個 Chromium;用 Playwright `APIRequestContext` 呼叫,憑證取自啟動子行程時的環境變數,不印出 |

## 既有違反

| 條文或標準 | 檔案 | 位置 |
|---|---|---|
| 無 | — | — |

這次評審的 9 份檔,全都在 truth-changes.md 登記為 dsl-refine 的 ADD,所以沒有既有違反。

## 落地試寫

- 試寫的句型:
  - 後端:
    - 節日 "{節日}" 的卡片失效時間是台灣時間 "{失效時間}",模板有:
    - 現在時間為 "{時間}"
    - 準備一個賀卡, with table:
    - "{訪客}" 在台灣時間 "{時間}" 已經建了 {張數} 張卡
    - (No Actor) 建立一張賀卡, call table:
    - (No Actor) 記一次瀏覽, call table:
    - (No Actor) 站長下架一張卡, call table:
    - (UID="$站長.token") 站長下架一張卡, call table:
    - 社群平台抓取卡片 "{卡片識別碼}" 的分享連結
    - 建立一張賀卡(201/400/409/429)回應, with table:
    - 記一次瀏覽(200/410)回應, with table:
    - 站長下架一張卡(200/401)回應, with table:
    - 應該存在一個賀卡, with table:
    - 應該不存在一個賀卡, with table:
    - 卡片 "{卡片識別碼}" 的回卡數是 {張數}
    - 預覽標題是 "{標題}"
    - 預覽圖是模板 "{模板}" 的預覽圖
    - 預覽連結是卡片 "{卡片識別碼}" 的分享連結
    - 預覽資訊不含下列原卡文字:
    - 情境結束檢查 E1~E3
  - 前端:
    - 節日 "{節日}" 的卡片失效時間是台灣時間 "{失效時間}",模板有:
    - 現在是台灣時間 "{時間}"
    - 有一張用模板 "{模板}" 做的卡:
    - "{訪客}" 已拆開 "{卡片名稱}" 的紅包
    - "{訪客}" 已從 "{卡片名稱}" 的卡按了 "回一張"
    - "{訪客}" 在過去 1 分鐘內已經做了 {張數} 張卡
    - "{卡片名稱}" 的卡已經 "{變成}"
    - "{訪客}" 用模板 "{模板}" 做一張卡:
    - "{訪客}" 拆開紅包
    - "{訪客}" 打開 "{卡片名稱}" 的卡
    - "{訪客}" 看到 "{卡片名稱}" 這張卡的分享連結
    - "{訪客}" 沒有看到分享連結
    - "{訪客}" 看到原因 "{原因}"
    - "{訪客}" 看到 "{欄位}" 欄被標出有錯
    - "{訪客}" 看到模板 "{模板}" 的卡,寫著:
    - "{訪客}" 看到這張卡的瀏覽數是 {次數}
    - "{訪客}" 沒有看到下列卡片文字:
    - "{卡片名稱}" 的卡瀏覽數仍是 {次數},這次打開沒有記瀏覽
    - "{訪客}" 送出的卡標明回覆 "{卡片名稱}" 的卡
    - 測試伺服器的啟動與回收、情境結束檢查 E1~E4
- 整段試寫的 Example:
  - specs/truth/features/backend/建卡.feature「阿嬤從回一張回卡給小明」
  - specs/truth/features/backend/建卡.feature「阿明一分鐘內做第 6 張」
  - specs/truth/features/frontend/看卡.feature Rule「已被移除或已過期的卡,打開時必須不記瀏覽」的 Scenario Outline(兩個 Examples 區塊)
  - specs/truth/features/frontend/回一張.feature Rule「從「回一張」送出的卡,必須標明它回覆的原卡」(含 Background)

| # | 句型 | 被迫的假設 | 會受影響的 Example | 判成的問題 |
|---|---|---|---|---|
| B1 | 所有後端手寫句型、E1~E3 | SpecFormula 在 `context.sf` 提供 db、http、clock、config、response_log、app_errors | 無 | G11 建議 |
| B2 | `現在時間為`、`已經建了` | 用 `sf.clock.set_mock_time` 與 `now()` 讀回,ISA 與手寫共用同一個時鐘 | 無 | G11 建議 |
| B3 | 時間欄 `createdAt`、`expires_at` | 存成 ISO 文字,比對時換成時間點 | 無(`card.dbml` 已定格式,正確的系統兩種比法都通過) | G12 建議 |
| B4 | `節日…模板有:` | 模板名稱是 `templates.name`,關聯欄是 `templates.festival_id` | 無(`card.dbml` 已定) | G12 建議 |
| B5 | `準備一個賀卡` | 省略 `replyToCardId` 時寫入 NULL | 無 | G13 建議 |
| B6 | `已經建了 {張數} 張卡` | HMAC 的 key 與位址以 UTF-8 編碼,輸出小寫 hex | BE-03、BE-08、BE-09:產品用另一種 key 編碼時,正確的系統前置失敗 | G2 必修 |
| B7 | 手寫的 Then、E1、E3 | 回應紀錄帶步驟關鍵字,Then 取最後一筆 When 的紀錄 | 無 | G14 建議 |
| B8 | `社群平台抓取…` | 不跟隨轉址、不帶 CF-Connecting-IP | 無 | G13 建議 |
| B9 | `預覽圖是模板…` | `preview_image` 以 `/` 開頭,直接接在 `PUBLIC_BASE_URL` 後面 | 無(`card.dbml` 已定以 `/static/` 開頭) | G12 建議 |
| B10 | `預覽資訊不含…` | 跳脫寫法包含 `html.escape` 與十進位、十六進位字元參照,拿去比對未解碼的原文 | 無 | G15 建議 |
| B11 | `預覽標題是` | `<title>` 恰好一個 | 無 | G13 建議 |
| B12 | E1、ISA 的錯誤回應 | `x-messages` 是 code 對應原文;期望值取單值 `enum`;錯誤本文是扁平結構 | 無(契約已定) | G16 建議 |
| B13 | E1~E3 | 掛在 `after_scenario`,在 SpecFormula 清理之前執行 | 無 | G11 建議 |
| B14 | 所有 Given | 前置失敗用 `PreconditionFailed` 回報 | 無 | G11 建議 |
| B15 | `(UID="$站長.token") 站長下架一張卡` | isa.yml 把 UID 帶成 Bearer;紀錄遮蔽 Authorization | 無 | G14 建議 |
| B16 | ISA 的表格比對 | 依欄位型別先轉型再比對 | 無(由 SpecFormula 決定,不是試寫者的選擇) | G16 建議 |
| F1 | 設定時鐘的句型 | `GET /__test__/clock` 回 `{"now": ISO}`,比時間點 | 所有前端 Example:伺服器回 UTC 時,照字串比對的寫法會前置失敗 | G4 必修 |
| F2 | 時間欄 | ISO 文字 `+08:00`,比時間點 | 無(`card.dbml` 已定) | G18 建議 |
| F3 | `節日…`、`已經 "過了節日的卡片失效時間"` | `templates.name`,經 `template_id` 關聯到 `festival_id` | 無(`card.dbml` 已定) | G18 建議 |
| F4 | `有一張用模板…做的卡:` | 祝福欄是 `blessing`,沒有其他必填欄 | 無(`card.dbml` 已定) | G18 建議 |
| F5 | 測試伺服器 | `sqlite:///` 絕對路徑,由 app 工廠跑 migration | 無 | G18 建議 |
| F6 | 測試伺服器 | 把 stderr 併進 stdout 再解析 port | FE-01~29:照字面只讀 stdout 等不到 port | G3 必修 |
| F7 | 做卡的兩個 When | 假 `api.js` 同時支援多種整合方式,另設 `__fakeTurnstileIssued` 當等待條件 | FE-01~08、FE-27~28:只模擬一種整合方式時,實作選了另一種的系統拿不到 token | G5 必修 |
| F8 | `拆開紅包` | `views-offline` 的選擇器 | 無(沒有 Example 走到離線) | G20 建議 |
| F9 | `打開…的卡` | 「找不到」是 `[data-state="not-found"]` | 無(沒有 Example 打開不存在的卡) | G20 建議 |
| F10 | 請求紀錄 | 同時存回應的 JSON | 無(要做 ③ 只有這一種讀法) | G19 建議 |
| F11 | `沒有看到分享連結` | 動作紀錄多記 `cards_before` | 無 | G19 建議 |
| F12 | 接在 When 後面的 Then | 每個 Then 都先檢查「等不到」 | 無(只做 ① 的 Then 在等不到時本來就會失敗) | G19 建議 |
| F13 | `看到這張卡的瀏覽數是` | 從網址 `/c/<id>` 取出卡片識別碼 | 無 | G20 建議 |
| F14 | `瀏覽數仍是…,這次打開沒有記瀏覽` | ③ 的時間窗算到 1000 毫秒等完為止 | FE-25、FE-26:系統晚送記瀏覽請求時,照字面只看到動作結束的寫法會漏掉 | G6 必修 |
| F15 | `欄被標出有錯` | 另外兩欄沒有 `aria-invalid` 也算 false | FE-05:要求字面上是 `"false"` 時,正確的系統失敗 | G7 必修 |
| F16 | `看到…這張卡的分享連結` | `#share-url` 比對 input 的 value | FE-01~03:比對文字內容時,正確的系統失敗 | G8 必修 |
| F17 | 「目前的頁面」 | 這位訪客最後開的那一頁 | 無(現有 Example 在 Then 時只有一頁要看) | G20 建議 |
| F18 | `已拆開`、`已從…按了 "回一張"` | Given 的 ① 等 5000 毫秒;做卡頁載入 = `#maker` 看得見 | FE-14~16、FE-25~29:不等就斷言時,正確的系統會前置失敗 | G9 必修 |
| F19 | E3 | 用 `expose_binding` 即時回報 | 無(只影響這些 Example 沒有要抓的錯) | G21 建議 |
| F20 | `已經 "被站長下架"`、時鐘端點 | 用 `APIRequestContext`,不帶訪客 IP,憑證取自子行程的環境變數 | 無 | G21 建議 |
| F21 | E1~E4 | 掛在 `after_scenario`,失敗時 raise,回收放在 finally | 無 | G21 建議 |
| F22 | E1 | 主控台的「Failed to load resource」一律計入 | 無(契約定已移除、已過期頁回 200) | G21 建議 |
| F23 | E2、E4 | E2 略過非 http(s);E4 只檢查還開著的頁 | 無 | G21 建議 |
| F24 | 測試接縫 | 每個行程只開一個 Chromium | 無 | G21 建議 |

## 沒有發現問題的標準

A1、A2、A3、A4、A5、A6、B2、B3、B5、B6、B7、A7、C1、C3、C7(G6 以外)、C8(G15 以外)、D1、D2、D3、D4

## 第二輪試寫(2026-12-07,改完第一輪之後)

兩支新的、不帶脈絡的 subagent 依改過的 dsl.md 重新試寫全部句型。這一輪允許讀 dsl.md 指名「以它為準」的 `card.dbml` 與 `card.openapi.yaml`。判成必修的假設都已改進 dsl.md。

| ID | 標準 | 嚴重度 | 位置 | 被迫的假設與受影響的 Example | 已改成 |
|---|---|---|---|---|---|
| G22 | C5 | 必修 | backend/dsl.md E1 | `FESTIVAL_ENDED` 的原文是樣板「<節日名稱>賀卡活動已結束(例如…)」,照字面比對時 BE-10、BE-11 會在正確系統上失敗 | 去掉「(例如…)」,把 `<節日名稱>` 換成目前節日的 `name` |
| G23 | C5 | 必修 | backend/dsl.md E1 | 寫的 `x-messages` 位置和契約不同,找不到對照表時,所有錯誤回應的 Example 都失敗 | 改成 `components.schemas.Error.properties.code.x-messages` |
| G24 | C5 | 必修 | backend/dsl.md E1 | 契約沒有 `required` 標頭;如果讀成「每個回應都要有 Cache-Control」,4xx 的 Example 都失敗 | 改成「該狀態碼宣告的標頭裡,schema 是單值 enum 的才驗」 |
| G25 | C4 | 必修 | backend/dsl.md `現在時間為`、`context.sf.clock` | 時鐘如果會走,5 次建卡跨過整秒時 BE-03、08、09 偶發前置失敗 | 時鐘凍結,只在設定時改變 |
| G26 | C2 | 必修 | backend/dsl.md 預覽句型 | 「HTML 裡恰好一個 `<title>`」:body 裡的 SVG `<title>` 會讓 BE-12、15 失敗 | 改成 head 區(到第一個 `<body` 之前)裡恰好一個 |
| G27 | C2 | 必修 | backend/dsl.md `預覽資訊不含…` | 省略 `<head>` 標籤的正確系統在 BE-16 失敗 | 用同一個 head 區定義,不要求寫出 `<head>` |
| G28 | C9 | 必修 | frontend/dsl.md 測試伺服器 | 指令寫 `--port 0`,同一格又說用 N,全部 Example 都受影響 | 指令改成 `--port <N>` |
| G29 | C2 | 必修 | frontend/dsl.md 共用定義 | 「文字完全相同」用不用去頭尾空白;Jinja 的換行會讓 FE-02、11~16、25~29 失敗 | 新增「文字完全相同 = textContent 去頭尾空白後相等」 |
| G30 | C2 | 必修 | frontend/dsl.md 介面來源、做卡的 When | 選模板要點 `<label>` 還是 check radio;radio 視覺隱藏時 FE-01~08、28 失敗 | 寫明 `label.tpl-option` 裡的 radio 是視覺隱藏的,點文字等於模板名稱的 label |
| G31 | C2 | 必修 | frontend/dsl.md 介面來源 `#reply` | 回一張是同一頁導覽還是開新分頁(FE-02、27、28);是 `a` 還是 `button`(FE-29) | `a#reply[href="/?replyTo=…"]`,在同一頁導覽 |
| G32 | C2 | 必修 | frontend/dsl.md 共用定義 | 「有一個看得見的 h1/連結」是至少一個還是恰好一個(FE-09、17~20) | 新增「看得見的一個 = 看得見的恰好一個,隱藏的狀態不算」 |
| G33 | C2 | 必修 | frontend/dsl.md `卡片下方寫著` | `.safety-notice` 可能有多個(FE-12、13);句型沒有訪客參數 | 寫明取前一個動作的訪客,看得見的恰好一個 |
| G34 | C5 | 必修 | frontend/dsl.md E1 | 「契約宣告的狀態碼」只豁免 404 的話,Chromium 對 400、429 印出的訊息會讓 FE-04~08 失敗 | 用 `location.url` 對回請求,只要是該操作宣告過的任一狀態碼就不算 |
| G35 | C5 | 必修 | frontend/dsl.md E4 | 做卡頁也有 `#card`(卡面預覽),FE-01~10、27、28 會被檢查 | 只檢查 `/c/<id>` 的頁,而且只在 `#card` 裡檢查 |
| G36 | C9 | 必修 | frontend/dsl.md Turnstile 假元件 | `render` 只收元素時,傳字串的正確實作在 FE-01~08、28 失敗 | `render` 接受選擇器或元素;其他函式接受 widgetId 或不帶參數 |

以下判成建議,也一併改了:

- When 的每一段等待各自有上限,逾時一律記成等不到。
- 正向 Then 的 ①②③ 一起輪詢,③ 的時間窗算到檢查的當下。
- 動作紀錄記下卡片名稱。
- E1~E3 先把情境標成失敗,再丟例外。
- JSON Schema 2020-12。
- 時鐘的型別。

其餘換一種寫法結果也不變的假設不另外列,例如 HMAC 計數、`測試收件人` 的編號、子行程的工作目錄。
