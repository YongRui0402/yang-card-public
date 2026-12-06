# Tasks: 羊年賀卡

**Input**: `specs/plans/001-greeting-card/` 的設計文件(這次的 Plan),與 `specs/truth/` 裡 `truth-changes.md` 登記的檔

**Prerequisites**: plan.md、spec.md、research.md、truth-changes.md、`features/acceptance/` 的總驗收、`specs/truth/techstack.md`、清單登記的 Feature Files 與各端點的 dsl.md、specs/truth/contracts/card.openapi.yaml、specs/truth/contracts/turnstile.openapi.yaml、specs/truth/data/card.dbml、specs/truth/design/backend.md、ui/index.html、ui/card.html、deploy/compose.yaml

**Tests**: 以 Feature File 為單位。`truth-changes.md` 登記的每個 Feature File(在 `specs/truth/features/<端點>/`)與這次 Plan 的每個總驗收檔(`features/acceptance/`)自成一個 phase,固定三個任務:🔴 Red、🟢 Green、🔵 Refactor;這次範圍的 Scenario 一個一個走,交給 `/bdd`。這次的 7 個 Feature File 都是整個檔新增,範圍是整個檔;清單沒有 DELETE,不排 🗑。

**Organization**: Setup 之後,這次範圍的每個 Feature File 一個 phase。同一個 Endpoint 裡的先後:〈端點〉的依賴矩陣那一列沒有任何「依賴」的檔排最前;有依賴的,照它依賴的 Feature File 在各自車道裡最晚排第幾個,越早湊齊的排越前;湊齊的時間相同時,再照使用者故事的優先順序。phase 編號只代表位置:同一個 Endpoint 的編號先後就是執行順序,不同 Endpoint 之間的編號先後不代表誰先做,執行順序看依賴矩陣。`features/acceptance/` 的檔排在所有端點檔之後;橫跨幾個故事的檔,Story 欄寫出全部故事。所有 Feature File 之後是 NFR 重構 phase,最後是只放 📏 量測的全域測試區。

## Format

- **phase 標題**:Feature File 的路徑:端點的檔照 `truth-changes.md`「Truth 檔」欄寫成 `features/<端點>/<檔名>.feature`(檔在 `specs/truth/` 底下),總驗收寫成 `features/acceptance/<檔名>.feature`(檔在這個 Plan 底下);底下寫這個 phase 共用的資訊,三個任務不再重複:
  - **Endpoint**:這個檔屬於哪個端點(〈端點〉表的第一欄);`features/acceptance/` 的檔寫「跨端點」
  - **範圍**:照抄 `truth-changes.md` 在這個檔的每一列,寫成「動作 元素」,多列用;分隔;整個檔新增的寫 `ADD (整個檔)`;總驗收的 phase 不寫
  - **Story**:這個檔的案例所屬的使用者故事與優先順序,橫跨幾個故事寫 `US1、US2`
  - **Runner**:只執行這個檔(整個檔)的指令,照〈端點〉表「資料夾 Runner」那一欄的寫法換成這個檔的路徑;整個檔被刪掉的 phase 不寫
  - ⚙:這個檔要做出來或測到的介面元素,至少照 dsl.md「介面來源」表正式欄的規格錨點寫;Truth 的檔寫成從專案根目錄起的路徑(`specs/truth/contracts/…`、`specs/truth/data/…`),這次 Plan 的原型寫成相對於 Plan 的路徑(`ui/…`);`truth-changes.md` 在契約與資料檔登記的每一列,都要出現在某個 phase 的 ⚙;沒有規格檔的端點(plan.md〈分析波段〉這個端點的每一步都是「無合適的 planner」,acceptance 則是每個端點都是)只寫一行 `⚙ 無(<理由>)`
  - 📎:要對照的依據,取自 Feature File 帶這次 plan 編號的 tag(`@<plan 編號>-FR-`、`-NFR-`、`-SC-`,寫的時候去掉前綴)、`truth-changes.md` 在這個檔每一列依據的 CH,以及 `research.md` § R、`plan.md` § Q;清單改到這個端點 dsl.md 的既有定義時,寫 `specs/truth/features/<端點>/dsl.md` § 清單的元素;Endpoint 在 plan.md 有設計文件(〈分析波段〉design-plan 那一步在 Documentation 樹的產出)時,有 🔴🟢🔵 的 phase 再寫 `specs/truth/design/<端點短名>.md` § 這個檔走到的流程與模組(`流程 流N`、`模組 模N`),這個檔不走設計裡任何流程時改在 phase 層寫一行 `- **設計**:無(<理由>)`
- **此刻應綠範圍**:〈端點〉表這個 Endpoint 的「回歸」,扣掉這次同一個 Endpoint 還有任務沒勾的其他 phase 的 Feature File(Truth 在規劃時就改好了,那些檔這次的 Example 要等它的 phase 做完才會綠),加上這個 phase 的 Feature File;清單由 `/implement` 依勾選狀態算出
- **Feature File phase 的完成條件**:🟢 做完時 Runner 全綠(整個檔,既有的 Scenario 不能被改壞),〈影響〉表去處是這個 phase、類別是「跟著改實作」(含相容擴充)的被波及檔也全綠;🔵 與 🗑 的每一步與結束時,此刻應綠範圍全綠。和這不一樣的 phase 才另寫 Checkpoint
- **任務**:`[ID] [步驟] Description`,編號從 T001 起連號
  - 🔴 `/bdd Red`:寫出 Step Definition 檔,以及這個 phase 是同一條車道第一個用到的新句型(`new_sentences`)原文;對這次範圍裡每個還沒做的 Scenario 依序呼叫 `/bdd Red`,直到每個 Scenario 都有紅燈證據(Scenario 的 Given 要靠同一個檔前面的 Scenario 🟢 之後才成立時,`/implement` 會把 🔴 與 🟢 交錯著做,兩個任務照樣各勾各的);既有的檔寫出這次範圍的 `@案例ID`,dsl.md 改到既有定義時寫出要跟著改的既有 Step Definition 檔;已經被既有程式或同一個 Endpoint 前面的 phase 做到的 Scenario,列出 `@案例ID` 與做到它的位置(任務編號,或不加反引號的檔名與函式),寫成對照組;反引號包起來的程式與 Step Definition 路徑只寫這個 phase 要改的檔,沿用前面任務寫好的寫 `沿用 T<編號>`,不寫路徑;反引號的路徑一律從專案根目錄寫起(規格檔也是,例如 `specs/truth/features/backend/dsl.md`),此刻還不存在、這個 phase 才新增的檔在路徑後面緊接寫 `(新檔)`
  - 🟢 `/bdd Green`:寫出要改的實作檔;對這次範圍的每個 Scenario 依序呼叫 `/bdd Green`,只寫剛好讓它通過的程式碼,直到 Runner 與〈影響〉表指到這個 phase 的被波及檔全綠;有被波及檔時寫出它們的路徑;反引號路徑的寫法同 🔴
  - 🔵 `/bdd Refactor`:呼叫一次 `/bdd Refactor`,在此刻應綠範圍全綠下整理重構清單,每改一小步執行此刻應綠範圍,變紅就撤回那一步;任務裡只寫重構的範圍
  - 🗑 移除:清單在這個檔有 DELETE、這個檔 MODIFY 的 Rule 留下孤兒句型(`orphan_sentences`),或這個 phase 的 📎 寫到 dsl.md 刪掉的定義(`removed_definitions`)時排在這個 phase 的最後(這次範圍的 Scenario 都帶 `@人工` 的檔留下孤兒句型時,phase 只有這個 🗑);寫出要刪的 Step Definition 檔與不再需要的實作檔,還有人用的句型取自 `find_truth_impact.py` 的 `shared_sentences`,寫出誰在用、留著不刪;每刪一步執行此刻應綠範圍,變紅就撤回那一步
  - 🔵 NFR 重構:所有 Feature File 都綠之後,為了補上某條 NFR 的缺口重構既有程式;📎 指到那條 NFR,寫出要改的檔,以及重構完由哪個 Scenario 證明缺口補上了
  - 📏 量測:照 spec.md 的 SC、NFR 自動量測(腳本或瀏覽器自動化),記下數字與門檻比較;護欄與判定者照抄 `specs/truth/techstack.md` § 量測護欄;🧪 指到它量的 SC、NFR
  - 需要人工判定的事不排任務,免得開發流程卡在等人:`@人工` 案例由「資料夾 Runner」的指令排除,和只能人工量的 SC、NFR 一起由 `/implement` 的完成報告列為待人工驗證
  - 不標步驟的只限 Setup 的四類:工具鏈設定、原樣複製 Plan 的規格檔、CI 設定、退役已交付 Plan 的 acceptance
