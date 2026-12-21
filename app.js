const WA_SVG = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M12.04 2C6.58 2 2.13 6.45 2.13 11.91c0 1.75.46 3.45 1.32 4.95L2.05 22l5.25-1.38c1.45.79 3.08 1.21 4.74 1.21 5.46 0 9.91-4.45 9.91-9.91C21.95 6.45 17.5 2 12.04 2zm5.79 14.01c-.24.68-1.42 1.3-1.95 1.38-.5.07-1.13.1-1.82-.12-.42-.13-.96-.31-1.65-.61-2.91-1.26-4.81-4.2-4.96-4.4-.15-.2-1.18-1.57-1.18-2.99 0-1.42.75-2.12 1.01-2.41.26-.29.58-.36.77-.36.19 0 .39.01.56.01.18 0 .42-.07.66.5.24.58.83 2.02.9 2.17.07.15.12.32.02.52-.1.2-.15.32-.29.5-.15.17-.31.38-.44.51-.15.15-.3.31-.13.61.17.29.77 1.27 1.65 2.06 1.13 1.01 2.09 1.32 2.38 1.47.29.15.46.12.63-.07.17-.2.73-.85.93-1.14.2-.29.39-.24.66-.15.27.1 1.72.81 2.02.96.29.15.49.22.56.34.07.12.07.7-.17 1.38z"/></svg>';

let WA_NUMBER = "51948206358";
let COMPANY = "Inversiones Armunsa E.I.R.L.";
let PRODUCTS = [];
const state = {};

function money(v) {
  return "S/ " + Number(v).toFixed(2);
}

