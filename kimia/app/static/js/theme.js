/**
 * KIMIA — Theme Manager
 *
 * Theme is persisted in instance/settings.json (``theme``: ``dark`` | ``light``).
 * The inline script in base.html applies the server value before paint.
 */

(function () {
  "use strict";

  function getTheme() {
    return document.documentElement.classList.contains("dark") ? "dark" : "light";
  }

  function updateToggleButton(theme) {
    document.querySelectorAll("#theme-toggle, #settings-theme-toggle").forEach(function (btn) {
      btn.querySelectorAll(".theme-toggle-label").forEach(function (span) {
        var isDarkLabel = span.classList.contains("dark:hidden") || span.textContent.toLowerCase().includes("dark");
        var isLightLabel = span.classList.contains("hidden") && span.classList.contains("dark:inline");
        if (isDarkLabel || (!isLightLabel && span.textContent.toLowerCase().includes("mode"))) {
          /* labels use dark:hidden / hidden dark:inline — leave classes intact */
        }
      });
    });
  }

  function applyTheme(theme, persist) {
    var html = document.documentElement;
    if (theme === "dark") {
      html.classList.add("dark");
      html.setAttribute("data-theme", "dark");
    } else {
      html.classList.remove("dark");
      html.setAttribute("data-theme", "light");
    }
    window.__KIMIA_THEME__ = theme;
    updateToggleButton(theme);

    if (persist) {
      fetch("/api/theme", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ theme: theme }),
      }).then(function () {
        var sel = document.getElementById("settings-theme-select");
        if (sel) sel.value = theme;
      }).catch(function (err) {
        console.warn("[KIMIA] Failed to save theme to settings.json", err);
      });
    }
  }

  function toggleTheme() {
    applyTheme(getTheme() === "dark" ? "light" : "dark", true);
  }

  var initial = window.__KIMIA_THEME__ || "dark";
  applyTheme(initial, false);

  document.addEventListener("click", function (e) {
    var target = e.target.closest("#theme-toggle, #settings-theme-toggle");
    if (target) {
      e.preventDefault();
      toggleTheme();
    }
  });
})();
