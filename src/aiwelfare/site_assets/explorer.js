// Parameter explorer (D6, D8). GENERATED SITE ASSET: edit src/aiwelfare/site_assets/explorer.js.
//
// This script computes nothing itself (D10). It loads Pyodide, copies the repository's own
// Python files (engine, explorer, models) into it, and asks aiwelfare.explorer for the chart.
// It only builds controls from data/spec.json and keeps the page address in step with them.
"use strict";

(async function () {
  const $ = (id) => document.getElementById(id);
  const status = $("status");
  if (location.protocol === "file:") {
    // Browsers do not let a page opened from disk load its data files, so the explorer cannot
    // start. The chart and the card pages are static and work as they are.
    status.innerHTML =
      "Opened as a file: the chart below and the card pages work, but the sliders and the " +
      "counterfactual switch need the folder served. In the repository, run " +
      "<code>python -m http.server --directory site</code> and open " +
      "<code>http://localhost:8000</code>.";
    status.classList.add("warn");
    const note = $("sliders-note");
    if (note) {
      note.innerHTML = "Opened as a file: the sliders need the folder served. In the repository, run " +
        "<code>python -m http.server --directory site</code> and open <code>http://localhost:8000</code>.";
      note.classList.add("warn");
    }
    return;
  }
  const spec = await (await fetch("data/spec.json")).json();
  let state = { counterfactual: spec.default_counterfactual, settings: {} };
  let py = null;

  if (location.search.length > 1) {
    status.textContent =
      "Loading your settings from the page address. Until Python has loaded, the chart below " +
      "is the canonical default, not your settings.";
    status.classList.add("warn");
  }

  // ---- controls built from the models' declared parameters ------------------------------

  const sig3 = (v) => Number(Number(v).toPrecision(3));
  const toValue = (p, pos) => {
    const t = pos / 200;
    return sig3(p.log ? p.min * Math.pow(p.max / p.min, t) : p.min + (p.max - p.min) * t);
  };
  const toPos = (p, v) => {
    const t = p.log ? Math.log(v / p.min) / Math.log(p.max / p.min) : (v - p.min) / (p.max - p.min);
    return Math.round(200 * Math.min(1, Math.max(0, t)));
  };
  const show = (v) => (Math.abs(v) >= 1e4 || (v !== 0 && Math.abs(v) < 1e-3) ? v.toExponential(2) : String(v));

  function paramControl(card, p, i) {
    const div = document.createElement("div");
    div.className = "param";
    div.dataset.risk = card.risk;
    div.dataset.param = p.name;
    const swing = p.swing == null ? "" : ` · crux swing ×${Number(p.swing).toPrecision(2)}`;
    const meta = `<small>Default: full distribution (${p.distribution}) · evidence basis: ${p.basis}${swing} · claims: ${p.claims.join(", ")}</small>`;
    if (p.categorical) {
      const opts = ['<option value="">Mixed, equal weight (default, D14)</option>']
        .concat(p.categories.map((c) => `<option value="${c}">${c} only</option>`)).join("");
      div.innerHTML = `<label>${i < 3 ? "★ " : ""}<code>${p.name}</code>: ${p.description}</label>
        <select disabled>${opts}</select>${meta}`;
      div.querySelector("select").addEventListener("change", (e) => setParam(card.risk, p.name, e.target.value || null));
    } else {
      div.innerHTML = `<label>${i < 3 ? "★ " : ""}<code>${p.name}</code>: ${p.description}</label>
        <span class="fix"><label><input type="checkbox" disabled> fix at</label>
        <input type="range" min="0" max="200" step="1" disabled value="${toPos(p, p.median)}">
        <output>${show(sig3(p.median))}</output></span>${meta}`;
      const box = div.querySelector("input[type=checkbox]");
      const range = div.querySelector("input[type=range]");
      const out = div.querySelector("output");
      range.addEventListener("input", () => { out.textContent = show(toValue(p, range.value)); });
      range.addEventListener("change", () => { if (box.checked) setParam(card.risk, p.name, String(toValue(p, range.value))); });
      box.addEventListener("change", () => setParam(card.risk, p.name, box.checked ? String(toValue(p, range.value)) : null));
    }
    return div;
  }

  const sliders = $("sliders");
  const note = $("sliders-note");
  // Same order as the rows of the default chart (spec.chart_order), so the two can be read together.
  const rank = (c) => {
    const i = (spec.chart_order || []).indexOf(c.risk);
    return i < 0 ? Infinity : i;
  };
  [...spec.cards].sort((a, b) => rank(a) - rank(b)).forEach((card, k) => {
    const d = document.createElement("details");
    d.id = "assume-" + card.risk;
    d.open = k === 0;
    d.innerHTML = `<summary>${card.title}</summary><p class="small"><a href="${card.href}" target="_blank" rel="noopener">Open the card</a>: ` +
      "how the number is made, and the sources behind each input.</p>";
    const more = document.createElement("details");
    more.innerHTML = "<summary>More parameters</summary>";
    card.params.forEach((p, i) => (i < 3 ? d : more).appendChild(paramControl(card, p, i)));
    if (card.params.length > 3) d.appendChild(more);
    sliders.appendChild(d);
  });
  if (note && spec.cards.length) note.textContent = "Loading Python in your browser (about 10 MB, once); the sliders work once it has loaded.";
  if (window.aiwelfareShowTab && location.hash.startsWith("#assume-")) window.aiwelfareShowTab(location.hash);

  document.querySelectorAll("input[name=cf]").forEach((el) =>
    el.addEventListener("change", () => { state.counterfactual = el.value; render(); }));

  function setParam(risk, name, value) {
    const s = (state.settings[risk] = state.settings[risk] || {});
    if (value === null) delete s[name]; else s[name] = value;
    render();
  }

  // Every parameter back to its default, in place: same tab, same comparison.
  function resetParams() {
    state.settings = {};
    document.querySelectorAll(".param").forEach((div) => {
      const p = spec.cards.find((c) => c.risk === div.dataset.risk).params.find((x) => x.name === div.dataset.param);
      if (p.categorical) return; // syncControls resets the menus and the "fix at" boxes
      div.querySelector("input[type=range]").value = toPos(p, p.median);
      div.querySelector("output").textContent = show(sig3(p.median));
    });
    render();
  }
  document.addEventListener("click", (e) => { if (e.target.closest(".to-defaults")) resetParams(); });

  function syncControls() {
    document.querySelectorAll("input[name=cf]").forEach((el) => (el.checked = el.value === state.counterfactual));
    document.querySelectorAll(".param").forEach((div) => {
      const card = spec.cards.find((c) => c.risk === div.dataset.risk);
      const p = card.params.find((x) => x.name === div.dataset.param);
      const v = (state.settings[card.risk] || {})[p.name];
      if (p.categorical) { div.querySelector("select").value = v || ""; return; }
      div.querySelector("input[type=checkbox]").checked = v !== undefined;
      if (v !== undefined) {
        div.querySelector("input[type=range]").value = toPos(p, Number(v));
        div.querySelector("output").textContent = show(Number(v));
      }
    });
  }

  // ---- talking to Python ---------------------------------------------------------------

  function query() {
    const parts = [];
    if (state.counterfactual !== spec.default_counterfactual) parts.push(["cf", state.counterfactual]);
    for (const [r, ps] of Object.entries(state.settings))
      for (const [k, v] of Object.entries(ps)) parts.push([`${r}.${k}`, v]);
    return parts.map(([k, v]) => `${encodeURIComponent(k)}=${encodeURIComponent(v)}`).join("&");
  }

  function apply(view) {
    state = view.state;
    document.querySelectorAll(".chart").forEach((f) => (f.innerHTML = view.svg));
    $("commands").textContent = view.commands.join("\n") || "aiwelfare --help";
    document.querySelectorAll(".settings-banner").forEach((banner) => {
      banner.hidden = view.is_canonical;
      banner.innerHTML = view.is_canonical ? "" :
        "These are <strong>your settings, not the canonical chart</strong>. Do not cite them as " +
        'the repository\'s estimates. <button type="button" class="to-defaults">Return to the default values</button>';
    });
    const nm = $("not-modelled");
    nm.innerHTML = view.not_modelled.length
      ? "<h3>Not modelled under this comparison</h3><ul>" + view.not_modelled
          .map((r) => `<li><strong>${r.title}</strong>: ${r.reason}</li>`).join("") + "</ul>"
      : "";
    if (view.problems.length) {
      status.textContent = "Some settings in the address were ignored: " + view.problems.join("; ");
      status.classList.add("warn");
    }
    const url = location.pathname + (view.query ? "?" + view.query : "") + location.hash;
    if (url !== location.pathname + location.search + location.hash) history.replaceState(null, "", url);
    syncControls();
  }

  function render() {
    if (!py) return;
    status.textContent = "Computing…";
    setTimeout(() => {
      apply(JSON.parse(py.runPython(`_update(${JSON.stringify(query())})`)));
      status.textContent = `Computed in your browser: ${spec.draws.toLocaleString()} draws, seed ${spec.seed}, same code as the CLI.`;
      status.classList.remove("warn");
    }, 0);
  }

  try {
    if (!spec.cards.length) {
      status.textContent = "No card is on this chart yet, so there is nothing to explore.";
      return;
    }
    py = await loadPyodide({ indexURL: spec.pyodide.url });
    await py.loadPackage("numpy");
    const root = "/home/pyodide/repo";
    for (const f of spec.py_files) {
      const text = await (await fetch("py/" + f)).text();
      const dir = root + "/" + f.split("/").slice(0, -1).join("/");
      py.FS.mkdirTree(dir);
      py.FS.writeFile(root + "/" + f, text);
    }
    const claims = await (await fetch("data/claims.json")).text();
    py.globals.set("_spec_json", JSON.stringify(spec));
    py.globals.set("_claims_json", claims);
    py.runPython(`
import json, sys
sys.path.insert(0, "${root}")
from aiwelfare import explorer as _ex
_EXP = _ex.Explorer(json.loads(_spec_json), json.loads(_claims_json), "${root}")
def _update(q):
    return json.dumps(_EXP.update(q))
`);
    const diffs = py.runPython("json.dumps(_EXP.check_defaults())");
    document.querySelectorAll("input, select").forEach((el) => (el.disabled = false));
    document.querySelectorAll(".fix input[type=range]").forEach((el) => (el.disabled = false));
    const startQuery = location.search.replace(/^\?/, "");
    status.textContent = "Computing…";
    apply(JSON.parse(py.runPython(`_update(${JSON.stringify(startQuery)})`)));
    if (note) note.textContent = "Ready: fix any input below; the chart under the sliders updates.";
    status.textContent = `Ready. Computed in your browser: ${spec.draws.toLocaleString()} draws, seed ${spec.seed}, same code as the CLI.`;
    status.classList.remove("warn");
    if (JSON.parse(diffs).length) {
      status.textContent = "Warning: this browser's default numbers differ from the CLI's: " + JSON.parse(diffs).join("; ");
      status.classList.add("warn");
    }
  } catch (e) {
    status.textContent = "The explorer could not start (" + e + "). The chart below is the canonical default.";
    if (note) note.textContent = "The sliders could not start (" + e + ").";
    status.classList.add("warn");
  }
})();
