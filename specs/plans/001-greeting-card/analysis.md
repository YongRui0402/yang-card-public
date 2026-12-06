# 跨產出物分析: 羊年賀卡

**Feature**: [spec.md](./spec.md) | **Tasks**: [tasks.md](./tasks.md) | **Constitution**: `constitution/`

## 判定

**最新一輪:第 2 輪(2026-12-07)— ✅ 可以進 `/implement`**

沒有未解決的 CRITICAL 或 HIGH;剩 1 個 MEDIUM(A6),不擋實作,留給 `/design-verify` 量測後回寫設計文件。

## 檢查範圍

| 產出物 | 產出的步驟 |
|---|---|
| `spec.md` | `/specify` |
| `features/acceptance/greeting-card.feature` | `/spec-by-example` |
| `research.md`、`specs/truth/techstack.md` | `/technical-research` |
| `truth-changes.md` | 各列的登記者 |
| `plan.md`、`features/系統分析假設.md` | `/system-analysis` |
| `specs/truth/contracts/card.openapi.yaml`、`specs/truth/contracts/turnstile.openapi.yaml` | `/api-plan` |
| `specs/truth/data/card.dbml` | `/data-plan` |
| `specs/truth/design/backend.md` | `/design-plan` |
| `ui/` | `/ui-plan` |
| `deploy/` | `/deploy-plan` |
| `specs/truth/features/backend/`、`specs/truth/features/frontend/` 的 Feature File 與 dsl.md,`features/退回清單.md`、`features/介面欄位盤點.md` | `/dsl-refine` |
| `tasks.md` | `/tasks` |
| `constitution/dsl-refine/feature.md` | `/constitution` |

---

## 第 1 輪(2026-12-07)

### 前置檢查

| 腳本 | 結果 |
|---|---|
| `analyze/scripts/check_truth_changes.py` | ✅ 通過(清單與 git 一致;spec.md 沒有 CH) |
| `specify/scripts/check_spec.py` | ✅ 通過 |
| `spec-by-example/scripts/check_acceptance.py` | ✅ 通過 |
| `system-analysis/scripts/check_plan.py` | ✅ 通過 |
| `tasks/scripts/check_tasks.py` | ✅ 通過 |
| `design-plan/scripts/check_design.py` | ✅ 通過 |
| `analyze/scripts/check_design_links.py` | ✅ 通過 |

### 問題