- **怎麼排**:
  - 同一個 Endpoint 的 phase 依編號串行,它們共用同一批實作檔
  - 不同 Endpoint 的 phase 可以平行;依賴矩陣填「依賴」的,等那一欄的 Feature File 的 phase 做完才開始
  - 跨端點的 phase 等所有 Endpoint 的 phase 都做完、驗收過才開始
  - phase 裡照編號一次做一個任務,後一個依賴前一個

## 端點

| Endpoint | `features/` 資料夾 | 資料夾 Runner(排除 `@人工`) | 回歸(不排除 `@人工`) | 測試支援資料夾 |
|---|---|---|---|---|
| E2 後端 | `backend/` | `uv run python -m behave -r tests.backend.runner:BackendRunner --tags="not @人工" specs/truth/features/backend` | `uv run python -m behave -r tests.backend.runner:BackendRunner specs/truth/features/backend`(Truth 後端的全部 Feature File) | 無(專案此刻還沒有任何測試資料夾;T001b 建立 tests/backend/,之後以各任務點名的檔為準,見 plan.md Q69) |
| E1 前端 | `frontend/` | `uv run python -m behave -r tests.frontend.runner:FrontendRunner --tags="not @人工" specs/truth/features/frontend` | `uv run python -m behave -r tests.frontend.runner:FrontendRunner specs/truth/features/frontend`(Truth 前端的全部 Feature File) | 無(專案此刻還沒有任何測試資料夾;T001b 建立 tests/frontend/,之後以各任務點名的檔為準,見 plan.md Q69) |
| 跨端點 | `acceptance/` | `uv run python -m behave -r tests.acceptance.runner:AcceptanceRunner --tags="not @人工" specs/plans/001-greeting-card/features/acceptance` | 無(各次迭代的 acceptance 只在那次迭代的 Acceptance Gate 跑,不進回歸) | 無(專案此刻還沒有任何測試資料夾;T001b 建立 tests/acceptance/,之後以各任務點名的檔為準,見 plan.md Q69) |

- **呼叫關係**:E1 → E2

### 依賴矩陣

| 消費端 phase | `features/backend/建卡.feature` | `features/backend/卡片預覽.feature` | `features/backend/瀏覽數.feature` | `features/backend/下架.feature` |
|---|---|---|---|---|
| `features/frontend/做卡.feature` | 依賴:US1-FE-01、US2-FE-02、US1-FE-03 送出要後端建卡回 201 與 `shareUrl`;US1-FE-03、US1-FE-07、US1-FE-08 的前置要建卡 API 連續回 201、第 6 張回 429;US1-FE-04~US1-FE-06 要後端回 400 `CONTACT_INFO_NOT_ALLOWED` 與 `field`;另共用 `app/testing.py`、`app/db/migrations/0001_init.sql`(T005 建立) | 依賴:US2-FE-02 的前置「已從…按了 "回一張"」要先打開卡片頁 `GET /c/{cardId}`;共用 `app/routes/pages.py`、`app/templates/card.html`(T008 建立) | 依賴:US2-FE-02 的前置先拆開紅包,要 `POST /api/cards/{cardId}/views` 回 200 才成立 | 不依賴:沒有一例下架卡片,也不呼叫 `takedownCard` |
| `features/frontend/回一張.feature` | 依賴:US2-FE-28 送出帶 `replyToCardId` 要後端照 US2-BE-02 回 201;共用 `app/testing.py`(T005 建立) | 依賴:US2-FE-27、US2-FE-28 的前置要打開卡片頁;共用 `app/routes/pages.py`(T008 建立) | 依賴:US2-FE-27 的前置「已拆開」與 US2-FE-28 的前置「已從…按了 "回一張"」都要記瀏覽回 200 | 不依賴:沒有一例下架卡片 |
| `features/frontend/看卡.feature` | 依賴:共用 `app/testing.py`、`app/db/migrations/0001_init.sql`(T005 建立);前置的卡直接寫進 SQLite,不呼叫建卡 API | 依賴:每一例都打開卡片頁,US3-FE-17、US3-FE-19、US3-FE-21、US3-FE-23、US3-FE-25 要後端把已被移除的卡輸出成「已被移除」頁;共用 `app/routes/pages.py`、`app/templates/card.html`(T008 建立) | 依賴:US1-FE-11~US1-FE-16、US2-FE-29 拆開紅包要記瀏覽回 200 與加完的 `views`;US3-FE-25、US1-FE-26 的前置「已拆開」也要 | 依賴:US3-FE-17、US3-FE-19、US3-FE-21、US3-FE-23、US3-FE-25 的前置「被站長下架」要呼叫 `takedownCard` 回 200 |

## 影響

| 被波及的 Feature File | 來自哪一列變更 | 類別 | 意思會變的 Rule | 去處 |
|---|---|---|---|---|
| 沒有 | — | — | — | — |

可能波及:0 個檔,不逐列判讀

追不到:0 項

---

## Phase 1: Setup (Shared Infrastructure)

- [x] T001a 建立 uv 專案的工具鏈:`pyproject.toml`(Python 3.12;runtime 依賴照 techstack.md「依賴」的 6 個:fastapi 0.165、uvicorn、sqlalchemy 2.1、jinja2、httpx、regex;dev group:behave 1.3、specformula-bdd[behave]、specformula-bridge[fastapi]、specformula-testcontainer、specformula-core 以 git 依賴固定 commit `479b12a1`、playwright)、`uv.lock`、`.python-version`、`.gitignore`(`.venv/`、`__pycache__/`、`*.db`、`.env`);`uv sync` 成功、`uv run python -m behave --version` 是 1.3.x、`uv run playwright install chromium` 成功;私有 SpecFormula 的存取只用本機既有的 git 憑證,任何 token 不寫進檔案(量測護欄 P6)
  - 📎 `plan.md` § Project Structure、Q19、Q27;`research.md` § R2、R10
