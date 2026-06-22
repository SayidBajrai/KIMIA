/**
 * KIMIA IDE — shell controller
 * Tab system, sidebar pin, AI panel toggle, keyboard shortcuts.
 */
(function () {
  "use strict";

  var STORAGE_TABS = "kimia-ide-tabs";
  var STORAGE_PANEL = "kimia-ai-panel-collapsed";
  var STORAGE_SIDEBAR_PIN = "kimia-sidebar-pinned";
  var STORAGE_PANEL_WIDTH = "kimia-ai-panel-width";

  var sidebar = document.getElementById("sidebar");
  var tabContainer = document.getElementById("ide-tabs");
  var aiPanel = document.getElementById("ide-ai-panel");
  var statusContext = document.getElementById("ide-status-context");

  function pageTitle() {
    return document.body.getAttribute("data-page-title") || document.title.split("—")[0].trim() || "Untitled";
  }

  function pagePath() {
    return document.body.getAttribute("data-page-path") || window.location.pathname;
  }

  function loadTabs() {
    try {
      return JSON.parse(localStorage.getItem(STORAGE_TABS) || "[]");
    } catch (e) {
      return [];
    }
  }

  function saveTabs(tabs) {
    localStorage.setItem(STORAGE_TABS, JSON.stringify(tabs.slice(0, 12)));
  }

  function ensureCurrentTab() {
    var tabs = loadTabs();
    var path = pagePath();
    var title = pageTitle();
    var idx = tabs.findIndex(function (t) { return t.path === path; });
    if (idx === -1) {
      tabs.push({ id: "tab-" + Date.now(), path: path, title: title });
    } else {
      tabs[idx].title = title;
    }
    saveTabs(tabs);
    return { tabs: tabs, activePath: path };
  }

  function renderTabs() {
    if (!tabContainer) return;
    var state = ensureCurrentTab();
    tabContainer.innerHTML = "";
    state.tabs.forEach(function (tab) {
      var el = document.createElement("a");
      el.href = tab.path;
      el.className = "ide-tab" + (tab.path === state.activePath ? " active" : "");
      el.setAttribute("role", "tab");
      el.setAttribute("aria-selected", tab.path === state.activePath ? "true" : "false");
      el.dataset.path = tab.path;
      el.innerHTML =
        '<svg class="w-3 h-3 shrink-0 opacity-50" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.5" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m0 12.75h7.5m-7.5 3H12M10.5 2.25H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z"/></svg>' +
        '<span class="truncate">' + escapeHtml(tab.title) + "</span>" +
        '<button type="button" class="ide-tab-close" aria-label="Close tab" data-close="' + escapeHtml(tab.path) + '">' +
        '<svg class="w-2.5 h-2.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12"/></svg></button>';
      tabContainer.appendChild(el);
    });

    tabContainer.querySelectorAll("[data-close]").forEach(function (btn) {
      btn.addEventListener("click", function (e) {
        e.preventDefault();
        e.stopPropagation();
        closeTab(btn.getAttribute("data-close"));
      });
    });
  }

  function closeTab(path) {
    var tabs = loadTabs().filter(function (t) { return t.path !== path; });
    saveTabs(tabs);
    if (path === pagePath() && tabs.length) {
      window.location.href = tabs[tabs.length - 1].path;
    } else if (!tabs.length) {
      saveTabs([{ id: "home", path: "/", title: "Workspace" }]);
      window.location.href = "/";
    } else {
      renderTabs();
    }
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/"/g, "&quot;");
  }

  function setAiPanelCollapsed(collapsed) {
    if (!aiPanel) return;
    aiPanel.dataset.collapsed = collapsed ? "true" : "false";
    localStorage.setItem(STORAGE_PANEL, collapsed ? "true" : "false");
    var toggle = document.getElementById("ide-toggle-ai");
    if (toggle) toggle.setAttribute("aria-pressed", collapsed ? "false" : "true");
  }

  function toggleAiPanel() {
    var collapsed = aiPanel && aiPanel.dataset.collapsed === "true";
    setAiPanelCollapsed(!collapsed);
  }

  function initSidebarPin() {
    if (!sidebar) return;
    var pinned = localStorage.getItem(STORAGE_SIDEBAR_PIN) === "true";
    sidebar.dataset.pinned = pinned ? "true" : "false";
    var pinBtn = document.getElementById("sidebar-pin");
    if (pinBtn) {
      pinBtn.addEventListener("click", function () {
        pinned = sidebar.dataset.pinned !== "true";
        sidebar.dataset.pinned = pinned ? "true" : "false";
        localStorage.setItem(STORAGE_SIDEBAR_PIN, pinned ? "true" : "false");
      });
    }
  }

  function initPanelResize() {
    var handle = document.getElementById("ide-ai-resize");
    if (!handle || !aiPanel) return;
    var stored = localStorage.getItem(STORAGE_PANEL_WIDTH);
    if (stored) document.documentElement.style.setProperty("--ide-ai-panel-w", stored);

    var dragging = false;
    handle.addEventListener("mousedown", function (e) {
      dragging = true;
      handle.classList.add("dragging");
      e.preventDefault();
    });
    document.addEventListener("mousemove", function (e) {
      if (!dragging) return;
      var w = Math.min(560, Math.max(280, window.innerWidth - e.clientX));
      document.documentElement.style.setProperty("--ide-ai-panel-w", w + "px");
    });
    document.addEventListener("mouseup", function () {
      if (!dragging) return;
      dragging = false;
      handle.classList.remove("dragging");
      var w = getComputedStyle(document.documentElement).getPropertyValue("--ide-ai-panel-w").trim();
      localStorage.setItem(STORAGE_PANEL_WIDTH, w);
    });
  }

  function initShortcuts() {
    document.addEventListener("keydown", function (e) {
      if ((e.metaKey || e.ctrlKey) && e.key === "k") {
        e.preventDefault();
        if (window.KimiaPalette) window.KimiaPalette.open();
        return;
      }
      if ((e.metaKey || e.ctrlKey) && e.key === "l") {
        e.preventDefault();
        toggleAiPanel();
        return;
      }
      if ((e.metaKey || e.ctrlKey) && /^[1-9]$/.test(e.key)) {
        var link = document.querySelector('[data-shortcut="' + e.key + '"]');
        if (link && link.href) {
          e.preventDefault();
          window.location.href = link.href;
        }
      }
    });
  }

  function initStatusBar() {
    if (statusContext) statusContext.textContent = pageTitle();
    var paletteBtn = document.getElementById("ide-status-palette");
    var aiBtn = document.getElementById("ide-status-ai");
    if (paletteBtn) paletteBtn.addEventListener("click", function () {
      if (window.KimiaPalette) window.KimiaPalette.open();
    });
    if (aiBtn) aiBtn.addEventListener("click", toggleAiPanel);
  }

  function bindUi() {
    var toggleAi = document.getElementById("ide-toggle-ai");
    var closeAi = document.getElementById("ai-close-panel");
    var openPalette = document.getElementById("ide-open-palette");
    var newTab = document.getElementById("ide-tab-new");

    if (toggleAi) toggleAi.addEventListener("click", toggleAiPanel);
    if (closeAi) closeAi.addEventListener("click", function () { setAiPanelCollapsed(true); });
    if (openPalette) openPalette.addEventListener("click", function () {
      if (window.KimiaPalette) window.KimiaPalette.open();
    });
    if (newTab) newTab.addEventListener("click", function () {
      if (window.KimiaPalette) window.KimiaPalette.open();
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    renderTabs();
    initSidebarPin();
    initPanelResize();
    initShortcuts();
    initStatusBar();
    bindUi();
    setAiPanelCollapsed(localStorage.getItem(STORAGE_PANEL) === "true");
  });

  window.KimiaIDE = {
    openPalette: function () {
      if (window.KimiaPalette) window.KimiaPalette.open();
    },
    toggleAiPanel: toggleAiPanel,
    getContext: function () {
      return {
        path: pagePath(),
        title: pageTitle(),
      };
    },
  };
})();
