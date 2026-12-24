"""Numbers and tables for the outreach report (`docs/outreach/report.qmd`; roadmap, item 9).

Everything the report states as a number comes from here, read from the generated cards
(`results/<id>/card.json`), the claims and sources, the MIT mapping, or a fresh run of the
models with the repository's seed. So the report changes when the cards change, and every
number in it can be reproduced with the CLI (D10): `show`, `cruxes`, `whatif`, `stress`,
`index`.
"""

from __future__ import annotations

import collections
import json
import subprocess
from pathlib import Path

import yaml

from . import card as cardmod
from . import data, engine, mit_index
from . import stress as stressmod
from .dotplot import fmt

VERDICT_ORDER = {"plausibly large": 0, "unknown": 1, "small": 2}
GROUP_LABEL = {
    "malicious-use": "Malicious use",
    "malfunctions": "Malfunctions",
    "systemic-risks": "Systemic risks",
    "benefits": "Benefits",
}
EXPERT_OR_SPECULATION = ("speculation", "expert-judgement")
# Names for running text (titles are for tables and headings).
SHORT = {
    "bio-misuse": "biological misuse",
    "conflict-power": "conflict and power concentration",
    "environmental-footprint": "environmental footprint",
    "chatbots-mental-health": "chatbots and mental health",
    "clinical-ai": "clinical AI",
    "labour-displacement": "labour displacement",
    "biomedical-research": "faster biomedical research",
    "autonomous-vehicles": "autonomous vehicles",
    "cyber-health-infrastructure": "cyberattacks",
}


def short(risk: str) -> str:
    return SHORT.get(risk, risk)


def names(risks: list[str]) -> str:
    """'a', 'a and b', 'a, b and c'."""
    t = [short(x) for x in risks]
    return t[0] if len(t) == 1 else ", ".join(t[:-1]) + " and " + t[-1] if t else ""


# ---- loading ------------------------------------------------------------------------


def load(root: Path | None = None) -> dict:
    """The dataset, every card's generated JSON and its prose frontmatter, in table order:
    by verdict (plausibly large, unknown, small), then by the size of the median."""
    ds = data.load(root)
    cards = []
    for path in sorted((ds.root / "results").glob("*/card.json")):
        c = json.loads(path.read_text())
        c["meta"] = cardmod.load_card_source(ds, c["risk"]).meta
        cards.append(c)
    cards.sort(
        key=lambda c: (VERDICT_ORDER[c["triage"]["verdict"]], -abs(c["summary"]["median"]))
    )
    return {"ds": ds, "cards": cards, "by_id": {c["risk"]: c for c in cards}}


def commit(root: Path) -> str:
    return subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=root, capture_output=True, text=True
    ).stdout.strip()


# ---- formatting -----------------------------------------------------------------------


def dalys(v: float, kind: str) -> str:
    """A DALY figure with its direction. Benefit cards count DALYs averted; a net card's
    negative values are averted and its positive ones lost; harms are lost (unmarked)."""
    if kind == "benefit":
        return f"{fmt(abs(v))} averted"
    if kind == "net":
        return f"{fmt(-v)} averted" if v < 0 else f"{fmt(v)} lost"
    return fmt(v)


def interval(c: dict, s: dict | None = None) -> str:
    s = s or c["summary"]
    if c["kind"] == "net":
        return f"{dalys(s['p05'], 'net')} – {dalys(s['p95'], 'net')}"
    if c["kind"] == "benefit":
        return f"{fmt(s['p05'])} – {fmt(s['p95'])} averted"
    return f"{fmt(s['p05'])} – {fmt(s['p95'])}"


def verdict_label(verdict: str, kind: str, median: float) -> str:
    """'Plausibly large (harm)' for net cards, whose direction matters."""
    v = verdict.capitalize()
    if kind == "net" and verdict == "plausibly large":
        return f"{v} ({'benefit' if median < 0 else 'harm'})"
    return v


def pct(x: float) -> str:
    return f"{x:.0%}"


def md_table(header: list[str], rows: list[list[str]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(x) for x in r) + " |" for r in rows]
    return "\n".join(lines)


# ---- inventory (section 3.1) ------------------------------------------------------------


