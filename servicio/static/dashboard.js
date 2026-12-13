/**
 * AquaForecast El Tambo — Dashboard Ciudadano, Simulador, Planificador 7d y MLOps
 */

const state = {
  resumen: null,
  modelos: null,
  historico: null,
  semanaResultado: null,
  charts: {},
  ultimosDias: 90,
};

const fmt = (n, dec = 1) =>
  Number(n).toLocaleString("es-PE", {
    minimumFractionDigits: dec,
    maximumFractionDigits: dec,
  });

const fmtInt = (n) => Math.round(Number(n)).toLocaleString("es-PE");

function badgeClass(color) {
  const map = {
    success: "badge-success",
    warning: "badge-warning",
    danger: "badge-danger",
    info: "badge-info",
  };
  return map[color] || "badge-neutral";
}

function getThemeColors() {
  const dark = document.documentElement.getAttribute("data-theme") === "dark";
  return {
    text: dark ? "#cbd5e1" : "#475569",
    grid: dark ? "rgba(148,163,184,0.14)" : "rgba(15,23,42,0.08)",
  };
}

function destroyChart(id) {
  if (state.charts[id]) {
    state.charts[id].destroy();
    delete state.charts[id];
  }
}

/* ==================== NAVEGACIÓN Y TEMA ==================== */
function initNavigation() {
  const tabs = document.querySelectorAll(".nav-tab");
  const panels = document.querySelectorAll(".tab-panel");

  function switchTab(target) {
    tabs.forEach((b) => {
      const active = b.dataset.tab === target;
      b.classList.toggle("active", active);
      b.setAttribute("aria-selected", active ? "true" : "false");
    });
    panels.forEach((p) => p.classList.toggle("active", p.id === `tab-${target}`));

    if (target === "mlops" && !state.modelos) {
      cargarModelos();
    }
    if (target === "semana" && !state.semanaResultado) {
      calcularSemana();
    }
  }

  tabs.forEach((btn) => btn.addEventListener("click", () => switchTab(btn.dataset.tab)));

  document.getElementById("btn-go-simulador")?.addEventListener("click", () => switchTab("simulador"));
  document.getElementById("btn-go-semana")?.addEventListener("click", () => switchTab("semana"));
  document.getElementById("btn-open-aquabot")?.addEventListener("click", () => {
    window.AquaBotUI?.open();
  });

  // Tema claro / oscuro
  const savedTheme = localStorage.getItem("aquaforecast_theme") || "light";
  document.documentElement.setAttribute("data-theme", savedTheme);
  const themeBtn = document.getElementById("theme-toggle");
  const syncThemeIcon = () => {
    const dark = document.documentElement.getAttribute("data-theme") === "dark";
    if (themeBtn) themeBtn.textContent = dark ? "☀️" : "🌙";
  };
  syncThemeIcon();

  themeBtn?.addEventListener("click", () => {
    const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
    document.documentElement.setAttribute("data-theme", next);
    localStorage.setItem("aquaforecast_theme", next);
    syncThemeIcon();
    rerenderVisibleCharts();
  });
}

function rerenderVisibleCharts() {
  if (state.historico) renderHistoricoChart(state.historico);
  if (state.resumen) {
    renderSemanalChart(state.resumen.patron_semanal);
    renderMensualChart(state.resumen.patron_mensual);
  }
  if (state.modelos) renderModelosChart(state.modelos.comparacion_modelos);
  if (state.semanaResultado) renderSemanaChart(state.semanaResultado);
}

/* ==================== CARGA INICIAL (/salud + /api/resumen) ==================== */
async function cargarEstadoYSalud() {
  try {
    const [saludResp, resumenResp] = await Promise.all([
      fetch("/salud"),
      fetch("/api/resumen"),
    ]);
    const salud = await saludResp.json();
    const resumen = await resumenResp.json();
    state.resumen = resumen;

    const pillText = document.getElementById("live-status-text");
    pillText.textContent = `Activo · ${salud.modelo} · SHA-256 ✔`;

    renderHeroYKPIs(resumen);
    renderSemanalChart(resumen.patron_semanal);
    renderMensualChart(resumen.patron_mensual);
    inicializarSimulador(resumen);
    inicializarTablaSemana(resumen);

    await cargarHistorico(state.ultimosDias);
  } catch (err) {
    console.error("Error cargando resumen:", err);
    document.getElementById("live-status-text").textContent = "Error de conexión";
  }
}

