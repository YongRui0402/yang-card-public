// 做卡頁的互動(正式版放 app/static/,同源載入,符合 CSP)。
// 使用者文字一律 textContent 或表單的 value;固定圖形由 Art 寫入。
document.addEventListener("DOMContentLoaded", () => {
  const $ = (id) => document.getElementById(id);
  const festival = Proto.load("festival");
  const templates = Proto.load("templates").sort((a, b) => a.sortOrder - b.sortOrder);
  const form = $("maker");
  const card = $("card");
  const stage = $("make-stage");
  const fields = { toName: $("toName"), fromName: $("fromName"), blessing: $("blessing") };
  const TOKEN = "XXXX.DUMMY.TOKEN.XXXX";

  // 錯誤碼 → 畫面狀態;同一句訊息的錯誤碼共用一個狀態,其餘照原樣顯示回應的 message
  const STATE_OF = {
    TO_NAME_REQUIRED: "to-name-required",
    FROM_NAME_REQUIRED: "from-name-required",
    BLESSING_REQUIRED: "blessing-required",
    TO_NAME_TOO_LONG: "to-name-too-long",
    FROM_NAME_TOO_LONG: "from-name-too-long",
    BLESSING_TOO_LONG: "blessing-too-long",
    CONTACT_INFO_NOT_ALLOWED: "contact-info-not-allowed",
    HUMAN_CHECK_REQUIRED: "human-check-required",
    HUMAN_CHECK_FAILED: "human-check-failed",
    HUMAN_CHECK_MISCONFIGURED: "human-check-unavailable",
    HUMAN_CHECK_UNAVAILABLE: "human-check-unavailable",
    RATE_LIMITED_PER_MINUTE: "rate-limited",
    RATE_LIMITED_PER_DAY: "rate-limited",
    REPLY_TARGET_REMOVED: "reply-target-removed",
    REPLY_TARGET_EXPIRED: "reply-target-expired",
  };

  let replyTarget = null;
  let base = "normal";
  let token = null;
  let checkRound = 0;
  let focused = null;
  let invalidField = null;

  // 選模板:只列名稱與配色(配色依 templateId 寫在 style.css,001-Q51);名稱用 textContent
  templates.forEach((t, i) => {
    const label = document.createElement("label");
    label.className = `tpl-option tpl-${t.templateId}`;
    const input = document.createElement("input");
    Object.assign(input, { type: "radio", name: "templateId", value: t.templateId, className: "sr-only", checked: i === 0 });
    const swatch = document.createElement("span");
    swatch.className = "tpl-swatch";
    swatch.setAttribute("aria-hidden", "true");
    const name = document.createElement("span");
    name.textContent = t.name;
    label.append(input, swatch, name);
    $("tpl-picker").append(label);
  });
  const templateId = () => form.elements.templateId.value;
  const selectTemplate = (id) => {
    form.querySelectorAll("input[name=templateId]").forEach((input) => { input.checked = input.value === id; });
  };

  // 選模板時卡面立刻換成那個模板的畫法,紅包袋的紅跟著微調
  const renderTemplate = () => {
    Proto.applyTemplate(card, templateId());
    stage.className = `make-stage tpl-${templateId()}`;
    form.querySelectorAll(".tpl-option").forEach((label) => {
      label.classList.toggle("is-selected", label.querySelector("input").checked);
    });
  };

  // 卡上的字跟著長:名字的寬度、祝福的高度與字級(只是版面尺寸;CSSOM 不受 CSP 的 style-src 限制)
  const fitBlessing = () => {
    fields.blessing.style.height = "auto";
    fields.blessing.style.height = `${fields.blessing.scrollHeight}px`;
  };
  // 字級用 cqw、由祝福框繼承給 textarea:換了字級或模板之後,瀏覽器要過幾個畫格才把新字級算到 textarea(實測 2~4 格);
  // 接下來約 0.2 秒每個畫格再量一次,祝福框才不會比字高、把字往上推到主圖上
  let refit = 0;
  const refitBlessing = () => {
    cancelAnimationFrame(refit);
    let frames = 12;
    const step = () => {
      fitBlessing();
      if (--frames > 0) refit = requestAnimationFrame(step);
    };
    refit = requestAnimationFrame(step);
  };
  const autosize = () => {
    ["toName", "fromName"].forEach((key) => {
      const el = fields[key];
      const chars = Proto.length(el.value || el.placeholder);
      el.style.width = `${Math.min(Math.max(chars, 2), 14) + 1.5}em`;
    });
    $("pocket-to").dataset.size = Proto.nameSize(fields.toName.value || fields.toName.placeholder);
    $("card-from").dataset.size = Proto.nameSize(fields.fromName.value || fields.fromName.placeholder);
    $("blessing-box").dataset.size = Proto.blessingSize(fields.blessing.value || fields.blessing.placeholder);
    fitBlessing();
    refitBlessing();
  };

  // 字數(以字素計,001-Q34):只在寫那一欄、那一欄被標紅或超過上限時出現,不擋輸入
  const renderCounter = () => {
    const over = Object.keys(fields).find((key) => Proto.length(fields[key].value.trim()) > LIMITS[key]);
    const key = focused ?? invalidField ?? over;
    if (!key) {
      $("counter").textContent = "";
      $("counter").classList.remove("is-over");
      return;
    }
    const count = Proto.length(fields[key].value.trim());
    $("counter").textContent = `${FIELD_LABEL[key]} ${count}/${LIMITS[key]}`;
    $("counter").classList.toggle("is-over", count > LIMITS[key]);
  };

  const show = (state) => {
    Proto.showState(state);
    $("submit").disabled = state === "submitting";
    $("submit").textContent = state === "submitting" ? "包紅包中…" : "包好紅包,傳給親友";
    Object.entries(fields).forEach(([key, el]) => {
      el.setAttribute("aria-invalid", invalidField === key ? "true" : "false");
    });
    renderCounter();
  };

  // 失敗:顯示回應的 message,依回應的 field 標出那一欄(001-Q44、001-Q49)
  const showError = (body) => {
    if (body.code === "FESTIVAL_ENDED") return showEnded(body.message);
    const state = STATE_OF[body.code] ?? "error";
    document.querySelector(`[data-state="${state}"]`).textContent = body.message;
    invalidField = body.field ?? null;
    show(state);
    if (invalidField) fields[invalidField].focus();
  };
  const failure = (code) => ({ code, message: MESSAGES[code] });

  // Turnstile 佔位:interaction-only,一般使用者無感,約一秒後自動通過;token 只能用一次
  const startHumanCheck = () => {
    const round = ++checkRound;
    token = null;
    $("human-check").classList.remove("is-done");
    $("human-check-text").textContent = "人機驗證中…";
    Proto.later(1200, () => {
      if (round !== checkRound) return;
      token = TOKEN;
      $("human-check").classList.add("is-done");
      $("human-check-text").textContent = "已通過人機驗證";
    });
  };

  const setReply = (target) => {
    replyTarget = target;
    base = target ? "reply" : "normal";
    document.title = target && target.fromName ? `回一張給${target.fromName}|羊.tw` : `做一張${festival.name}賀卡|羊.tw`;
  };

  const fillForm = (sample) => {
    if (!sample) return;
    selectTemplate(sample.templateId);
    Object.keys(fields).forEach((key) => { fields[key].value = sample[key]; });
  };

  const showCreated = (result, made) => {
    $("done-hb").className = `hb tpl-${made.templateId}`;
    $("done-hb").querySelector("[data-hb-to]").textContent = made.toName;
    $("done-to").dataset.size = Proto.nameSize(made.toName);
    $("share-url").value = result.shareUrl;
    $("open-card").href = `card.html?id=${encodeURIComponent(result.cardId)}`;
    $("copied").textContent = `複製連結,貼進 LINE 傳給${made.toName}`;
    $("copied").dataset.to = made.toName;
    document.title = `${Proto.cardTitle(made, festival)}|羊.tw`;
    Proto.showState("created");
    window.scrollTo(0, 0);
  };

  const showEnded = (message) => {
    $("ended-title").textContent = message ?? `${festival.name}賀卡活動已結束`;
    Proto.showState("ended");
  };

  form.addEventListener("change", (event) => {
    if (event.target.name !== "templateId") return;
    renderTemplate();
    autosize(); // 每個模板的字級與行高不同
  });
  form.addEventListener("input", (event) => {
    autosize();
    if (event.target.name === invalidField) invalidField = null;
    const current = document.body.dataset.current;
    if (current !== base && current !== "submitting" && !current.startsWith("reply-target")) show(base);
    else show(current);
  });
  Object.entries(fields).forEach(([key, el]) => {
    el.addEventListener("focus", () => { focused = key; renderCounter(); });
    el.addEventListener("blur", () => { focused = null; renderCounter(); });
  });
  // 名字欄按 Enter 不送出:收件人跳到祝福,署名收起鍵盤
  fields.toName.addEventListener("keydown", (event) => {
    if (event.key === "Enter") { event.preventDefault(); fields.blessing.focus(); }
  });
  fields.fromName.addEventListener("keydown", (event) => {
    if (event.key === "Enter") { event.preventDefault(); fields.fromName.blur(); }
  });

  const submit = () => {
    if (document.body.dataset.current === "submitting") return;
    // 人機驗證還沒完成:不送請求(001-Q37)
    if (!token) return showError(failure("HUMAN_CHECK_REQUIRED"));
    const request = {
      templateId: templateId(),
      toName: fields.toName.value,
      fromName: fields.fromName.value,
      blessing: fields.blessing.value,
      turnstileToken: token,
      ...(replyTarget ? { replyToCardId: replyTarget.cardId } : {}),
    };
    invalidField = null;
    show("submitting");
    Proto.later(900, () => {
      const response = Api.createCard(request);
      startHumanCheck();
      if (response.status === 201) {
        const made = Proto.load("cards").find((c) => c.cardId === response.body.cardId);
        return showCreated(response.body, made);
      }
      showError(response.body);
    });
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    submit();
  });

  // 原卡被下架或過期:使用者按了才拿掉回覆關係,填的字不動,直接再送一次(001-Q31)
  $("drop-reply").addEventListener("click", () => {
    setReply(null);
    submit();
  });

  $("copy").addEventListener("click", () => {
    const done = () => { $("copied").textContent = `已複製,貼進 LINE 傳給${$("copied").dataset.to}吧`; };
    $("share-url").select();
    if (navigator.clipboard) navigator.clipboard.writeText($("share-url").value).then(done, done);
    else done();
  });

  const start = (state) => {
    renderTemplate();
    autosize();
    show(state);
  };

  // 狀態總覽指定的狀態:照驗收情境填好內容,錯誤一樣經過模擬後端拿到契約的 message
  const forced = Proto.param("state");
  const cards = Proto.load("cards");
  if (forced) {
    const viaApi = (sample, extra = {}) => {
      fillForm(sample);
      start(base);
      startHumanCheck();
      showError(Api.createCard({ ...sample, turnstileToken: TOKEN, ...extra }).body);
    };
    const viaCode = (sample, code) => {
      fillForm(sample);
      start(base);
      if (code !== "HUMAN_CHECK_REQUIRED") startHumanCheck();
      showError(failure(code));
    };
    const runs = {
      reply: () => {
        setReply(cards[0]);
        fields.toName.value = cards[0].fromName;
        fields.fromName.value = cards[0].toName;
        start("reply");
        startHumanCheck();
      },
      submitting: () => { fillForm(SAMPLES.journey1); start("submitting"); },
      "to-name-required": () => viaApi(SAMPLES.toBlank),
      "from-name-required": () => viaApi(SAMPLES.fromBlank),
      "blessing-required": () => viaApi(SAMPLES.blessingBlank),
      "to-name-too-long": () => viaApi(SAMPLES.toLong),
      "from-name-too-long": () => viaApi(SAMPLES.fromLong),
      "blessing-too-long": () => viaApi(SAMPLES.blessingLong),
      "contact-info-not-allowed": () => viaApi(SAMPLES.contactBlessing),
      "human-check-required": () => viaCode(SAMPLES.journey1, "HUMAN_CHECK_REQUIRED"),
      "human-check-failed": () => viaCode(SAMPLES.journey1, "HUMAN_CHECK_FAILED"),
      "human-check-unavailable": () => viaCode(SAMPLES.journey1, "HUMAN_CHECK_UNAVAILABLE"),
      "rate-limited": () => viaCode(SAMPLES.journey3, "RATE_LIMITED_PER_MINUTE"),
      // 回一張指到旅程 4 那張已被下架的卡:模擬後端照檢查順序回 REPLY_TARGET_REMOVED
      "reply-target-removed": () => { setReply(cards[1]); viaApi(SAMPLES.replyJourney4, { replyToCardId: cards[1].cardId }); },
      "reply-target-expired": () => { setReply(cards[0]); viaCode(SAMPLES.replyJourney1, "REPLY_TARGET_EXPIRED"); },
      // 其他錯誤以「找不到要回覆的卡」為例:回應的 message 照原樣顯示
      error: () => { setReply({ cardId: "Hk3vQ9xLm2Pw7RtY5cBn8A" }); viaApi(SAMPLES.replyJourney1, { replyToCardId: "Hk3vQ9xLm2Pw7RtY5cBn8A" }); },
      offline: () => { fillForm(SAMPLES.journey1); start("offline"); startHumanCheck(); },
      created: () => {
        renderTemplate();
        showCreated({ cardId: cards[0].cardId, shareUrl: `${SITE_ORIGIN}/c/${cards[0].cardId}` }, cards[0]);
      },
      ended: () => showEnded(),
    };
    (runs[forced] ?? (() => { start("normal"); startHumanCheck(); }))();
    return;
  }

  if (Api.festivalEnded()) return showEnded();
  // 回一張:原卡是正常狀態才預填;不存在、已被移除或已過期一律忽略(001-Q7)
  const replyTo = Proto.param("replyTo");
  if (replyTo) {
    const { state, card: original } = Api.cardState(replyTo);
    if (state === "normal") {
      setReply(original);
      fields.toName.value = original.fromName;
      fields.fromName.value = original.toName;
    }
  }
  start(base);
  startHumanCheck();
});