| ID | 類別 | 嚴重度 | 位置 | 摘要 | 回哪一步 |
|---|---|---|---|---|---|
| A1 | 遺漏 | HIGH | `spec.md` § 使用者故事 1 驗收情境 1、使用者故事 2 驗收情境 3、使用者故事 3 驗收情境 4;`plan.md` § Q68;`tasks.md` § T014、T017、T020;`specs/truth/contracts/card.openapi.yaml` § `takedownCard` 的 `'404'` | spec.md 要「看到這 3 個模板可以選」(FR-001)、「改掉預填的名字後送出,仍記錄為回覆原卡」、「站長要下架的識別碼不存在,系統回報找不到這張卡」;7 個 Feature File 沒有任何 Example 走到這三件事(`下架.feature` 只有 US3-BE-24~26,`做卡.feature` 沒有斷言模板清單,`回一張.feature` 只送出沒改過名字的卡)。Q68 列出的沒有 Scenario 保護、照契約做的行為點名了驗收情境 5、6、7,沒有這三個;T014 只補 `ADMIN_CREDENTIAL_INVALID` 與 ADMIN_TOKEN 未設定,沒有 `CARD_NOT_FOUND`,T017、T020 也沒寫。照 `/bdd` Green 只寫剛好讓 Scenario 通過的程式碼,這三個驗收情境做不出來或測不到 | `/tasks` |
| A2 | 遺漏 | MEDIUM | `features/系統分析假設.md` § 前端 的「測試用時鐘端點」列;`specs/truth/features/frontend/dsl.md` § 介面來源「測試用時鐘端點」列;`tasks.md` § T017、Phase 11 | 假設寫「正式的 `create_production_app` 不掛,部署的 app 打這兩條路徑一律 404」,前端 dsl.md 寫「只掛在測試用 app 工廠」;T017 在 `app/testing.py` 掛這個端點,但沒有任何任務或 Scenario 確認正式組裝打 `GET`、`POST /__test__/clock` 是 404。這個端點能任意設定伺服器時間,漏進正式環境就能繞過 FR-008、FR-009 的失效時間與 NFR-006 的速率視窗;照設計不該出錯,所以給 MEDIUM,但要有一個量測把它釘住 | `/tasks` |
| A3 | 矛盾 | MEDIUM | `research.md` § R7;`spec.md` § FR-006 與 2026-12-06 釐清最後一題;`specs/truth/contracts/card.openapi.yaml` § `getCardPage` 說明;`plan.md` § Q54 | R7 的決策寫「瀏覽數…頁面載入後由前端 JS 呼叫一次『記一次瀏覽』的 API」;spec.md 釐清與 Q54(b) 改成「瀏覽數在拆開紅包時才加 1」,契約寫「瀏覽數由收件人拆開紅包時,前端 JS 呼叫一次 `recordCardView`」。照 R7 做,只打開沒拆紅包也會計數;Feature File(US3-FE-25、US1-FE-14 的 ③ 恰好一次)與契約都釘住拆開才記,實作不會照 R7 做錯,所以給 MEDIUM 不給 HIGH | `/technical-research` |
| A4 | 矛盾 | LOW | `research.md` § R8、R4;`features/系統分析假設.md` § 前端 的「兩個端點的 runner」列;`plan.md` § Q69;`specs/truth/features/backend/dsl.md` § 測試接縫 | R8 寫「前端的 BDD…和後端共用同一個 Behave 執行」,假設與 Q69 定成前端、後端、acceptance 各一個 Behave 行程與 runner 類別;R4 寫假驗證器「由情境決定『通過』或『不通過』」,dsl.md 與 T005 的假驗證器一律通過、驗證失敗走 T035 的官方測試金鑰。產品行為不受影響,照 tasks 做 | `/technical-research` |
| A5 | 矛盾 | LOW | `plan.md` § Project Structure 的 Source Code 樹;`plan.md` § Q14、Q69;`tasks.md` § T001b、T002、T004 | Source Code 樹寫 repo 根目錄的 `Dockerfile`、`tests/isa.yml`、`tests/environment.py`、`tests/features/`;Q14 定 `deploy/Dockerfile`,Q69 與 T001b、T004 定 `tests/backend/isa.yml`、`tests/<端點>/environment.py`,Feature File 直接從 `specs/truth/features/` 讀、不複製。照 tasks 做,樹是舊的說明 | `/system-analysis` |
| A6 | 遺漏 | MEDIUM | `specs/truth/design/backend.md` § 5.1 模組表 模4;`specs/truth/features/backend/dsl.md` § 介面來源「測試用的 app 工廠」列;`tasks.md` § T005、T017 | 模4 的程式位置只有 `app/routes/`、`app/services/`、`app/main.py`,設計文件沒有測試組裝(`create_test_app`、`/__test__/clock`)也沒有 `app/settings.py`;後端 dsl.md 註明「設計文件只寫了正式環境的 `create_production_app`」,T005 新增 `app/settings.py`、`app/testing.py`,T017 在 `app/testing.py` 掛時鐘端點。不擋實作,但 design-verify 會把它們量成「建了而設計沒有」,測試組裝與正式組裝的界線也沒有寫進設計 | `/design-plan` |

### 追溯缺口

只列有缺口的需求;其餘需求從規格檔到任務都接得上。

| 需求 | 規格檔元素 | 任務 | 缺口 |
|---|---|---|---|
| FR-001 列出模板(US1 驗收情境 1) | `card.openapi.yaml` § `getMakeCardPage`;`ui/index.html` § `#tpl-picker` | T017(⚙ 有 `#tpl-picker`,但沒有 Scenario 斷言 3 個模板,也不在 Q68 清單) | A1 |
| FR-012 改名後仍記錄回覆(US2 驗收情境 3) | `card.openapi.yaml` § `CreateCardRequest.replyToCardId` | T020(只寫回一張送出帶 `replyToCardId`,沒有改名的情況) | A1 |
| FR-016 下架不存在的卡(US3 驗收情境 4) | `card.openapi.yaml` § `takedownCard` 的 `'404'` | 無(T014 的補做清單沒有 `CARD_NOT_FOUND`) | A1 |

