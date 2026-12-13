/**
 * AquaBot — Widget Conversacional Flotante conectado a POST /api/chat
 * Inspirado en el patrón UX de eligebien2026 + inferencia real en vivo con red GRU.
 */

(function () {
  let isOpen = false;
  let initialized = false;

  const SUGERENCIAS_INICIALES = [
    "¿Cuánta agua se necesitará mañana con 16°C y sin lluvia?",
    "¿Qué día de la semana se consume más agua?",
    "¿Por qué se eligió el modelo GRU?",
    "Dame consejos para ahorrar agua en casa",
  ];

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;");
  }

  function formatMarkdown(text) {
    let html = escapeHtml(text);
    html = html.replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>");
    html = html.replace(/`([^`]+)`/g, "<code>$1</code>");
    html = html.replace(/\n/g, "<br>");
    return html;
  }

  function renderWidget() {
    const root = document.getElementById("aquabot-root");
    if (!root || initialized) return;
    initialized = true;

    root.innerHTML = `
      <button class="aquabot-fab" id="aquabot-fab" aria-label="Abrir asistente AquaBot">
        <span>💧</span>
        <span>AquaBot IA</span>
      </button>

      <div class="aquabot-window" id="aquabot-window" role="dialog" aria-label="Asistente AquaBot">
        <div class="aquabot-header">
          <div class="aquabot-id">
            <div class="aquabot-avatar" aria-hidden="true">🤖</div>
            <div>
              <h3>AquaBot · El Tambo</h3>
              <p id="aquabot-status">En línea • Conectado a red GRU</p>
            </div>
          </div>
          <div class="aquabot-header-btns">
            <button class="aquabot-hbtn" id="aquabot-clear" title="Reiniciar conversación" aria-label="Reiniciar chat">↺</button>
            <button class="aquabot-hbtn" id="aquabot-close" title="Cerrar" aria-label="Cerrar chat">&times;</button>
          </div>
        </div>

        <div class="aquabot-messages" id="aquabot-messages"></div>
        <div class="aquabot-suggestions" id="aquabot-suggestions"></div>

        <form class="aquabot-input-bar" id="aquabot-form">
          <input
            type="text"
            class="aquabot-input"
            id="aquabot-input"
            placeholder="Pregunta por el pronóstico, clima o modelo..."
            autocomplete="off"
          />
          <button type="submit" class="aquabot-send" aria-label="Enviar">➤</button>
        </form>
      </div>
    `;

    document.getElementById("aquabot-fab").addEventListener("click", () => setOpen(true));
    document.getElementById("aquabot-close").addEventListener("click", () => setOpen(false));
    document.getElementById("aquabot-clear").addEventListener("click", resetChat);
    document.getElementById("aquabot-form").addEventListener("submit", (e) => {
      e.preventDefault();
      const input = document.getElementById("aquabot-input");
      const msg = input.value.trim();
      if (!msg) return;
      input.value = "";
      enviarMensaje(msg);
    });

    resetChat();
  }

  function setOpen(open) {
    isOpen = open;
    document.getElementById("aquabot-window")?.classList.toggle("active", isOpen);
    document.getElementById("aquabot-fab")?.classList.toggle("hidden", isOpen);
    if (isOpen) {
      document.getElementById("aquabot-input")?.focus();
    }
  }

  function resetChat() {
    const box = document.getElementById("aquabot-messages");
    if (!box) return;
    box.innerHTML = "";
    agregarMensaje(
      "bot",
      "¡Hola! Soy **AquaBot**, tu asistente de **AquaForecast (Sector A · El Tambo)**.\n\n" +
        "Puedo calcular **pronósticos reales en vivo** con la red neuronal GRU, consultar datos históricos (2021–2025), darte consejos de ahorro o explicar la seguridad SHA-256 y MLOps del proyecto."
    );
    renderSugerencias(SUGERENCIAS_INICIALES);
  }

  function agregarMensaje(tipo, texto, prediccion = null) {
    const box = document.getElementById("aquabot-messages");
    const div = document.createElement("div");
    div.className = `chat-msg ${tipo}`;
    div.innerHTML = formatMarkdown(texto);

    if (prediccion) {
      const card = document.createElement("div");
      card.className = "chat-pred-card";
      card.innerHTML = `
        <div><span>Pronóstico (${prediccion.fecha})</span><strong>${Number(prediccion.demanda_m3).toLocaleString("es-PE")} m³</strong></div>
        <div><span>Nivel de Alerta</span><strong>${escapeHtml(prediccion.etiqueta_alerta)}</strong></div>
        <div><span>Familias aprox.</span><strong>~${Number(prediccion.familias).toLocaleString("es-PE")}</strong></div>
        <div><span>Reserva (+15%)</span><strong>${Number(prediccion.reserva_m3).toLocaleString("es-PE")} m³</strong></div>
      `;
      div.appendChild(card);
    }

    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
    return div;
  }

  function renderSugerencias(lista) {
    const wrap = document.getElementById("aquabot-suggestions");
    if (!wrap) return;
    wrap.innerHTML = "";
    (lista || []).forEach((s) => {
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "chip-btn";
      btn.textContent = s;
      btn.addEventListener("click", () => enviarMensaje(s));
      wrap.appendChild(btn);
    });
  }

  async function enviarMensaje(texto) {
    agregarMensaje("user", texto);
    const typingEl = agregarMensaje("bot", "Analizando con AquaForecast GRU…");

    try {
      const resp = await fetch("/api/chat", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ mensaje: texto }),
      });
      const data = await resp.json();
      typingEl.remove();

      if (!resp.ok) {
        agregarMensaje("bot", "No pude procesar esa consulta. Intenta reformular tu pregunta.");
        return;
      }

      if (data.modelo_activo) {
        const st = document.getElementById("aquabot-status");
        if (st) st.textContent = `En línea • Modelo ${data.modelo_activo} (${data.fuente === "gemini_con_datos_reales" ? "Gemini + GRU" : "GRU en vivo"})`;
      }

      agregarMensaje("bot", data.respuesta, data.prediccion || null);
      if (data.sugerencias?.length) {
        renderSugerencias(data.sugerencias);
      }
    } catch (err) {
      typingEl.remove();
      agregarMensaje("bot", "Error de conexión con el servidor de AquaForecast.");
    }
  }

  window.AquaBotUI = {
    open: () => setOpen(true),
    close: () => setOpen(false),
    ask: (q) => {
      setOpen(true);
      enviarMensaje(q);
    },
  };

  document.addEventListener("DOMContentLoaded", renderWidget);
})();
