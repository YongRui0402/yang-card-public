# 第三題證據(yang-card 001 補展開,分支 bot-claude/4-reexpand-001)

| 資料夾 | 什麼時候跑的 | 結果 |
|---|---|---|
| baseline/ | 補展開之前(main 30f07a6) | 後端 26、前端 30 全綠 |
| red-測試接上之前/ | Feature File 補完(c03b513),步驟與產品都還沒改 | 後端 78:24 failed、2 error;前端 73:24 failed、15 error、9 undefined |
| red-測試接上之後/ | 記號代換、路人.token、新步驟接上,產品還沒改(前端是把電話判斷換回 30f07a6 的版本再跑) | 後端 78:3 failed(1 個是 Feature File 誤寫 401,2 個是產品漏擋 8 位數字電話);前端 73:0 failed |
| green/ | 照 gherkin-and-dsl 評審修完之後(本 README 所在的 commit);acceptance.log 是 39c7aa9 | 後端 78、前端 73、總驗收 5 全綠 |
| coverage/ | 改進前後的 check_spec_coverage | 改進前缺 FR-001、003、004、007、013;改進後 0 缺 |
| sc006/ | 電話判斷改前改後的 SC-006 量測 | 都是釣魚 27/27、一般祝福語 65 句誤擋 0 |
| 對照組/ | 暫時改壞一處產品碼、只跑對應的 Example、跑完 git checkout 還原 | 7 組都轉紅(見下表) |

## 對照組紅燈

新 Example 有一半在產品沒改時就綠了(產品早就做到)。抽 7 條,暫時改壞產品,確認測試抓得到:

| 改壞的地方 | 跑的 Example | 斷言 |
|---|---|---|
| 下架不比對憑證(admin_api.py) | 001-US3-BE-41、BE-42 | removed 應為 0 實際 1;應 403 實際 200 |
| 打開卡片頁也記瀏覽(pages.py) | 001-US1-BE-39 | views 應為 0 實際 1 |
| og:title 不跳脫(card.html) | 001-US1-BE-40 | og:title 不等於預期的標題 |
| 祝福不跳脫(card.html) | 001-US1-FE-40 | 卡面是 '恭喜alert(1)',應為原樣文字 |
| 找不到的頁面標題寫錯(pages.py) | 001-US1-FE-42 | h1 是 '找不到',應為 '找不到這張卡' |
| 做卡頁只列兩個模板(make.html) | 001-US1-FE-31 | 模板選項少了三羊開泰 |
| 同一分頁用 sessionStorage 去重瀏覽數(app.js) | 001-US1-FE-38(重新整理後再拆) | When 等不到 #views(第三次拆開沒有記瀏覽) |
