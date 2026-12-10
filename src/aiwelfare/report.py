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


def stress_table(r: dict, results: list[dict]) -> str:
    rows = []
    for res in results:
        c = r["by_id"][res["risk"]]
        pub = res["published"]["verdict"]

        def cell(run, pub=pub, kind=c["kind"]):
            if run is None:
                return "—"
            lab = verdict_label(run["verdict"], kind, run["median"])
            return f"**{lab}**" if run["verdict"] != pub else lab

        d, s = res["deciding"], res["speculation"]
        rows.append(
            [
                c["title"],
                res["n_speculation"],
                verdict_label(pub, c["kind"], res["published"]["median"]),
                cell(d["low"]),
                cell(d["high"]),
                cell(s["down"]),
                cell(s["up"]),
            ]
        )
    return md_table(
        [
            "Card",
            "Speculative inputs",
            "Published verdict",
            "Deciding input low",
            "Deciding input high",
            "All speculation down",
            "All speculation up",
        ],
        rows,
    )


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
            "Swing from speculation or expert judgement",
            "MIT frameworks naming it (entries)",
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
