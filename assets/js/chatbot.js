(function () {
  "use strict";
  if (document.getElementById("evChatPanel")) return;

  // El endpoint de Preview se usa solo para validar esta rama.
  // Antes de producción debe apuntar al backend que tenga desplegado el endpoint.
  var CHATBOT_ENDPOINT = "https://escudo-vecinal-chatbot-preview.onrender.com/api/chatbot/message";
  var launcher = document.createElement("button");
  launcher.className = "ev-chat-launcher";
  launcher.type = "button";
  launcher.textContent = "💬 Asistente Vecinal";
  launcher.setAttribute("aria-label", "Abrir Asistente Vecinal");
  launcher.setAttribute("aria-expanded", "false");
  launcher.setAttribute("aria-controls", "evChatPanel");

  var panel = document.createElement("section");
  panel.className = "ev-chat-panel";
  panel.id = "evChatPanel";
  panel.setAttribute("aria-label", "Chat con Asistente Vecinal");
  panel.hidden = true;
  panel.innerHTML = '<div class="ev-chat-head"><div><div class="ev-chat-title">Asistente Vecinal</div><div class="ev-chat-subtitle">Prevención de estafas digitales</div></div><button class="ev-chat-close" type="button" aria-label="Cerrar chat">×</button></div><div class="ev-chat-notice">No escribas contraseñas, códigos, datos bancarios ni información personal. Las conversaciones no se guardan en Escudo Vecinal. Si se utiliza IA, la consulta se procesa mediante el proveedor configurado.</div><div class="ev-chat-messages" id="evChatMessages" role="log" aria-live="polite"></div><div class="ev-chat-status" id="evChatStatus" aria-live="polite"></div><form class="ev-chat-form" id="evChatForm"><textarea class="ev-chat-input" id="evChatInput" maxlength="1200" rows="1" aria-label="Escribí tu consulta" placeholder="¿Cómo puedo reconocer una estafa?" required></textarea><button class="ev-chat-send" id="evChatSend" type="submit">Enviar</button></form>';
  document.body.appendChild(launcher);
  document.body.appendChild(panel);

  var messages = panel.querySelector("#evChatMessages");
  var form = panel.querySelector("#evChatForm");
  var input = panel.querySelector("#evChatInput");
  var send = panel.querySelector("#evChatSend");
  var status = panel.querySelector("#evChatStatus");

  function addBubble(value, kind) {
    var bubble = document.createElement("div");
    bubble.className = "ev-chat-bubble " + kind;
    bubble.textContent = value;
    messages.appendChild(bubble);
    messages.scrollTop = messages.scrollHeight;
  }
  function openChat() {
    panel.hidden = false;
    launcher.setAttribute("aria-expanded", "true");
    if (!messages.childElementCount) {
      addBubble("¡Hola! Soy Asistente Vecinal. Puedo orientarte para reconocer estafas y saber cómo actuar. ¿Qué te gustaría consultar?", "bot");
    }
    input.focus();
  }
  function closeChat() {
    panel.hidden = true;
    launcher.setAttribute("aria-expanded", "false");
    launcher.focus();
  }
  launcher.addEventListener("click", function () {
    if (panel.hidden) openChat(); else closeChat();
  });
  panel.querySelector(".ev-chat-close").addEventListener("click", closeChat);

  form.addEventListener("submit", function (event) {
    event.preventDefault();
    var message = input.value.trim();
    if (message.length < 2 || send.disabled) return;
    addBubble(message, "user");
    input.value = "";
    send.disabled = true;
    status.textContent = "Preparando una respuesta…";
    var municipalityView = document.getElementById("muni");
    var scope = municipalityView && !municipalityView.hidden ? "institutional" : "citizen";

    fetch(CHATBOT_ENDPOINT, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: message, scope: scope })
    }).then(function (response) {
      return response.json().catch(function () { return {}; }).then(function (data) {
        if (!response.ok) throw new Error(data.message || data.detail || "El servidor respondió con error " + response.status);
        return data;
      });
    }).then(function (data) {
      addBubble(data.answer || "No pude preparar una respuesta. Probá nuevamente.", "bot");
      status.textContent = data.mode === "ai" ? "Respuesta generada con IA" : "Orientación preventiva";
    }).catch(function (error) {
      addBubble(error.message || "No se pudo conectar. Intentá nuevamente.", "bot");
      status.textContent = "";
    }).finally(function () {
      send.disabled = false;
      input.focus();
    });
  });
})();