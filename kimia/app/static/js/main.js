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
  // ---- Sidebar collapse / expand ----
  var _s=document.getElementById("sidebar");
  var _t=document.getElementById("sidebar-toggle");
  function _sc(c){
    if(!_s)return;
    if(c){_s.classList.add("collapsed");_s.dataset.collapsed="true";localStorage.setItem("sidebar-collapsed","true");}
    else{_s.classList.remove("collapsed");_s.dataset.collapsed="false";localStorage.setItem("sidebar-collapsed","false");}
  }
  if(_s&&localStorage.getItem("sidebar-collapsed")==="true")_sc(true);
  if(_t)_t.addEventListener("click",function(){_sc(!(_s.dataset.collapsed==="true"));});
})();
