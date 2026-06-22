/**
 * KIMIA Command Palette — global search and actions (⌘K).
 */
(function () {
  "use strict";

  var root = document.getElementById("ide-palette-root");
  var input = document.getElementById("ide-palette-input");
  var resultsEl = document.getElementById("ide-palette-results");
  var backdrop = document.getElementById("ide-palette-backdrop");

  if (!root || !input || !resultsEl) return;

  var selectedIndex = 0;
  var items = [];
  var debounceTimer = null;

  var STATIC_ACTIONS = [
    { type: "action", title: "New project", subtitle: "Create a research workspace", url: "/projects/create", icon: "+" },
    { type: "action", title: "Open settings", subtitle: "AI provider and preferences", url: "/settings", icon: "⚙" },
    { type: "action", title: "AI Chemistry Lab", subtitle: "Predictions workbench", url: "/chemistry/predict", icon: "🧪" },
    { type: "action", title: "Compound library", subtitle: "Browse stored molecules", url: "/chemistry/compounds", icon: "📦" },
    { type: "action", title: "Toggle AI panel", subtitle: "Show or hide copilot", action: "toggle-ai", icon: "✦" },
    { type: "action", title: "Mutate protein", subtitle: "Open design workspace via projects", url: "/projects/", icon: "🧬" },
    { type: "action", title: "Import from PubChem", subtitle: "Search and import structures", url: "/chemistry/pubchem", icon: "🌐" },
  ];

  function open() {
    root.classList.remove("hidden");
    input.value = "";
    items = STATIC_ACTIONS.slice();
    selectedIndex = 0;
    render();
    setTimeout(function () { input.focus(); }, 50);
  }

  function close() {
    root.classList.add("hidden");
  }

  function render() {
    resultsEl.innerHTML = "";
    if (!items.length) {
      resultsEl.innerHTML = '<div class="px-4 py-6 text-xs text-center" style="color: var(--ide-subtle)">No results</div>';
      return;
    }
    items.forEach(function (item, i) {
      var el = document.createElement("div");
      el.className = "ide-palette-item" + (i === selectedIndex ? " selected" : "");
      el.setAttribute("role", "option");
      el.dataset.index = String(i);
      el.innerHTML =
        '<span class="w-6 text-center shrink-0 opacity-60">' + (item.icon || "→") + "</span>" +
        '<div class="min-w-0"><div class="font-medium truncate">' + escapeHtml(item.title) + '</div>' +
        (item.subtitle ? '<div class="text-2xs truncate" style="color: var(--ide-subtle)">' + escapeHtml(item.subtitle) + "</div>" : "") +
        "</div>" +
        (item.type ? '<kbd>' + item.type + "</kbd>" : "");
      el.addEventListener("mouseenter", function () {
        selectedIndex = i;
        render();
      });
      el.addEventListener("click", function () {
        execute(item);
      });
      resultsEl.appendChild(el);
    });
    var selected = resultsEl.querySelector(".selected");
    if (selected) selected.scrollIntoView({ block: "nearest" });
  }

  function escapeHtml(s) {
    return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;");
  }

  function execute(item) {
    close();
    if (item.action === "toggle-ai" && window.KimiaIDE) {
      window.KimiaIDE.toggleAiPanel();
      return;
    }
    if (item.url) window.location.href = item.url;
  }

  function filterStatic(q) {
    q = q.toLowerCase();
    return STATIC_ACTIONS.filter(function (a) {
      return (a.title + " " + (a.subtitle || "")).toLowerCase().indexOf(q) !== -1;
    });
  }

  async function searchRemote(q) {
    if (!q || q.length < 2) return [];
    try {
      var resp = await fetch("/api/search?q=" + encodeURIComponent(q));
      var data = await resp.json();
      return data.results || [];
    } catch (e) {
      return [];
    }
  }

  async function runSearch(q) {
    var staticItems = q ? filterStatic(q) : STATIC_ACTIONS.slice();
    var remote = await searchRemote(q);
    items = staticItems.concat(remote);
    selectedIndex = 0;
    render();
  }

  input.addEventListener("input", function () {
    clearTimeout(debounceTimer);
    var q = input.value.trim();
    debounceTimer = setTimeout(function () { runSearch(q); }, 120);
  });

  input.addEventListener("keydown", function (e) {
    if (e.key === "Escape") {
      e.preventDefault();
      close();
      return;
    }
    if (e.key === "ArrowDown") {
      e.preventDefault();
      selectedIndex = Math.min(items.length - 1, selectedIndex + 1);
      render();
      return;
    }
    if (e.key === "ArrowUp") {
      e.preventDefault();
      selectedIndex = Math.max(0, selectedIndex - 1);
      render();
      return;
    }
    if (e.key === "Enter" && items[selectedIndex]) {
      e.preventDefault();
      execute(items[selectedIndex]);
    }
  });

  if (backdrop) {
    backdrop.addEventListener("click", function (e) {
      if (e.target === backdrop) close();
    });
  }

  window.KimiaPalette = { open: open, close: close };
})();
