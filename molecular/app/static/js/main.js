/**
 * Molecular — Main Application Script
 * ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
 *
 * Lightweight vanilla JS behaviours: flash dismissal, sidebar state,
 * and general UI enhancements.
 */

(function () {
  "use strict";

  // ---- Flash message auto-dismiss ----------------------------------------

  document.addEventListener("DOMContentLoaded", function () {
    document.querySelectorAll(".flash-message").forEach(function (msg) {
      setTimeout(function () {
        msg.style.opacity = "0";
        msg.style.transform = "translateY(-8px)";
        msg.style.transition = "opacity 0.3s ease, transform 0.3s ease";
        setTimeout(function () {
          msg.remove();
        }, 300);
      }, 5000);
    });
  });

  // ---- Keyboard shortcut: Cmd+K / Ctrl+K for search (placeholder) --------

  document.addEventListener("keydown", function (e) {
    if ((e.metaKey || e.ctrlKey) && e.key === "k") {
      e.preventDefault();
      console.log("[Molecular] Cmd+K / Ctrl+K pressed — search placeholder.");
      // Future: open a command palette / search modal
    }
  });

})();