- [x] T001b 建立三條 Runner 的 behave 接線:`tests/__init__.py`、`tests/backend/runner.py`(`BackendRunner` 繼承 SpecFormula 的 `SpecFormulaRunner`)、`tests/frontend/runner.py`(`FrontendRunner`)、`tests/acceptance/runner.py`(`AcceptanceRunner`),各自在 `setup_paths` 把 behave 的 `steps_dir` 與 `environment_file` 設成自己資料夾的 `steps/` 與 `environment.py` 的絕對路徑,Feature File 直接從 `specs/truth/features/<端點>` 與 Plan 的 `features/acceptance` 讀,不複製;三個資料夾各建空的 `steps/`;完成條件:〈端點〉表三個「資料夾 Runner」加 `--dry-run` 都不報 ConfigError,分別列出 26、30、5 個 Scenario(步驟此刻都未定義)
  - 📎 `plan.md` § Q22、Q69;`specs/truth/features/backend/dsl.md` § 測試接縫;`specs/truth/features/frontend/dsl.md` § 測試接縫
- [x] T002 原樣複製 Plan 的部署檔到各自的落點:`deploy/compose.yaml`、`deploy/Dockerfile`、`deploy/Dockerfile.dockerignore`、`deploy/start.sh`、`deploy/cloudflared.yml`,以及 repo 根目錄的 `fly.toml`。相對路徑逐一核對:compose 的 `build.context` 原值 `..` 改成 `..`(落點 `deploy/` 的上一層就是 repo 根目錄,值不變)、`build.dockerfile` 原值 `deploy/Dockerfile` 改成 `deploy/Dockerfile`(相對於 build context,值不變);`fly.toml` 的 `[build] dockerfile` 原值 `deploy/Dockerfile` 改成 `deploy/Dockerfile`(fly.toml 在 repo 根目錄,值不變);Dockerfile 的 `COPY` 來源 `pyproject.toml`、`uv.lock`、`app`、`deploy/start.sh`、`deploy/cloudflared.yml` 相對於 build context(repo 根目錄),值都不變;`Dockerfile.dockerignore` 的 `!app/`、`!deploy/start.sh`、`!deploy/cloudflared.yml` 值不變;`start.sh` 與 `cloudflared.yml` 內容不改(打開確認過只有映像內的絕對路徑);完成條件:`docker compose -f deploy/compose.yaml config -q` 通過;不 build、不執行 flyctl、不碰 Cloudflare
  - ⚙ `deploy/compose.yaml` § `services.app`
  - 📎 `plan.md` § Q13、Q14、Q19、Q29
- [x] T003 CI 設定:把 Plan 的 `deploy/deploy.yml` 複製成 `.github/workflows/deploy.yml`,照 Q22 把測試那一步 `uv run behave tests/features` 換成〈端點〉表 E2 與 E1 的「回歸」兩行指令;其餘不改,不 push、不觸發
  - 📎 `plan.md` § Q20、Q22

---

## Phase 2: `features/backend/建卡.feature`

- **Endpoint**:E2 後端
- **範圍**:ADD (整個檔)
- **Story**:US1(P1)🎯 MVP、US2(P2)
- **Runner**:`uv run python -m behave -r tests.backend.runner:BackendRunner --tags="not @人工" specs/truth/features/backend/建卡.feature`
- ⚙ `specs/truth/contracts/card.openapi.yaml` § `paths./api/cards.post`、`components.schemas.CreateCardRequest`、`components.schemas.CreateCardResult`、`components.schemas.CardId`、`components.schemas.Error`;`specs/truth/data/card.dbml` § `Table festivals`、`Table templates`、`Table cards`、`Table creation_logs`;`specs/truth/contracts/turnstile.openapi.yaml` § `paths./siteverify.post`、`components.schemas.SiteverifyRequest`、`components.schemas.SiteverifySuccess`、`components.schemas.SiteverifyFailure`(Q68,照契約做、沒有 Scenario 驗)
- 📎 `spec.md` § FR-002、FR-009、FR-012、FR-014、NFR-006;`research.md` § R3、R4、R5、R6、R10;`plan.md` § Q7、Q8、Q28、Q39、Q40、Q41、Q43、Q68;`specs/truth/design/backend.md` § 流程 流1、流程 流2、流程 流4、模組 模1、模組 模2、模組 模3、模組 模4

- [x] T004 🔴 /bdd Red:在 `tests/backend/environment.py`(新檔,bridge bootstrap、測試用 app 工廠、`context.sf` 資源、after_scenario 的 E1~E3)、`tests/backend/isa.yml`(新檔,API 規格指向 specs/truth/contracts/、資料規格是 migration 的 DDL、`db_type: embedded`、實體對照 賀卡 → cards)、`tests/backend/steps/isa.py`(新檔,載入 SpecFormula 的 ISA 句型)、`tests/backend/steps/節日與模板.py`(新檔)、`tests/backend/steps/建卡前置.py`(新檔)、`tests/backend/steps/建卡紀錄.py`(新檔)、`tests/backend/support/回應紀錄.py`(新檔,記下步驟關鍵字、請求與回應,Authorization 只存 sha256 前 8 碼)、`tests/backend/support/情境結束檢查.py`(新檔) 寫這個檔的 Step Definition:Given「節日 "{節日}" 的卡片失效時間是台灣時間 "{失效時間}",模板有:」、Given「現在時間為 "{時間}"」、Given「準備一個賀卡, with table:」、Given「"{訪客}" 在台灣時間 "{時間}" 已經建了 {張數} 張卡」、When「(No Actor) 建立一張賀卡, call table:」、Then「建立一張賀卡(201)回應, with table:」、Then「建立一張賀卡(400)回應, with table:」、Then「建立一張賀卡(409)回應, with table:」、Then「建立一張賀卡(429)回應, with table:」、Then「應該存在一個賀卡, with table:」、Then「應該不存在一個賀卡, with table:」、Then「卡片 "{卡片識別碼}" 的回卡數是 {張數}」、Then「建卡紀錄仍是 {張數} 筆」;每個 Scenario 都有紅燈證據;站長憑證與 SOURCE_HASH_KEY 每個情境亂數產生,不寫進檔案、不印出
- [x] T005 🟢 /bdd Green:在 `app/__init__.py`(新檔)、`app/main.py`(新檔,create_app 與組裝)、`app/settings.py`(新檔)、`app/testing.py`(新檔,create_test_app:假人機驗證器、可設定的時鐘、亂數的 ADMIN_TOKEN 與 SOURCE_HASH_KEY、未處理例外紀錄)、`app/db/migrate.py`(新檔)、`app/db/migrations/0001_init.sql`(新檔,照 card.dbml 手寫、寫入 yang-2027 與三個模板)、`app/domain/card.py`(新檔,Card、CardStatus、Template、Festival)、`app/domain/card_text.py`(新檔)、`app/domain/contact_info.py`(新檔)、`app/verify/human.py`(新檔,HumanVerifier、HumanCheckResult、FakeHumanVerifier)、`app/repos/cards.py`(新檔)、`app/repos/templates.py`(新檔)、`app/repos/creation_logs.py`(新檔)、`app/services/clock.py`(新檔)、`app/services/rate_limiter.py`(新檔)、`app/services/card_service.py`(新檔)、`app/routes/card_api.py`(新檔)、`app/routes/errors.py`(新檔) 讓這個檔全綠(各子套件的 __init__.py 一併新增);另照 plan.md Q68(先採用 b)補上沒有 Scenario 驗、照契約與設計做的部分:請求格式與 SOURCE_UNKNOWN、三欄必填與長度(以字素計,regex 的 \X)、TEMPLATE_NOT_FOUND、REPLY_TARGET_* 三種、HUMAN_CHECK_* 四種與 429 的 Retry-After、每天 50 張上限與寫入時刪掉 7 天前的建卡紀錄、research R6 定案的完整防釣魚規則,以及正式環境的組裝 `app/verify/turnstile.py`(新檔,TurnstileVerifier:3 秒逾時、不送 remoteip、不重試)與 create_production_app、Settings.from_env(含 turnstile_sitekey,Q38)
- [x] T006 🔵 /bdd Refactor:範圍限 `app/`、`tests/backend/`

