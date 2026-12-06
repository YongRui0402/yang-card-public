"""SpecFormula 的 ISA 句型(時間控制、準備一個賀卡、API 呼叫、回應驗證、應該(不)存在一個賀卡)。

這些句型由 `isa.yml` 宣告,SpecFormula 在 before_all 登記成 Behave 的 step,這裡不另寫 Step Definition。
下面的對照表只是讓人看得到每個 Feature File 用到哪個 ISA 指令;實際的接線在 `tests/backend/isa.yml` 與 `environment.py`。
"""

ISA_SENTENCES = {
    "現在時間為": "time_control",
    "準備一個賀卡": "entity_setup",
    "建立一張賀卡 / 記一次瀏覽 / 站長下架一張卡": "api_call",
    "…回應": "response_validate",
    "應該存在一個賀卡": "entity_validate",
    "應該不存在一個賀卡": "entity_non_existence_validate",
}
