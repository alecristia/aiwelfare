// Tabs on the overview page. GENERATED SITE ASSET: edit src/aiwelfare/site_assets/tabs.js.
//
// Computes nothing (D10). Without JavaScript every panel shows, one after the other. The page
// address's #fragment picks the tab: a panel's own id, or the id of anything inside it (e.g.
// #results, #limitations), or #assume-<risk> for one card's sliders.
"use strict";

(function () {
  const panels = [...document.querySelectorAll(".tab-panel")];
  const links = [...document.querySelectorAll(".tabs a")];
  if (!panels.length) return;

  function show(hash) {
    const id = decodeURIComponent((hash || "").replace(/^#/, ""));
    const target = id ? document.getElementById(id) : null;
    let panel = target ? target.closest(".tab-panel") : null;
    if (!panel && id.startsWith("assume-")) panel = document.getElementById("assumptions");
    panel = panel || panels[0];
    panels.forEach((p) => (p.hidden = p !== panel));
    links.forEach((a) => a.classList.toggle("active", a.getAttribute("href") === "#" + panel.id));
    if (target && target !== panel) {
      if (target.tagName === "DETAILS") target.open = true;
      target.scrollIntoView();
    }
  }

  window.addEventListener("hashchange", () => show(location.hash));
  show(location.hash);
  window.aiwelfareShowTab = show; // explorer.js calls it again once the sliders exist
})();