function renderHeroYKPIs(data) {
  const p = data.pronostico_destacado;
  const i = p.interpretacion;
  const r = data.resumen_datos;
  const s = data.servicio;

  document.getElementById("hero-fecha-badge").textContent =
    `Pronóstico ${p.fecha} · ${i.dia_semana}`;

  const alertaEl = document.getElementById("hero-alerta-badge");
  alertaEl.textContent = i.etiqueta_alerta;
  alertaEl.className = `badge ${badgeClass(i.color)}`;

  document.getElementById("hero-demanda").textContent = fmt(p.demanda_m3, 1);
  document.getElementById("hero-rango").textContent =
    `Rango ±RMSE: ${fmt(i.rango_estimado_m3.min, 0)} – ${fmt(i.rango_estimado_m3.max, 0)} m³`;
  document.getElementById("hero-resumen").textContent = i.resumen_ciudadano;

  document.getElementById("hero-familias").textContent =
    `~${fmtInt(i.equivalencias_ciudadanas.familias_abastecidas_aprox)}`;
  document.getElementById("hero-tanques").textContent =
    fmtInt(i.equivalencias_ciudadanas.tanques_domesticos_1100l);
  document.getElementById("hero-piscinas").textContent =
    `${i.equivalencias_ciudadanas.piscinas_olimpicas} piscinas olímpicas`;
  document.getElementById("hero-reserva").textContent =
    `${fmt(i.operacion.reserva_recomendada_m3, 0)} m³`;
  document.getElementById("hero-bombeo").textContent =
    `Bombeo sugerido: ~${i.operacion.horas_bombeo_sugeridas} h/día`;

  const dPct = i.comparacion.variacion_vs_7d_pct;
  document.getElementById("hero-delta").textContent = `${dPct >= 0 ? "+" : ""}${fmt(dPct, 1)}%`;
  document.getElementById("hero-latencia").textContent = `Inferencia GRU: ${p.latencia_ms} ms`;

  // KPIs
  document.getElementById("kpi-prom-hist").textContent = `${fmt(r.promedio_m3, 1)} m³`;
  document.getElementById("kpi-rango-hist").textContent =
    `Normal: ${fmt(r.min_normal_m3, 0)} – ${fmt(r.max_normal_m3, 0)} m³ (${fmtInt(r.total_dias)} días)`;

  document.getElementById("kpi-clima").textContent = `${fmt(p.temp_c, 1)} °C · ${fmt(p.lluvia_mm, 1)} mm`;
  document.getElementById("kpi-clima-sub").textContent =
    `${p.feriado === 1 ? "Feriado / Semana Santa" : "Día laborable"} · ${i.dia_semana}`;

  document.getElementById("kpi-calidad").textContent =
    `${r.cortes_detectados} cortes · ${r.huecos_detectados} huecos`;

  document.getElementById("kpi-modelo").textContent = `${s.arquitectura} (${s.modelo})`;
  document.getElementById("kpi-sha").textContent = `SHA-256: ${s.sha256.slice(0, 14)}… ✔`;

  // Guía ciudadana y operativa
  const ulFact = document.getElementById("lista-factores");
  ulFact.innerHTML = i.factores.map((f) => `<li>${f}</li>`).join("");
  document.getElementById("texto-operacion").textContent = i.operacion.accion_operativa;
  const ulTips = document.getElementById("lista-consejos");
  ulTips.innerHTML = i.consejos_ahorro.map((t) => `<li>💧 ${t}</li>`).join("");
  document.getElementById("aviso-sintetico").textContent = i.aviso_datos_sinteticos;
}

/* ==================== GRÁFICO HISTÓRICO ==================== */
async function cargarHistorico(dias) {
  state.ultimosDias = dias;
  const resp = await fetch(`/api/historico?dias=${dias}`);
  const data = await resp.json();
  state.historico = data;
  renderHistoricoChart(data);
}

