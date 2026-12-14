/* Portfolio Rebalancer GUI Controller (Spanish default with EN toggle)
 * Motion patterns follow iart-ai/web-animation-skills:
 * GPU-composited transform/opacity only, GSAP timelines with reduced-motion fallback.
 */

const I18N = {
  es: {
    page_title: "Balanceador de Portafolio: Panel interactivo y pruebas",
    tab_rebalancer: "Balanceador",
    tab_tests: "Pruebas",
    brand_name: "Balanceador de Portafolio",
    preset_classic: "Clásico 40/60",
    preset_surge: "Alza de precio",
    preset_exit: "Salir de GOOG",
    preset_thirds: "Fracciones exactas",
    rebalancer_title: "Rebalancea tus acciones con aritmética exacta Decimal",
    rebalancer_lead:
      "Edita tus acciones, el último precio disponible y la distribución objetivo para calcular órdenes de venta y compra directamente desde el módulo Python.",
    btn_rebalance: "Calcular rebalanceo",
    btn_add_stock: "Agregar acción",
    btn_open_tests: "Ver suite de pruebas",
    metric_total: "Valor total",
    metric_sell: "Monto a vender",
    metric_buy: "Monto a comprar",
    metric_alloc: "Suma objetivo",
    holdings_heading: "Posiciones y distribución objetivo",
    min_trade_label: "Orden mínima ($)",
    col_ticker: "Nemotécnico",
    col_price: "Precio actual ($)",
    col_shares: "Acciones",
    col_target: "Objetivo (%)",
    col_value: "Valor actual",
    col_remove: "Eliminar fila",
    orders_heading: "Órdenes de rebalanceo",
    col_action: "Operación",
    col_amount: "Monto ($)",
    col_shift: "Cambio de peso",
    dist_heading: "Distribución actual frente al objetivo",
    tests_title: "Suite pytest en vivo y cobertura de código",
    tests_lead:
      "Ejecuta la batería de pruebas unitarias directamente en Python e inspecciona cada caso y el porcentaje de cobertura por módulo.",
    btn_run_tests: "Ejecutar pruebas pytest",
    btn_back_rebalancer: "Volver al balanceador",
    metric_passed: "Aprobadas",
    metric_failed: "Fallidas",
    metric_coverage: "Cobertura",
    metric_duration: "Duración",
    cases_heading: "Casos de prueba",
    filter_all: "Todas",
    col_status: "Estado",
    col_case: "Caso de prueba",
    col_suite: "Clase",
    coverage_heading: "Cobertura por módulo",
    col_module: "Módulo",
    col_stmts: "Sentencias",
    col_missed: "Faltantes",
    col_cover: "Cobertura",
    status_ready: "Listo",
    status_calculating: "Calculando…",
    status_balanced: "Balanceado",
    status_check_inputs: "Revisa los datos",
    status_offline: "Sin conexión",
    empty_stocks: "No hay acciones configuradas. Selecciona Agregar acción para comenzar.",
    empty_balanced: "El portafolio ya coincide con la distribución objetivo. No se requieren órdenes.",
    empty_tests: "No hay pruebas que coincidan con este filtro.",
    side_sell: "Vender",
    side_buy: "Comprar",
    test_passed: "Aprobada",
    weight_shift: (cur, tgt) => `${cur} a ${tgt}`,
    alloc_detail: (cur, tgt) => `Actual ${cur}, objetivo ${tgt}`,
    orders_count: (sells, buys) => `${sells} venta, ${buys} compra`,
    err_rebalance: "No fue posible calcular el rebalanceo.",
    err_server: "No se pudo conectar con el servidor Python local. Verifica que dashboard.py esté en ejecución.",
    err_pytest: "Falló la ejecución de pytest.",
    err_tests_offline: "No se pudo conectar con /api/tests/run. Confirma que el servidor local esté activo.",
    aria_ticker: (i) => `Nemotécnico fila ${i}`,
    aria_price: (i) => `Precio actual fila ${i}`,
    aria_shares: (i) => `Acciones fila ${i}`,
    aria_target: (i) => `Objetivo porcentaje fila ${i}`,
    aria_remove: (sym) => `Eliminar fila ${sym || "de acción"}`,
  },
  en: {
    page_title: "Portfolio Rebalancer: Live Workbench and Test Suite",
    tab_rebalancer: "Rebalancer",
    tab_tests: "Test suite",
    brand_name: "Portfolio Rebalancer",
    preset_classic: "40/60 preset",
    preset_surge: "Price surge",
    preset_exit: "Exit unallocated",
    preset_thirds: "Fractional thirds",
    rebalancer_title: "Rebalance stock positions with exact Decimal math",
    rebalancer_lead:
      "Edit share counts, last available prices, and target weights to compute self-financing sell and buy orders directly from the Python module.",
    btn_rebalance: "Run rebalance",
    btn_add_stock: "Add stock",
    btn_open_tests: "Inspect test suite",
    metric_total: "Total value",
    metric_sell: "Sell volume",
    metric_buy: "Buy volume",
    metric_alloc: "Allocation sum",
    holdings_heading: "Holdings and target allocation",
    min_trade_label: "Minimum trade ($)",
    col_ticker: "Ticker",
    col_price: "Current price ($)",
    col_shares: "Shares held",
    col_target: "Target weight (%)",
    col_value: "Current value",
    col_remove: "Remove row",
    orders_heading: "Rebalance trade orders",
    col_action: "Action",
    col_amount: "Amount ($)",
    col_shift: "Weight shift",
    dist_heading: "Current versus target distribution",
    tests_title: "Live pytest suite and statement coverage",
    tests_lead:
      "Execute the repository test suite directly against Python and inspect every unit test outcome and module coverage line.",
    btn_run_tests: "Run pytest suite",
    btn_back_rebalancer: "Back to rebalancer",
    metric_passed: "Passed",
    metric_failed: "Failed",
    metric_coverage: "Coverage",
    metric_duration: "Duration",
    cases_heading: "Test cases",
    filter_all: "All",
    col_status: "Status",
    col_case: "Test case",
    col_suite: "Suite",
    coverage_heading: "Module coverage",
    col_module: "Module",
    col_stmts: "Statements",
    col_missed: "Missed",
    col_cover: "Coverage",
    status_ready: "Ready",
    status_calculating: "Calculating…",
    status_balanced: "Balanced",
    status_check_inputs: "Check inputs",
    status_offline: "Offline",
    empty_stocks: "No stocks configured. Select Add stock to begin.",
    empty_balanced: "Portfolio already matches target allocation. No trades needed.",
    empty_tests: "No tests match this filter.",
    side_sell: "Sell",
    side_buy: "Buy",
    test_passed: "Passed",
    weight_shift: (cur, tgt) => `${cur} to ${tgt}`,
    alloc_detail: (cur, tgt) => `Current ${cur}, target ${tgt}`,
    orders_count: (sells, buys) => `${sells} sell, ${buys} buy`,
    err_rebalance: "Unable to calculate rebalance.",
    err_server: "Could not reach the local Python server. Check that dashboard.py is running.",
    err_pytest: "Pytest execution failed.",
    err_tests_offline: "Could not reach /api/tests/run. Confirm the local server is running.",
    aria_ticker: (i) => `Ticker symbol row ${i}`,
    aria_price: (i) => `Current price row ${i}`,
    aria_shares: (i) => `Shares held row ${i}`,
    aria_target: (i) => `Target weight percent row ${i}`,
    aria_remove: (sym) => `Remove ${sym || "stock"} row`,
  },
};