---

## Phase 3: `features/backend/卡片預覽.feature`

- **Endpoint**:E2 後端
- **範圍**:ADD (整個檔)
- **Story**:US1(P1)、US3(P1)
- **Runner**:`uv run python -m behave -r tests.backend.runner:BackendRunner --tags="not @人工" specs/truth/features/backend/卡片預覽.feature`
- ⚙ `specs/truth/contracts/card.openapi.yaml` § `paths./c/{cardId}.get`(正常、已被移除兩種狀態的 head 區預覽資訊,與 Cache-Control、X-Robots-Tag、Content-Security-Policy 標頭)、`servers`;`specs/truth/data/card.dbml` § `Table templates.preview_image`、`Table cards.removed`
- 📎 `spec.md` § FR-010、FR-017;`research.md` § R7;`plan.md` § Q6、Q10、Q12、Q50、Q57、Q68;`specs/plans/001-greeting-card/features/退回清單.md` § 決定(2026-12-06);`specs/truth/design/backend.md` § 流程 流1、流程 流3、模組 模1、模組 模3、模組 模4

- [x] T007 🔴 /bdd Red:在 `tests/backend/steps/預覽.py`(新檔,head 區的定義是到第一個 body 開始標籤為止) 寫這個檔的 Step Definition:When「社群平台抓取卡片 "{卡片識別碼}" 的分享連結」、Then「預覽標題是 "{標題}"」、Then「預覽圖是模板 "{模板}" 的預覽圖」、Then「預覽連結是卡片 "{卡片識別碼}" 的分享連結」、Then「預覽資訊不含下列原卡文字:」;沿用 T004 的節日、時間、準備賀卡句型;每個 Scenario 都有紅燈證據
- [x] T008 🟢 /bdd Green:在 `app/routes/pages.py`(新檔,卡片頁路由)、`app/templates/card.html`(新檔,先只有 head 區與狀態標題)、`app/services/card_service.py`(新檔,T005 建立)、`app/domain/card.py`(新檔,T005 建立)、`app/main.py`(新檔,T005 建立) 讓這個檔全綠;把 Plan 原型 ui/og 底下的 4 張圖複製成 `app/static/og/site.png`(新檔)、`app/static/og/yang-mimi.png`(新檔)、`app/static/og/golden-yang.png`(新檔)、`app/static/og/three-yang.png`(新檔);另照退回清單的決定與 plan.md Q68(先採用 b)補上沒有 Scenario 驗的:正常卡的 og:description、已過期與找不到的 head 區與 404、HTML 裡的 robots noindex
- [x] T009 🔵 /bdd Refactor:範圍限 `app/`、`tests/backend/`

---

## Phase 4: `features/backend/瀏覽數.feature`

- **Endpoint**:E2 後端
- **範圍**:ADD (整個檔)
- **Story**:US1(P1)、US3(P1)
- **Runner**:`uv run python -m behave -r tests.backend.runner:BackendRunner --tags="not @人工" specs/truth/features/backend/瀏覽數.feature`
- ⚙ `specs/truth/contracts/card.openapi.yaml` § `paths./api/cards/{cardId}/views.post`、`components.schemas.CardViewResult`、`components.schemas.Error`(`CARD_REMOVED`、`CARD_EXPIRED`);`specs/truth/data/card.dbml` § `Table cards.views`、`Table festivals.expires_at`
- 📎 `spec.md` § FR-006、FR-008、FR-017;`plan.md` § Q12、Q54、Q61;`specs/truth/design/backend.md` § 流程 流1、流程 流3、流程 流4、模組 模1、模組 模3、模組 模4

- [x] T010 🔴 /bdd Red:在 `tests/backend/steps/isa.py`(新檔,T004 建立) 確認並補上這個檔的 ISA 句型接線:When「(No Actor) 記一次瀏覽, call table:」、Then「記一次瀏覽(200)回應, with table:」、Then「記一次瀏覽(410)回應, with table:」(路徑參數 P:cardId 與 410 回應);沿用 T004 的節日、時間、準備賀卡與「應該存在一個賀卡」;每個 Scenario 都有紅燈證據
- [x] T011 🟢 /bdd Green:在 `app/routes/card_api.py`(新檔,T005 建立)、`app/services/card_service.py`(新檔,T005 建立)、`app/domain/card.py`(新檔,T005 建立)、`app/repos/cards.py`(新檔,T005 建立) 讓這個檔全綠
- [x] T012 🔵 /bdd Refactor:範圍限 `app/`、`tests/backend/`

---

## Phase 5: `features/backend/下架.feature`

- **Endpoint**:E2 後端
- **範圍**:ADD (整個檔)
- **Story**:US3(P1)
- **Runner**:`uv run python -m behave -r tests.backend.runner:BackendRunner --tags="not @人工" specs/truth/features/backend/下架.feature`
- ⚙ `specs/truth/contracts/card.openapi.yaml` § `paths./api/admin/cards/{cardId}/takedown.post`、`components.schemas.TakedownResult`、`components.schemas.Error`(`ADMIN_CREDENTIAL_MISSING`);`specs/truth/data/card.dbml` § `Table cards.removed`(下架改成 1)
- 📎 `spec.md` § FR-016;`plan.md` § Q11、Q12、Q68;`specs/truth/design/backend.md` § 流程 流3、模組 模3、模組 模4

- [x] T013 🔴 /bdd Red:在 `tests/backend/steps/isa.py`(新檔,T004 建立)、`tests/backend/environment.py`(新檔,T004 建立) 寫這個檔的 Step Definition:When「(No Actor) 站長下架一張卡, call table:」、When「(UID="$站長.token") 站長下架一張卡, call table:」、Then「站長下架一張卡(200)回應, with table:」、Then「站長下架一張卡(401)回應, with table:」;每個情境開始時把測試用 app 工廠亂數產生的 ADMIN_TOKEN 存進 SpecFormula 變數 站長.token,token producer 以 Authorization: Bearer 送出,值不進任何輸出;沿用 T004 的「應該存在一個賀卡」;每個 Scenario 都有紅燈證據(US3-BE-24 在路由還不存在時,紅燈來自情境結束檢查 E1:404 的本文不合契約)
- [x] T014 🟢 /bdd Green:在 `app/routes/admin_api.py`(新檔,AdminGuard 以 hmac.compare_digest 比對)、`app/services/card_service.py`(新檔,T005 建立)、`app/repos/cards.py`(新檔,T005 建立)、`app/main.py`(新檔,T005 建立) 讓這個檔全綠;另照 plan.md Q68(先採用 b)補上沒有 Scenario 驗的 ADMIN_CREDENTIAL_INVALID 與 ADMIN_TOKEN 未設定時一律拒絕;另照 Q75 補上要下架的識別碼不存在時回 404 `CARD_NOT_FOUND`(spec.md US3 驗收情境 4)
- [x] T015 🔵 /bdd Refactor:範圍限 `app/`、`tests/backend/`