def inventory(r: dict) -> dict:
    ds, cards = r["ds"], r["cards"]
    risks = {c["risk"] for c in cards}
    claims = [c for c in ds.claims.values() if c["risk"] in risks]
    used = sorted({s for c in cards for s in c["sources"]})
    types = collections.Counter(ds.sources[s]["type"] for s in used)
    params = [p for c in cards for p in c["params"]]
    basis = collections.Counter(p["basis"] for p in params)
    return {
        "cards": len(cards),
        "sources": len(used),
        "source_types": dict(types.most_common()),
        "claims": len(claims),
        "speculation_claims": sum(c["claim_type"] == "assumption" for c in claims),
        "params": len(params),
        "params_by_basis": dict(basis.most_common()),
        "window": cards[0]["window"],
        "threshold": cards[0]["triage"]["threshold_dalys"],
        "smallest_baseline": min(b["dalys_window"] for b in cards[0]["baselines"]),
        "smallest_baseline_label": min(cards[0]["baselines"], key=lambda b: b["dalys_window"])[
            "label"
        ],
    }


# ---- evidence behind the verdicts (section 3.3) ------------------------------------------


def deciding(r: dict) -> dict:
    cards = r["cards"]
    spec = [c for c in cards if c["triage"]["deciding_assumption"]["basis"] == "speculation"]
    other = [c for c in cards if c not in spec]
    shares = [c["confidence"]["swing_share_expert_or_speculation"] for c in spec]
    return {
        "speculation_decides": len(spec),
        "others": [
            (c["risk"], c["triage"]["deciding_assumption"]["basis"], c["confidence"])
            for c in other
        ],
        "share_min": min(shares) if shares else None,
        "share_max": max(shares) if shares else None,
    }


def stress_all(r: dict) -> list[dict]:
    """`aiwelfare stress all`, frozen-2026, the repository's seed and draws."""
    ds = r["ds"]
    out = []
    for c in r["cards"]:
        res = stressmod.stress_test(ds, c["risk"])
        res["changed"] = stressmod.changed(res)
        res["n_speculation"] = len(res["speculation"]["params"])
        out.append(res)
    return out


def stress_counts(results: list[dict]) -> dict:
    decider = [r for r in results if r["changed"]["deciding_low"] or r["changed"]["deciding_high"]]
    spec = [
        r for r in results if r["changed"]["speculation_down"] or r["changed"]["speculation_up"]
    ]
    return {
        "decider_changes": [r["risk"] for r in decider],
        "speculation_changes": [r["risk"] for r in spec],
        "robust": [r["risk"] for r in results if not any(r["changed"].values())],
    }


HARM, BENEFIT, UNKNOWN = "#d55e00", "#0072b2", "#777777"  # distinct for colour-blind readers


def verdict_grid(r: dict, results: list[dict]) -> list[dict]:
    """One row per card: its verdict and direction as published, and in each of the four runs of
    the stress test. Cards whose verdict changes most often come first."""
    rows = []
    for res in results:
        kind = r["by_id"][res["risk"]]["kind"]
        pub, d, s = res["published"], res["deciding"], res["speculation"]
        cells = []
        for run in (pub, d["low"], d["high"], s["down"], s["up"]):
            if run is None:
                cells.append(None)
                continue
            benefit = run["median"] < 0 if kind == "net" else kind == "benefit"
            cells.append(
                {
                    "verdict": run["verdict"],
                    "direction": None
                    if run["verdict"] == "unknown"
                    else ("benefit" if benefit else "harm"),
                    "changed": run["verdict"] != pub["verdict"],
                }
            )
        rows.append(
            {
                "risk": res["risk"],
                "net": kind == "net",
                "n_speculation": res["n_speculation"],
                "cells": cells,
                "changes": sum(c["changed"] for c in cells if c),
            }
        )
    return sorted(rows, key=lambda x: -x["changes"])  # stable: ties keep the table's order


