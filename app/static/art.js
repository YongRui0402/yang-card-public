// 羊.tw 賀卡的固定圖形(原創 SVG):紅包、燙金羊頭徽記、三個模板的卡面插圖與空紅包。
// 這裡只有網站自己的固定圖形,不含任何使用者文字;頁面用 innerHTML 寫入的只有這些字串(使用者文字一律 textContent,001-NFR-009)。
// 顏色不寫在這裡:每個圖形只帶 class,顏色由 style.css 的 :root 變數決定;漸層的色票也是 class(stop-color 由 CSS 給)。
// 正式版(app/static/)沿用同一份:同源的 .js,符合 CSP 的 script-src 'self';SVG 不用 style 屬性,符合 style-src 'self'。
//
// 三個模板各只用一種畫法(001-Q52):
//   yang-mimi  羊咩咩拜年 = Riso 三色套印的可愛正面羊(紅、粉、黃三色 multiply 疊印、網點、墨斑)
//   golden-yang 金羊納福  = 燙金單線(同一種線寬的全身羊,圓章外框,米白厚卡雙金框)
//   three-yang 三羊開泰  = 剪紙斗方(一張紅紙刻出來的三隻羊與太陽,斗方圓窗,楷體與朱印)
// 紅包袋三個模板共用:同色紅的羊角捲紋壓紋、燙金單線羊頭徽記、金色「開」。