---

## Phase 6: `features/frontend/做卡.feature`

- **Endpoint**:E1 前端
- **範圍**:ADD (整個檔)
- **Story**:US1(P1)、US2(P2)
- **Runner**:`uv run python -m behave -r tests.frontend.runner:FrontendRunner --tags="not @人工" specs/truth/features/frontend/做卡.feature`
- ⚙ `specs/truth/contracts/card.openapi.yaml` § `paths./.get`(可以做卡、活動已結束、回一張預填)、`paths./api/cards.post`(前端送出與錯誤顯示);`ui/index.html` § `#maker`、`#tpl-picker`、`#toName`、`#blessing`、`#fromName`、`#submit`、`#turnstile`、`.notice-error`、`[data-state="contact-info-not-allowed"]`、`[data-state="rate-limited"]`、`[data-state="created"]`、`#share-url`、`[data-state="ended"]`、`#ended-title`、`[data-state="reply"]`;`ui/card.html` § `#hb`、`#open`、`#card`、`#views`、`#reply`(US2-FE-02 前置要用到的最小版本)
- 📎 `spec.md` § FR-002、FR-009、FR-014、NFR-006;`research.md` § R4、R8;`plan.md` § Q31、Q34、Q37、Q44、Q48、Q49、Q51、Q52、Q55、Q63、Q64、Q65、Q66、Q68、Q70

- [x] T016 🔴 /bdd Red:在 `tests/frontend/environment.py`(新檔,一個行程一個 Chromium、每個情境的子行程與暫存 SQLite、hooks 與 finally 回收、E1~E4)、`tests/frontend/support/伺服器.py`(新檔,先要空 port 再以 --port 啟動 uvicorn --factory app.testing:create_test_app、就緒判定、時鐘端點、站長操作用的 APIRequestContext)、`tests/frontend/support/請求紀錄.py`(新檔)、`tests/frontend/support/情境結束檢查.py`(新檔)、`tests/frontend/support/turnstile_fake.js`(新檔)、`tests/frontend/support/卡片頁.py`(新檔,打開、拆開、按回一張的共用動作)、`tests/frontend/steps/前置.py`(新檔)、`tests/frontend/steps/做卡.py`(新檔)、`tests/frontend/steps/畫面文字.py`(新檔) 寫這個檔的 Step Definition:Given「節日 "{節日}" 的卡片失效時間是台灣時間 "{失效時間}",模板有:」、Given「現在是台灣時間 "{時間}"」、Given「時間過了 {分鐘} 分鐘」、Given「有一張用模板 "{模板}" 做的卡:」、Given「"{訪客}" 已從 "{卡片名稱}" 的卡按了 "回一張"」、Given「"{訪客}" 在過去 1 分鐘內已經做了 {張數} 張卡」、When「"{訪客}" 用模板 "{模板}" 做一張卡:」、When「"{訪客}" 選模板 "{模板}",寫祝福 "{祝福}" 送出」、When「"{訪客}" 打開做卡頁」、Then「"{訪客}" 看到 "{卡片名稱}" 這張卡的分享連結」、Then「"{訪客}" 沒有看到分享連結」、Then「"{訪客}" 看到原因 "{原因}"」、Then「"{訪客}" 看到 "{欄位}" 欄被標出有錯」、Then「"{訪客}" 看到 "{提示}"」、Then「"{訪客}" 沒有看到做卡的表單」;每個 Scenario 都有紅燈證據。Turnstile 假元件:寫替身之前,先在真的 Chromium 以官方測試 sitekey(量測護欄 P3)跑一次真的 Turnstile(explicit render、interaction-only),看到 render 之後 callback 與 cf-turnstile-response 欄位出現的先後、reset 之後再給 token 的先後才寫;回一張帶 replyTo 進做卡頁(導頁)、重新整理、送出被拒(400、429)之後重新取 token,每一種都要看,看到的順序寫在 `tests/frontend/support/turnstile_fake.js`(新檔) 的檔頭註解;這次觀察是一次性的探針,不進任何 Scenario
- [x] T017 🟢 /bdd Green:在 `app/templates/make.html`(新檔)、`app/templates/card.html`(新檔,T008 建立)(紅包、拆開、卡面、瀏覽數與回一張連結,US2-FE-02 前置所需的最小版本)、`app/static/app.js`(新檔,送出、Turnstile 與瀏覽數回報)、`app/static/art.js`(新檔,照原型的卡面插畫,不碰網路)、`app/static/style.css`(新檔,照原型;Q65 的長署名留白限定在卡片頁)、`app/routes/pages.py`(新檔,T008 建立)(做卡頁、活動已結束、replyTo 預填)、`app/services/card_service.py`(新檔,T005 建立)(MakeCardForm)、`app/testing.py`(新檔,T005 建立)(從環境變數讀設定、掛測試用時鐘端點)、`app/main.py`(新檔,T005 建立)(只加 `/static` 的 StaticFiles 掛載,Q76) 讓這個檔全綠;另照 plan.md Q68(先採用 b)補上沒有 Scenario 驗、照原型做的做卡頁狀態:必填與長度、人機驗證三種、回覆對象已移除或已過期(Q31)、送出中、斷線與其他錯誤;另照 Q75 讓做卡頁列出節日底下全部 3 個模板可選(spec.md US1 驗收情境 1)
- [x] T018 🔵 /bdd Refactor:範圍限 `app/templates/`、`app/static/`、`app/routes/`、`app/services/`、`app/testing.py`、`tests/frontend/`

---

## Phase 7: `features/frontend/回一張.feature`

- **Endpoint**:E1 前端
- **範圍**:ADD (整個檔)
- **Story**:US2(P2)
- **Runner**:`uv run python -m behave -r tests.frontend.runner:FrontendRunner --tags="not @人工" specs/truth/features/frontend/回一張.feature`
- ⚙ `specs/truth/contracts/card.openapi.yaml` § `paths./.get`(replyTo 預填)、`components.schemas.CreateCardRequest`(`replyToCardId`);`ui/index.html` § `#toName`、`#fromName`(回一張預填);`ui/card.html` § `#reply`
- 📎 `spec.md` § FR-011、FR-012;`plan.md` § Q31、Q55

- [x] T019 🔴 /bdd Red:在 `tests/frontend/steps/卡片頁.py`(新檔)、`tests/frontend/steps/回一張.py`(新檔) 寫這個檔的 Step Definition:Given「"{訪客}" 已拆開 "{卡片名稱}" 的紅包」(沿用 T016 寫好的卡片頁共用動作)、When「"{訪客}" 在 "{卡片名稱}" 的卡按 "回一張"」、Then「"{訪客}" 看到做卡頁已經填好給 "{給誰}"、從 "{從誰}"」、Then「"{訪客}" 送出的卡標明回覆 "{卡片名稱}" 的卡」;US2-FE-28 每個 Scenario 都有紅燈證據。`@001-US2-FE-27` 會被 T017 做到(US2-FE-02 的前置已經要求 replyTo 預填對調的名字),寫成對照組:先執行確認通過,再暫時放入第一種錯誤實作確認斷言失敗後撤回(US2-FE-27:預填時沒有對調,收件人填成原卡的給誰)
- [x] T020 🟢 /bdd Green:在 `app/static/app.js`(新檔,T017 建立) 讓這個檔全綠(回一張送出時帶 replyToCardId);另照 Q75 確保改掉預填的名字後送出仍帶 replyToCardId(spec.md US2 驗收情境 3,不寫測試)
- [x] T021 🔵 /bdd Refactor:範圍限 `app/static/`、`app/routes/`、`tests/frontend/`

