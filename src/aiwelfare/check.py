"""The human check's claim sample (docs/human-check.md, part 2).

Claims are drawn with a fixed seed, with probability proportional to how much the parameters
they feed move their card's estimate, so a person's checking time goes where an extraction
error would matter most. Every card counts equally. Within a card:

- a sampled parameter's influence is its crux swing (D12; `engine.cruxes`): the log of the
  ratio for single-quantity cards, the absolute change for the net of a net card (D17);
- a fixed parameter has no spread, so its influence is the swing when its value is off by a
  factor of two (×√2 each way), the size of a common extraction error;
- influences are shares of the card's total over the parameters that cite at least one claim
  with a source (renormalised, so every card still counts equally), and each parameter's share
  is split evenly among those claims. Assumptions have no source to check against; the
  procedure reviews each card's deciding assumption separately (part 3).
"""

from __future__ import annotations

import math

import numpy as np

from . import engine

FIXED_ERROR = 2.0  # a fixed value read wrong by this factor (×√2 each way)


def risks(ds) -> list[str]:
    """Every card with a model, as risk IDs (models/<snake>.py → <kebab>)."""
    return sorted(
        p.stem.replace("_", "-")
        for p in (ds.root / "models").glob("*.py")
        if not p.stem.startswith("_")
    )


def _fixed_swing(model, p, counterfactual, n, seed, absolute):
    value = float(model.draw(1, seed)[p.name][0])
    k = math.sqrt(FIXED_ERROR)

    def ev(v):
        return float(model.run(counterfactual, n, seed, {p.name: v})[0].mean())

    a, b = sorted([ev(value / k), ev(value * k)])
    if absolute:
        return b - a
    return math.log(b / a) if a > 0 else 0.0


def influence(ds, risk: str, counterfactual: str, n: int, seed: int) -> dict[str, float]:
    """Each parameter's share of its card's total influence (shares sum to 1)."""
    model = engine.Model.load(ds, risk)
    absolute = model.is_net
    raw = {}
    for row in engine.cruxes(model, counterfactual, n=n, seed=seed):
        s = row["swing"]
        if not absolute:
            s = math.log(s) if math.isfinite(s) and s > 0 else 0.0
        raw[row["param"]] = max(s, 0.0)
    for p in model.params:
        if p.fixed:
            raw[p.name] = max(_fixed_swing(model, p, counterfactual, n, seed, absolute), 0.0)
    total = sum(raw.values())
    return {k: v / total for k, v in raw.items()} if total > 0 else {}


def weights(ds, counterfactual: str, n: int, seed: int) -> dict[str, dict]:
    """Claim ID → {weight, risk, params}, for claims that have a source."""
    out: dict[str, dict] = {}
    cards = risks(ds)
    for risk in cards:
        model = engine.Model.load(ds, risk)
        shares = influence(ds, risk, counterfactual, n, seed)
        checkable = {
            p.name: [c for c in p.claims if ds.claims[c].get("source")]
            for p in model.params
            if shares.get(p.name)
        }
        checkable = {k: v for k, v in checkable.items() if v}
        total = sum(shares[k] for k in checkable)  # renormalised: every card counts equally
        for name, sourced in checkable.items():
            for c in sourced:
                row = out.setdefault(c, {"weight": 0.0, "risk": risk, "params": []})
                row["weight"] += shares[name] / total / len(sourced) / len(cards)
                row["params"].append(name)
    return out


def sample(ds, size: int, seed: int, counterfactual: str, n: int = 5_000) -> list[dict]:
    """Draw `size` claims without replacement, weighted by influence; largest weight first."""
    w = weights(ds, counterfactual, n, engine.DEFAULT_SEED)
    ids = sorted(w)
    p = np.array([w[c]["weight"] for c in ids])
    p = p / p.sum()
    size = min(size, int((p > 0).sum()))
    rng = np.random.default_rng(seed)
    drawn = rng.choice(len(ids), size=size, replace=False, p=p)
    rows = []
    for i in drawn:
        c = ds.claims[ids[i]]
        rows.append(
            {
                "claim": c["id"],
                "risk": w[c["id"]]["risk"],
                "params": w[c["id"]]["params"],
                "weight": float(p[i]),
                "source": c["source"],
                "locator": c.get("locator"),
                "quote": c.get("quote"),
                "value": c.get("value"),
                "units": c.get("units"),
                "conditions": c.get("conditions"),
                "time_window": c.get("time_window"),
                "geography": c.get("geography"),
                "description": c.get("description"),
            }
        )
    return sorted(rows, key=lambda r: -r["weight"])