def verdict_figure(r: dict, results: list[dict]):
    """The stress test at a glance: size is the verdict, colour the direction, and verdicts equal
    to the published one are pale."""
    import matplotlib.pyplot as plt

    colour = {"harm": HARM, "benefit": BENEFIT, None: UNKNOWN}
    size = {"plausibly large": 330, "small": 40, "unknown": 150}
    xs = [0, 1.35, 2.35, 3.7, 4.7]

    def dot(ax, x, y, cell, pale):
        ring = cell["verdict"] == "unknown"
        c = colour[cell["direction"]]
        ax.scatter(
            [x],
            [y],
            s=size[cell["verdict"]],
            facecolors="none" if ring else c,
            edgecolors=c,
            linewidths=1.8 if ring else 0,
            alpha=0.25 if pale else 1,
            clip_on=False,
        )

    rows = verdict_grid(r, results)
    n = len(rows)
    fig, ax = plt.subplots(figsize=(7, 0.42 * n + 1.75))
    for i, row in enumerate(rows):
        y = n - 1 - i
        ax.axhline(y - 0.5, color="#e4e4e4", lw=0.6, zorder=0)
        name = short(row["risk"])
        ax.text(-3.35, y + 0.13, name[:1].upper() + name[1:], fontsize=9, va="center")
        k = row["n_speculation"]
        note = f"{k} speculative input{'s' if k != 1 else ''}"
        note += " · harms and benefits netted" if row["net"] else ""
        ax.text(-3.35, y - 0.23, note, fontsize=6.5, color="#777", va="center")
        for j, (x, cell) in enumerate(zip(xs, row["cells"], strict=True)):
            if cell:
                dot(ax, x, y, cell, pale=j > 0 and not cell["changed"])
            else:
                ax.text(x, y, "–", ha="center", va="center", color="#777")
    top = n - 0.3
    for x, label in zip(xs, ["Published", "low", "high", "all down", "all up"], strict=True):
        ax.text(x, top, label, ha="center", va="bottom", fontsize=8.5)
    for a, b, label in ((xs[1], xs[2], "Deciding input"), (xs[3], xs[4], "All speculation")):
        ax.text((a + b) / 2, top + 0.62, label, ha="center", va="bottom", fontsize=9, weight="bold")
        ax.plot([a - 0.4, b + 0.4], [top + 0.55] * 2, color="#999", lw=0.8, clip_on=False)
    key = [
        (-3.2, "plausibly large", "harm", "large harm"),
        (-1.75, "small", "harm", "small harm"),
        (-0.4, "plausibly large", "benefit", "large benefit"),
        (1.25, "small", "benefit", "small benefit"),
        (2.75, "unknown", None, "unknown"),
    ]
    for x, verdict, direction, label in key:
        dot(ax, x, -1.15, {"verdict": verdict, "direction": direction}, pale=False)
        ax.text(x + 0.22, -1.15, label, fontsize=8, va="center")
    ax.text(3.95, -1.15, "pale: unchanged", fontsize=8, va="center", color="#777")
    ax.set_xlim(-3.4, 5.25)
    ax.set_ylim(-1.5, n + 1)
    ax.axis("off")
    fig.tight_layout(pad=0.3)
    return fig


def stress_figure(r: dict, results: list[dict], path: str | None = None):
    """Upper end of the 90% interval: published, all speculation down, all speculation up.
    Net cards are left out: their sign changes (section 3.3)."""
    import matplotlib.pyplot as plt

    rows = [x for x in results if not r["by_id"][x["risk"]]["kind"] == "net"]
    rows.sort(key=lambda x: x["published"]["p95"])
    fig, ax = plt.subplots(figsize=(7, 0.55 * len(rows) + 1.2))
    thr = r["cards"][0]["triage"]["threshold_dalys"]
    for i, x in enumerate(rows):
        lo, hi = x["speculation"]["down"]["p95"], x["speculation"]["up"]["p95"]
        ax.plot([lo, hi], [i, i], color="#999", lw=2, zorder=1)
        ax.scatter([lo, hi], [i, i], color="#999", s=25, zorder=2)
        ax.scatter([x["published"]["p95"]], [i], color="#1f4e79", s=45, zorder=3)
    ax.axvline(thr, color="#b03a2e", ls="--", lw=1)
    ax.text(thr, -0.6, f" line: {fmt(thr)}", color="#b03a2e", fontsize=8, va="center")
    ax.set_xscale("log")
    ax.set_ylim(-0.9, len(rows) - 0.5)
    labels = [short(x["risk"]) for x in rows]
    ax.set_yticks(range(len(rows)), [s[:1].upper() + s[1:] for s in labels])
    ax.set_xlabel("Upper end of the 90% interval (DALYs, absolute)")
    ax.set_title("Published (dark) and all speculation down / up (grey)", fontsize=9)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    if path:
        fig.savefig(path)
    return fig


# ---- the trace on one card (section 3.2) ----------------------------------------------------