const Art = {
  // 共用的 defs:漸層、壓紋、濾鏡、符號;整頁只放一次,圖形以 url(#yc-…) 與 <use> 參照
  defs: `
<svg class="svg-defs" aria-hidden="true" focusable="false" width="0" height="0">
  <defs>
    <linearGradient id="yc-foil" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" class="foil-0"/><stop offset=".3" class="foil-1"/><stop offset=".45" class="foil-2"/>
      <stop offset=".6" class="foil-3"/><stop offset=".8" class="foil-4"/><stop offset="1" class="foil-5"/>
    </linearGradient>

    <!-- 紅包的同色壓紋:小羊角捲紋排成四方連續 -->
    <pattern id="yc-emboss" width="34" height="34" patternUnits="userSpaceOnUse">
      <path class="emboss-line" d="M8 20c0-7 9-9 11-3 1 4-4 6-5 3M26 4c0 5 6 6 7 2M25 30c0-6 8-8 9-3"/>
    </pattern>

    <!-- 紙的纖維與孔版的雜訊 -->
    <filter id="yc-grain" x="0" y="0" width="100%" height="100%">
      <feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" stitchTiles="stitch"/>
      <feColorMatrix values="0 0 0 0 .45  0 0 0 0 .32  0 0 0 0 .2  0 0 0 .5 0"/>
    </filter>
    <!-- 孔版的墨斑:色塊上細小的漏白 -->
    <filter id="yc-ink" x="-5%" y="-5%" width="110%" height="110%">
      <feTurbulence type="fractalNoise" baseFrequency="1.4" numOctaves="1" seed="3" result="t"/>
      <feColorMatrix in="t" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.6 2.5" result="m"/>
      <feComposite in="SourceGraphic" in2="m" operator="in"/>
    </filter>
    <pattern id="yc-dots" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(20)">
      <circle class="riso-fill-r" cx="3.5" cy="3.5" r="1.6"/>
    </pattern>
    <clipPath id="yc-fleece">
      <circle cx="110" cy="122" r="46"/><circle cx="68" cy="116" r="30"/><circle cx="152" cy="116" r="30"/>
      <circle cx="82" cy="84" r="28"/><circle cx="138" cy="84" r="28"/><circle cx="110" cy="72" r="28"/>
      <circle cx="74" cy="146" r="26"/><circle cx="146" cy="146" r="26"/><circle cx="110" cy="156" r="30"/>
    </clipPath>
    <clipPath id="yc-window"><circle cx="110" cy="110" r="66"/></clipPath>

    <!-- 燙金單線羊頭徽記:取甲骨文「羊」只畫頭與兩角的造字法 -->
    <symbol id="yc-ram" viewBox="0 0 100 100">
      <g class="foil-line">
        <circle cx="50" cy="50" r="47" stroke-width="1.6"/>
        <circle cx="50" cy="50" r="42.5" stroke-width=".8"/>
        <path stroke-width="3" d="M41 40C34 24 14 26 15 42c1 12 17 12 16 3-1-7-9-6-8 0"/>
        <path stroke-width="3" d="M59 40C66 24 86 26 85 42c-1 12-17 12-16 3 1-7 9-6 8 0"/>
        <path stroke-width="2.6" d="M39 41Q50 33 61 41Q61.5 56 56 66Q50 76 44 66Q38.5 56 39 41Z"/>
        <path stroke-width="2" d="M45 39q2.5-5 5 0q2.5-5 5 0"/>
        <path stroke-width="2" d="M43.5 51.5q2 2.2 4 0M52.5 51.5q2 2.2 4 0"/>
        <path stroke-width="1.8" d="M47.5 66.5q2.5 2.2 5 0"/>
      </g>
      <g class="foil-fill"><path d="M41 50Q31 49 26 56Q35 59 42 55Z"/><path d="M59 50Q69 49 74 56Q65 59 58 55Z"/></g>
    </symbol>

    <symbol id="yc-corner-curl" viewBox="0 0 40 40">
      <g class="foil-line">
        <path d="M4 36V14c0-6 4-10 10-10h22" stroke-width="1.4"/>
        <path d="M10 30c0-9 6-14 13-12 5 1.5 5 8 0 8-3 0-3-4 0-4" stroke-width="1.6"/>
      </g>
    </symbol>

    <!-- 剪紙羊:一張紅紙,用「刻掉的縫」分出頭、角、腿;身體刻月牙紋當羊毛 -->
    <symbol id="yc-pc-sheep" viewBox="0 0 240 200">
      <g class="pc-fill">
        <circle cx="98" cy="96" r="25"/><circle cx="126" cy="82" r="27"/><circle cx="158" cy="86" r="26"/>
        <circle cx="182" cy="108" r="22"/><circle cx="170" cy="134" r="23"/><circle cx="138" cy="141" r="25"/>
        <circle cx="106" cy="134" r="22"/><circle cx="138" cy="110" r="38"/><circle cx="203" cy="100" r="10"/>
        <rect x="104" y="146" width="12" height="34" rx="6"/><rect x="126" y="150" width="12" height="32" rx="6"/>
        <rect x="156" y="148" width="12" height="33" rx="6"/><rect x="176" y="144" width="12" height="34" rx="6"/>
      </g>
      <g class="pc-cut" stroke-width="3.2">
        <path d="M118 78q7 7 14 0M146 74q7 7 14 0M172 92q6 6 12 0"/>
        <path d="M110 100q7 7 14 0M134 98q7 7 14 0M158 100q7 7 14 0M180 114q6 6 12 0"/>
        <path d="M112 122q7 7 14 0M136 120q7 7 14 0M160 124q7 7 14 0"/>
        <path d="M124 142q7 7 14 0M150 142q7 7 14 0"/>
      </g>
      <g class="pc-fill pc-cut-edge" stroke-width="5">
        <path d="M80 68C63 68 49 83 43 103c-4 13 0 24 11 26 11 2 21-4 29-13l14-17c4-17-2-31-17-31z"/>
        <ellipse cx="100" cy="106" rx="15" ry="6" transform="rotate(28 100 106)"/>
      </g>
      <path class="pc-cut" stroke-width="17" d="M71 74c10-22 44-20 46 4 1 18-18 26-28 16-7-7-2-17 6-15"/>
      <path class="pc-horn" stroke-width="10" d="M71 74c10-22 44-20 46 4 1 18-18 26-28 16-7-7-2-17 6-15"/>
      <path class="pc-cut" stroke-width="2" d="M78 70c9-12 30-10 31 7"/>
      <path class="pc-cut" stroke-width="3" d="M58 96q5 5 10 0"/>
      <path class="pc-cut" stroke-width="2.6" d="M50 120q3 3 7 1"/>
      <circle class="pc-paper" cx="70" cy="110" r="3.5"/>
    </symbol>

    <symbol id="yc-pc-corner" viewBox="0 0 46 46">
      <path class="pc-corner-line" d="M6 40V6h34" stroke-width="3"/>
      <path class="pc-corner-fill" d="M12 34V12h22v8H20v14z"/>
      <path class="pc-cut" d="M17 17h8" stroke-width="2"/>
    </symbol>
  </defs>
</svg>`,

  // 紅包袋上的燙金羊頭徽記
  emblem(extraClass = "") {
    return `<svg class="emblem ${extraClass}" viewBox="0 0 100 100" aria-hidden="true" focusable="false"><use href="#yc-ram"/></svg>`;
  },

  // 紅包的同色壓紋(鋪滿父元素)
  emboss() {
    return `<svg class="emboss" aria-hidden="true" focusable="false"><rect width="100%" height="100%" fill="url(#yc-emboss)"/></svg>`;
  },

  // 卡面插圖:每個模板一種畫法
  illustration(templateId) {
    const art = {
      // Riso 三色套印:黃版太陽(羊 = 陽)、粉版羊毛、紅版網點與五官,疊印產生第四色
      "yang-mimi": `
<svg class="riso-art" viewBox="0 0 260 232" aria-hidden="true" focusable="false">
  <g class="riso-layer" filter="url(#yc-ink)">
    <circle class="riso-fill-y" cx="178" cy="92" r="70"/>
  </g>
  <g transform="translate(20 24)">
    <g class="riso-layer" filter="url(#yc-ink)">
      <g clip-path="url(#yc-fleece)"><rect class="riso-fill-p" width="220" height="200"/></g>
    </g>
    <g class="riso-layer" filter="url(#yc-ink)">
      <g clip-path="url(#yc-fleece)" opacity=".55"><rect width="220" height="200" fill="url(#yc-dots)"/></g>
      <rect class="riso-fill-r" x="90" y="168" width="13" height="26" rx="6.5"/><rect class="riso-fill-r" x="117" y="168" width="13" height="26" rx="6.5"/>
      <ellipse class="riso-fill-r" cx="80" cy="120" rx="13" ry="6" transform="rotate(25 80 120)"/>
      <ellipse class="riso-fill-r" cx="140" cy="120" rx="13" ry="6" transform="rotate(-25 140 120)"/>
      <g class="riso-horn">
        <path d="M93 96C80 74 52 80 54 100c2 16 24 16 24 4 0-8-10-8-10-2"/>
        <path d="M127 96C140 74 168 80 166 100c-2 16-24 16-24 4 0-8 10-8 10-2"/>
      </g>
    </g>
    <path class="riso-face" d="M88 98Q110 84 132 98Q137 128 120 144Q110 152 100 144Q83 128 88 98Z"/>
    <g class="riso-layer"><circle class="riso-fill-p" cx="99" cy="93" r="9"/><circle class="riso-fill-p" cx="110" cy="88" r="10"/><circle class="riso-fill-p" cx="121" cy="93" r="9"/></g>
    <circle class="riso-fill-r" cx="101" cy="116" r="4"/><circle class="riso-fill-r" cx="119" cy="116" r="4"/>
    <path class="riso-mouth" d="M104 131q3 4 6 0q3 4 6 0"/>
    <g class="riso-layer"><circle class="riso-fill-p" cx="96" cy="128" r="6"/><circle class="riso-fill-p" cx="124" cy="128" r="6"/></g>
  </g>
</svg>`,
      // 燙金單線:同一種線寬畫出全身羊(雲朵羊毛 + 捲角羊頭),圓章外框;羊頭與羊毛交疊處先「刻空」再上金線
      "golden-yang": `
<svg class="gold-art" viewBox="0 0 200 200" aria-hidden="true" focusable="false">
  <g class="foil-line">
    <circle cx="100" cy="100" r="95" stroke-width="1.6"/>
    <circle cx="100" cy="100" r="89.5" stroke-width=".8"/>
  </g>
  <g class="foil-fill">
    <path d="M40 46l1.6 4.4 4.4 1.6-4.4 1.6-1.6 4.4-1.6-4.4-4.4-1.6 4.4-1.6z"/>
    <path d="M162 40l1.2 3.3 3.3 1.2-3.3 1.2-1.2 3.3-1.2-3.3-3.3-1.2 3.3-1.2z"/>
    <path d="M160 150l1.6 4.4 4.4 1.6-4.4 1.6-1.6 4.4-1.6-4.4-4.4-1.6 4.4-1.6z"/>
  </g>
  <g transform="translate(100 104) scale(1.1) translate(-100 -104)">
  <g class="foil-line" stroke-width="2.6">
    <path d="M86 160v15M114 160v15"/>
  </g>
  <path class="gold-fleece" stroke-width="2.6" d="M100 62A13 13 0 0 1 122 66.9A13 13 0 0 1 139.4 81.4A13 13 0 0 1 148.6 102.1A13 13 0 0 1 147.6 124.7A13 13 0 0 1 137.6 145A13 13 0 0 1 120.4 158.9A13 13 0 0 1 100 166A13 13 0 0 1 79.6 158.9A13 13 0 0 1 62.4 145A13 13 0 0 1 52.4 124.7A13 13 0 0 1 51.4 102.1A13 13 0 0 1 60.6 81.4A13 13 0 0 1 78 66.9A13 13 0 0 1 100 62Z"/>
  <g class="foil-line" stroke-width="1.6">
    <path d="M70 136c0-5 7-6 8-1 .6 3-3 4-4 2M126 140c0-5 7-6 8-1 .6 3-3 4-4 2M96 150c0-5 7-6 8-1 .6 3-3 4-4 2"/>
  </g>
  <g transform="translate(35 22) scale(1.3)">
    <g class="gold-knock" stroke-width="6">
      <path d="M41 40C34 24 14 26 15 42c1 12 17 12 16 3-1-7-9-6-8 0"/>
      <path d="M59 40C66 24 86 26 85 42c-1 12-17 12-16 3 1-7 9-6 8 0"/>
    </g>
    <path class="gold-face" stroke-width="2.2" d="M39 41Q50 33 61 41Q61.5 56 56 66Q50 76 44 66Q38.5 56 39 41Z"/>
    <g class="foil-line">
      <path stroke-width="2.4" d="M41 40C34 24 14 26 15 42c1 12 17 12 16 3-1-7-9-6-8 0"/>
      <path stroke-width="2.4" d="M59 40C66 24 86 26 85 42c-1 12-17 12-16 3 1-7 9-6 8 0"/>
      <path stroke-width="1.6" d="M45 39q2.5-5 5 0q2.5-5 5 0"/>
      <path stroke-width="1.6" d="M43.5 51.5q2 2.2 4 0M52.5 51.5q2 2.2 4 0"/>
      <path stroke-width="1.5" d="M47.5 66.5q2.5 2.2 5 0"/>
    </g>
    <g class="foil-fill"><path d="M41 50Q31 49 26 56Q35 59 42 55Z"/><path d="M59 50Q69 49 74 56Q65 59 58 55Z"/></g>
  </g>
  </g>
</svg>`,
      // 剪紙斗方:紅紙菱形、圓窗裡一輪太陽與三隻剪紙羊(後面兩隻是金紙,疊紙投影)
      "three-yang": `
<svg class="pc-art" viewBox="0 0 220 220" aria-hidden="true" focusable="false">
  <rect class="pc-red" x="35" y="35" width="150" height="150" transform="rotate(45 110 110)"/>
  <rect class="pc-gold-line" x="43" y="43" width="134" height="134" transform="rotate(45 110 110)" stroke-width="1.5"/>
  <g class="pc-paper">
    <path d="M110 18l6 7-6 7-6-7z"/><circle cx="96" cy="32" r="2.5"/><circle cx="124" cy="32" r="2.5"/>
    <path d="M110 202l6-7-6-7-6 7z"/><circle cx="96" cy="188" r="2.5"/><circle cx="124" cy="188" r="2.5"/>
    <path d="M18 110l7-6 7 6-7 6z"/><circle cx="32" cy="96" r="2.5"/><circle cx="32" cy="124" r="2.5"/>
    <path d="M202 110l-7-6-7 6 7 6z"/><circle cx="188" cy="96" r="2.5"/><circle cx="188" cy="124" r="2.5"/>
  </g>
  <circle class="pc-paper" cx="110" cy="110" r="66"/>
  <g clip-path="url(#yc-window)">
    <circle class="pc-red" cx="110" cy="66" r="13"/>
    <g class="pc-ray" stroke-width="3">
      <path d="M110 46v-6M110 86v6M90 66h-6M130 66h6M96 52l-4-4M124 52l4-4M96 80l-4 4M124 80l4 4"/>
    </g>
    <use class="pc-back" href="#yc-pc-sheep" x="10" y="70" width="100" height="84"/>
    <g transform="translate(220 0) scale(-1 1)"><use class="pc-back" href="#yc-pc-sheep" x="10" y="70" width="100" height="84"/></g>
    <use href="#yc-pc-sheep" x="40" y="84" width="132" height="110"/>
  </g>
  <circle class="pc-window-ring" cx="110" cy="110" r="66" stroke-width="5"/>
</svg>`,
    };
    return art[templateId] ?? art["golden-yang"];
  },

  // 卡面的固定裝飾(框、角花、干支字樣);不含使用者文字
  decor(templateId) {
    const decor = {
      "yang-mimi": `
<svg class="grain" aria-hidden="true" focusable="false"><rect width="100%" height="100%" filter="url(#yc-grain)"/></svg>
<!-- 碎紙片只放在主圖兩側(y 85~250):做卡頁與卡片頁、祝福 1~50 字,收件人、祝福與署名都不會排到這一帶 -->
<svg class="riso-confetti" viewBox="0 0 350 560" aria-hidden="true" focusable="false">
  <g class="riso-layer" filter="url(#yc-ink)">
    <path class="riso-fill-y" d="M20 176l10-10 10 10-10 10z"/><path class="riso-fill-y" d="M320 196l8-8 8 8-8 8z"/><path class="riso-fill-y" d="M58 96l6-6 6 6-6 6z"/>
    <circle class="riso-fill-p" cx="318" cy="118" r="5"/><circle class="riso-fill-p" cx="34" cy="232" r="4"/>
    <g class="riso-fill-p" transform="translate(316 232)"><circle r="5" cx="0" cy="-7"/><circle r="5" cx="6.7" cy="-2.2"/><circle r="5" cx="4.1" cy="5.7"/><circle r="5" cx="-4.1" cy="5.7"/><circle r="5" cx="-6.7" cy="-2.2"/></g>
  </g>
  <g class="riso-chun">
    <rect class="riso-fill-y riso-layer" x="34" y="476" width="54" height="54" transform="rotate(45 61 503)" filter="url(#yc-ink)"/>
    <rect class="riso-fill-r" x="40" y="482" width="42" height="42" transform="rotate(45 61 503)" filter="url(#yc-ink)"/>
    <text class="riso-chun-text" x="61" y="513" text-anchor="middle">春</text>
  </g>
</svg>
<p class="riso-year">丁未<b>2027</b></p>`,
      "golden-yang": `
<svg class="corner corner-tl" viewBox="0 0 40 40" aria-hidden="true" focusable="false"><use href="#yc-corner-curl"/></svg>
<svg class="corner corner-tr" viewBox="0 0 40 40" aria-hidden="true" focusable="false"><use href="#yc-corner-curl"/></svg>
<svg class="corner corner-bl" viewBox="0 0 40 40" aria-hidden="true" focusable="false"><use href="#yc-corner-curl"/></svg>
<svg class="corner corner-br" viewBox="0 0 40 40" aria-hidden="true" focusable="false"><use href="#yc-corner-curl"/></svg>`,
      "three-yang": `
<svg class="grain" aria-hidden="true" focusable="false"><rect width="100%" height="100%" filter="url(#yc-grain)"/></svg>
<svg class="corner corner-tl" viewBox="0 0 46 46" aria-hidden="true" focusable="false"><use href="#yc-pc-corner"/></svg>
<svg class="corner corner-tr" viewBox="0 0 46 46" aria-hidden="true" focusable="false"><use href="#yc-pc-corner"/></svg>
<svg class="corner corner-bl" viewBox="0 0 46 46" aria-hidden="true" focusable="false"><use href="#yc-pc-corner"/></svg>
<svg class="corner corner-br" viewBox="0 0 46 46" aria-hidden="true" focusable="false"><use href="#yc-pc-corner"/></svg>
<p class="pc-year">丁未・二〇二七</p>`,
    };
    return decor[templateId] ?? "";
  },

  // 已被移除、已過期、找不到、活動已結束用的小紅包:收起來的(closed)或空的(empty),顏色壓暗,不喧賓奪主
  envelope(kind) {
    if (kind === "empty") {
      return `
<svg class="message-art" viewBox="0 0 120 150" aria-hidden="true" focusable="false">
  <path class="env-muted-2" d="M14 58Q60 4 106 58Z"/>
  <rect class="env-muted" x="14" y="58" width="92" height="84" rx="7"/>
  <path class="env-muted-line" d="M14 66Q60 104 106 66" stroke-width="1.5"/>
  <circle class="env-muted-gold" cx="60" cy="112" r="13" stroke-width="1.5"/>
</svg>`;
    }
    return `
<svg class="message-art" viewBox="0 0 120 150" aria-hidden="true" focusable="false">
  <rect class="env-muted" x="14" y="14" width="92" height="128" rx="7"/>
  <path class="env-muted-2" d="M14 21Q14 14 21 14H99Q106 14 106 21V52Q60 86 14 52Z"/>
  <circle class="env-muted-gold" cx="60" cy="68" r="12" stroke-width="1.5"/>
  <g class="env-muted-gold" stroke-width="1.4"><path d="M40 112h40M48 122h24"/></g>
</svg>`;
  },

  // 整頁放一次 defs,並把頁面上標了 data-art 的位置填好固定圖形
  mount(root = document) {
    if (!document.getElementById("yc-foil")) document.body.insertAdjacentHTML("afterbegin", Art.defs);
    root.querySelectorAll("[data-art=emblem]").forEach((el) => { el.innerHTML = Art.emblem(); });
    root.querySelectorAll("[data-art=emboss]").forEach((el) => { el.innerHTML = Art.emboss(); });
    root.querySelectorAll("[data-art=envelope-closed]").forEach((el) => { el.innerHTML = Art.envelope("closed"); });
    root.querySelectorAll("[data-art=envelope-empty]").forEach((el) => { el.innerHTML = Art.envelope("empty"); });
  },
};

document.addEventListener("DOMContentLoaded", () => Art.mount());