function renderHistoricoChart(data) {
  if (typeof Chart === "undefined") return;
  destroyChart("historico");

  const regs = data.registros;
  const labels = regs.map((r) => r.fecha);
  const limpia = regs.map((r) => r.demanda_limpia);
  const cortes = regs.map((r) => (r.es_corte ? r.demanda_raw : null));

  // Agregar punto del pronóstico destacado al final
  const pred = state.resumen?.pronostico_destacado;
  const predSeries = new Array(regs.length).fill(null);
  if (pred) {
    labels.push(`${pred.fecha} (GRU)`);
    limpia.push(null);
    cortes.push(null);
    predSeries.push(pred.demanda_m3);
  }

  const tc = getThemeColors();
  const ctx = document.getElementById("chart-historico").getContext("2d");

  state.charts.historico = new Chart(ctx, {
    type: "line",
    data: {
      labels,
      datasets: [
        {
          label: "Demanda limpia (m³)",
          data: limpia,
          borderColor: "#0284c7",
          backgroundColor: "rgba(2, 132, 199, 0.12)",
          borderWidth: 2,
          pointRadius: regs.length > 180 ? 0 : 2,
          tension: 0.25,
          fill: true,
        },
        {
          label: "Corte de servicio detectado",
          data: cortes,
          borderColor: "#ef4444",
          backgroundColor: "#ef4444",
          showLine: false,
          pointRadius: 5,
          pointStyle: "triangle",
        },
        {
          label: "Pronóstico GRU",
          data: predSeries,
          borderColor: "#10b981",
          backgroundColor: "#10b981",
          showLine: false,
          pointRadius: 7,
          pointHoverRadius: 9,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      interaction: { mode: "index", intersect: false },
      plugins: {
        legend: { display: false },
        tooltip: {
          callbacks: {
            label: (ctx) => `${ctx.dataset.label}: ${fmt(ctx.parsed.y, 1)} m³`,
          },
        },
      },
      scales: {
        x: {
          ticks: { color: tc.text, maxTicksLimit: 9 },
          grid: { display: false },
        },
        y: {
          ticks: { color: tc.text, callback: (v) => `${fmtInt(v)} m³` },
          grid: { color: tc.grid },
        },
      },
    },
  });
}

function renderSemanalChart(patron) {
  if (typeof Chart === "undefined" || !patron?.length) return;
  destroyChart("semanal");
  const tc = getThemeColors();
  const maxVal = Math.max(...patron.map((p) => p.promedio_m3));

  const ctx = document.getElementById("chart-semanal").getContext("2d");
  state.charts.semanal = new Chart(ctx, {
    type: "bar",
    data: {
      labels: patron.map((p) => p.dia),
      datasets: [
        {
          label: "Demanda media (m³)",
          data: patron.map((p) => p.promedio_m3),
          backgroundColor: patron.map((p) =>
            p.promedio_m3 >= maxVal - 40 ? "#0284c7" : "rgba(6, 182, 212, 0.55)"
          ),
          borderRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: { ticks: { color: tc.text }, grid: { display: false } },
        y: {
          suggestedMin: Math.floor(Math.min(...patron.map((p) => p.promedio_m3)) - 150),
          ticks: { color: tc.text },
          grid: { color: tc.grid },
        },
      },
    },
  });
}

function renderMensualChart(patron) {
  if (typeof Chart === "undefined" || !patron?.length) return;
  destroyChart("mensual");
  const tc = getThemeColors();
  const ctx = document.getElementById("chart-mensual").getContext("2d");

  state.charts.mensual = new Chart(ctx, {
    type: "bar",
    data: {
      labels: patron.map((p) => p.mes),
      datasets: [
        {
          type: "line",
          label: "Demanda media (m³)",
          data: patron.map((p) => p.promedio_m3),
          borderColor: "#0284c7",
          backgroundColor: "#0284c7",
          borderWidth: 2.5,
          tension: 0.3,
          yAxisID: "y",
        },
        {
          type: "bar",
          label: "Lluvia media (mm)",
          data: patron.map((p) => p.lluvia_mm),
          backgroundColor: "rgba(56, 189, 248, 0.35)",
          borderRadius: 6,
          yAxisID: "y1",
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { labels: { color: tc.text } } },
      scales: {
        x: { ticks: { color: tc.text }, grid: { display: false } },
        y: {
          position: "left",
          ticks: { color: tc.text },
          grid: { color: tc.grid },
        },
        y1: {
          position: "right",
          ticks: { color: tc.text, callback: (v) => `${v} mm` },
          grid: { display: false },
        },
      },
    },
  });
}

/* ==================== SIMULADOR INTERACTIVO ==================== */
function inicializarSimulador(data) {
  const v = data.ventana_reciente;
  const fechaEl = document.getElementById("sim-fecha");
  const tempEl = document.getElementById("sim-temp");
  const lluviaEl = document.getElementById("sim-lluvia");
  const histEl = document.getElementById("sim-historial");

  fechaEl.value = v.fecha_sugerida;
  tempEl.value = v.temp_sugerida;
  lluviaEl.value = v.lluvia_sugerida;
  histEl.value = v.historial.join(", ");

  const syncLabels = () => {
    document.getElementById("sim-temp-val").textContent = `${fmt(tempEl.value, 1)} °C`;
    document.getElementById("sim-lluvia-val").textContent = `${fmt(lluviaEl.value, 1)} mm`;
  };
  syncLabels();

  tempEl.addEventListener("input", syncLabels);
  lluviaEl.addEventListener("input", syncLabels);

  document.querySelectorAll(".preset-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const p = btn.dataset.preset;
      if (p === "calor") {
        tempEl.value = 18.0;
        lluviaEl.value = 0.0;
        setFeriadoRadio(0);
      } else if (p === "lluvia") {
        tempEl.value = 9.0;
        lluviaEl.value = 16.0;
        setFeriadoRadio(0);
      } else if (p === "feriado") {
        tempEl.value = 14.0;
        lluviaEl.value = 0.0;
        setFeriadoRadio(1);
      } else {
        fechaEl.value = v.fecha_sugerida;
        tempEl.value = v.temp_sugerida;
        lluviaEl.value = v.lluvia_sugerida;
        setFeriadoRadio(v.feriado_sugerido);
        histEl.value = v.historial.join(", ");
      }
      syncLabels();
      ejecutarSimulacion();
    });
  });

  document.getElementById("sim-form").addEventListener("submit", (e) => {
    e.preventDefault();
    ejecutarSimulacion();
  });

  document.getElementById("btn-copy-json")?.addEventListener("click", () => {
    const txt = document.getElementById("sim-json-preview").textContent;
    navigator.clipboard?.writeText(txt);
    const btn = document.getElementById("btn-copy-json");
    btn.textContent = "¡Copiado!";
    setTimeout(() => (btn.textContent = "Copiar JSON"), 1600);
  });

  ejecutarSimulacion();
}

function setFeriadoRadio(val) {
  document.querySelectorAll('input[name="sim-feriado"]').forEach((r) => {
    r.checked = Number(r.value) === Number(val);
  });
}

async function ejecutarSimulacion() {
  const fecha = document.getElementById("sim-fecha").value;
  const temp_c = parseFloat(document.getElementById("sim-temp").value);
  const lluvia_mm = parseFloat(document.getElementById("sim-lluvia").value);
  const feriado = parseInt(
    document.querySelector('input[name="sim-feriado"]:checked')?.value || "0",
    10
  );

  const historial = document
    .getElementById("sim-historial")
    .value.split(",")
    .map((s) => parseFloat(s.trim()))
    .filter((n) => Number.isFinite(n));

  if (historial.length !== 28) {
    alert("El historial debe contener exactamente 28 números positivos separados por coma.");
    return;
  }

  const payload = { fecha, historial, temp_c, lluvia_mm, feriado };

  try {
    const resp = await fetch("/api/simular", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await resp.json();
    if (!resp.ok) {
      alert(`Error de validación (${resp.status}): ${JSON.stringify(data)}`);
      return;
    }

    const i = data.interpretacion;
    document.getElementById("sim-out-demanda").textContent = `${fmt(data.demanda_m3, 1)} m³`;
    document.getElementById("sim-out-rango").textContent =
      `Rango estimado (±RMSE): ${fmt(i.rango_estimado_m3.min, 0)} – ${fmt(i.rango_estimado_m3.max, 0)} m³`;

    const badge = document.getElementById("sim-out-alerta");
    badge.textContent = i.etiqueta_alerta;
    badge.className = `badge ${badgeClass(i.color)}`;

    document.getElementById("sim-out-latencia").textContent = `${data.latencia_ms} ms · ${data.modelo}`;
    document.getElementById("sim-out-familias").textContent = `~${fmtInt(i.equivalencias_ciudadanas.familias_abastecidas_aprox)}`;
    document.getElementById("sim-out-tanques").textContent = fmtInt(i.equivalencias_ciudadanas.tanques_domesticos_1100l);
    document.getElementById("sim-out-reserva").textContent = `${fmt(i.operacion.reserva_recomendada_m3, 0)} m³`;
    document.getElementById("sim-out-bombeo").textContent = `${i.operacion.horas_bombeo_sugeridas} h/día`;
    document.getElementById("sim-out-resumen").textContent = `${i.resumen_ciudadano} ${i.operacion.accion_operativa}`;

    // Preview exacto del contrato POST /predecir
    const preview = {
      POST_predecir_request: {
        fecha: payload.fecha,
        historial: `[28 valores: ${historial[0]} ... ${historial[27]}]`,
        temp_c: payload.temp_c,
        lluvia_mm: payload.lluvia_mm,
        feriado: payload.feriado,
      },
      POST_predecir_response: {
        demanda_m3: data.demanda_m3,
        modelo: data.modelo,
      },
    };
    document.getElementById("sim-json-preview").textContent = JSON.stringify(preview, null, 2);

    renderSimCompareChart(data.demanda_m3, i.comparacion);
  } catch (err) {
    console.error("Error simulación:", err);
  }
}

function renderSimCompareChart(predVal, comp) {
  if (typeof Chart === "undefined") return;
  destroyChart("simCompare");
  const tc = getThemeColors();
  const ctx = document.getElementById("chart-sim-compare").getContext("2d");

  state.charts.simCompare = new Chart(ctx, {
    type: "bar",
    data: {
      labels: ["Red GRU (Actual)", "Persistencia (Ayer)", "Estacional (7d)", "Prom. últimos 7d"],
      datasets: [
        {
          label: "m³/día",
          data: [
            predVal,
            comp.persistencia_ayer_m3,
            comp.estacional_7d_m3,
            comp.promedio_7d_m3,
          ],
          backgroundColor: ["#0284c7", "#94a3b8", "#64748b", "#06b6d4"],
          borderRadius: 8,
        },
      ],
    },
    options: {
      indexAxis: "y",
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { display: false } },
      scales: {
        x: {
          suggestedMin: Math.floor(
            Math.min(predVal, comp.persistencia_ayer_m3, comp.estacional_7d_m3, comp.promedio_7d_m3) - 250
          ),
          ticks: { color: tc.text },
          grid: { color: tc.grid },
        },
        y: { ticks: { color: tc.text }, grid: { display: false } },
      },
    },
  });
}

/* ==================== PLAN 7 DÍAS Y LOTE ==================== */
function inicializarTablaSemana(data) {
  const baseDate = new Date(data.ventana_reciente.fecha_sugerida + "T12:00:00");
  const tbody = document.getElementById("tabla-semana-body");
  const diasEs = ["Domingo", "Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado"];

  const tempsDefault = [12.5, 13.8, 15.2, 11.0, 10.4, 14.6, 16.0];
  const lluviasDefault = [0.0, 0.0, 0.0, 6.5, 12.0, 1.5, 0.0];

  tbody.innerHTML = "";
  for (let i = 0; i < 7; i++) {
    const d = new Date(baseDate);
    d.setDate(baseDate.getDate() + i);
    const iso = d.toISOString().slice(0, 10);
    const nombreDia = diasEs[d.getDay()];

    const tr = document.createElement("tr");
    tr.dataset.fecha = iso;
    tr.innerHTML = `
      <td><strong>${iso}</strong></td>
      <td>${nombreDia}</td>
      <td><input type="number" class="wk-temp" step="0.5" min="2" max="26" value="${tempsDefault[i]}" /></td>
      <td><input type="number" class="wk-lluvia" step="0.5" min="0" max="60" value="${lluviasDefault[i]}" /></td>
      <td>
        <select class="wk-feriado">
          <option value="0" selected>No</option>
          <option value="1">Sí (Feriado)</option>
        </select>
      </td>
      <td class="wk-demanda">--</td>
      <td class="wk-reserva">--</td>
      <td class="wk-bombeo">--</td>
      <td class="wk-nivel">--</td>
    `;
    tbody.appendChild(tr);
  }

  document.getElementById("btn-calc-semana")?.addEventListener("click", calcularSemana);
  document.getElementById("btn-export-csv")?.addEventListener("click", exportarCSV);
  document.getElementById("btn-print-report")?.addEventListener("click", () => window.print());

  document.querySelectorAll(".batch-run-btn").forEach((btn) => {
    btn.addEventListener("click", () => probarLoteOficial(parseInt(btn.dataset.n, 10)));
  });
}

async function calcularSemana() {
  if (!state.resumen) return;
  const rows = Array.from(document.querySelectorAll("#tabla-semana-body tr"));
  const dias = rows.map((tr) => ({
    fecha: tr.dataset.fecha,
    temp_c: parseFloat(tr.querySelector(".wk-temp").value) || 12.0,
    lluvia_mm: Math.max(0, parseFloat(tr.querySelector(".wk-lluvia").value) || 0.0),
    feriado: parseInt(tr.querySelector(".wk-feriado").value, 10) || 0,
  }));

  const resp = await fetch("/api/pronostico_semana", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      historial_inicial: state.resumen.ventana_reciente.historial,
      dias,
    }),
  });
  const data = await resp.json();
  state.semanaResultado = data;

  rows.forEach((tr, idx) => {
    const r = data.dias[idx];
    tr.querySelector(".wk-demanda").innerHTML = `<strong>${fmt(r.demanda_m3, 1)} m³</strong>`;
    tr.querySelector(".wk-reserva").textContent = `${fmt(r.reserva_recomendada_m3, 0)} m³`;
    tr.querySelector(".wk-bombeo").textContent = `${r.horas_bombeo} h`;
    tr.querySelector(".wk-nivel").innerHTML = `<span class="badge ${badgeClass(r.color)}">${r.etiqueta_alerta}</span>`;
  });

  document.getElementById("wk-total").textContent = `${fmt(data.total_periodo_m3, 0)} m³`;
  document.getElementById("wk-prom").textContent = `${fmt(data.promedio_diario_m3, 1)} m³/día`;
  document.getElementById("wk-pico").textContent = `${data.pico_dia.dia_semana} (${fmt(data.pico_dia.demanda_m3, 0)} m³)`;
  document.getElementById("wk-lat").textContent = `${data.latencia_total_ms} ms (${data.modelo})`;

  renderSemanaChart(data);
}