### 修正順序

1. `/technical-research` 把 R7 的記瀏覽時機改成拆開紅包時(A3)、R8 改成各端點各一個 Behave 行程、R4 改成假驗證器一律通過、驗證失敗走官方測試金鑰(A4);只改 research.md,techstack.md 不受影響
2. `/system-analysis` 把 Project Structure 的 Source Code 樹對齊 Q14、Q69(A5)
3. `/design-plan` 在模4 補上 `app/settings.py` 與測試組裝(`app/testing.py` 的 `create_test_app`、`/__test__/clock` 只在測試組裝)(A6);也可以留給 design-verify 量測後回寫
4. `/tasks` 把 US1 驗收情境 1、US2 驗收情境 3、US3 驗收情境 4 寫進 Q68 的清單與 T014(`CARD_NOT_FOUND`)、T017(列出全部模板)、T020(改名後仍帶 `replyToCardId`)的補做說明(A1);加一個確認正式組裝打 `/__test__/clock` 回 404 的量測(A2)
5. 重跑 `/analyze`

---

## 第 2 輪(2026-12-07)

### 前置檢查

| 腳本 | 結果 |
|---|---|
| `analyze/scripts/check_truth_changes.py` | ✅ 通過(清單與 git 一致;spec.md 沒有 CH) |
| `specify/scripts/check_spec.py` | ✅ 通過 |
| `spec-by-example/scripts/check_acceptance.py` | ✅ 通過 |
| `system-analysis/scripts/check_plan.py` | ✅ 通過 |
| `tasks/scripts/check_tasks.py` | ✅ 通過 |
| `design-plan/scripts/check_design.py` | ✅ 通過 |
| `analyze/scripts/check_design_links.py` | ✅ 通過 |

### 上一輪的問題

| ID | 狀態 | 依據 |
|---|---|---|
| A1 | ✅ 已修正 | `plan.md` § Q75 比照 Q68(b);`tasks.md` § T014 補 404 `CARD_NOT_FOUND`(US3 驗收情境 4)、T017 補做卡頁列出全部 3 個模板(US1 驗收情境 1)、T020 補改名後仍帶 `replyToCardId`(US2 驗收情境 3) |
| A2 | ✅ 已修正 | `tasks.md` § T035 對 `create_production_app` 的組裝打 `GET`、`POST /__test__/clock`,門檻兩者都是 404;`plan.md` § Q75 |
| A3 | ✅ 已修正 | `research.md` § R7 改成收件人拆開紅包時才呼叫記一次瀏覽,與 spec.md FR-006、契約 `getCardPage` 一致 |
| A4 | ✅ 已修正 | `research.md` § R8 改成前端、後端與 acceptance 各一個 Behave 行程與 runner(Q69);§ R4 改成假驗證器一律通過、失敗情況以官方測試金鑰在 📏 量測(T035) |
| A5 | ✅ 已修正 | `plan.md` § Project Structure 的 Source Code 樹改成 `deploy/Dockerfile`(Q14)與 `tests/backend/`、`tests/frontend/`、`tests/acceptance/`、`tests/measure/`(Q69、Q71) |
| A6 | ❌ 仍存在 | `specs/truth/design/backend.md` § 5.1 模4 仍沒有 `app/settings.py` 與測試組裝;不擋實作,交給 `/design-verify` 量測後回寫 |

### 修正順序

1. `/design-plan` 或 `/design-verify` 在模4 補上 `app/settings.py` 與測試組裝(`create_test_app`、`/__test__/clock` 只在測試組裝)(A6);`/implement` 的 design-verify 會量到它,在那時一併回寫
2. 重跑 `/analyze`(只在上游再有改動時)