---

## Phase 8: `features/frontend/看卡.feature`

- **Endpoint**:E1 前端
- **範圍**:ADD (整個檔)
- **Story**:US1(P1)、US2(P2)、US3(P1)
- **Runner**:`uv run python -m behave -r tests.frontend.runner:FrontendRunner --tags="not @人工" specs/truth/features/frontend/看卡.feature`
- ⚙ `specs/truth/contracts/card.openapi.yaml` § `paths./c/{cardId}.get`(紅包、卡面與已被移除、已過期、找不到三種提示頁)、`paths./api/cards/{cardId}/views.post`(拆開時記一次瀏覽);`ui/card.html` § `#hb`、`#open`、`#card`、`#views`、`#reply`、`.safety-notice`、`[data-state="removed"]`、`[data-state="expired"]`(擴充 T017 的最小版本)、`[data-state="not-found"]`、`[data-state="views-offline"]`(Q68,照原型做、沒有 Scenario 驗)
- 📎 `spec.md` § FR-005、FR-006、FR-008、FR-011、FR-015、FR-017;`research.md` § R8;`plan.md` § Q36、Q53、Q54、Q56、Q58、Q60、Q61、Q62、Q67、Q68

- [x] T022 🔴 /bdd Red:在 `tests/frontend/steps/卡片頁.py`(新檔,T019 建立)、`tests/frontend/steps/畫面文字.py`(新檔,T016 建立)(「看到 "{提示}"」擴充到卡片頁的三種提示頁) 寫這個檔的 Step Definition:Given「"{訪客}" 已打開 "{卡片名稱}" 的卡」、Given「"{卡片名稱}" 的卡已經 "{變成}"」、When「"{訪客}" 拆開紅包」、When「"{訪客}" 打開 "{卡片名稱}" 的卡」、Then「"{訪客}" 看到模板 "{模板}" 的卡,寫著:」、Then「卡片下方寫著 "{提示}"」、Then「"{訪客}" 看到這張卡的瀏覽數是 {次數}」、Then「"{訪客}" 看到可以按的 "{按鈕}"」、Then「"{訪客}" 看到做新卡的入口」、Then「"{訪客}" 沒有看到 "{按鈕}"」、Then「"{訪客}" 沒有看到下列卡片文字:」、Then「"{卡片名稱}" 的卡瀏覽數仍是 {次數},這次打開沒有記瀏覽」;沿用 T016 的前置與 T019 的「已拆開」;其餘 Scenario 都有紅燈證據。`@001-US1-FE-14`、`@001-US1-FE-15`、`@001-US1-FE-16`、`@001-US2-FE-29` 會被 T017 做到(US2-FE-02 的前置已經要求拆開後記瀏覽、顯示加完的瀏覽數並能按回一張),寫成對照組:先執行確認通過,再暫時放入第一種錯誤實作確認斷言失敗後撤回(US1-FE-14、US1-FE-15、US1-FE-16:#views 顯示拆開前的瀏覽數,不用記瀏覽回應的 views;US2-FE-29:拆開後回一張連結維持隱藏)
- [x] T023 🟢 /bdd Green:在 `app/templates/card.html`(新檔,T008 建立)、`app/static/app.js`(新檔,T017 建立)、`app/static/style.css`(新檔,T017 建立)、`app/routes/pages.py`(新檔,T008 建立) 讓這個檔全綠;另照 Q80 把 `app/static/app.js` 判斷 Turnstile 是否載入的條件改成 `typeof window.turnstile?.render !== "function"`(不寫測試),並把 Q79 探針結果回填到 `tests/frontend/support/turnstile_fake.js` 的檔頭註解;另照 plan.md Q68(先採用 b)補上沒有 Scenario 驗、照原型做的找不到頁與 views-offline 狀態(Q36)
- [x] T024 🔵 /bdd Refactor:範圍限 `app/templates/`、`app/static/`、`app/routes/`、`tests/frontend/`

---

## Phase 9: `features/acceptance/greeting-card.feature`

- **Endpoint**:跨端點(真的 Chromium 接 Uvicorn 子行程跑的測試用 app 工廠,只有人機驗證換成假驗證器)
- **Story**:US1(P1)、US2(P2)、US3(P1)
- **Runner**:`uv run python -m behave -r tests.acceptance.runner:AcceptanceRunner --tags="not @人工" specs/plans/001-greeting-card/features/acceptance/greeting-card.feature`
- ⚙ `specs/truth/contracts/card.openapi.yaml` § `paths./.get`、`paths./c/{cardId}.get`、`paths./api/cards.post`、`paths./api/cards/{cardId}/views.post`、`paths./api/admin/cards/{cardId}/takedown.post`;`ui/index.html` § `#share-url`、`.notice-error`;`ui/card.html` § `#hb`、`#open`、`#card`、`#views`、`#reply`、`.safety-notice`、`[data-state="removed"]`、`[data-state="expired"]`
- 📎 `spec.md` § 使用者故事 1 - 做一張羊年賀卡並傳給對方打開(優先順序:P1)、使用者故事 2 - 收到卡的人一鍵回一張(優先順序:P2)、使用者故事 3 - 站長緊急下架惡意卡(優先順序:P1);`plan.md` § Q41

- [ ] T025 🔴 /bdd Red:在 `tests/acceptance/environment.py`(新檔)、`tests/acceptance/steps/旅程.py`(新檔) 照 specs/truth/features/frontend/dsl.md 與 specs/truth/features/backend/dsl.md(只讀的規格檔,不加反引號)「展開說明」001 那一節的換法寫這個檔的 Step Definition:畫面動作沿用 T016、T019、T022 的前端共用動作與情境結束檢查,LINE 預覽以 HTTP 抓卡片頁讀 head 區、回卡數讀 SQLite、站長下架以 APIRequestContext 帶 Bearer;Background 只確認 migration 寫好的節日與模板,不寫入(Q41)。整個檔的 5 條旅程都會被 T005、T008、T011、T014、T017、T020、T023 做到,寫成對照組:每條旅程先執行確認通過,再暫時放入第一種錯誤實作確認斷言失敗後撤回(旅程1:回一張送出不帶 replyToCardId;旅程2:防釣魚判斷前不把全形轉半形;旅程3:每分鐘視窗改成 2 分鐘;旅程4:已被移除頁的 og:title 仍是原卡標題;旅程5:卡片狀態不判斷已過期)
- [ ] T026 🟢 /bdd Green:這個檔由前面的 phase 做到,確認 `app/services/card_service.py`(新檔,T005 建立)、`app/routes/pages.py`(新檔,T008 建立)、`app/static/app.js`(新檔,T017 建立) 不需要為它改程式碼;紅燈時若有 Scenario 其實沒有通過,才在 `app/services/card_service.py`(新檔,T005 建立)、`app/routes/pages.py`(新檔,T008 建立)、`app/static/app.js`(新檔,T017 建立) 只寫讓它通過的程式碼
- [ ] T027 🔵 /bdd Refactor:範圍限 `tests/acceptance/`

**Checkpoint**: 〈端點〉表每一列的「資料夾 Runner」與「回歸」都全綠

---

## Phase 10: NFR 重構

**Purpose**: 所有 Feature File 都綠之後,逐條看 `spec.md` 的 NFR,判斷既有程式有沒有 Feature File 與量測都擋不住的缺口;每條都寫出判斷與證據,有缺口的才排 🔵 NFR 重構任務

| NFR | 判斷 | 任務 |
|---|---|---|
| NFR-001(識別碼不得是連續編號) | 沒有缺口:T005 以 22 個 URL 安全字元的亂數產生 cardId(契約 `CardId`),不用自動遞增欄位;T031 以 1,000 張量重複與可推算性 | — |
| NFR-002(繁體中文、手機直式) | 沒有缺口:畫面文字由前端 Then 逐字比對契約與原型的繁中文字(US1-FE-04、US3-FE-17 等);手機直式版面與 LINE 內建瀏覽器只能人工看(Q58),由 `/implement` 的完成報告列為待人工驗證 | — |
| NFR-003(不登入、不註冊、不裝 App) | 沒有缺口:程式沒有任何登入或註冊路由;US1-FE-01 與 US1-BE-01 不帶任何身分就建卡成功 | — |
| NFR-004(4G 下 2 秒內看見紅包) | 沒有缺口:卡片頁沒有建置步驟、只載入同源靜態檔;T028 以模擬 4G 量 | — |
| NFR-005(期間服務重啟不得遺失) | 沒有缺口:卡片存在 SQLite 檔(正式環境在 Fly volume),沒有只存在記憶體的資料;T033 重啟 Uvicorn 子行程後讀回 | — |
| NFR-006(每分鐘與每天的建卡上限) | 沒有缺口:每分鐘上限由 US1-BE-08、US1-BE-09、US1-FE-07、US1-FE-08 驗;每天上限沒有 Scenario,由 T032 量 | — |
| NFR-007(建卡前通過人機驗證,失敗拒絕) | 沒有缺口:所有 Scenario 都用一律通過的假驗證器,驗證失敗與 Turnstile 無法使用的路徑由 T005 照契約做(Q68),T035 以官方測試金鑰量 | — |
| NFR-008(下架 5 分鐘內生效,含快取) | 沒有缺口(本機範圍):卡片頁的 `Cache-Control: no-store` 由 `features/backend/卡片預覽.feature` 每一例的情境結束檢查 E1 驗;T034 量下架後立刻打開與爬蟲重抓;Cloudflare 的快取只能上線後由使用者確認(量測護欄 P2) | — |
| NFR-009(使用者文字一律純文字) | 沒有缺口:前端每個情境的情境結束檢查 E4 確認卡面三欄都是文字節點,後端 `預覽資訊不含下列原卡文字:` 以解碼後的值比對;這次的 Scenario 資料不含 HTML,含標籤的文字由 T036 量 | — |
| NFR-010(不被搜尋引擎收錄、沒有卡片清單) | 沒有缺口:卡片頁的 `X-Robots-Tag: noindex` 由 `features/backend/卡片預覽.feature` 每一例的 E1 驗;程式沒有列出或搜尋卡片的路由;HTML 的 robots meta 由 T037 量 | — |
| NFR-011(只走 HTTPS、經代理、不公開源站) | 沒有缺口(程式範圍):T002 的 `fly.toml` 不宣告 `[http_service]`、app 只聽 127.0.0.1;實際對外入口只能上線後由使用者確認(量測護欄 P2) | — |
| NFR-012(來源位址只存雜湊、不超過 7 天、不顯示) | 沒有缺口:後端每個情境的 E3 確認回應不含來源位址、`source_hash` 是 64 位十六進位且不等於原始位址;7 天前的紀錄刪除沒有 Scenario,由 T038 量 | — |

**Checkpoint**: 〈端點〉表每一列的「資料夾 Runner」與「回歸」都全綠;判斷表每一條 NFR 都寫了判斷與證據

---

## Phase 11: 全域測試區

**Purpose**: 照 `spec.md` 的 SC 與 NFR 量測跨故事的成功標準;只放 📏 量測,量的是 NFR 重構之後的程式

- **不排量測的 SC、NFR**:SC-003(由 `features/backend/卡片預覽.feature` 的 US1-BE-12、US1-BE-13 驗證預覽標題與預覽圖;貼進 LINE 的實際預覽只能上線後由使用者檢查,量測護欄 P2)、NFR-003(由 `features/frontend/做卡.feature` 的 US1-FE-01 與 `features/backend/建卡.feature` 的 US1-BE-01 驗證)、NFR-011(程式範圍由 T002 的部署檔做到;對外入口只能上線後由使用者檢查,量測護欄 P2);只能人工量的:SC-001(第一次使用的真人操作時間)、SC-004(上線後的營運指標,量測護欄 P5)、NFR-002(手機直式版面與 LINE 內建瀏覽器的實機呈現)

- [ ] T028 📏 量測:撰寫 `tests/measure/sc002_red_packet.py`,以 Playwright 的 Chromium 照 Q72 的 4G 條件,冷快取打開三個模板的卡片頁各 5 次,記下每次從開始導覽到寫著收件人的紅包([data-hb-to] 看得見且文字是收件人)出現的毫秒數,最大值和門檻(2,000 ms)比較,結果寫進 `specs/plans/001-greeting-card/measurements.md` 並註明「只代表本機」;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P2:不連正式站(羊.tw 子網域)與 Fly 上的正式 app;上線後的手動煙霧檢查(打開一張測試卡、貼進 LINE 看預覽)由使用者執行,不在 CI 跑(001-R9)。P4:SC-002 用 Playwright 模擬 4G 網路在本機量,結果註明「只代表本機」(001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § SC-002、NFR-004
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q71、Q72
- [ ] T029 📏 量測:撰寫 `tests/measure/sc006_phishing.py`,把 research R6 的驗收樣本(session 暫存區的 yang-card-samples,照 Q73)搬進 `tests/measure/samples/sc006/`,以測試用 app 工廠的建卡 API 逐筆送出:釣魚樣本(半形與全形網址、夾空白的網域、LINE ID、電話各類)記下被拒絕的比例和門檻(100%)比較,一般祝福語樣本(含年份與吉祥數字至少 30 筆)記下誤擋筆數和門檻(0 筆)比較,並記下每一類的實際筆數是否達到 5 筆,結果寫進 `specs/plans/001-greeting-card/measurements.md`;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P3:人機驗證在測試中一律用假驗證器;需要碰 Turnstile 時只用官方測試金鑰,正式 secret 不進 repo 與測試(001-R4、001-R9)。P7:SC-006 用 001-R6 的樣本檔驗收,調整用與驗收用分開,驗收用的樣本不拿來調規則(001-R6、001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § SC-006
  - 📎 `specs/truth/techstack.md` § 量測護欄;`research.md` § R6;`plan.md` § Q71、Q73
- [ ] T030 📏 量測:撰寫 `tests/measure/sc007_rate_limit.py`,以測試用 app 工廠、同一個 `CF-Connecting-IP`:同一分鐘內送 6 張、記下第 6 張是否回 429;再以時鐘每次前進 2 分鐘送到第 51 張、記下第 51 張是否回 429;超過上限的請求被拒絕的比例和門檻(100%)比較,結果寫進 `specs/plans/001-greeting-card/measurements.md`;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P3:人機驗證在測試中一律用假驗證器;需要碰 Turnstile 時只用官方測試金鑰,正式 secret 不進 repo 與測試(001-R4、001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § SC-007、NFR-006
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q71
- [ ] T031 📏 量測:撰寫 `tests/measure/sc005_card_ids.py`,以測試用 app 工廠連續建 1,000 張卡(每張用不同的 `CF-Connecting-IP`,避開速率限制),記下重複的識別碼數(門檻 0)、識別碼是否全是 22 個 URL 安全字元,以及相鄰兩張識別碼的共同前綴長度與字元差的分布(門檻:看不出遞增關係),結果寫進 `specs/plans/001-greeting-card/measurements.md`;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P3:人機驗證在測試中一律用假驗證器;需要碰 Turnstile 時只用官方測試金鑰,正式 secret 不進 repo 與測試(001-R4、001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § SC-005、NFR-001
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q71
- [ ] T032 📏 量測:撰寫 `tests/measure/nfr006_daily.py`,和 T030 同一個環境,另以 5 個不同來源各送到每天上限加 1 張(時鐘每次前進 2 分鐘),記下每個來源第 51 張的狀態碼與 `RATE_LIMITED_PER_DAY` 是否出現,和門檻(5 個來源都被拒絕)比較,結果寫進 `specs/plans/001-greeting-card/measurements.md`;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P3:人機驗證在測試中一律用假驗證器;需要碰 Turnstile 時只用官方測試金鑰,正式 secret 不進 repo 與測試(001-R4、001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § NFR-006
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q71
- [ ] T033 📏 量測:撰寫 `tests/measure/nfr005_restart.py`,以 Uvicorn 子行程跑測試用 app 工廠、建 3 張卡,終止並回收子行程後用同一個 SQLite 暫存檔重新啟動,記下三張卡的卡片頁是否都還是正常狀態、瀏覽數是否不變,遺失筆數和門檻(0)比較,結果寫進 `specs/plans/001-greeting-card/measurements.md`;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P2:不連正式站(羊.tw 子網域)與 Fly 上的正式 app;上線後的手動煙霧檢查(打開一張測試卡、貼進 LINE 看預覽)由使用者執行,不在 CI 跑(001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § NFR-005
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q71
- [ ] T034 📏 量測:撰寫 `tests/measure/sc008_takedown.py`,以測試用 app 工廠建 1 張卡、先以訪客與爬蟲 User-Agent 各打開一次,站長下架後立刻以 3 個不同來源與爬蟲 User-Agent 再打開,記下每次是否是「這張卡已被移除」、回應是否帶 `Cache-Control: no-store`、head 區與本文是否不含原卡文字,和門檻(100%)比較,結果寫進 `specs/plans/001-greeting-card/measurements.md` 並註明「Cloudflare 快取未量,上線後由使用者確認」;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P2:不連正式站(羊.tw 子網域)與 Fly 上的正式 app;上線後的手動煙霧檢查(打開一張測試卡、貼進 LINE 看預覽)由使用者執行,不在 CI 跑(001-R9)。P6:任何 token、密鑰與站長憑證只放環境變數、CI secret 與 Vaultwarden;要確認時只印長度或 sha256 前 8 碼(001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § SC-008、NFR-008
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q71
- [ ] T035 📏 量測:撰寫 `tests/measure/nfr007_turnstile.py`,以 create_production_app 的組裝、只換成 Cloudflare 官方測試 secret,各送 3 次建卡:一律通過的 secret 記下是否 201,一律失敗的 secret 記下是否 403 `HUMAN_CHECK_FAILED`,siteverify 位址指到本機關閉的 port 記下是否 503 `HUMAN_CHECK_UNAVAILABLE`、token 空白記下是否 400 `HUMAN_CHECK_REQUIRED`,另照 Q75 對同一個組裝打 `GET`、`POST /__test__/clock` 記下狀態碼(門檻:兩者都是 404,測試用時鐘端點不在正式組裝),符合預期的比例和門檻(100%)比較,結果寫進 `specs/plans/001-greeting-card/measurements.md`;只連 Turnstile 官方的 siteverify,不連正式站;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P3:人機驗證在測試中一律用假驗證器;需要碰 Turnstile 時只用官方測試金鑰,正式 secret 不進 repo 與測試(001-R4、001-R9)。P6:任何 token、密鑰與站長憑證只放環境變數、CI secret 與 Vaultwarden;要確認時只印長度或 sha256 前 8 碼(001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § NFR-007
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q5、Q68、Q71、Q75
- [ ] T036 📏 量測:撰寫 `tests/measure/nfr009_plain_text.py`,以 Playwright 在測試用 app 工廠建 5 張三欄含 HTML 標籤與實體字元(例如角括號的 b、img、script 標籤與 &amp;)但不含網址的卡,打開並拆開每張卡,記下卡面三欄的子節點是否都是文字節點、畫面文字是否等於原文、有沒有任何腳本執行或 CSP 違規、`og:title` 解碼後是否等於原文,以及做卡頁回一張預填欄的值是否等於原文,符合的比例和門檻(100%)比較,結果寫進 `specs/plans/001-greeting-card/measurements.md`;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P3:人機驗證在測試中一律用假驗證器;需要碰 Turnstile 時只用官方測試金鑰,正式 secret 不進 repo 與測試(001-R4、001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § NFR-009
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q71
- [ ] T037 📏 量測:撰寫 `tests/measure/nfr010_noindex.py`,對測試用 app 工廠的正常、已被移除、已過期、找不到四種卡片頁與帶 replyTo 的做卡頁,記下回應的 `X-Robots-Tag` 與 HTML 的 robots meta 是否都是 noindex,並對 `/api/cards`(GET)、`/c/`、`/sitemap.xml` 記下是否都沒有列出任何卡片,符合的比例和門檻(100%)比較,結果寫進 `specs/plans/001-greeting-card/measurements.md`;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P2:不連正式站(羊.tw 子網域)與 Fly 上的正式 app;上線後的手動煙霧檢查(打開一張測試卡、貼進 LINE 看預覽)由使用者執行,不在 CI 跑(001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § NFR-010
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q71
- [ ] T038 📏 量測:撰寫 `tests/measure/nfr012_retention.py`,以測試用 app 工廠用 3 個來源各建 1 張卡,時鐘前進 7 天又 1 分鐘後再建 1 張,記下 `creation_logs` 裡 7 天前的筆數(門檻 0)、`creation_logs` 與 `cards` 的每一欄是否都不含原始位址(門檻 0 筆)、做卡頁與卡片頁的 HTML 是否不含原始位址(門檻 0 頁),結果寫進 `specs/plans/001-greeting-card/measurements.md`;護欄:P1:只啟動本機的 Uvicorn 子行程(`127.0.0.1`、隨機 port)與 Behave 測試行程;資料庫用 SpecFormula `embedded` 的暫存 SQLite 檔,量完刪除(001-R9)。P6:任何 token、密鑰與站長憑證只放環境變數、CI secret 與 Vaultwarden;要確認時只印長度或 sha256 前 8 碼(001-R9);判定者:AI(使用者尚未複核)(001-R9)
  - 🧪 `spec.md` § NFR-012
  - 📎 `specs/truth/techstack.md` § 量測護欄;`plan.md` § Q71

**Checkpoint**: `specs/plans/001-greeting-card/measurements.md` 每一項都寫了數字與是否過門檻,沒過的列為待決問題