const prefersReducedMotion = () =>
  window.matchMedia("(prefers-reduced-motion: reduce)").matches;

const hasGsap = () => typeof window.gsap !== "undefined" && !prefersReducedMotion();

const state = {
  lang: "es",
  view: "rebalancer",
  presets: [],
  activePresetId: null,
  stocks: [
    { symbol: "META", price: "100", shares: "6", allocation: "40" },
    { symbol: "AAPL", price: "200", shares: "2", allocation: "60" },
  ],
  minTradeAmount: "0",
  lastResult: null,
  testFilter: "all",
  lastTestRun: null,
};

const t = (key) => I18N[state.lang][key];

const els = {
  segmentTabs: document.querySelectorAll(".segment-tab"),
  langButtons: document.querySelectorAll("[data-lang]"),
  presetButtons: document.querySelectorAll("[data-preset]"),
  viewRebalancer: document.getElementById("view-rebalancer"),
  viewTests: document.getElementById("view-tests"),
  holdingsTbody: document.getElementById("holdings-tbody"),
  ordersTbody: document.getElementById("orders-tbody"),
  allocationBars: document.getElementById("allocation-bars"),
  minTradeInput: document.getElementById("min-trade-input"),
  formError: document.getElementById("form-error"),
  ordersStatus: document.getElementById("orders-status"),
  metricTotalValue: document.getElementById("metric-total-value"),
  metricSellVolume: document.getElementById("metric-sell-volume"),
  metricBuyVolume: document.getElementById("metric-buy-volume"),
  metricAllocSum: document.getElementById("metric-alloc-sum"),
  btnRebalance: document.getElementById("btn-rebalance"),
  btnAddStock: document.getElementById("btn-add-stock"),
  btnOpenTests: document.getElementById("btn-open-tests"),
  btnRunTests: document.getElementById("btn-run-tests"),
  btnBackRebalancer: document.getElementById("btn-back-rebalancer"),
  testsError: document.getElementById("tests-error"),
  testsTbody: document.getElementById("tests-tbody"),
  coverageTbody: document.getElementById("coverage-tbody"),
  testFilterButtons: document.querySelectorAll("[data-test-filter]"),
  testMetricPassed: document.getElementById("test-metric-passed"),
  testMetricFailed: document.getElementById("test-metric-failed"),
  testMetricCoverage: document.getElementById("test-metric-coverage"),
  testMetricDuration: document.getElementById("test-metric-duration"),
};

