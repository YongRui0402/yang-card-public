// 依 ?og=<代號> 組出 1200×630 的連結預覽圖;只有固定圖形與固定文字。
document.addEventListener("DOMContentLoaded", () => {
  const kind = new URLSearchParams(location.search).get("og") ?? "site";
  const root = document.getElementById("og");
  const hb = `
<div class="og-hb">
  <div class="hb">
    <div class="hb-back"></div>
    <div class="hb-front">${Art.emboss()}</div>
    <div class="hb-flap"><div class="hb-flap-out">${Art.emboss()}</div></div>
    <div class="hb-face"><span class="hb-emblem">${Art.emblem()}</span><p class="hb-tiny">丁未・羊年大吉</p></div>
    <span class="hb-seal">開</span>
  </div>
</div>`;
  const layouts = {
    "yang-mimi": `
<div class="og-side og-left"><p class="og-riso-title">羊年<br>賀卡</p></div>
<div class="og-center og-riso-art">${Art.illustration("yang-mimi")}</div>
<div class="og-side og-right"><p class="riso-year og-riso-year">丁未<b>2027</b></p><p class="og-riso-name">羊咩咩拜年</p></div>`,
    "golden-yang": `
<div class="og-emboss">${Art.emboss()}</div>
<div class="og-side og-left"><p class="og-vertical og-gold-text">金羊納福</p></div>
<div class="og-center og-gold-art">${Art.illustration("golden-yang")}</div>
<div class="og-side og-right"><p class="og-vertical og-gold-text og-small">丁未・羊年賀卡</p></div>`,
    "three-yang": `
<div class="og-pc-frame"></div>
<div class="og-side og-left"><p class="og-vertical og-pc-text">三羊開泰</p></div>
<div class="og-center og-pc-art">${Art.illustration("three-yang")}</div>
<div class="og-side og-right"><p class="og-vertical og-pc-text og-small">丁未・二〇二七</p><span class="og-pc-seal">羊<br>年</span></div>`,
    site: `
<div class="og-side og-left"><p class="og-site-brand">羊.tw</p></div>
<div class="og-center">${hb}</div>
<div class="og-side og-right"><p class="og-vertical og-gold-text og-small">羊年賀卡・拆紅包</p></div>`,
  };
  root.className = `og og-${kind} tpl-${kind === "site" ? "golden-yang" : kind}`;
  root.innerHTML = layouts[kind] ?? layouts.site;
  if (kind === "yang-mimi" || kind === "three-yang") {
    root.insertAdjacentHTML("afterbegin", `<svg class="grain" aria-hidden="true"><rect width="100%" height="100%" filter="url(#yc-grain)"/></svg>`);
  }
  document.body.dataset.ready = "1";
});