def whatif(r: dict, risk: str, fixed: dict) -> dict:
    """`aiwelfare whatif`: the card's model with some inputs fixed (frozen-2026, the seed)."""
    ds = r["ds"]
    model = engine.Model.load(ds, risk)
    comps, _ = model.run_components(cardmod.DEFAULT_COUNTERFACTUAL, engine.DEFAULT_DRAWS,
                                    engine.DEFAULT_SEED, fixed=fixed)
    s = engine.summarise_model(model, comps)
    c = r["by_id"][risk]
    v = cardmod.triage_verdict(s, c["baselines"], model.is_net)
    return {**s, "verdict": v["verdict"]}


def claim(r: dict, cid: str) -> dict:
    return r["ds"].claims[cid]


# ---- estimates (section 3.4) ------------------------------------------------------------------


def estimates_table(r: dict) -> str:
    rows = []
    for c in r["cards"]:
        s, t = c["summary"], c["triage"]
        verdict = verdict_label(t["verdict"], c["kind"], s["median"])
        if c["kind"] == "net" and t["verdict"] == "unknown":
            verdict += f": net harmful in {pct(s['share_net_harm'])} of futures"
        if s.get("tail_dominated") and c["kind"] != "net":
            verdict += "; tail-dominated"
        d = t["deciding_assumption"]
        ix = c["index_entries"]
        rows.append(
            [
                c["title"],
                GROUP_LABEL.get(c["meta"].get("group"), c["meta"].get("group", "")),
                verdict,
                dalys(s["median"], c["kind"]),
                interval(c),
                f"{d['description']} ({d['basis']})",
                pct(c["confidence"]["swing_share_expert_or_speculation"]),
                f"{ix['frameworks']} ({ix['entries']})",
            ]
        )
    return md_table(
        [
            "Card",
            "Group",
            "Verdict",
            "Median (DALYs)",
            "90% interval (DALYs)",
            "Deciding input (evidence basis)",
            "Swing",
            "MIT (entries)",
        ],
        rows,
    )


def verdict_counts(r: dict) -> dict:
    return dict(collections.Counter(c["triage"]["verdict"] for c in r["cards"]))


def near_line(r: dict, within: float = 0.25) -> list[tuple[str, float]]:
    """Cards whose upper end lies within `within` of the line, as a signed share of it."""
    out = []
    for c in r["cards"]:
        t = c["triage"]
        gap = t["upper_magnitude"] / t["threshold_dalys"] - 1
        if abs(gap) <= within:
            out.append((c["risk"], gap))
    return out


def no_ai_changes(r: dict) -> dict:
    """Verdicts against no modern AI, where it is modelled, and the ratio of medians."""
    changed, ratios = [], []
    for c in r["cards"]:
        alt = c["by_counterfactual"]["no-ai"]
        if not alt.get("modelled"):
            continue
        v = cardmod.triage_verdict(alt, c["baselines"], c["kind"] == "net")["verdict"]
        if v != c["triage"]["verdict"]:
            changed.append((c["risk"], v, alt))
        if c["kind"] != "net" and c["summary"]["median"]:
            ratios.append(alt["median"] / c["summary"]["median"])
    return {"changed": changed, "ratio_min": min(ratios), "ratio_max": max(ratios)}


# ---- the MIT AI Risk Repository (sections 2.3 and 4) ---------------------------------------


def mit(r: dict) -> dict:
    root = r["ds"].root
    s = json.loads((root / mit_index.SUMMARY).read_text())
    gaps = {g: len(v) for g, v in s["gaps"].items()}
    cuts = {
        k.split(":", 1)[1]: n for k, n in s["destinations"].items() if k.startswith("scope-cut:")
    }
    return {
        "entries": s["entries"],
        "frameworks": s["frameworks"],
        "by_basis": s["entries_by_basis"],
        "not_dalys": s["destinations"].get("not-dalys", 0),
        "not_mapped": s["destinations"].get("not-mapped", 0),
        "excluded": s["destinations"].get("excluded-by-source", 0),
        "scope_cuts": cuts,
        "gaps": gaps,
        "only_gaps": s["entries_mapping_only_to_gaps"],
        "subdomains": yaml.safe_load(
            (root / mit_index.MIT_DIR / "subdomains.yaml").read_text()
        )["subdomains"],
    }