function renderSemanaChart(data) {
  if (typeof Chart === "undefined") return;
  destroyChart("semana");
  const tc = getThemeColors();
  const ctx = document.getElementById("chart-semana").getContext("2d");

  state.charts.semana = new Chart(ctx, {
    type: "bar",
    data: {
      labels: data.dias.map((d) => `${d.dia_semana.slice(0, 3)} ${d.fecha.slice(5)}`),
      datasets: [
        {
          label: "Demanda Pronosticada (m³)",
          data: data.dias.map((d) => d.demanda_m3),
          backgroundColor: "#0284c7",
          borderRadius: 8,
        },
        {
          type: "line",
          label: "Reserva Operativa Sugerida (+15%)",
          data: data.dias.map((d) => d.reserva_recomendada_m3),
          borderColor: "#10b981",
          backgroundColor: "#10b981",
          borderWidth: 2.5,
          tension: 0.25,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { labels: { color: tc.text } } },
      scales: {
        x: { ticks: { color: tc.text }, grid: { display: false } },
        y: { ticks: { color: tc.text }, grid: { color: tc.grid } },
      },
    },
  });
}

function exportarCSV() {
  if (!state.semanaResultado) return;
  const header = "fecha,dia_semana,temp_c,lluvia_mm,feriado,demanda_m3,reserva_recomendada_m3,horas_bombeo,nivel_alerta\n";
  const lines = state.semanaResultado.dias
    .map(
      (d) =>
        `${d.fecha},${d.dia_semana},${d.temp_c},${d.lluvia_mm},${d.feriado},${d.demanda_m3},${d.reserva_recomendada_m3},${d.horas_bombeo},"${d.etiqueta_alerta}"`
    )
    .join("\n");
  const blob = new Blob([header + lines], { type: "text/csv;charset=utf-8;" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `plan_agua_el_tambo_7dias_${state.semanaResultado.modelo}.csv`;
  a.click();
}

async function probarLoteOficial(n) {
  const box = document.getElementById("batch-result-box");
  box.textContent = `Enviando ${n} casos a POST /predecir_lote...`;

  const histResp = await fetch(`/api/historico?dias=${n + 28}`);
  const histData = await histResp.json();
  const regs = histData.registros;

  const casos = [];
  for (let i = 28; i < Math.min(regs.length, 28 + n); i++) {
    casos.push({
      fecha: regs[i].fecha,
      historial: regs.slice(i - 28, i).map((r) => r.demanda_limpia),
      temp_c: regs[i].temp_c,
      lluvia_mm: regs[i].lluvia_mm,
      feriado: regs[i].feriado,
    });
  }

  const t0 = performance.now();
  const resp = await fetch("/predecir_lote", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ casos }),
  });
  const ms = (performance.now() - t0).toFixed(1);
  const json = await resp.json();

  if (!resp.ok) {
    box.innerHTML = `<span class="badge badge-danger">HTTP ${resp.status}</span> ${JSON.stringify(json)}`;
    return;
  }

  const vals = json.resultados.map((r) => r.demanda_m3);
  const prom = vals.reduce((a, b) => a + b, 0) / vals.length;
  const minV = Math.min(...vals);
  const maxV = Math.max(...vals);

  box.innerHTML = `
    <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:8px;">
      <span class="badge badge-success">HTTP 200 OK</span>
      <span class="badge badge-info">n = ${json.n} casos</span>
      <span class="badge badge-neutral">Latencia total: ${ms} ms</span>
      <span class="badge badge-neutral">Modelo: ${json.resultados[0]?.modelo}</span>
    </div>
    <p>Promedio predicho: <strong>${fmt(prom, 1)} m³</strong> · Mín: <strong>${fmt(minV, 1)} m³</strong> · Máx: <strong>${fmt(maxV, 1)} m³</strong></p>
  `;
}

