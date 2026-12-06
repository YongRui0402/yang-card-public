// 卡片頁的互動(正式版放 app/static/,同源載入,符合 CSP)。
// 使用者文字一律 textContent(001-NFR-009);固定圖形由 Art 寫入。
document.addEventListener("DOMContentLoaded", () => {
  const $ = (id) => document.getElementById(id);
  const festival = Proto.load("festival");
  const templates = Proto.load("templates");
  const cards = Proto.load("cards");
  const OPEN_MS = 1950;
  const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // 瀏覽數:undefined = 還在等回應,null = 取不到,數字 = 加完之後的瀏覽數
  let views;
  let openTimer = null;
  let cardId = null; // 照著流程打開的那張卡;狀態總覽指定狀態時是 null,不記瀏覽
  let viewRecorded = false;

  // 連結預覽的欄位:正式版由伺服器輸出(契約 getCardPage 的 openGraph),這裡照同樣的內容換掉,方便對照
  const setPreview = ({ title, description, image }) => {
    document.title = title;
    document.querySelector("meta[property='og:title']").setAttribute("content", title);
    document.querySelector("meta[property='og:description']").setAttribute("content", description);
    document.querySelector("meta[property='og:image']").setAttribute("content", image);
  };
  const GENERIC = { description: "到羊.tw 做一張新的賀卡", image: "og/site.png" };
  const TITLES = { removed: "這張卡已被移除", expired: "羊.tw 賀卡", "not-found": "羊.tw 賀卡" };

  const renderCard = (card) => {
    Proto.fillCard($("card"), card);
    $("hb").className = `hb tpl-${card.templateId}`;
    $("hb").querySelector("[data-hb-to]").textContent = card.toName;
    $("hb-to").dataset.size = Proto.nameSize(card.toName);
    $("reply").href = `index.html?replyTo=${encodeURIComponent(card.cardId)}`;
    const template = templates.find((t) => t.templateId === card.templateId);
    setPreview({
      title: Proto.cardTitle(card, festival),
      description: "這是使用者自製的賀卡,羊.tw 不會要求你點連結、付款或提供個資",
      image: template.previewImage.replace("/static/", ""),
    });
  };

  // 打開之後的狀態:看瀏覽數的回應決定
  const settled = () => {
    if (views === undefined) return "views-loading";
    if (views === null) return "views-offline";
    $("views").textContent = Proto.number(views);
    return "normal";
  };

  // 紅包還沒拆時,報讀器也先只讀到紅包
  const hideCard = (hidden) => {
    if (hidden) $("card").setAttribute("aria-hidden", "true");
    else $("card").removeAttribute("aria-hidden");
  };

  const finishOpening = () => {
    clearTimeout(openTimer);
    hideCard(false);
    $("card").classList.add("is-landing");
    Proto.showState(settled());
  };

  // 拆開紅包才記一次瀏覽(001-Q54):按下「開」的那一刻送出,沒拆就關掉不計;同一次打開只記一次。
  // 回應通常在拆紅包動畫播完前就回來;還沒回來時打開後先顯示「瀏覽 … 次」
  const recordView = () => {
    if (!cardId || viewRecorded) return;
    viewRecorded = true;
    Proto.later(450, () => {
      const response = Api.recordCardView(cardId);
      views = response.status === 200 ? response.body.views : null;
      if (document.body.dataset.current === "views-loading") Proto.showState(settled());
    });
  };

  // 拆紅包:金幣「開」轉一圈 → 封口翻開 → 卡片抽出來 → 紅包退場(約 2 秒)
  const open = () => {
    if (document.body.dataset.current !== "sealed") return;
    recordView();
    if (reduceMotion) return finishOpening();
    Proto.showState("opening");
    openTimer = Proto.later(OPEN_MS, finishOpening);
  };

  $("open").addEventListener("click", (event) => {
    event.stopPropagation();
    open();
  });
  // 點紅包任何地方都能拆;拆的途中再點一下就直接跳到打開後
  $("open-stage").addEventListener("click", () => {
    const current = document.body.dataset.current;
    if (current === "sealed") return open();
    if (current === "opening") {
      document.getAnimations().forEach((a) => { if (a.effect?.getComputedTiming().iterations !== Infinity) a.finish(); });
      finishOpening();
    }
  });

  // 狀態總覽指定的狀態:不記瀏覽數
  const forced = Proto.param("state");
  if (forced) {
    if (TITLES[forced]) {
      setPreview({ title: TITLES[forced], ...GENERIC });
      return;
    }
    const sample = forced === "normal" ? cards[3] : cards[0];
    renderCard(sample);
    views = forced === "views-loading" ? undefined : forced === "views-offline" ? null : sample.views + 1;
    hideCard(forced === "sealed" || forced === "opening");
    if (forced === "opening") {
      // 停在拆到一半(卡片正從紅包裡升起)
      requestAnimationFrame(() => requestAnimationFrame(() => {
        document.getAnimations().forEach((a) => {
          if (a.effect?.getComputedTiming().iterations === Infinity) return;
          a.pause();
          a.currentTime = 1050;
        });
      }));
      return;
    }
    if (forced !== "sealed") settled();
    return;
  }

  // 照著流程打開:沒帶 id 時打開總驗收旅程 1 的那張卡
  const id = Proto.param("id") ?? cards[0].cardId;
  const { state, card } = Api.cardState(id);
  if (state !== "normal") {
    setPreview({ title: TITLES[state], ...GENERIC });
    return Proto.showState(state);
  }
  cardId = id;
  renderCard(card);
  // 頁面載入時不記瀏覽,先看到紅包(001-Q54)
  Proto.showState("sealed");
  hideCard(true);
  // 系統設了「減少動態效果」:不演拆紅包,直接顯示打開後的卡片,視同拆開,記一次
  if (reduceMotion) open();
});
