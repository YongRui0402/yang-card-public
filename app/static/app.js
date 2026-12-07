// 前端的互動(同源載入,符合 CSP;不寫 inline script):做卡頁的送出與 Turnstile、卡片頁的拆開紅包與瀏覽數回報。
// 使用者文字一律 textContent 或表單的 value,不用 innerHTML(001-NFR-009);固定圖形由 art.js 的 Art 寫入。
(() => {
  const $ = (id) => document.getElementById(id);
  const LIMITS = { toName: 12, fromName: 12, blessing: 50 };
  // 字數提示用的欄位稱呼(卡面說法,不用「給誰」「從誰」)
  const FIELD_LABEL = { toName: "收件人", fromName: "你的名字", blessing: "祝福" };
  // 只有前端自己產生的訊息;其餘一律顯示回應的 message(契約 x-messages 原文,001-Q44、001-Q49)
  const MESSAGES = { HUMAN_CHECK_REQUIRED: "請先完成人機驗證" };

  // data-state="x":只在狀態 x 顯示;data-in="x y z":在列出的任一個狀態都顯示(同一張卡跨好幾個狀態)
  const showState = (name) => {
    document.querySelectorAll("[data-state]").forEach((el) => { el.hidden = el.dataset.state !== name; });
    document.querySelectorAll("[data-in]").forEach((el) => { el.hidden = !el.dataset.in.split(/\s+/).includes(name); });
    document.body.dataset.current = name;
  };

  // 長度以使用者看到的字計:一個 emoji(含膚色與 ZWJ 組合)算一個字(001-Q34)
  const length = (text) => {
    if (typeof Intl !== "undefined" && Intl.Segmenter) {
      return [...new Intl.Segmenter("zh-Hant", { granularity: "grapheme" }).segment(text)].length;
    }
    return Array.from(text).length;
  };
  // 祝福越長字越小,50 個字也放得進卡面(只是版面尺寸)
  const blessingSize = (text) => {
    const n = length(text.trim());
    if (n <= 10) return "s";
    if (n <= 20) return "m";
    if (n <= 34) return "l";
    return "xl";
  };
  // 紅包袋與卡面上的名字:越長字越小(12 個字也放得下,001-Q63、Q66)
  const nameSize = (text) => {
    const n = length(text.trim());
    if (n <= 4) return "s";
    if (n <= 7) return "m";
    return "l";
  };
  // 把卡面換成某個模板:固定圖形由 Art 寫入,使用者文字不經過這裡
  const applyTemplate = (root, templateId) => {
    root.className = root.className.replace(/\btpl-[\w-]+/g, "").trim();
    root.classList.add(`tpl-${templateId}`);
    root.dataset.template = templateId;
    root.querySelector("[data-card-decor]").innerHTML = Art.decor(templateId);
    root.querySelector("[data-card-art]").innerHTML = Art.illustration(templateId);
  };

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

  // ---------- 做卡頁 ----------
  const initMakePage = (form) => {
    const card = $("card");
    const stage = $("make-stage");
    const fields = { toName: $("toName"), fromName: $("fromName"), blessing: $("blessing") };
    // 回一張:原卡在填寫期間被下架或過期時,使用者按「改成一般的卡再送出」才拿掉回覆關係,填的字不動(001-Q31)
    let replyTarget = form.dataset.replyTo || null;
    let base = replyTarget ? "reply" : "normal";
    let token = null;
    let widgetId = null;
    let focused = null;
    let invalidField = null;

    const templateId = () => form.elements.templateId.value;

    // 選模板時卡面立刻換成那個模板的畫法,紅包袋的紅跟著微調
    const renderTemplate = () => {
      applyTemplate(card, templateId());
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
    // 接下來約 0.2 秒每個畫格再量一次,祝福框才不會比字高、把字往上推到主圖上(001-Q64)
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
        const chars = length(el.value || el.placeholder);
        el.style.width = `${Math.min(Math.max(chars, 2), 14) + 1.5}em`;
      });
      $("pocket-to").dataset.size = nameSize(fields.toName.value || fields.toName.placeholder);
      $("card-from").dataset.size = nameSize(fields.fromName.value || fields.fromName.placeholder);
      $("blessing-box").dataset.size = blessingSize(fields.blessing.value || fields.blessing.placeholder);
      fitBlessing();
      refitBlessing();
    };

    // 字數(以字素計,001-Q34):只在寫那一欄、那一欄被標紅或超過上限時出現,不擋輸入
    const renderCounter = () => {
      const over = Object.keys(fields).find((key) => length(fields[key].value.trim()) > LIMITS[key]);
      const key = focused ?? invalidField ?? over;
      if (!key) {
        $("counter").textContent = "";
        $("counter").classList.remove("is-over");
        return;
      }
      const count = length(fields[key].value.trim());
      $("counter").textContent = `${FIELD_LABEL[key]} ${count}/${LIMITS[key]}`;
      $("counter").classList.toggle("is-over", count > LIMITS[key]);
    };

    const show = (state) => {
      showState(state);
      $("submit").disabled = state === "submitting";
      $("submit").textContent = state === "submitting" ? "包紅包中…" : "包好紅包,傳給親友";
      Object.entries(fields).forEach(([key, el]) => {
        el.setAttribute("aria-invalid", invalidField === key ? "true" : "false");
      });
      renderCounter();
    };

    // 人機驗證:Turnstile 以 interaction-only 渲染,一般使用者無感;token 只能用一次,每次送出之後(不論成敗)都重新取得(001-NFR-007)
    const setCheckText = (done, text) => {
      $("human-check").classList.toggle("is-done", done);
      $("human-check-text").textContent = text;
    };
    const startHumanCheck = () => {
      token = null;
      setCheckText(false, "人機驗證中…");
      // 頁面有 id="turnstile" 的元素時,api.js 沒載入(被擋或斷線),window.turnstile 會是那個元素,不能只看 typeof 是不是 undefined(001-Q80)
      if (typeof window.turnstile?.render !== "function") return;
      if (widgetId === null) {
        widgetId = turnstile.render("#turnstile", {
          sitekey: form.dataset.sitekey,
          appearance: "interaction-only",
          callback: (value) => {
            token = value;
            setCheckText(true, "已通過人機驗證");
          },
          "error-callback": () => { token = null; },
          "expired-callback": () => { token = null; setCheckText(false, "人機驗證中…"); },
        });
      } else {
        turnstile.reset(widgetId);
      }
    };

    // 失敗:顯示回應的 message,依回應的 field 標出那一欄(001-Q44、001-Q49)
    const showError = (body) => {
      // 建卡時才發現活動已結束:顯示回應的 message,不再顯示表單
      if (body.code === "FESTIVAL_ENDED") {
        $("ended-title").textContent = body.message;
        return showState("ended");
      }
      const state = STATE_OF[body.code] ?? "error";
      document.querySelector(`[data-state="${state}"]`).textContent = body.message;
      invalidField = body.field ?? null;
      show(state);
      if (invalidField) fields[invalidField].focus();
    };

    const showCreated = (result, made) => {
      $("done-hb").className = `hb tpl-${made.templateId}`;
      $("done-hb").querySelector("[data-hb-to]").textContent = made.toName;
      $("done-to").dataset.size = nameSize(made.toName);
      $("share-url").value = result.shareUrl;
      $("open-card").href = `/c/${encodeURIComponent(result.cardId)}`;
      $("copied").textContent = `複製連結,貼進 LINE 傳給${made.toName}`;
      $("copied").dataset.to = made.toName;
      showState("created");
      window.scrollTo(0, 0);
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

    const submit = async () => {
      if (document.body.dataset.current === "submitting") return;
      // 人機驗證還沒完成:不送請求,提示請先完成人機驗證(001-Q37)
      const humanToken = token || (typeof turnstile !== "undefined" && widgetId !== null ? turnstile.getResponse(widgetId) : null);
      if (!humanToken) return showError({ code: "HUMAN_CHECK_REQUIRED", message: MESSAGES.HUMAN_CHECK_REQUIRED });
      const request = {
        templateId: templateId(),
        toName: fields.toName.value,
        fromName: fields.fromName.value,
        blessing: fields.blessing.value,
        turnstileToken: humanToken,
        // 回一張:標明回覆的原卡;使用者改掉預填的名字也照樣帶(001-FR-012),只有按了「改成一般的卡再送出」才不帶
        ...(replyTarget ? { replyToCardId: replyTarget } : {}),
      };
      invalidField = null;
      show("submitting");
      let status;
      let body;
      try {
        const response = await fetch("/api/cards", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(request),
        });
        status = response.status;
        body = await response.json();
      } catch {
        // 斷線(或回應不是 JSON):紅包沒送出,請使用者再按一次
        startHumanCheck();
        return show("offline");
      }
      startHumanCheck();
      if (status === 201) return showCreated(body, request);
      showError(body);
    };

    form.addEventListener("submit", (event) => {
      event.preventDefault();
      submit();
    });

    // 原卡被下架或過期:使用者按了才拿掉回覆關係,填的字不動,直接再送一次(001-Q31)
    $("drop-reply").addEventListener("click", () => {
      replyTarget = null;
      base = "normal";
      submit();
    });

    $("copy").addEventListener("click", () => {
      const done = () => { $("copied").textContent = `已複製,貼進 LINE 傳給${$("copied").dataset.to}吧`; };
      $("share-url").select();
      if (navigator.clipboard) navigator.clipboard.writeText($("share-url").value).then(done, done);
      else done();
    });

    renderTemplate();
    autosize();
    show(base);
    startHumanCheck();
  };

  // ---------- 卡片頁 ----------
  const initCardPage = (stage) => {
    const cardId = stage.dataset.cardId;
    const card = $("card");
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    const OPEN_MS = 1950;
    // 瀏覽數:undefined = 還在等回應,null = 取不到,數字 = 加完之後的瀏覽數
    let views;
    let openTimer = null;
    let viewRecorded = false;

    // 卡面與紅包袋:給誰與祝福已由伺服器放好(純文字),這裡只畫固定圖形與版面尺寸
    applyTemplate(card, card.dataset.template);
    $("hb-to").dataset.size = nameSize(card.querySelector("[data-card-to]").textContent);
    card.querySelector(".card-to").dataset.size = nameSize(card.querySelector("[data-card-to]").textContent);
    card.querySelector("[data-card-blessing]").dataset.size = blessingSize(card.querySelector("[data-card-blessing]").textContent);

    // 打開之後的狀態:看瀏覽數的回應決定
    const settled = () => {
      if (views === undefined) return "views-loading";
      if (views === null) return "views-offline";
      $("views").textContent = views.toLocaleString("zh-TW");
      return "normal";
    };

    // 紅包還沒拆時,報讀器也先只讀到紅包
    const hideCard = (hidden) => {
      if (hidden) card.setAttribute("aria-hidden", "true");
      else card.removeAttribute("aria-hidden");
    };

    const finishOpening = () => {
      clearTimeout(openTimer);
      hideCard(false);
      card.classList.add("is-landing");
      showState(settled());
    };

    // 拆開紅包才記一次瀏覽(001-Q54):按下「開」的那一刻送出,沒拆就關掉不計;同一次打開只記一次
    const recordView = () => {
      if (viewRecorded) return;
      viewRecorded = true;
      fetch(`/api/cards/${encodeURIComponent(cardId)}/views`, { method: "POST" })
        .then((response) => (response.status === 200 ? response.json().then((body) => body.views) : null))
        .catch(() => null)
        .then((value) => {
          views = value;
          if (document.body.dataset.current === "views-loading") showState(settled());
        });
    };

    // 拆紅包:金幣「開」轉一圈 → 封口翻開 → 卡片抽出來 → 紅包退場(約 2 秒)
    const open = () => {
      if (document.body.dataset.current !== "sealed") return;
      recordView();
      if (reduceMotion) return finishOpening();
      showState("opening");
      openTimer = setTimeout(finishOpening, OPEN_MS);
    };

    $("open").addEventListener("click", (event) => {
      event.stopPropagation();
      open();
    });
    // 點紅包任何地方都能拆;拆的途中再點一下就直接跳到打開後
    stage.addEventListener("click", () => {
      const current = document.body.dataset.current;
      if (current === "sealed") return open();
      if (current === "opening") {
        document.getAnimations().forEach((a) => { if (a.effect?.getComputedTiming().iterations !== Infinity) a.finish(); });
        finishOpening();
      }
    });

    // 頁面載入時不記瀏覽,先看到紅包(001-Q54)
    showState("sealed");
    hideCard(true);
    // 系統設了「減少動態效果」:不演拆紅包,直接顯示打開後的卡片,視同拆開,記一次
    if (reduceMotion) open();
  };

  document.addEventListener("DOMContentLoaded", () => {
    const form = $("maker");
    if (form) initMakePage(form);
    const stage = $("open-stage");
    if (stage) initCardPage(stage);
  });
})();
