/**
 * KIMIA — Main Application Script
 * Flash dismissal and small UI helpers.
 */
(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".flash-message").forEach(function (msg) {
      setTimeout(function () {
        msg.style.opacity = "0";
        msg.style.transform = "translateY(-4px)";
        msg.style.transition = "opacity 0.25s ease, transform 0.25s ease";
        setTimeout(function () { msg.remove(); }, 250);
      }, 5000);
    });
  });
})();