function formatCurrency(val) {
  const num = Number(val);
  if (!Number.isFinite(num)) return `$${val}`;
  const locale = state.lang === "es" ? "es-CL" : "en-US";
  return new Intl.NumberFormat(locale, {
    style: "currency",
    currency: "USD",
    currencyDisplay: "narrowSymbol",
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(num);
}

function formatPercent(weightStr) {
  const num = Number(weightStr) * 100;
  if (!Number.isFinite(num)) return "0%";
  return `${Number(num.toFixed(2))}%`;
}

function animateElementsIn(nodes, yOffset = 8) {
  if (!nodes || nodes.length === 0) return;
  if (hasGsap()) {
    window.gsap.fromTo(
      nodes,
      { opacity: 0, y: yOffset },
      {
        opacity: 1,
        y: 0,
        duration: 0.28,
        stagger: 0.035,
        ease: "power3.out",
        clearProps: "transform,opacity",
      }
    );
  }
}

function animateBars(barPairs) {
  barPairs.forEach(({ el, scale }) => {
    const clamped = Math.max(0, Math.min(1, scale));
    if (hasGsap()) {
      window.gsap.to(el, {
        scaleX: clamped,
        duration: 0.42,
        ease: "power3.out",
      });
    } else {
      el.style.transform = `scaleX(${clamped})`;
    }
  });
}

function applyLanguage(langCode) {
  state.lang = langCode === "en" ? "en" : "es";
  document.documentElement.lang = state.lang;
  document.title = t("page_title");

  document.querySelectorAll("[data-i18n]").forEach((node) => {
    const key = node.getAttribute("data-i18n");
    if (key && typeof I18N[state.lang][key] === "string") {
      node.textContent = I18N[state.lang][key];
    }
  });

  els.langButtons.forEach((btn) => {
    const active = btn.dataset.lang === state.lang;
    btn.classList.toggle("is-active", active);
    btn.setAttribute("aria-pressed", String(active));
  });

  renderHoldingsTable();
  if (state.lastResult) {
    renderRebalanceResult(state.lastResult);
  } else {
    els.ordersStatus.textContent = t("status_ready");
  }
  if (state.lastTestRun) {
    renderTestResults();
  }
}

function setView(viewName, pushHash = true) {
  state.view = viewName === "tests" ? "tests" : "rebalancer";
  els.viewRebalancer.hidden = state.view !== "rebalancer";
  els.viewTests.hidden = state.view !== "tests";

  els.segmentTabs.forEach((tab) => {
    const active = tab.dataset.view === state.view;
    tab.classList.toggle("is-active", active);
    tab.setAttribute("aria-pressed", String(active));
  });

  if (pushHash) {
    history.replaceState(null, "", `#${state.view}`);
  }

  const activePanel = state.view === "tests" ? els.viewTests : els.viewRebalancer;
  animateElementsIn([activePanel], 6);

  if (state.view === "tests" && !state.lastTestRun) {
    runTestSuite();
  }
}

function updateAllocationSumIndicator() {
  const sum = state.stocks.reduce((acc, row) => {
    const val = Number(row.allocation);
    return acc + (Number.isFinite(val) ? val : 0);
  }, 0);
  const rounded = Number(sum.toFixed(4));
  els.metricAllocSum.textContent = `${rounded}%`;
  const valid = Math.abs(rounded - 100) < 0.0001;
  els.metricAllocSum.style.color = valid ? "" : "var(--color-error)";
}

function renderHoldingsTable() {
  els.holdingsTbody.innerHTML = "";

  if (state.stocks.length === 0) {
    els.holdingsTbody.innerHTML = `<tr><td colspan="6" class="empty-cell">${escapeHtml(t("empty_stocks"))}</td></tr>`;
    updateAllocationSumIndicator();
    return;
  }

  state.stocks.forEach((row, index) => {
    const tr = document.createElement("tr");
    const curValue = (Number(row.price) || 0) * (Number(row.shares) || 0);

    tr.innerHTML = `
      <td>
        <input
          type="text"
          class="input-field"
          aria-label="${escapeAttr(t("aria_ticker")(index + 1))}"
          value="${escapeAttr(row.symbol)}"
          data-field="symbol"
          data-index="${index}"
          autocomplete="off"
        >
      </td>
      <td>
        <input
          type="text"
          inputmode="decimal"
          class="input-field mono-figure"
          aria-label="${escapeAttr(t("aria_price")(index + 1))}"
          value="${escapeAttr(row.price)}"
          data-field="price"
          data-index="${index}"
          autocomplete="off"
        >
      </td>
      <td>
        <input
          type="text"
          inputmode="decimal"
          class="input-field mono-figure"
          aria-label="${escapeAttr(t("aria_shares")(index + 1))}"
          value="${escapeAttr(row.shares)}"
          data-field="shares"
          data-index="${index}"
          autocomplete="off"
        >
      </td>
      <td>
        <input
          type="text"
          inputmode="decimal"
          class="input-field mono-figure"
          aria-label="${escapeAttr(t("aria_target")(index + 1))}"
          value="${escapeAttr(row.allocation)}"
          data-field="allocation"
          data-index="${index}"
          autocomplete="off"
        >
      </td>
      <td class="num-col mono-figure" data-row-value="${index}">${formatCurrency(curValue)}</td>
      <td class="num-col">
        <button
          type="button"
          class="btn-icon-remove"
          data-remove="${index}"
          aria-label="${escapeAttr(t("aria_remove")(row.symbol))}"
          ${state.stocks.length <= 1 ? "disabled" : ""}
        >
          <svg width="16" height="16" viewBox="0 0 16 16" aria-hidden="true">
            <path d="M4 4l8 8M12 4l-8 8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"></path>
          </svg>
        </button>
      </td>
    `;
    els.holdingsTbody.appendChild(tr);
  });

  updateAllocationSumIndicator();
}

function escapeAttr(val) {
  return String(val ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll('"', "&quot;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function escapeHtml(val) {
  return String(val ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;");
}

function renderRebalanceResult(data) {
  state.lastResult = data;
  els.formError.textContent = "";
  els.metricTotalValue.textContent = formatCurrency(data.total_value);
  els.metricSellVolume.textContent = formatCurrency(data.summary.total_sell_amount);
  els.metricBuyVolume.textContent = formatCurrency(data.summary.total_buy_amount);

  if (data.summary.balanced) {
    els.ordersStatus.textContent = t("status_balanced");
    els.ordersTbody.innerHTML = `<tr><td colspan="5" class="empty-cell">${escapeHtml(t("empty_balanced"))}</td></tr>`;
  } else {
    els.ordersStatus.textContent = t("orders_count")(
      data.summary.sell_count,
      data.summary.buy_count
    );
    els.ordersTbody.innerHTML = "";
    data.orders.forEach((order) => {
      const tr = document.createElement("tr");
      const isSell = order.side === "SELL";
      tr.innerHTML = `
        <td><span class="badge ${isSell ? "badge-sell" : "badge-buy"}">${isSell ? t("side_sell") : t("side_buy")}</span></td>
        <td class="mono-figure">${escapeHtml(order.symbol)}</td>
        <td class="num-col mono-figure">${escapeHtml(order.shares)}</td>
        <td class="num-col mono-figure">${formatCurrency(order.amount)}</td>
        <td class="num-col mono-figure">${escapeHtml(t("weight_shift")(formatPercent(order.current_weight), formatPercent(order.target_weight)))}</td>
      `;
      els.ordersTbody.appendChild(tr);
    });
    animateElementsIn(els.ordersTbody.querySelectorAll("tr"), 6);
  }

  els.allocationBars.innerHTML = "";
  const barPairs = [];
  data.positions.forEach((pos) => {
    const row = document.createElement("div");
    row.className = "alloc-row";
    row.innerHTML = `
      <div class="alloc-header">
        <span class="alloc-symbol">${escapeHtml(pos.symbol)}</span>
        <span class="alloc-numbers mono-figure">${escapeHtml(t("alloc_detail")(formatPercent(pos.current_weight), formatPercent(pos.target_weight)))}</span>
      </div>
      <div class="bar-tracks">
        <div class="bar-track" aria-label="${escapeAttr(pos.symbol)}">
          <div class="bar-fill bar-fill-current"></div>
        </div>
        <div class="bar-track" aria-label="${escapeAttr(pos.symbol)}">
          <div class="bar-fill bar-fill-target"></div>
        </div>
      </div>
    `;
    els.allocationBars.appendChild(row);
    barPairs.push({
      el: row.querySelector(".bar-fill-current"),
      scale: Number(pos.current_weight) || 0,
    });
    barPairs.push({
      el: row.querySelector(".bar-fill-target"),
      scale: Number(pos.target_weight) || 0,
    });
  });

  animateBars(barPairs);
}

async function runRebalance() {
  els.btnRebalance.disabled = true;
  els.ordersStatus.textContent = t("status_calculating");
  els.formError.textContent = "";

  const payload = {
    min_trade_amount: state.minTradeAmount,
    stocks: state.stocks.map((row) => ({
      symbol: row.symbol,
      price: row.price,
      shares: row.shares,
      allocation: String((Number(row.allocation) || 0) / 100),
    })),
  };

  try {
    const res = await fetch("/api/rebalance", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    if (!res.ok) {
      els.formError.textContent = data.error || t("err_rebalance");
      els.ordersStatus.textContent = t("status_check_inputs");
      return;
    }
    renderRebalanceResult(data);
  } catch {
    els.formError.textContent = t("err_server");
    els.ordersStatus.textContent = t("status_offline");
  } finally {
    els.btnRebalance.disabled = false;
  }
}

function applyPreset(presetId) {
  const preset = state.presets.find((p) => p.id === presetId);
  if (!preset) return;
  state.activePresetId = preset.id;
  state.minTradeAmount = preset.min_trade_amount;
  els.minTradeInput.value = preset.min_trade_amount;
  state.stocks = preset.stocks.map((s) => ({
    symbol: s.symbol,
    price: s.price,
    shares: s.shares,
    allocation: String(Number((Number(s.allocation) * 100).toFixed(4))),
  }));

  els.presetButtons.forEach((btn) => {
    btn.classList.toggle("is-active", btn.dataset.preset === preset.id);
  });

  if (state.view !== "rebalancer") {
    setView("rebalancer");
  }
  renderHoldingsTable();
  runRebalance();
}

function renderTestResults() {
  const run = state.lastTestRun;
  if (!run) return;

  els.testMetricPassed.textContent = String(run.passed);
  els.testMetricFailed.textContent = String(run.failed);
  els.testMetricCoverage.textContent = run.total_coverage;
  els.testMetricDuration.textContent = `${run.duration_seconds}s`;

  const filtered =
    state.testFilter === "all"
      ? run.tests
      : run.tests.filter((tItem) => tItem.file === state.testFilter);

  els.testsTbody.innerHTML = "";
  if (filtered.length === 0) {
    els.testsTbody.innerHTML = `<tr><td colspan="3" class="empty-cell">${escapeHtml(t("empty_tests"))}</td></tr>`;
  } else {
    filtered.forEach((tItem) => {
      const tr = document.createElement("tr");
      const ok = tItem.outcome === "PASSED";
      tr.innerHTML = `
        <td><span class="badge ${ok ? "badge-pass" : "badge-fail"}">${ok ? t("test_passed") : escapeHtml(tItem.outcome)}</span></td>
        <td class="test-name-cell">${escapeHtml(tItem.name)}</td>
        <td>${escapeHtml(tItem.group)}</td>
      `;
      els.testsTbody.appendChild(tr);
    });
    animateElementsIn(els.testsTbody.querySelectorAll("tr"), 4);
  }

  els.coverageTbody.innerHTML = "";
  run.coverage.forEach((cov) => {
    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td class="test-name-cell">${escapeHtml(cov.module)}</td>
      <td class="num-col mono-figure">${cov.statements}</td>
      <td class="num-col mono-figure">${cov.missed}</td>
      <td class="num-col mono-figure">${escapeHtml(cov.cover)}</td>
    `;
    els.coverageTbody.appendChild(tr);
  });
}

async function runTestSuite() {
  els.btnRunTests.disabled = true;
  els.testsError.textContent = "";
  els.testsTbody.innerHTML = `
    <tr><td colspan="3"><div class="skeleton-bar"></div></td></tr>
    <tr><td colspan="3"><div class="skeleton-bar"></div></td></tr>
    <tr><td colspan="3"><div class="skeleton-bar"></div></td></tr>
  `;

  try {
    const res = await fetch("/api/tests/run", { method: "POST" });
    const data = await res.json();
    if (!res.ok) {
      els.testsError.textContent = data.error || t("err_pytest");
      return;
    }
    state.lastTestRun = data;
    renderTestResults();
  } catch {
    els.testsError.textContent = t("err_tests_offline");
  } finally {
    els.btnRunTests.disabled = false;
  }
}

async function init() {
  document.documentElement.classList.add("js");

  els.segmentTabs.forEach((tab) => {
    tab.addEventListener("click", () => setView(tab.dataset.view));
  });

  els.langButtons.forEach((btn) => {
    btn.addEventListener("click", () => applyLanguage(btn.dataset.lang));
  });

  els.btnOpenTests.addEventListener("click", () => setView("tests"));
  els.btnBackRebalancer.addEventListener("click", () => setView("rebalancer"));
  els.btnRebalance.addEventListener("click", runRebalance);
  els.btnRunTests.addEventListener("click", runTestSuite);

  els.btnAddStock.addEventListener("click", () => {
    state.stocks.push({ symbol: "NVDA", price: "120", shares: "0", allocation: "0" });
    state.activePresetId = null;
    els.presetButtons.forEach((btn) => btn.classList.remove("is-active"));
    renderHoldingsTable();
  });

  els.minTradeInput.addEventListener("input", (event) => {
    state.minTradeAmount = event.target.value;
  });

  els.holdingsTbody.addEventListener("input", (event) => {
    const target = event.target;
    if (!(target instanceof HTMLInputElement)) return;
    const index = Number(target.dataset.index);
    const field = target.dataset.field;
    if (!Number.isInteger(index) || !field || !state.stocks[index]) return;

    state.stocks[index][field] = target.value;
    const row = state.stocks[index];
    const valueCell = els.holdingsTbody.querySelector(`[data-row-value="${index}"]`);
    if (valueCell) {
      const curValue = (Number(row.price) || 0) * (Number(row.shares) || 0);
      valueCell.textContent = formatCurrency(curValue);
    }
    updateAllocationSumIndicator();
  });

  els.holdingsTbody.addEventListener("click", (event) => {
    const btn = event.target.closest("[data-remove]");
    if (!btn || state.stocks.length <= 1) return;
    const index = Number(btn.dataset.remove);
    state.stocks.splice(index, 1);
    renderHoldingsTable();
    runRebalance();
  });

  els.presetButtons.forEach((btn) => {
    btn.addEventListener("click", () => applyPreset(btn.dataset.preset));
  });

  els.testFilterButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      state.testFilter = btn.dataset.testFilter;
      els.testFilterButtons.forEach((b) =>
        b.classList.toggle("is-active", b.dataset.testFilter === state.testFilter)
      );
      renderTestResults();
    });
  });

  const urlLang = new URLSearchParams(window.location.search).get("lang");
  applyLanguage(urlLang === "en" ? "en" : "es");

  try {
    const res = await fetch("/api/presets");
    const data = await res.json();
    state.presets = data.presets || [];
  } catch {
    state.presets = [];
  }

  const initialHash = window.location.hash.replace("#", "");
  setView(initialHash === "tests" ? "tests" : "rebalancer", false);

  if (state.presets.length > 0) {
    applyPreset(state.presets[0].id);
  } else {
    renderHoldingsTable();
    runRebalance();
  }
}

init();
