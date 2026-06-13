/**
 * Molecular — Theme Manager
 * ~~~~~~~~~~~~~~~~~~~~~~~~~~
 *
 * Manages dark / light theme with localStorage persistence and OS
 * preference detection.
 *
 * The initial theme is applied via an inline script in base.html to
 * prevent a flash of unstyled content (FOUC).  This file handles
 * subsequent toggles and synchronises the state with the DOM.
 */

(function () {
  "use strict";

  const STORAGE_KEY = "molecular-theme";

  // ---- Helpers -----------------------------------------------------------

  /** Return the currently active theme ('dark' | 'light'). */
  function getTheme() {
    return document.documentElement.classList.contains("dark") ? "dark" : "light";
  }

  /** Persist the theme choice to localStorage. */
  function saveTheme(theme) {
    try {
      localStorage.setItem(STORAGE_KEY, theme);
    } catch (_) {
      /* localStorage may be unavailable in some environments */
    }
  }

  /** Apply a theme to the document. */
  function applyTheme(theme) {
    const html = document.documentElement;
    if (theme === "dark") {
      html.classList.add("dark");
      html.setAttribute("data-theme", "dark");
    } else {
      html.classList.remove("dark");
      html.setAttribute("data-theme", "light");
    }
    saveTheme(theme);

    // Notify the toggle button of the change
    updateToggleButton(theme);
  }

  /** Toggle between dark and light. */
  function toggleTheme() {
    const current = getTheme();
    applyTheme(current === "dark" ? "light" : "dark");
  }

  /** Update any theme-toggle button text/icons to match current theme. */
  function updateToggleButton(theme) {
    const buttons = document.querySelectorAll(
      "#theme-toggle, #settings-theme-toggle"
    );
    buttons.forEach((btn) => {
      if (!btn) return;
      const spans = btn.querySelectorAll("span");
      spans.forEach((span) => {
        if (span.textContent.includes("Dark") || span.textContent.includes("Light")) {
          span.textContent =
            theme === "dark" ? "Light Mode" : "Dark Mode";
        }
      });
    });
  }

  // ---- Initialisation ----------------------------------------------------

  // Ensure the initial OS-preference / stored theme is applied (the inline
  // script in base.html already does this, but we re-apply here in case
  // this script loads asynchronously).
  const stored = (function () {
    try {
      return localStorage.getItem(STORAGE_KEY);
    } catch (_) {
      return null;
    }
  })();
  const prefersDark = window.matchMedia("(prefers-color-scheme: dark)").matches;
  const initial = stored || (prefersDark ? "dark" : "light");
  applyTheme(initial);

  // ---- Event listeners ---------------------------------------------------

  // Listen for clicks on any element with id="theme-toggle"
  document.addEventListener("click", function (e) {
    const target = e.target.closest("#theme-toggle, #settings-theme-toggle");
    if (target) {
      e.preventDefault();
      toggleTheme();
    }
  });

  // Watch for OS-level theme changes when the user hasn't explicitly set one.
  window
    .matchMedia("(prefers-color-scheme: dark)")
    .addEventListener("change", function (e) {
      const storedPref = (function () {
        try {
          return localStorage.getItem(STORAGE_KEY);
        } catch (_) {
          return null;
        }
      })();
      if (!storedPref) {
        applyTheme(e.matches ? "dark" : "light");
      }
    });
})();