/* ==================== TAB 4: MODELOS, MLOPS Y VERIFICADOR ==================== */
async function cargarModelos() {
  const resp = await fetch("/api/modelos");
  const data = await resp.json();
  state.modelos = data;

  renderModelosChart(data.comparacion_modelos);

  // Registro de versiones
  const regWrap = document.getElementById("registry-cards");
  const activa = data.servicio.modelo;
  const modelosReg = data.registro?.modelos || [];
  regWrap.innerHTML = modelosReg
    .map((m) => {
      const esActiva = m.version === activa;
      return `
        <div class="registry-card ${esActiva ? "is-active" : ""}">
          <div class="registry-top">
            <h4>Versión ${m.version} · ${m.configuracion} (${m.arquitectura})</h4>
            <span class="badge ${esActiva ? "badge-success" : "badge-neutral"}">
              ${esActiva ? "ACTIVA EN CONTENEDOR" : "RESPALDO / ROLLBACK"}
            </span>
          </div>
          <div class="registry-meta">
            <div><strong>Semilla:</strong> ${m.semilla}</div>
            <div><strong>Fecha:</strong> ${m.fecha || "2026-12-09"}</div>
            <div><strong>RMSE Validación:</strong> ${fmt(m.metricas_validacion.RMSE, 2)} m³</div>
            <div><strong>MAE Validación:</strong> ${fmt(m.metricas_validacion.MAE, 2)} m³</div>
            <div><strong>Units / LR:</strong> ${m.parametros.units} / ${m.parametros.learning_rate}</div>
            <div><strong>Épocas:</strong> ${m.parametros.epocas_ejecutadas}</div>
          </div>
          <div class="sha-line"><strong>SHA-256:</strong> ${m.sha256}</div>
        </div>
      `;
    })
    .join("");

  // Tabla 12 corridas
  const tbody = document.getElementById("tabla-semillas-body");
  tbody.innerHTML = (data.resultados_semillas || [])
    .map(
      (r) => `
      <tr>
        <td><strong>${r.arquitectura}</strong></td>
        <td>${r.config}</td>
        <td>${r.units}</td>
        <td>${r.learning_rate}</td>
        <td>${r.semilla}</td>
        <td>${r.epocas}</td>
        <td><strong>${fmt(r.rmse, 2)}</strong></td>
        <td>${fmt(r.mae, 2)}</td>
      </tr>
    `
    )
    .join("");
}

