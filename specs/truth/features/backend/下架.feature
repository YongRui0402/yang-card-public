Feature: 站長下架賀卡
  站長帶著站長憑證,以卡片識別碼呼叫下架 API,卡片變成已被移除;資料保留,之後打開只看到「這張卡已被移除」。
  沒有站長憑證或憑證不對的下架被拒絕,卡片維持原狀;識別碼不存在時回報找不到這張卡。

  Background:
    Given 節日 "羊年" 的卡片失效時間是台灣時間 "2027-03-31 23:59",模板有:
      | 模板       |
      | 羊咩咩拜年 |
      | 金羊納福   |
      | 三羊開泰   |
    And 現在時間為 "2027-01-25T12:05:00+08:00"
    And 準備一個賀卡, with table:
      | cardId                 | templateId  | toName   | fromName | blessing           | views | removed | createdAt                 |
      | tax-bureau-card-000001 | golden-yang | 全體市民 | 國稅局   | 新年退稅請盡快辦理 | 1     | 0       | 2027-01-25T11:00:00+08:00 |

  Rule: 沒有站長憑證或憑證不對的下架,卡片必須維持原狀

    @001-旅程4 @001-US3-BE-24 @001-FR-016
    Example: 路人想下架國稅局的卡
      When (No Actor) 站長下架一張卡, call table:
        | P:cardId               |
        | tax-bureau-card-000001 |
      Then 應該存在一個賀卡, with table:
        | cardId                 | removed |
        | tax-bureau-card-000001 | 0       |

    @001-規格 @001-US3-BE-41 @001-FR-016
    Example: 路人拿錯的憑證想下架國稅局的卡
      When (UID="$路人.token") 站長下架一張卡, call table:
        | P:cardId               |
        | tax-bureau-card-000001 |
      Then 應該存在一個賀卡, with table:
        | cardId                 | removed |
        | tax-bureau-card-000001 | 0       |

  Rule: 沒有站長憑證或憑證不對的下架,必須回原因

    @001-旅程4 @001-US3-BE-25 @001-FR-016
    Example: 路人想下架國稅局的卡
      When (No Actor) 站長下架一張卡, call table:
        | P:cardId               |
        | tax-bureau-card-000001 |
      Then 站長下架一張卡(401)回應, with table:
        | code                     | message      |
        | ADMIN_CREDENTIAL_MISSING | 沒有站長權限 |

    @001-規格 @001-US3-BE-42 @001-FR-016
    Example: 路人拿錯的憑證想下架國稅局的卡
      When (UID="$路人.token") 站長下架一張卡, call table:
        | P:cardId               |
        | tax-bureau-card-000001 |
      Then 站長下架一張卡(403)回應, with table:
        | code                     | message      |
        | ADMIN_CREDENTIAL_INVALID | 沒有站長權限 |

  Rule: 站長下架後,卡片必須變成已被移除

    @001-旅程4 @001-US3-BE-26 @001-FR-016
    Example: 站長下架國稅局的卡
      When (UID="$站長.token") 站長下架一張卡, call table:
        | P:cardId               |
        | tax-bureau-card-000001 |
      Then 站長下架一張卡(200)回應, with table:
        | cardId                 | status  |
        | tax-bureau-card-000001 | removed |
      And 應該存在一個賀卡, with table:
        | cardId                 | removed | toName   | fromName | blessing           |
        | tax-bureau-card-000001 | 1       | 全體市民 | 國稅局   | 新年退稅請盡快辦理 |

  Rule: 站長下架不存在的卡,必須回找不到這張卡

    @001-規格 @001-US3-BE-43 @001-FR-016
    Example: 站長打錯識別碼
      When (UID="$站長.token") 站長下架一張卡, call table:
        | P:cardId               |
        | no-such-card-000000001 |
      Then 站長下架一張卡(404)回應, with table:
        | code           | message      |
        | CARD_NOT_FOUND | 找不到這張卡 |
