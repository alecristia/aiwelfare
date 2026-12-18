"""Risk cards (D4): analysis as data, then rendering to Markdown + a dotplot SVG.

`analyse()` computes everything a card shows and returns plain data, so the CLI's
--json output and the card always agree (D10). `render()` turns it into Markdown,
merging the hand-written prose from cards/<risk>.md. Cards are never hand-edited.
"""

from __future__ import annotations

import json
import subprocess
import textwrap
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import yaml

from . import dotplot, engine, lancet, literature, mit_index
from .dotplot import fmt, fmt_net, fmt_ratio, power_of_ten, ratio_phrase

DEFAULT_COUNTERFACTUAL = "frozen-2026"
ALL_COUNTERFACTUALS = {
    "no-ai": "No modern AI",
    "frozen-2026": "AI frozen at 2026 levels",
    "open-only": "Only open-weight / older models advance",
}
CLOSE_TO_ML = {
    "very": "✅ Very",
    "yes": "✅ Yes",
    "partly": "➖ Partly",
    "no": "❌ No",
    True: "✅ Yes",
    False: "❌ No",
}  # YAML reads bare yes/no as booleans
CONFIDENCE_ICON = {"low": "🔺 **Low**", "medium": "🔸 **Medium**", "high": "🟢 **High**"}

# D18: triage estimates
TRIAGE_BANNER_TEXT = "TRIAGE ESTIMATE: order of magnitude only. Not a full card (D18)."
TRIAGE_TOP = f"> △ **{TRIAGE_BANNER_TEXT}**"
# "Unknown" if the 90% interval spans this factor or more (three orders of magnitude).
TRIAGE_UNKNOWN_SPAN = 1_000.0
# "Plausibly large" if the upper end of the 90% interval reaches this share of the smallest
# baseline's burden over the same years; otherwise "small". A judgement, stated on every triage
# card; agreed with the maintainer 2026-12-03 (D18).
TRIAGE_LARGE_SHARE = 1 / 1_000
# A net card's direction is "unknown" if the chance of net harm is between these.
TRIAGE_NET_SIGN_BAND = (0.1, 0.9)


# ---- card source (hand-written prose) ------------------------------------------


@dataclass
class CardSource:
    meta: dict
    sections: dict[str, str]
    path: Path


def load_card_source(ds, risk: str) -> CardSource:
    path = ds.root / "cards" / f"{risk}.md"
    if not path.exists():
        raise FileNotFoundError(f"no card source for {risk}")
    _, front, body = path.read_text().split("---\n", 2)
    sections: dict[str, str] = {}
    current = None
    for line in body.splitlines():
        if line.startswith("## "):
            current = line[3:].strip()
            sections[current] = ""
        elif current:
            sections[current] += line + "\n"
    return CardSource(yaml.safe_load(front), {k: v.strip() for k, v in sections.items()}, path)


def card_stage(ds, risk: str) -> str:
    """'triage' or 'full' (D18). A card without prose counts as full (nothing to label)."""
    try:
        stage = load_card_source(ds, risk).meta.get("stage", "full")
    except FileNotFoundError:
        return "full"
    if stage not in ("triage", "full"):
        raise ValueError(f"{risk}: stage must be 'triage' or 'full', not {stage!r}")
    return stage


def triage_verdict(summary: dict, baselines: list[dict], is_net: bool) -> dict:
    """D18 verdict: 'plausibly large', 'small' or 'unknown', with the reason in words."""
    p05, p95 = summary["p05"], summary["p95"]
    smallest = min((b["dalys_window"] for b in baselines), default=None)
    threshold = smallest * TRIAGE_LARGE_SHARE if smallest else None
    top = max(abs(p05), abs(p95))
    out = {"threshold_dalys": threshold, "upper_magnitude": top}
    lo_band, hi_band = TRIAGE_NET_SIGN_BAND
    if is_net and lo_band < summary["share_net_harm"] < hi_band:
        return {
            **out,
            "verdict": "unknown",
            "reason": f"the net is harmful in {summary['share_net_harm']:.0%} of futures, so "
            "even its direction is unsettled",
        }
    if threshold is not None and top < threshold:
        return {
            **out,
            "verdict": "small",
            "reason": f"even the upper end of the 90% interval ({fmt(top)} DALYs) is below "
            f"1/{round(1 / TRIAGE_LARGE_SHARE):,} of the smallest baseline",
        }
    lo_mag = min(abs(p05), abs(p95)) if not is_net else abs(summary["median"])
    if lo_mag == 0 or top / lo_mag >= TRIAGE_UNKNOWN_SPAN:
        return {
            **out,
            "verdict": "unknown",
            "reason": "the 90% interval spans three or more orders of magnitude",
        }
    return {
        **out,
        "verdict": "plausibly large",
        "reason": f"the upper end of the 90% interval ({fmt(top)} DALYs) reaches at least "
        f"1/{round(1 / TRIAGE_LARGE_SHARE):,} of the smallest baseline",
    }


# ---- helpers -------------------------------------------------------------------


