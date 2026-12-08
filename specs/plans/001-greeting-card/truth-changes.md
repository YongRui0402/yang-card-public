# Truth 變更清單:001-greeting-card

> 這次迭代對 `specs/truth/` 的每一項新增、修改、刪除。改 Truth 的 Skill 改完就各自追加一列;下游的 Skill 以這份清單得知上游改了什麼。
> Truth 檔寫相對於 `specs/truth` 的路徑;元素寫改到的最小單位,整份新增或刪除的檔寫 `(整個檔)`;動作只用 ADD、MODIFY、DELETE。
> 依據寫這次 Plan 的編號:修改或刪除既有的 Rule、刪除契約或資料的元素,要有 spec.md「對既有行為的變更」的 CH;`techstack.md` 寫研究項(R1);其餘寫需求編號(FR、NFR、SC)。

| Truth 檔 | 元素 | 動作 | 登記者 | 依據 |
|---|---|---|---|---|
| `techstack.md` | (整個檔) | ADD | technical-research | R1、R2、R3、R4、R5、R6、R7、R8、R9、R10 |
| `contracts/turnstile.openapi.yaml` | (整個檔) | ADD | api-plan | NFR-007 |
| `contracts/card.openapi.yaml` | (整個檔) | ADD | api-plan | FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-008、FR-009、FR-010、FR-011、FR-012、FR-013、FR-014、FR-015、FR-016、FR-017、NFR-001、NFR-003、NFR-006、NFR-007、NFR-008、NFR-009、NFR-010、NFR-012、SC-003、SC-005、SC-006、SC-007、SC-008 |
| `design/backend.md` | (整個檔) | ADD | design-plan | FR-002、FR-003、FR-004、FR-005、FR-006、FR-008、FR-009、FR-010、FR-011、FR-012、FR-014、FR-015、FR-016、FR-017、NFR-001、NFR-005、NFR-006、NFR-007、NFR-008、NFR-009、NFR-010、NFR-012 |
| `data/card.dbml` | (整個檔) | ADD | data-plan | FR-001、FR-002、FR-005、FR-006、FR-008、FR-009、FR-010、FR-011、FR-012、FR-013、FR-016、FR-017、NFR-001、NFR-005、NFR-006、NFR-012、SC-005、SC-007 |
| `features/backend/建卡.feature` | (整個檔) | ADD | dsl-refine | FR-002、FR-003、FR-004、FR-009、FR-012、FR-014、NFR-006 |
| `features/backend/卡片預覽.feature` | (整個檔) | ADD | dsl-refine | FR-010、FR-017、NFR-009 |
| `features/backend/瀏覽數.feature` | (整個檔) | ADD | dsl-refine | FR-006、FR-008、FR-017 |
| `features/backend/下架.feature` | (整個檔) | ADD | dsl-refine | FR-016 |
| `features/backend/dsl.md` | (整個檔) | ADD | dsl-refine | FR-002、FR-003、FR-004、FR-006、FR-008、FR-009、FR-010、FR-012、FR-014、FR-016、FR-017、NFR-006、NFR-009 |
| `features/frontend/做卡.feature` | (整個檔) | ADD | dsl-refine | FR-001、FR-002、FR-003、FR-004、FR-009、FR-014、NFR-006 |
| `features/frontend/看卡.feature` | (整個檔) | ADD | dsl-refine | FR-005、FR-006、FR-007、FR-008、FR-011、FR-015、FR-017、NFR-009 |
| `features/frontend/回一張.feature` | (整個檔) | ADD | dsl-refine | FR-011、FR-012 |
| `features/frontend/dsl.md` | (整個檔) | ADD | dsl-refine | FR-001、FR-002、FR-003、FR-004、FR-005、FR-006、FR-007、FR-008、FR-009、FR-011、FR-012、FR-014、FR-015、FR-017、NFR-006、NFR-009 |
