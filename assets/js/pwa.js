(function () {
  "use strict";
  if (!("serviceWorker" in navigator)) return;

  window.addEventListener("load", function () {
    navigator.serviceWorker.register("/sw.js").catch(function (error) {
      console.warn("No se pudo activar el modo PWA:", error);
    });
  });

  var installPrompt = null;
  window.addEventListener("beforeinstallprompt", function (event) {
    event.preventDefault();
    installPrompt = event;
    if (document.getElementById("evInstallButton")) return;

    var button = document.createElement("button");
    button.id = "evInstallButton";
    button.type = "button";
    button.textContent = "Instalar Escudo Vecinal";
    button.setAttribute("aria-label", "Instalar Escudo Vecinal en este dispositivo");
    button.style.cssText = "position:fixed;left:16px;bottom:18px;z-index:9997;border:1px solid #cbd7e8;border-radius:999px;padding:11px 16px;background:#fff;color:#123b78;font:600 14px Inter,Arial,sans-serif;box-shadow:0 6px 20px rgba(3,20,81,.16);cursor:pointer";
    button.addEventListener("click", function () {
      if (!installPrompt) return;
      installPrompt.prompt();
      installPrompt.userChoice.finally(function () {
        installPrompt = null;
        button.remove();
      });
    });
    document.body.appendChild(button);
  });

  window.addEventListener("appinstalled", function () {
    var button = document.getElementById("evInstallButton");
    if (button) button.remove();
    installPrompt = null;
  });
})();