def _git(ds, *args: str) -> str:
    try:
        return subprocess.run(
            ["git", *args], cwd=ds.root, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return ""


REPO_BLOB = "https://github.com/alecristia/aiwelfare/blob/main"


def model_formula(doc: str) -> str:
    """The model's formula: the indented block under the docstring's 'Model ...:' line."""
    lines = doc.splitlines()
    start = next((i for i, x in enumerate(lines) if x.startswith("Model")), None)
    if start is None:
        return ""
    block = []
    for x in lines[start + 1 :]:
        if x.strip() and not x.startswith(" "):
            break
        block.append(x)
    return textwrap.dedent("\n".join(block)).strip("\n")


def _locator(loc: dict | None) -> str:
    """'p. 4, Executive summary, table 2', without doubling a prefix the value already has."""
    loc = loc or {}
    parts = []
    for k, prefix in (("page", "p. "), ("section", ""), ("table", "table "), ("figure", "figure ")):
        if k not in loc:
            continue
        v = str(loc[k])
        bare = prefix and v[:1].isdigit()  # '4' → 'p. 4'; 'SI p. 22', 'Table 2' stay as they are
        parts.append(f"{prefix}{v}" if bare else v)
    return ", ".join(parts)


def _authors(names: list[str]) -> str:
    return ", ".join(names) if len(names) <= 3 else f"{names[0]} et al."


def citations(ds, claim_ids: list[str]) -> list[dict]:
    """The sources behind a card's claims, in order of first use, each with its claims."""
    out: dict[str, dict] = {}
    for cid in claim_ids:
        c = ds.claims.get(cid)
        if not c or not c.get("source"):
            continue
        s = ds.sources[c["source"]]
        e = out.setdefault(
            s["id"],
            {
                "id": s["id"],
                "authors": _authors(s["authors"]),
                "year": str(s["published"])[:4],
                "title": s["title"],
                "publisher": s.get("publisher", ""),
                "link": s.get("landing_page") or s.get("url", ""),
                "claims": [],
            },
        )
        if cid not in [x["claim"] for x in e["claims"]]:
            e["claims"].append(
                {"claim": cid, "locator": _locator(c.get("locator")), "quote": c.get("quote", "")}
            )
    for e in out.values():
        e["claims"].sort(key=lambda x: x["claim"])
    return list(out.values())


def risk_claims(ds, risk: str) -> list[dict]:
    return [c for c in ds.claims.values() if c["risk"] == risk]


def input_paths(ds, model, cs: CardSource, risk: str) -> list[str]:
    return [
        str(model.path.relative_to(ds.root)),
        str(cs.path.relative_to(ds.root)),
        f"claims/{risk}",
        mit_index.MAPPING,  # the card's index entries (D3)
        *literature.INPUTS,  # complementary perspectives (D18, amended 2026-12-14)
    ]


def changelog(ds, paths: list[str], limit: int = 10) -> list[dict]:
    out = _git(
        ds, "log", f"-{limit}", "--date=short", "--format=%h%x1f%ad%x1f%s%x1f%b%x1e", "--", *paths
    )
    rows = []
    for rec in out.split("\x1e"):
        parts = rec.strip().split("\x1f")
        if len(parts) >= 3:
            why = parts[3].strip().split("\n\n")[0].replace("\n", " ") if len(parts) > 3 else ""
            rows.append({"commit": parts[0], "date": parts[1], "change": parts[2], "why": why})
    return rows


def refs_for_tag(ds, risk: str, tag: str) -> list[dict]:
    rows = []
    for c in risk_claims(ds, risk):
        if tag in c.get("tags", []):
            src = ds.sources.get(c.get("source") or "", {})
            rows.append(
                {
                    "claim": c["id"],
                    "source": c.get("source"),
                    "locator": c.get("locator"),
                    "quote": c.get("quote"),
                    "source_title": src.get("title"),
                }
            )
    return rows


def _group_refs(refs: list[dict]) -> str:
    """`source` (p. 2, 10), one entry per source."""
    by: dict[str, set] = {}
    for r in refs:
        loc = r.get("locator") or {}
        where = (
            f"p. {loc['page']}" if "page" in loc else loc.get("section") or loc.get("table") or ""
        )
        by.setdefault(r["source"], set()).add(where)
    return ", ".join(
        f"`{s}`" + (f" ({', '.join(sorted(w for w in ws if w))})" if any(ws) else "")
        for s, ws in sorted(by.items())
    )


def param_table(model, x: dict[str, np.ndarray]) -> list[dict]:
    rows = []
    for p in model.params:
        v = x[p.name]
        if p.fixed:
            shown = fmt(float(v[0]))
        elif p.categorical:
            shown = " · ".join(p.categories) + " (equal weight)"
        else:
            lo, hi = np.quantile(v, [0.05, 0.95])
            shown = f"{fmt(lo)} – {fmt(hi)}"
        rows.append(
            {
                "param": p.name,
                "description": p.description,
                "value": shown,
                "fixed": p.fixed,
                "categorical": p.categorical,
                "basis": p.basis,
                "evidence_types": p.evidence_types,
                "claims": p.claims,
                "fit": p.fit,
            }
        )
    return rows


# ---- analysis ------------------------------------------------------------------


def analyse(
    ds,
    risk: str,
    counterfactual: str = DEFAULT_COUNTERFACTUAL,
    n: int = engine.DEFAULT_DRAWS,
    seed: int = engine.DEFAULT_SEED,
    with_changelog: bool = True,
) -> dict:
    model = engine.Model.load(ds, risk)
    cs = load_card_source(ds, risk)
    mod = model.module
    if counterfactual not in model.counterfactuals:
        raise ValueError(
            f"{risk}: counterfactual '{counterfactual}' is not modelled: "
            f"{getattr(mod, 'NOT_MODELLED', {}).get(counterfactual, 'unknown')}"
        )
    claims = risk_claims(ds, risk)
    by_cf = {}
    for cf, label in ALL_COUNTERFACTUALS.items():
        if cf in model.counterfactuals:
            comps, _ = model.run_components(cf, n, seed)
            by_cf[cf] = {"label": label, "modelled": True, **engine.summarise_model(model, comps)}
        else:
            by_cf[cf] = {
                "label": label,
                "modelled": False,
                "reason": getattr(mod, "NOT_MODELLED", {}).get(cf, ""),
            }
    comps, x = model.run_components(counterfactual, n, seed)
    summary = engine.summarise_model(model, comps)
    crux_rows = engine.cruxes(model, counterfactual, seed=seed)
    conf = engine.confidence(summary, crux_rows)
    years = mod.WINDOW[1] - mod.WINDOW[0] + 1

    baselines = []
    for b in ds.baselines.values():
        total = b["dalys_per_year"] * years
        baselines.append(
            {
                "id": b["id"],
                "label": b["label"],
                "geography": b["geography"],
                "dalys_window": total,
                "ratio": abs(summary["expected_value"]) / total,  # |net| for net cards (D17)
                "source": b["source"],
            }
        )

    used_sources = sorted({c["source"] for c in claims if c.get("source")})

    work = []
    for w in cs.meta.get("kinds_of_work", []):
        work.append({**w, "refs": refs_for_tag(ds, risk, f"work/{w['slug']}")})
    not_captured = []
    for nc in cs.meta.get("not_captured", []):
        not_captured.append({**nc, "refs": refs_for_tag(ds, risk, f"not-captured/{nc['slug']}")})

    evidence = {}
    for c in claims:
        if c["claim_type"] == "qualitative":
            continue
        e = evidence.setdefault(
            c["evidence_type"], {"claims": [], "sources": set(), "basis": set()}
        )
        e["claims"].append(c["id"])
        if c.get("source"):
            e["sources"].add(c["source"])
        e["basis"].add(c["evidence_basis"])
    evidence = {
        k: {"claims": v["claims"], "sources": sorted(v["sources"]), "basis": sorted(v["basis"])}
        for k, v in sorted(evidence.items())
    }

    extras = {}
    if hasattr(mod, "deaths"):
        d = mod.deaths(x, counterfactual)
        extras["deaths"] = {
            "expected_value": float(d.mean()),
            "p05": float(np.quantile(d, 0.05)),
            "p95": float(np.quantile(d, 0.95)),
        }

    neighbour = cs.meta.get("neighbour_for_flip")
    flip_result = None
    if neighbour:
        try:
            flip_result = flip(ds, risk, neighbour, counterfactual, seed=seed)
        except (FileNotFoundError, ValueError) as e:
            flip_result = {"error": str(e)}

    stage = card_stage(ds, risk)
    triage = None
    if stage == "triage":  # D18
        conf = {**conf, "level": "low", "triage": True}
        top = crux_rows[0] if crux_rows else None
        triage = {
            **triage_verdict(summary, baselines, model.is_net),
            "deciding_assumption": (
                {
                    "param": top["param"],
                    "description": top["description"],
                    "basis": top["basis"],
                    "claims": top["claims"],
                }
                if top
                else None
            ),
            "full_card_would_add": cs.meta.get("full_card_would_add", []),
            "rule": {
                "unknown_span": TRIAGE_UNKNOWN_SPAN,
                "large_share_of_smallest_baseline": TRIAGE_LARGE_SHARE,
                "net_sign_band": list(TRIAGE_NET_SIGN_BAND),
            },
        }

    paths = input_paths(ds, model, cs, risk)
    # The last commit that changed any input (not HEAD), so `datalad rerun` reproduces the card.
    commit = _git(ds, "log", "-1", "--format=%h", "--", *paths, "src/aiwelfare", "baselines")
    dirty = bool(_git(ds, "status", "--porcelain", "--", *paths))

    return {
        "risk": risk,
        "title": cs.meta.get("title", mod.TITLE),
        "kind": "net" if model.is_net else cs.meta.get("kind", "risk"),
        "stage": stage,
        "triage": triage,
        "one_line": cs.meta.get("one_line", ""),
        "scope_note": cs.meta.get("scope_note", ""),
        "geography": getattr(mod, "GEOGRAPHY", "global"),
        "window": list(mod.WINDOW),
        "counterfactual": counterfactual,
        "counterfactual_label": ALL_COUNTERFACTUALS[counterfactual],
        "summary": summary,
        "confidence": conf,
        "by_counterfactual": by_cf,
        "cruxes": crux_rows,
        "variants": engine.variants(model, counterfactual, n, seed),
        "breakdown": engine.breakdown(model, counterfactual, n, seed),
        "breakdown_not_modelled": getattr(mod, "BREAKDOWN_NOT_MODELLED", ""),
        "baselines": baselines,
        "params": param_table(model, x),
        "evidence": evidence,
        "assumptions": [
            {
                "claim": c["id"],
                "description": c.get("description", ""),
                "rationale": c.get("rationale", ""),
                "replace_with": c.get("replace_with", ""),
            }
            for c in claims
            if c["claim_type"] == "assumption"
        ],
        "work": work,
        "not_captured": not_captured,
        "flip": flip_result,
        "neighbour": neighbour,
        "extras": extras,
        "limitations": cs.meta.get("limitations", []),
        "index_entries": (ix := mit_index.card_index(ds.root, risk)),  # D3
        "literature": literature.for_card(ds, risk, ix),  # D18, amended 2026-12-14
        "sources": used_sources,
        "formula": model_formula(mod.__doc__ or ""),
        "citations": citations(ds, list(dict.fromkeys(c for p in model.params for c in p.claims))),
        "provenance": {
            "model": str(model.path.relative_to(ds.root)),
            "card_source": str(cs.path.relative_to(ds.root)),
            "commit": commit,
            "uncommitted_input_changes": dirty,
            "seed": seed,
            "draws": n,
        },
        "changelog": changelog(ds, paths) if with_changelog else [],
    }


def flip(
    ds,
    a: str,
    b: str,
    counterfactual: str = DEFAULT_COUNTERFACTUAL,
    seed: int = engine.DEFAULT_SEED,
    n: int = 20_000,
) -> dict:
    """Which single parameter, moved to its 5th or 95th percentile, flips the EV ranking."""
    models = {r: engine.Model.load(ds, r) for r in (a, b)}
    ev = {r: float(m.run(counterfactual, n, seed)[0].mean()) for r, m in models.items()}
    hi_r, lo_r = (a, b) if ev[a] >= ev[b] else (b, a)
    flips = []
    for r, m in models.items():
        for c in engine.cruxes(m, counterfactual, n=n, seed=seed):
            # lowering the higher risk, or raising the lower one
            new = c["ev_low"] if r == hi_r else c["ev_high"]
            other = ev[lo_r] if r == hi_r else ev[hi_r]
            if (r == hi_r and new < other) or (r == lo_r and new > other):
                side = "low" if r == hi_r else "high"
                flips.append(
                    {
                        "risk": r,
                        "param": c["param"],
                        "description": c["description"],
                        "to": c["settings"][side],
                        "ev_after": new,
                    }
                )
    return {
        "counterfactual": counterfactual,
        "expected_values": ev,
        "higher": hi_r,
        "lower": lo_r,
        "ratio": ev[hi_r] / ev[lo_r] if ev[lo_r] > 0 else float("inf"),
        "single_parameter_flips": flips,
    }


# ---- rendering -----------------------------------------------------------------


def _commands(lines: list[tuple[str, str]]) -> str:
    w = max(len(c) for c, _ in lines) + 2
    body = "\n".join(f"{c:<{w}}# {why}" for c, why in lines)
    return f"```\n{body}\n```"


def _crux_rows(a: dict, cs: CardSource) -> list[str]:
    ev = a["summary"]["expected_value"]
    texts = cs.meta.get("cruxes", {})
    params = {p["param"]: p for p in a["params"]}
    rows = []
    for c in a["cruxes"][:3]:
        t = texts.get(c["param"], {})
        net = c.get("swing_kind") == "absolute"
        if params[c["param"]]["categorical"]:
            hi_txt = f"the **{c['settings']['high']}** estimate is the right one"
            lo_txt = f"the **{c['settings']['low']}** estimate is the right one"
        else:
            hi_txt = t.get(
                "high", f"{c['description']} is at the **high** end ({fmt(c['settings']['high'])})"
            )
            lo_txt = t.get(
                "low", f"{c['description']} is at the **low** end ({fmt(c['settings']['low'])})"
            )
        # which end of the parameter gives which end of the estimate
        hi_first = c["ev_high"] >= c["ev_low"]
        if net and not params[c["param"]]["categorical"] and not hi_first:
            hi_txt, lo_txt = lo_txt, hi_txt
        hi_ev, lo_ev = max(c["ev_low"], c["ev_high"]), min(c["ev_low"], c["ev_high"])
        if net:
            rows.append(f"| {hi_txt[0].upper() + hi_txt[1:]} | {_net_move(hi_ev - ev)} |")
            rows.append(f"| {lo_txt[0].upper() + lo_txt[1:]} | {_net_move(lo_ev - ev)} |")
        else:
            rows.append(f"| {hi_txt[0].upper() + hi_txt[1:]} | ⬆ ×{hi_ev / ev:.2g} |")
            rows.append(f"| {lo_txt[0].upper() + lo_txt[1:]} | ⬇ ×{lo_ev / ev:.2g} |")
    return rows


def _net_move(delta: float) -> str:
    """How far a crux moves a net estimate (D17): towards harm or towards benefit."""
    if delta >= 0:
        return f"⬆ {fmt(delta)} DALYs towards harm"
    return f"⬇ {fmt(-delta)} DALYs towards benefit"


def _net_dalys(v: float) -> str:
    """'260k DALYs averted' / '1.2k DALYs lost' (D17)."""
    return "0 DALYs" if v == 0 else f"{fmt(abs(v))} DALYs {'averted' if v < 0 else 'lost'}"


def _v(a: dict, v: float) -> str:
    """A value as the card shows it: signed words for net cards, plain otherwise."""
    return fmt_net(v) if a["kind"] == "net" else fmt(v)


def _net_header(a: dict) -> list[str]:
    s, (w0, w1) = a["summary"], a["window"]
    ev = s["expected_value"]
    head = "net benefit" if ev < 0 else "net harm"
    parts = " · ".join(
        f"{'benefit' if c['role'] == 'benefit' else 'harm'}, {c['label']}: "
        f"~{fmt(c['expected_value'])} DALYs {'averted' if c['role'] == 'benefit' else 'lost'}"
        + (" (tail-dominated)" if c["tail_dominated"] else "")
        for c in s["components"].values()
    )
    return [
        f"| **Expected net effect, {w0}–{w1}** | **~{fmt(abs(ev))} DALYs "
        f"{'averted' if ev < 0 else 'lost'}** ({head}; 90% range: {fmt_net(s['p05'])} → "
        f"{fmt_net(s['p95'])}) |",
        f"| **Chance the net is harmful** | {s['share_net_harm']:.0%} of simulated futures |",
        f"| **Components** | {parts} |",
    ]


def _oom(v: float) -> str:
    """An order of magnitude in words a card can show: '~10⁵', or '0'."""
    return "0" if v == 0 else "~" + power_of_ten(abs(v))


def _claim_link(cid: str) -> str:
    """A claim's number, linked to its entry under Sources."""
    return f"[{cid.rsplit('-', 1)[1]}](#claim-{cid})"


def _claim_links(ids: list[str]) -> str:
    return ", ".join(_claim_link(c) for c in ids)


def _how_made(a: dict) -> list[str]:
    """How the inputs below become the number: the simulation, then the model's own formula."""
    p = a["provenance"]
    L = [
        "## How the number is made",
        "",
        "Each input below is uncertain: studies disagree, measure something close to but not "
        "exactly what the model needs, or do not exist (the input is then flagged as "
        "speculation). So each input is a range fitted to the claims it cites, not one value. The "
        f"model simulates {p['draws']:,} possible futures: in each, every input takes one value "
        "from its range, and the values are combined as below. That gives one number per future; "
        "the card reports their median and the range that holds the middle 90% of them, which is "
        "the uncertainty of all the inputs together.",
    ]
    if a.get("formula"):
        L += ["", "```", a["formula"], "```"]
    L += [
        "",
        f"The model, with the reasoning behind each fit: [`{p['model']}`]({REPO_BLOB}/{p['model']}).",
        "",
    ]
    return L


def _sources(a: dict) -> list[str]:
    """Every source behind the card, with the claims taken from it (numbers as in the table)."""
    L = ["", "## Sources", ""]
    if not a.get("citations"):
        return L + ["*No sourced claims: every input is an assumption.*", ""]
    L += [
        "Claim numbers match the table under “What it rests on”. Each quote is checked against "
        "its source.",
        "",
    ]
    for s in a["citations"]:
        L.append(
            f"- **{s['authors']} ({s['year']}).** *{s['title']}*."
            + (f" {s['publisher']}." if s["publisher"] else "")
            + (f" <{s['link']}>" if s["link"] else "")
        )
        for c in s["claims"]:
            where = f" ({c['locator']})" if c["locator"] else ""
            L.append(
                f'  - <a id="claim-{c["claim"]}"></a>**{c["claim"].rsplit("-", 1)[1]}**{where}: '
                f"“{c['quote']}”"
            )
    if a["assumptions"]:
        L.append("- **Speculation, with no source** (the value is the project's own judgement):")
        for x in a["assumptions"]:
            why = " ".join(t.strip() for t in (x["description"], x["rationale"]) if t.strip())
            L.append(
                f'  - <a id="claim-{x["claim"]}"></a>**{x["claim"].rsplit("-", 1)[1]}**'
                + (f": {' '.join(why.split())}" if why else "")
            )
    return L + [""]


def _cell(s: str) -> str:
    return " ".join(s.replace("|", "/").split())


def _index_section(a: dict, heading: str = "## In the MIT AI Risk Repository") -> list[str]:
    """Counts and main subdomains, then every entry collapsed (D3; decided 2026-12-10)."""
    ix = a["index_entries"]
    L = [heading, "", mit_index.summary_line(ix), ""]
    if ix["list"]:
        L += [
            "<details>",
            f"<summary>All {ix['entries']} entries</summary>",
            "",
            "| Entry | Framework | Subdomain | Risk as the framework states it | Mapped |",
            "|---|---|---|---|---|",
            *(
                f"| {e['key']} | {_cell(e['framework'])} | {e['subdomain'] or 'none'} | "
                f"{_cell(e['name'])} | "
                + (
                    "by subdomain"
                    if e["basis"] == "subdomain default"
                    else "one by one" + (f": {_cell(e['why'])}" if e["why"] else "")
                )
                + " |"
                for e in ix["list"]
            ),
            "",
            "</details>",
            "",
        ]
    L += [
        "*An entry is one risk as one framework states it; the mapping and its limits: "
        "`docs/coverage-mit-ai-risk-repository.md`.* "
        f"Every entry: `aiwelfare index risk/{a['risk']}`; one entry with its text in the "
        "framework and the page: `aiwelfare index entry/<key>`.",
        "",
    ]
    return L


def _literature_section(a: dict) -> list[str]:
    """Complementary perspectives in previous literature (D18, amended 2026-12-14): the *Lancet*
    Commission, the MIT AI Risk Repository and Saeri et al., each linked to its description on
    the site's Related work tab. None of them checks the card's number."""
    lit, rid = a["literature"], a["risk"]
    lan, sae = lit["lancet"], lit["saeri"]
    fig = lan["figure"]
    w0, w1 = a["window"]
    L = [
        "## Complementary perspectives in previous literature",
        "",
        "Three bodies of work look at this card's risk from other angles. None of them can check "
        "its number; each is described in full on the site's Related work tab.",
        "",
        "### The *Lancet* Commission on 21st-century threats to health",
        "",
        "The Commission estimates the health at stake from 17 threats in “amenable” DALYs: the "
        "gap between a plausible worst and a plausible best future, summed over "
        f"{fig['window'][0]}–{fig['window'][1]}. It counts the whole of each threat; this card "
        "counts only what AI changes over five years. Its figures are set beside this card, "
        "not compared with it.",
        "",
    ]
    if lan["threats"]:
        L += [
            f"| Their threat | Theirs, {fig['window'][0]}–{fig['window'][1]} | "
            f"Theirs, {w0}–{w1} | How they differ |",
            "|---|---|---|---|",
        ]
        for t in lan["threats"]:
            f, fy = t["full"], t["five_year"]
            five = (
                f"{fmt(fy['dalys'])} † (median forecaster: {fmt(fy['median_forecaster'])})"
                if fy["status"] == "computed"
                else "*"
            )
            L.append(
                f"| {t['label']} (claim `{t['claim']}`) | {lancet.fmt_theirs(f['dalys'])} "
                f"({lancet.fmt_theirs(f['low'])} to {lancet.fmt_theirs(f['high'])}) | {five} | "
                f"{_cell(t['scope'])} |"
            )
        notes = []
        if any(t["five_year"]["status"] == "computed" for t in lan["threats"]):
            notes.append(
                "† Computed with the Commission's own equations, which model this threat as a "
                "constant yearly risk; the pessimistic forecaster behind its headline."
            )
        if any(t["five_year"]["status"] != "computed" for t in lan["threats"]):
            notes.append(
                "* The Commission publishes only the total; its results by year were requested "
                f"from IHME ({lan['requested_on']})."
            )
        L += ["", "*" + " ".join(notes).replace("*", "\\*") + "*", ""]
    else:
        L += [
            "None of the Commission's threats corresponds to this card "
            f"([why each threat sits where it does]({lan['mapping']})).",
            "",
        ]
    L += [
        f"More: [the Commission on the Related work tab]({lan['related']}).",
        "",
    ]
    L += _index_section(a, "### Relevant entries in the MIT AI Risk Repository")
    L += [f"More: [the repository on the Related work tab]({lit['mit']['related']}).", ""]
    c1, c2 = sae["caveat_claims"]
    L += [
        "### Related estimates within Saeri et al.",
        "",
        "In a Delphi study, Saeri et al. (2026) asked experts how likely the harm from each MIT "
        "subdomain is to reach each of five severity levels between late 2025 and late 2030, "
        "with and without stronger mitigations. **These ratings cannot be compared with this "
        "card's DALYs.** Each level is met by any one of several kinds of harm: “catastrophic” "
        f"means more than a million deaths, more than USD 100 billion, or civilisation-scale "
        f"intangible harm (claim `{c1}`), and the authors note that experts may have rated one "
        f"kind of harm only (claim `{c2}`).",
        "",
    ]
    if sae["subdomains"]:
        L += [
            "The panel's mean probability for each level, for this card's main subdomains:",
            "",
            "| Subdomain | Scenario | "
            + " | ".join(x.capitalize() for x in literature.SAERI_LEVELS)
            + " |",
            "|---|---|" + "---|" * len(literature.SAERI_LEVELS),
        ]
        for sub in sae["subdomains"]:
            for k, label in literature.SAERI_SCENARIOS.items():
                row = sub["scenarios"][k]
                L.append(
                    f"| {sub['id']} {_cell(sub['name'])} | {label} | "
                    + " | ".join(literature.pct(row[x]["mid"]) for x in literature.SAERI_LEVELS)
                    + " |"
                )
        L.append("")
    else:
        L += ["*No MIT subdomain of this card was rated: the repository lists only harms.*", ""]
    if sae["not_rated"]:
        why = {
            True: "entries the repository judged out of its own scope",
            False: "entries the repository placed in a domain but no subdomain",
        }
        L += [
            "*Not rated in the study: "
            + "; ".join(f"{x} ({why[x.startswith('X')]})" for x in sae["not_rated"])
            + ".*",
            "",
        ]
    L += [
        f"More: [Saeri et al. on the Related work tab]({sae['related']}).",
        "",
        _commands(
            [
                (f"aiwelfare literature risk/{rid}", "this section's data, with claim IDs"),
                ("aiwelfare claims risk/lancet-commission-ai", "the Commission's figures, quoted"),
                (f"aiwelfare index risk/{rid}", "every MIT entry mapped to this card"),
                ("aiwelfare claims risk/saeri-delphi", "every Saeri et al. rating, with its CI"),
            ]
        ),
        "",
    ]
    return L


def render_triage(a: dict, cs: CardSource) -> str:
    """A triage estimate (D18): one screen, never mistaken for a full card."""
    s, rid, t = a["summary"], a["risk"], a["triage"]
    w0, w1 = a["window"]
    ref = f"risk/{rid}"
    L: list[str] = [
        TRIAGE_TOP,
        "",
        f"<!-- GENERATED by `aiwelfare build card {rid}`. Do not edit: change "
        f"{a['provenance']['card_source']}, the model or the claims, then rebuild. -->",
        "",
        f"# {a['title']} (triage)",
        "",
        f"**In one line:** {a['one_line']}",
        "",
    ]
    if a["scope_note"]:
        L += [f"*Scope: {a['scope_note']}*", ""]
    if a["kind"] == "net":
        size = (
            f"median {_oom(s['median'])} DALYs {'averted' if s['median'] < 0 else 'lost'} "
            f"(90% range: {fmt_net(s['p05'])} → {fmt_net(s['p95'])}); net harmful in "
            f"{s['share_net_harm']:.0%} of futures"
        )
    else:
        verb = "averted" if a["kind"] == "benefit" else "lost"
        size = (
            f"median {_oom(s['median'])} DALYs {verb} (90% range: {_oom(s['p05'])} → "
            f"{_oom(s['p95'])})"
        )
    if a["baselines"]:
        lo = min(a["baselines"], key=lambda b: b["dalys_window"])
        hi = max(a["baselines"], key=lambda b: b["dalys_window"])
        scale = (
            " · ".join(
                ratio_phrase(b["ratio"], b["label"]) for b in ([hi, lo] if hi is not lo else [hi])
            )
            + " (expected value; the largest and smallest baselines)"
        )
    else:
        scale = "no sourced baselines yet"
    d = t["deciding_assumption"]
    decided = (
        f"`{d['param']}`: {d['description']} ({d['basis']}; claims {_claim_links(d['claims'])})"
        if d
        else "no parameter varies"
    )
    L += [
        "| | |",
        "|---|---|",
        f"| **Verdict** | **{t['verdict'].capitalize()}**: {t['reason']} |",
        f"| **Order of magnitude, {w0}–{w1}** | {size} |",
        *(
            [
                "| **Components** | "
                + " · ".join(
                    f"{c['role']}, {c['label']}: median {_oom(c['median'])} DALYs "
                    f"{'averted' if c['role'] == 'benefit' else 'lost'} (90% range: "
                    f"{_oom(c['p05'])} → {_oom(c['p95'])})"
                    for c in s["components"].values()
                )
                + " |"
            ]
            if a["kind"] == "net"
            else []
        ),
        f"| **Against the baselines** | {scale} |",
        f"| **Decided by** | {decided} |",
        f"| **Confidence** | {CONFIDENCE_ICON['low']} (triage)"
        + (
            (
                ". **Tail-dominated** (D11): "
                + (
                    ", ".join(s["tail_dominated_components"]) + " (per component)"
                    if a["kind"] == "net"
                    else f"the top 5% of futures give {a['confidence']['top5_share_of_ev']:.0%} "
                    "of the expected value"
                )
            )
            if s["tail_dominated"]
            else ""
        )
        + " |",
        f"| **Compared with** | {a['counterfactual_label']} |",
        "",
    ]
    if cs.sections.get("In short"):
        L += [cs.sections["In short"], ""]
    L += _how_made(a)
    L += [
        "## What it rests on",
        "",
        "| Parameter | What it is | Value | Evidence basis | Claims |",
        "|---|---|---|---|---|",
    ]
    L += [
        f"| `{p['param']}` | {p['description']} | {p['value']} | {p['basis']} | "
        f"{_claim_links(p['claims'])} |"
        for p in a["params"]
    ]
    if a["assumptions"]:
        L += [
            "",
            "⚠️ Speculation (no source gives these values): claims "
            + _claim_links([x["claim"] for x in a["assumptions"]]),
            "",
        ]
    if a["cruxes"]:  # the same section as on a full card (D4), so readers need no CLI
        L += [
            "",
            "## Why it might be much bigger, or much smaller",
            "",
            "The inputs that move the estimate most, each moved alone from the low end (5th "
            "percentile) to the high end (95th) of its range while the others stay as they are."
            + (
                " For a net estimate the move is in DALYs, since the net can change sign."
                if a["kind"] == "net"
                else ""
            ),
            "",
            "| If you believe… | …the expected value moves |",
            "|---|---|",
            *_crux_rows(a, cs),
            "",
            f"All inputs, ranked: `aiwelfare cruxes {ref}`.",
        ]
    L += _sources(a)
    L += ["", "## What a full card would add", ""]
    L += [f"- {x}" for x in t["full_card_would_add"]] or ["- *not stated yet*"]
    rule = t["rule"]
    L += [
        "",
        f"*How the verdict is set (D18): **small** if even the upper end of the 90% interval is "
        f"below 1/{round(1 / rule['large_share_of_smallest_baseline']):,} of the smallest "
        f"baseline's burden over the same years; otherwise **unknown** if the interval spans "
        f"three or more orders of magnitude"
        + (
            f", or if the net is harmful in {rule['net_sign_band'][0]:.0%}–"
            f"{rule['net_sign_band'][1]:.0%} of futures"
            if a["kind"] == "net"
            else ""
        )
        + "; otherwise **plausibly large**.*",
        "",
    ]
    L += _literature_section(a)
    top = d["param"] if d else "PARAM"
    L += [
        _commands(
            [
                (f"aiwelfare cruxes {ref}", "every parameter, by how much it moves the estimate"),
                (f"aiwelfare whatif {ref} --set {top}=VALUE", "rerun with your own assumption"),
                (f"aiwelfare claims {ref}", "every claim, with sources and quotes"),
                (f"aiwelfare rerun {ref}", "reproduce every number here"),
            ],
        ),
        "",
        f"*Inputs as of commit `{a['provenance']['commit']}`"
        + (
            " **with uncommitted input changes**"
            if a["provenance"]["uncommitted_input_changes"]
            else ""
        )
        + f" · seed {a['provenance']['seed']}, {a['provenance']['draws']:,} draws*",
        "",
        TRIAGE_TOP,
        "",
    ]
    return "\n".join(L)


def render(a: dict, cs: CardSource) -> str:
    if a.get("stage") == "triage":
        return render_triage(a, cs)
    s, rid = a["summary"], a["risk"]
    w0, w1 = a["window"]
    ref = f"risk/{rid}"
    L: list[str] = [
        f"<!-- GENERATED by `aiwelfare build card {rid}`. Do not edit: change "
        f"{a['provenance']['card_source']}, the model or the claims, then rebuild. -->",
        "",
    ]
    L += [f"# {a['title']}", "", f"**In one line:** {a['one_line']}", ""]
    if a["scope_note"]:
        L += [f"*Scope: {a['scope_note']}*", ""]

    # 1. Header box
    harm = "Expected harm" if a["kind"] == "risk" else "Expected benefit"
    if a["baselines"]:
        ratios = "against each baseline's burden over the same years: " + " · ".join(
            ratio_phrase(b["ratio"], b["label"])
            + (f" ({b['geography']})" if b["geography"] != a["geography"] else "")
            for b in sorted(a["baselines"], key=lambda b: -b["dalys_window"])
        )
    else:
        ratios = "no sourced baselines yet"
    mag = (
        f"order of {power_of_ten(abs(s['expected_value']))} DALYs"
        + (" (size of the net, either sign)" if a["kind"] == "net" else "")
        + f"; {ratios}"
        if s["expected_value"] != 0
        else "zero"
    )
    conf = a["confidence"]
    conf_txt = CONFIDENCE_ICON[conf["level"]]
    if a["kind"] == "net":
        tails = s["tail_dominated_components"]
        conf_txt += (
            ". Tail-dominated: " + ", ".join(tails) + " (D11, per component)"
            if tails
            else ". No component is tail-dominated (largest top-5% share: "
            f"{conf['top5_share_of_ev']:.0%} of a component's expected value)"
        )
    else:
        conf_txt += (
            f". Tail-dominated: the top 5% of futures give {conf['top5_share_of_ev']:.0%} "
            "of the expected value"
            if conf["tail_dominated"]
            else f". Not tail-dominated (top 5% of futures give {conf['top5_share_of_ev']:.0%} "
            "of the expected value)"
        )
    if a["breakdown"]:
        comes = " · ".join(f"{r['label']} ({r['share_of_ev']:.0%})" for r in a["breakdown"]["rows"])
    else:
        comes = "not modelled yet"
    if a["kind"] == "net":
        first = _net_header(a)
    else:
        first = [
            f"| **{harm}, {w0}–{w1}** | **~{fmt(s['expected_value'])} DALYs** "
            f"(90% range: {fmt(s['p05'])} → {fmt(s['p95'])}) |"
        ]
    L += [
        "| | |",
        "|---|---|",
        *first,
        f"| **Magnitude** | {mag} |",
        f"| **Confidence** | {conf_txt} |",
        f"| **Mainly comes from** | {comes} |",
        f"| **Compared with** | {a['counterfactual_label']} |",
        "",
    ]
    other = [
        cf
        for cf, v in a["by_counterfactual"].items()
        if v["modelled"] and cf != a["counterfactual"]
    ]
    lines = [
        (f"aiwelfare show {ref} --counterfactual {cf}", "same card, different comparison")
        for cf in other
    ]
    if lines:
        L += [_commands(lines), ""]
    L += ["---", ""]

    # 2. Is this big?
    L += ["## Is this big?", ""]
    if cs.sections.get("Is this big?"):
        L += [cs.sections["Is this big?"], ""]
    if a["kind"] == "net":
        gen = (
            f"In the model, the median future has a net of **{_net_dalys(s['median'])}** over "
            f"{w0}–{w1}, and 90% of simulated futures fall between {fmt_net(s['p05'])} and "
            f"{fmt_net(s['p95'])}. The net is harmful in {s['share_net_harm']:.0%} of futures."
        )
    else:
        gen = (
            f"In the model, the median future has **{fmt(s['median'])} DALYs** over {w0}–{w1}, "
            f"and 90% of simulated futures fall between {fmt(s['p05'])} and {fmt(s['p95'])}."
        )
    if s["share_zero"] > 0 and a["kind"] != "net":
        gen += f" In {s['share_zero']:.0%} of futures nothing happens."
    if "deaths" in a["extras"]:
        d = a["extras"]["deaths"]
        gen += (
            f" That is about **{fmt(d['expected_value'])} premature deaths** in expectation "
            f"({fmt(d['p05'])} → {fmt(d['p95'])})."
        )
    L += [gen, "", "![Quantile dotplot](dotplot.svg)", ""]
    if a["kind"] == "net":
        L += [
            "Each component on its own, as DALYs lost (harms) or averted (benefits):",
            "",
            "| Component | Role | Median | 90% interval | Expected value | Tail-dominated (D11) |",
            "|---|---|---|---|---|---|",
        ]
        for k, c in s["components"].items():
            L.append(
                f"| {c['label']} (`{k}`) | {c['role']} | {fmt(c['median'])} | {fmt(c['p05'])} – "
                f"{fmt(c['p95'])} | {fmt(c['expected_value'])} | "
                f"{'yes' if c['tail_dominated'] else 'no'} ({c['top5_share_of_ev']:.0%} from top 5%) |"
            )
        L += [""]
        L += [f"![{c['label']}](dotplot-{k}.svg)" for k, c in s["components"].items()] + [""]
    cmds = [(f"aiwelfare dist {ref}", "quantile dotplot + percentiles in the terminal")]
    if a["kind"] == "net":
        k0 = next(iter(s["components"]))
        cmds.append((f"aiwelfare dist {ref} --component {k0}", "one component on its own"))
    cmds += [
        (f"aiwelfare compare {ref} baseline/{b['id']}", "side by side, same window and units")
        for b in a["baselines"][:1]
    ]
    L += [_commands(cmds), ""]

    # 3. Why it might be much bigger or smaller
    L += [
        "## Why it might be much bigger, or much smaller",
        "",
        "The parameters below move the estimate most when each moves alone from its 5th to its "
        "95th percentile."
        + (
            " For a net estimate the move is in DALYs, since the net can change sign."
            if a["kind"] == "net"
            else ""
        ),
        "",
        "| If you believe… | …the estimate moves |",
        "|---|---|",
    ]
    L += _crux_rows(a, cs) + [""]
    f = a["flip"]
    if f and "error" not in f:
        if f["single_parameter_flips"]:
            items = "; ".join(
                f"`{x['param']}` ({x['risk']}) at {fmt(x['to']) if isinstance(x['to'], float) else x['to']}"
                for x in f["single_parameter_flips"][:3]
            )
            L += [
                f"**Ranking against** *{f['lower'] if f['higher'] == rid else f['higher']}*: "
                f"currently {f['higher']} is {fmt_ratio(f['ratio'])} larger. A single parameter at its "
                f"extreme can flip this: {items}.",
                "",
            ]
        else:
            L += [
                f"**Ranking against** *{a['neighbour']}*: {f['higher']} is {fmt_ratio(f['ratio'])} "
                "larger, and no single parameter at its 5th or 95th percentile flips the order.",
                "",
            ]
    else:
        L += [
            "**Ranking:** no neighbouring risk has a real estimate yet, so there is no ranking "
            "to flip.",
            "",
        ]
    top = a["cruxes"][0]["param"] if a["cruxes"] else "PARAM"
    cmds = [
        (f"aiwelfare cruxes {ref}", "full sensitivity analysis (all parameters)"),
        (f"aiwelfare whatif {ref} --set {top}=VALUE", "rerun with your own assumption"),
        (f"aiwelfare claims {ref} --param {top}", "every sourced claim behind the top crux"),
    ]
    if a["neighbour"]:
        cmds.insert(
            2,
            (
                f"aiwelfare flip {ref} risk/{a['neighbour']}",
                "what must change for the ranking to flip",
            ),
        )
    L += [_commands(cmds), ""]

    # 4. Which AI does it come from?
    L += ["## Which AI does it come from?", ""]
    if cs.sections.get("Which AI does it come from?"):
        L += [cs.sections["Which AI does it come from?"], ""]
    if a["breakdown"]:
        L += ["| Deployment | Share of expected value | 90% range of share |", "|---|---|---|"]
        L += [
            f"| {r['label']} | {r['share_of_ev']:.0%} | {r['share_p05']:.0%} – {r['share_p95']:.0%} |"
            for r in a["breakdown"]["rows"]
        ] + [""]
    else:
        L += [f"*Breakdown not modelled yet:* {a['breakdown_not_modelled']}", ""]
    L += [
        _commands(
            [
                (f"aiwelfare breakdown {ref} --by access-mode", "shares with intervals"),
                (f"aiwelfare claims {ref} --tag access-mode", "the evidence behind each row"),
            ],
        ),
        "",
    ]

    # 5. Kinds of work
    L += [
        {
            "risk": "## What kinds of work target this risk?",
            "net": "## What kinds of work act on these harms and benefits?",
        }.get(a["kind"], "## What kinds of work drive this benefit?"),
        "",
        "*This section describes the work; it does not rate how much each kind helps "
        "(tractability is out of scope, see VISION.md).*",
        "",
        "| Kind of work | Close to ML engineering? | Where it's done | Sources |",
        "|---|---|---|---|",
    ]
    for w in a["work"]:
        refs = _group_refs(w["refs"]) or "*no source linked yet*"
        L.append(f"| {w['name']} | {CLOSE_TO_ML[w['close_to_ml']]} | {w['where']} | {refs} |")
    first = a["work"][0]["slug"] if a["work"] else "SLUG"
    L += [
        "",
        _commands(
            [
                (f"aiwelfare work {ref} --refs", "each kind of work + the sources linking it"),
                (f"aiwelfare refs {ref} --work {first}", "sources for one kind of work only"),
                (f"aiwelfare work --kind {first}", "every risk this kind of work targets"),
            ],
        ),
        "",
    ]

    # 6. What this number leaves out
    L += [
        "## What this number leaves out",
        "",
        " · ".join(nc["text"] for nc in a["not_captured"]) + ".",
        "",
        _commands(
            [
                (
                    f"aiwelfare not-captured {ref} --refs",
                    "each excluded harm + the sources that discuss it",
                )
            ],
        ),
        "",
        "---",
        "",
    ]

    # 7. For checking
    L += [
        "<details>",
        "<summary><b>For checking: model, evidence and provenance</b></summary>",
        "",
        "### All three comparisons",
        "",
        "| Compared with… | Median | 90% interval | Expected value |",
        "|---|---|---|---|",
    ]
    for v in a["by_counterfactual"].values():
        if v["modelled"]:
            L.append(
                f"| {v['label']} | {_v(a, v['median'])} | {_v(a, v['p05'])} – {_v(a, v['p95'])} | "
                f"{_v(a, v['expected_value'])} |"
            )
        else:
            L.append(f"| {v['label']} | *not modelled* | | {v['reason']} |")
    L += [
        "",
        "### Model",
        "",
        f"`{a['provenance']['model']}`. Parameters, with the 90% interval of each as simulated:",
        "",
        "| Parameter | What it is | Value | Evidence basis | Claims |",
        "|---|---|---|---|---|",
    ]
    for p in a["params"]:
        L.append(
            f"| `{p['param']}` | {p['description']} | {p['value']} | {p['basis']} | "
            f"{', '.join(c.rsplit('-', 1)[1] for c in p['claims'])} |"
        )
    L += [
        "",
        "### Evidence, by type",
        "",
        "| Evidence type | Basis | Sources | Claims |",
        "|---|---|---|---|",
    ]
    for et, e in a["evidence"].items():
        L.append(
            f"| {et} | {', '.join(e['basis'])} | {', '.join(f'`{x}`' for x in e['sources']) or '—'} "
            f"| {len(e['claims'])} |"
        )
    if a["variants"]:
        L += [
            "",
            "Results by source, where several estimate the same quantity (D14):",
            "",
            "| Parameter | Variant | Median | 90% interval | Expected value |",
            "|---|---|---|---|---|",
        ]
        for v in a["variants"]:
            L.append(
                f"| `{v['param']}` | {v['variant']} | {_v(a, v['median'])} | {_v(a, v['p05'])} – "
                f"{_v(a, v['p95'])} | {_v(a, v['expected_value'])} |"
            )
        L += ["", "The combined figures weight each variant equally (D14)."]
    if a["assumptions"]:
        L += ["", "### ⚠️ Assumptions (no source gives these values)", ""]
        L += [
            f"- **{x['claim']}**: {x['description']} *Would be replaced by:* {x['replace_with']}"
            for x in a["assumptions"]
        ]
    c = a["confidence"]
    tail_txt = (
        f"Top 5% of futures give {c['top5_share_of_ev']:.0%} of the expected value "
        "(tail-dominated above 50%, D11)."
        if a["kind"] != "net"
        else f"Largest share of a component's expected value from its top 5% of futures: "
        f"{c['top5_share_of_ev']:.0%} (D11 applies per component; D17)."
    )
    swing_txt = (
        " Swings of the net are absolute changes in DALYs (D17)." if a["kind"] == "net" else ""
    )
    L += [
        "",
        "### Confidence (D12)",
        "",
        f"{c['level'].capitalize()}. {tail_txt} Share of crux swing from parameters "
        f"backed by measured evidence: {c['swing_share_measured']:.0%}; from expert judgement or "
        f"speculation only: {c['swing_share_expert_or_speculation']:.0%}.{swing_txt}",
    ]
    L += ["", "### Known limitations", ""] + [f"- {x}" for x in a["limitations"]]
    pv = a["provenance"]
    L += [""] + _index_section(a, "### Index")
    L += [
        "### Provenance",
        "",
        f"Model `{pv['model']}` · prose `{pv['card_source']}` · inputs as of commit "
        f"`{pv['commit']}`"
        + (" **with uncommitted input changes**" if pv["uncommitted_input_changes"] else "")
        + f" · seed {pv['seed']}, {pv['draws']:,} draws",
    ]
    if a["changelog"]:
        L += ["", "### Changelog", "", "| Date | Change | Why |", "|---|---|---|"]
        L += [f"| {r['date']} | {r['change']} | {r['why'][:160]} |" for r in a["changelog"]]
    L += [
        "",
        _commands(
            [
                (f"aiwelfare model {ref}", "print the model and its parameters"),
                (f"aiwelfare claims {ref} --evidence-type assumption", "the flagged assumptions"),
                (f"aiwelfare sources {ref}", "full bibliography, with pinned versions"),
                (f"aiwelfare rerun {ref}", "reproduce every number on this card"),
                (f"aiwelfare log {ref}", "full change history with reasons"),
            ],
        ),
        "",
        "</details>",
        "",
    ]
    return "\n".join(L)


def output_dir(ds, risk: str) -> Path:
    return ds.root / "results" / risk


def build(
    ds, risk: str, counterfactual: str = DEFAULT_COUNTERFACTUAL, seed: int = engine.DEFAULT_SEED
) -> tuple[Path, dict]:
    a = analyse(ds, risk, counterfactual, seed=seed)
    cs = load_card_source(ds, risk)
    out = output_dir(ds, risk)
    out.mkdir(parents=True, exist_ok=True)
    (out / "card.md").write_text(render(a, cs))
    title = f"{a['title']}: DALYs {a['window'][0]}–{a['window'][1]}, vs {a['counterfactual_label']}"
    if a["kind"] == "net":
        (out / "dotplot.svg").write_text(
            dotplot.svg_signed(a["summary"]["dotplot_quantiles"], "Net: " + title)
        )
        for k, c in a["summary"]["components"].items():
            verb = "averted" if c["role"] == "benefit" else "lost"
            (out / f"dotplot-{k}.svg").write_text(
                dotplot.svg(c["dotplot_quantiles"], f"{c['label']}: DALYs {verb}")
            )
    else:
        (out / "dotplot.svg").write_text(dotplot.svg(a["summary"]["dotplot_quantiles"], title))
    (out / "card.json").write_text(
        json.dumps(a, indent=1, ensure_ascii=False, default=_jsonable) + "\n"
    )
    return out, a


def _jsonable(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.bool_):
        return bool(o)
    if isinstance(o, set):
        return sorted(o)
    return str(o)