function renderModelosChart(lista) {
  if (typeof Chart === "undefined" || !lista?.length) return;
  destroyChart("modelos");
  const tc = getThemeColors();
  const ctx = document.getElementById("chart-modelos").getContext("2d");

  state.charts.modelos = new Chart(ctx, {
    type: "bar",
    data: {
      labels: lista.map((m) => m.modelo),
      datasets: [
        {
          label: "RMSE (m³/día)",
          data: lista.map((m) => m.rmse_media),
          backgroundColor: "#0284c7",
          borderRadius: 8,
        },
        {
          label: "MAE (m³/día)",
          data: lista.map((m) => m.mae_media),
          backgroundColor: "#06b6d4",
          borderRadius: 8,
        },
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      plugins: { legend: { labels: { color: tc.text } } },
      scales: {
        x: { ticks: { color: tc.text }, grid: { display: false } },
        y: { ticks: { color: tc.text }, grid: { color: tc.grid } },
      },
    },
  });
}

async function ejecutarAutoverificacionUI() {
  const out = document.getElementById("verify-output");
  out.innerHTML = "<p class='small-muted'>Ejecutando comprobaciones reales contra el contenedor...</p>";

  const checks = [];
  try {
    const rSalud = await fetch("/salud");
    const jSalud = await rSalud.json();
    checks.push({
      nombre: "GET /salud → 200",
      ok: rSalud.status === 200 && jSalud.estado === "ok",
      detalle: `modelo=${jSalud.modelo}`,
    });

    const r422 = await fetch("/predecir", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({}),
    });
    checks.push({
      nombre: "POST /predecir vacío → 422",
      ok: r422.status === 422,
      detalle: `HTTP ${r422.status}`,
    });

    const r404 = await fetch("/ruta-que-no-existe");
    checks.push({
      nombre: "GET ruta inexistente → 404",
      ok: r404.status === 404,
      detalle: `HTTP ${r404.status}`,
    });

    const rAuto = await fetch("/api/autoverificar", { method: "POST" });
    const jAuto = await rAuto.json();
    checks.push({
      nombre: "SHA-256 verificado antes de cargar",
      ok: jAuto.sha256_verificado === true,
      detalle: "Integridad confirmada",
    });
    checks.push({
      nombre: "Latencia p95 < 500 ms (25 corridas)",
      ok: jAuto.cumple_p95_500ms,
      detalle: `p50=${jAuto.latencia_p50_ms} ms | p95=${jAuto.latencia_p95_ms} ms`,
    });
    checks.push({
      nombre: "Consistencia /predecir_lote vs /predecir (≤ 1 m³)",
      ok: jAuto.cumple_consistencia_1m3,
      detalle: `dif máx=${jAuto.diferencia_lote_vs_individual_m3} m³`,
    });
  } catch (err) {
    checks.push({ nombre: "Error de red", ok: false, detalle: String(err) });
  }

  out.innerHTML = checks
    .map(
      (c) => `
      <div class="verify-item">
        <span><strong>${c.ok ? "✔" : "✘"}</strong> ${c.nombre}</span>
        <span class="badge ${c.ok ? "badge-success" : "badge-danger"}">${c.detalle}</span>
      </div>
    `
    )
    .join("");
}

/* ==================== EVENTOS GLOBALES ==================== */
document.addEventListener("DOMContentLoaded", () => {
  initNavigation();
  cargarEstadoYSalud();

  document.querySelectorAll("#range-selector .seg-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("#range-selector .seg-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      cargarHistorico(parseInt(btn.dataset.days, 10));
    });
  });

  document.getElementById("btn-run-verify")?.addEventListener("click", ejecutarAutoverificacionUI);
});
