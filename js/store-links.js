(function () {
  "use strict";

  // 2026-12-18 점검: 기존 네이버 스마트스토어(smartstore.naver.com/petschury)는
  // 2026-12-14 폐쇄되었고 2027-01-15 새 이름으로 재오픈 예정이다. 재오픈 전까지
  // 스마트스토어로 보내지 않고, 구매 버튼은 각 제품 공식 브랜드몰로 연결한다.
  // 새 스토어가 열리면 아래 naver 값만 채우면 된다.
  var STORES = [
    {
      key: "rotagal",
      name: "ROTAGAL® 로타갈",
      desc: { ko: "임신우 원샷 접종으로 송아지 설사병 3중 예방하는 EU GMP 백신", en: "EU GMP one-shot vaccine preventing calf diarrhea" },
      accent: "#d95d39",
      naver: "",
      coupang: "",
      site: "https://rotagal.kr"
    },
    {
      key: "vetacol",
      name: "VETACOL 베타콜",
      desc: { ko: "출생 직후 골든타임을 채우는 초유 면역 영양제 · 15ml 시린지", en: "Colostrum immune nutrition for newborns · 15 ml syringe" },
      accent: "#dfa32b",
      naver: "",
      coupang: "",
      site: "https://vetacol.kr"
    },
    {
      key: "parvogel",
      name: "PARVOGEL 파보겔",
      desc: { ko: "모든 동물 신생아 설사 케어 나노 몬모릴로나이트 보조제", en: "Nano montmorillonite anti-diarrheal support for newborns" },
      accent: "#7a5fc0",
      naver: "",
      coupang: "",
      site: "https://parvogel.kr"
    },
    {
      key: "monsmecta",
      name: "MONSMECTA 몬스멕타",
      desc: { ko: "반려동물·소동물·가축 장 점막 보호 및 설사 케어 솔루션", en: "Intestinal mucosal protection & digestive care solution for pets and livestock" },
      accent: "#2e8f81",
      naver: "",
      coupang: "",
      site: "https://monsmecta.kr",
      vetOnly: false
    }
  ];

  var MALLS = {
    naver: {
      ko: "네이버 스마트스토어",
      en: "Naver Smart Store",
      dot: "#03c75a",
      search: "https://smartstore.naver.com/search?keyword="
    },
    coupang: {
      ko: "쿠팡",
      en: "Coupang",
      dot: "#ae2b2b",
      search: "https://www.coupang.com/np/search?q="
    }
  };

  var lang = (document.documentElement.lang || "ko").toLowerCase().indexOf("en") === 0 ? "en" : "ko";

  function esc(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }

  function buyButtons(product) {
    var html = "";
    ["naver", "coupang"].forEach(function (mall) {
      var url = product[mall];
      if (!url) { return; }
      html += '<a class="buy-btn" target="_blank" rel="noopener" href="' + esc(url) + '">' +
        '<i class="dot" style="background:' + MALLS[mall].dot + '"></i>' + esc(MALLS[mall][lang] || mall) + "</a>";
    });
    if (!html && product.site && !product.vetOnly) {
      html += '<a class="buy-btn" target="_blank" rel="noopener" href="' + esc(product.site) + '">' +
        '<i class="dot" style="background:' + esc(product.accent || '#2e8f81') + '"></i>' +
        esc(lang === "ko" ? "공식 브랜드몰" : "Official Brand Store") + "</a>";
    }
    return html;
  }

  function renderBuyBoxes() {
    var boxes = document.querySelectorAll(".buy-box[data-product]");
    Array.prototype.forEach.call(boxes, function (box) {
      var key = box.getAttribute("data-product");
      var product = null;
      STORES.some(function (p) { if (p.key === key) { product = p; return true; } return false; });
      if (!product) { return; }
      var parts = buyButtons(product);
      if (!parts.length) { return; }
      box.innerHTML = '<span class="buy-box-title">' + (lang === "ko" ? "공식 온라인 구매처" : "Official online stores") + "</span>" + parts;
    });
  }

  renderBuyBoxes();
})();
