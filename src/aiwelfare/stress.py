"""Stress test: does a triage verdict survive the card's own speculation? (docs/checking.md, III)

Two tests, both with the D18 verdict rule (`card.triage_verdict`) and the card's own ranges:

- **Deciding input pinned.** The card's top crux is fixed at the 5th, then the 95th
  percentile of its range (the same values `cruxes` uses); every other input keeps
  its distribution.
- **All speculation pinned.** Every input whose evidence basis is speculation is fixed
  at once: first each at the end of its range that lowers the expected value, then
  each at the end that raises it. Every other input keeps its distribution.

The second is a stress test, not a scenario: if the inputs are independent, a future in
which all of them sit at a 5th or 95th percentile at once is very unlikely. It asks only
whether the verdict survives the uncertainty the card itself states about the inputs no
source gives. Fixing inputs also removes spread, so a move from "unknown" to a definite
verdict can be partly mechanical; a change of sign in a net card is not.
"""

from __future__ import annotations

from . import card as cardmod
from . import engine

SPECULATION = "speculation"


def baselines(ds, model: engine.Model) -> list[dict]:
    """The baselines over the card's window, as `card.build_card_json` computes them."""
    years = model.module.WINDOW[1] - model.module.WINDOW[0] + 1
    out = []
    for b in ds.baselines.values():
        total = b["dalys_per_year"] * years
        out.append({"id": b["id"], "label": b["label"], "dalys_window": total})
    return out


def _fixed_value(model: engine.Model, param: str, setting):
    """A crux setting as `Model.run` takes it (categorical variants by index)."""
    p = next(p for p in model.params if p.name == param)
    return p.categories.index(setting) if p.categorical else float(setting)


def _run(ds, model, counterfactual, n, seed, fixed, base_lines) -> dict:
    comps, _ = model.run_components(counterfactual, n, seed, fixed=fixed)
    s = engine.summarise_model(model, comps)
    v = cardmod.triage_verdict(s, base_lines, model.is_net)
    keep = ("expected_value", "median", "p05", "p95", "share_net_harm")
    return {
        "fixed": fixed,
        "verdict": v["verdict"],
        "reason": v["reason"],
        **{k: s[k] for k in keep if k in s},
    }


def stress_test(
    ds,
    risk: str,
    counterfactual: str = cardmod.DEFAULT_COUNTERFACTUAL,
    n: int = engine.DEFAULT_DRAWS,
    seed: int = engine.DEFAULT_SEED,
    crux_draws: int = 20_000,
) -> dict:
    model = engine.Model.load(ds, risk)
    if counterfactual not in model.counterfactuals:
        raise ValueError(f"{risk}: counterfactual '{counterfactual}' is not modelled")
    base_lines = baselines(ds, model)
    rows = engine.cruxes(model, counterfactual, n=crux_draws, seed=seed)
    published = _run(ds, model, counterfactual, n, seed, None, base_lines)

    out = {
        "risk": risk,
        "stage": cardmod.card_stage(ds, risk),
        "is_net": model.is_net,
        "published": published,
        "deciding": None,
        "speculation": {"params": [], "down": None, "up": None},
    }

    if rows:
        top = rows[0]
        out["deciding"] = {
            "param": top["param"],
            "basis": top["basis"],
            "claims": top["claims"],
            **{
                end: _run(
                    ds,
                    model,
                    counterfactual,
                    n,
                    seed,
                    {top["param"]: _fixed_value(model, top["param"], top["settings"][end])},
                    base_lines,
                )
                for end in ("low", "high")
            },
        }

    spec = [r for r in rows if r["basis"] == SPECULATION]
    out["speculation"]["params"] = [r["param"] for r in spec]
    if spec:
        for label, raise_ev in (("down", False), ("up", True)):
            fixed = {}
            for r in spec:
                up_end = "high" if r["ev_high"] >= r["ev_low"] else "low"
                end = up_end if raise_ev else ("low" if up_end == "high" else "high")
                fixed[r["param"]] = _fixed_value(model, r["param"], r["settings"][end])
            out["speculation"][label] = _run(ds, model, counterfactual, n, seed, fixed, base_lines)
    return out


def changed(result: dict) -> dict:
    """Which of the four pinned runs give a verdict other than the published one."""
    pub = result["published"]["verdict"]
    d, s = result["deciding"] or {}, result["speculation"]
    runs = {
        "deciding_low": d.get("low"),
        "deciding_high": d.get("high"),
        "speculation_down": s.get("down"),
        "speculation_up": s.get("up"),
    }
    return {k: (v is not None and v["verdict"] != pub) for k, v in runs.items()}