function esc(s) {
  return String(s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function waUrl(msg) {
  return "https://wa.me/" + WA_NUMBER + "?text=" + encodeURIComponent(msg);
}

function lineSubtotal(p, st) {
  if (st.qty <= 0 || p.disponible <= 0) return 0;
  if (st.mode === "box" && p.priceBox !== null) {
    return st.qty * p.boxTotal;
  }
  return st.qty * p.dozenTotal;
}

function orderedProducts() {
  const available = PRODUCTS
    .filter(p => Number(p.disponible) > 0)
    .sort((a, b) => a.order - b.order);
  const soldOut = PRODUCTS
    .filter(p => Number(p.disponible) <= 0)
    .sort((a, b) => a.order - b.order);
  return { available, soldOut, combined: available.concat(soldOut) };
}

function renderCard(p, totalCount) {
  const st = state[p.id];
  const hasBox = p.priceBox !== null && Number(p.boxUnits) > 0;
  const disp = Number(p.disponible) || 0;
  const isSoldOut = disp <= 0;
  const sub = lineSubtotal(p, st);
  const unitLabel = (st.mode === "box" && hasBox)
    ? (st.qty === 1 ? "1 caja" : st.qty + " cajas")
    : (st.qty === 1 ? "1 docena" : st.qty + " docenas");

  const card = document.createElement("article");
  card.className = "card" + (isSoldOut ? " is-soldout" : "");

  const thumbsHtml = p.photos.length > 1
    ? `<div class="thumbs">` + p.photos.map((src, idx) => `
        <button type="button" class="thumb-btn ${idx === st.photoIdx ? "active" : ""}" data-action="thumb" data-id="${p.id}" data-idx="${idx}" aria-label="Ver foto ${idx + 1}">
          <img src="${src}" alt="${esc(p.name)} foto ${idx + 1}" />
        </button>
      `).join("") + `</div>`
    : "";

  const boxTagLabel = (p.savingsPct && p.savingsPct > 0)
    ? `PRECIO POR CAJA · -${p.savingsPct}%`
    : "PRECIO POR CAJA";

  const boxPriceHtml = hasBox ? `
    <div class="price-card terra">
      <div class="pk">${boxTagLabel}</div>
      <div class="pv">${money(p.priceBox)} <span>c/u</span></div>
      <div class="ps">Caja x ${p.boxUnits} und.: ${money(p.boxTotal)}</div>
    </div>
  ` : "";

  const topTagsHtml = isSoldOut
    ? ""
    : `<span class="tag">LIQUIDACIÓN</span>${hasBox ? `<span class="tag terra">${boxTagLabel}</span>` : ""}`;
  const overlaySoldOutHtml = isSoldOut ? `<span class="soldout-overlay-badge">AGOTADO</span>` : "";

  let stockPillHtml = "";
  if (isSoldOut) {
    stockPillHtml = `<span class="stock-pill out">Disp: 0 und.</span>`;
  } else if (disp <= 24) {
    stockPillHtml = `<span class="stock-pill low">Disp: ${disp} und.</span>`;
  } else {
    stockPillHtml = `<span class="stock-pill">Disp: ${disp} und.</span>`;
  }

  let actionBlockHtml = "";
  if (isSoldOut) {
    actionBlockHtml = `<div class="soldout-note">Agotado temporalmente · Stock sujeto a nueva reposición</div>`;
  } else {
    const modeSwitchHtml = hasBox ? `
      <div class="mode-switch">
        <button type="button" class="mode-btn ${st.mode === "box" ? "active" : ""}" data-action="mode" data-id="${p.id}" data-mode="box">Caja x${p.boxUnits} (${money(p.boxTotal)})</button>
        <button type="button" class="mode-btn ${st.mode === "dozen" ? "active" : ""}" data-action="mode" data-id="${p.id}" data-mode="dozen">Docena (${money(p.dozenTotal)})</button>
      </div>
    ` : "";

    const singleQty = st.qty > 0 ? st.qty : 1;
    const singleLabel = (st.mode === "box" && hasBox)
      ? (singleQty + (singleQty === 1 ? " caja" : " cajas"))
      : (singleQty + (singleQty === 1 ? " docena" : " docenas"));
    const singleMsg = `Hola ${COMPANY}, quiero apartar ${singleLabel} de ${p.name} (Catálogo de liquidación).`;

    actionBlockHtml = `
      ${modeSwitchHtml}
      <div class="qty-row">
        <div class="qty-controls">
          <button type="button" class="qty-btn" data-action="dec" data-id="${p.id}" aria-label="Disminuir">−</button>
          <div class="qty-val">${unitLabel}</div>
          <button type="button" class="qty-btn" data-action="inc" data-id="${p.id}" aria-label="Aumentar">+</button>
        </div>
        <div class="line-sub">${st.qty > 0 ? money(sub) : "Agregar"}</div>
      </div>
      <a class="quick-wa" href="${waUrl(singleMsg)}" target="_blank" rel="noopener">
        ${WA_SVG}
        <span>Pedir este artículo por WhatsApp</span>
      </a>
    `;
  }

  card.innerHTML = `
    <div class="card-top">
      <div class="card-num">${p.num} <span>/ ${String(totalCount).padStart(2, "0")}</span></div>
      <div class="tag-row">${topTagsHtml}</div>
    </div>

    <button type="button" class="hero-img-btn" data-action="zoom" data-id="${p.id}">
      <img src="${p.photos[st.photoIdx]}" alt="${esc(p.name)}" />
      ${overlaySoldOutHtml}
      <span class="zoom-hint">Ampliar foto</span>
    </button>

    ${thumbsHtml}

    <div class="title-stock-row">
      <h2 class="prod-title">${esc(p.name)}</h2>
      ${stockPillHtml}
    </div>

    <div class="prices-grid ${hasBox ? "two" : "one"}">
      ${boxPriceHtml}
      <div class="price-card">
        <div class="pk">PRECIO POR DOCENA</div>
        <div class="pv">${money(p.priceDozen)} <span>c/u</span></div>
        <div class="ps">Docena (12 und.): ${money(p.dozenTotal)}</div>
      </div>
    </div>

    ${actionBlockHtml}
  `;

  return card;
}

function render() {
  const root = document.getElementById("cardsRoot");
  root.innerHTML = "";

  const totalCount = PRODUCTS.length;
  const { available, soldOut } = orderedProducts();

  available.forEach(p => root.appendChild(renderCard(p, totalCount)));

  if (soldOut.length > 0) {
    if (available.length > 0) {
      const div = document.createElement("div");
      div.className = "soldout-divider";
      div.textContent = "Productos agotados";
      root.appendChild(div);
    }
    soldOut.forEach(p => root.appendChild(renderCard(p, totalCount)));
  }

  updateSummary();
}

function updateSummary() {
  let items = 0;
  let total = 0;
  const lines = [];

  orderedProducts().available.forEach(p => {
    const st = state[p.id];
    if (st.qty > 0) {
      items++;
      const sub = lineSubtotal(p, st);
      total += sub;
      const unitTxt = (st.mode === "box" && p.priceBox !== null)
        ? (st.qty + (st.qty === 1 ? " caja x" + p.boxUnits : " cajas x" + p.boxUnits))
        : (st.qty + (st.qty === 1 ? " docena" : " docenas"));
      lines.push(`- ${p.name}: ${unitTxt} (${money(sub)})`);
    }
  });

  document.getElementById("topCartChip").textContent = items === 1 ? "1 ítem" : items + " ítems";
  document.getElementById("barCount").textContent = items === 0
    ? "Elige docenas o consulta directo"
    : (items === 1 ? "1 producto en tu pedido" : items + " productos en tu pedido");
  document.getElementById("barTotal").textContent = money(total);

  const btn = document.getElementById("barWaBtn");
  const label = document.getElementById("barBtnLabel");
  if (items === 0) {
    label.textContent = "WhatsApp →";
    btn.href = waUrl(`Hola ${COMPANY}, quiero consultar disponibilidad y apartar stock del catálogo de liquidación.`);
  } else {
    label.textContent = "Enviar pedido →";
    const fullMsg = `Hola ${COMPANY}, quiero apartar el siguiente pedido del catálogo de liquidación:\n` +
      lines.join("\n") +
      `\nTotal estimado: ${money(total)}`;
    btn.href = waUrl(fullMsg);
  }
}

document.getElementById("cardsRoot").addEventListener("click", (e) => {
  const target = e.target.closest("[data-action]");
  if (!target) return;
  const action = target.dataset.action;
  const id = Number(target.dataset.id);
  const st = state[id];
  const prod = PRODUCTS.find(x => x.id === id);
  if (!prod) return;

  if (action === "thumb") {
    st.photoIdx = Number(target.dataset.idx);
    render();
  } else if (action === "mode" && prod.disponible > 0) {
    st.mode = target.dataset.mode;
    render();
  } else if (action === "inc" && prod.disponible > 0) {
    st.qty += 1;
    render();
  } else if (action === "dec" && prod.disponible > 0) {
    st.qty = Math.max(0, st.qty - 1);
    render();
  } else if (action === "zoom") {
    document.getElementById("modalImg").src = prod.photos[st.photoIdx];
    document.getElementById("modalCaption").textContent = prod.name;
    document.getElementById("zoomModal").classList.add("open");
  }
});

document.getElementById("modalClose").addEventListener("click", () => {
  document.getElementById("zoomModal").classList.remove("open");
});
document.getElementById("zoomModal").addEventListener("click", (e) => {
  if (e.target.id === "zoomModal") {
    document.getElementById("zoomModal").classList.remove("open");
  }
});

async function init() {
  try {
    const res = await fetch("./data/productos.json", { cache: "no-store" });
    if (!res.ok) throw new Error("HTTP " + res.status);
    const data = await res.json();
    COMPANY = data.company || COMPANY;
    WA_NUMBER = data.whatsapp || WA_NUMBER;
    PRODUCTS = Array.isArray(data.products) ? data.products : [];

    document.getElementById("topBrand").textContent = COMPANY.toUpperCase();
    document.getElementById("footerCompany").textContent = COMPANY;
    if (data.whatsappDisplay) {
      document.getElementById("footerWa").textContent = data.whatsappDisplay;
    }

    PRODUCTS.forEach(p => {
      state[p.id] = { photoIdx: 0, mode: "dozen", qty: 0 };
    });

    render();
  } catch (err) {
    document.getElementById("cardsRoot").innerHTML =
      `<div class="loading-box">No se pudo cargar el catálogo (${esc(err.message)}).</div>`;
  }
}

init();
