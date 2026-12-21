"""The `aiwelfare` command-line interface (D10).

Every command supports --json. Every output that contains a number states the
counterfactual and the settings used, and any output that touches a triage
estimate carries the triage banner (D18).
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from typing import Annotated

import numpy as np
import typer

from . import card as cardmod
from . import check as checkmod
from . import data, dotplot, engine, lancet, literature, mit_index, quotes
from . import stress as stressmod
from .dotplot import fmt, fmt_ratio

app = typer.Typer(
    no_args_is_help=True,
    add_completion=False,
    help="Interrogate AI health-impact estimates (DALYs, 2026–2031).",
)
build_app = typer.Typer(no_args_is_help=True, help="Generate outputs (cards, site).")
app.add_typer(build_app, name="build")

JsonOpt = Annotated[bool, typer.Option("--json", help="Machine-readable output.")]
CfOpt = Annotated[
    str, typer.Option("--counterfactual", "-c", help="no-ai | frozen-2026 | open-only")
]
SeedOpt = Annotated[int, typer.Option(help="Random seed.")]
RiskArg = Annotated[str, typer.Argument(help="e.g. risk/environmental-footprint")]
ComponentOpt = Annotated[
    str | None,
    typer.Option(help="Net cards (D17): one component instead of the net; see `model`."),
]

TRIAGE_BANNER = "△  " + cardmod.TRIAGE_BANNER_TEXT
DEFAULT_CF = cardmod.DEFAULT_COUNTERFACTUAL


def _emit(payload: dict, as_json: bool, text: str) -> None:
    if as_json:
        typer.echo(json.dumps(payload, indent=2, ensure_ascii=False, default=cardmod._jsonable))
    else:
        if payload.get("stage") == "triage":  # D18
            text = f"{TRIAGE_BANNER}\n\n{text}\n\n{TRIAGE_BANNER}"
        typer.echo(text)


def _fail(msg: str, as_json: bool, code: int = 1) -> None:
    _emit({"error": msg}, as_json, f"Error: {msg}")
    raise typer.Exit(code)


def _risk_id(ref: str) -> str:
    return ref.removeprefix("risk/")


def _load_model(ds, risk: str, as_json: bool) -> engine.Model:
    try:
        return engine.Model.load(ds, risk)
    except FileNotFoundError as e:
        _fail(str(e), as_json)


def _risk_stage(ds, risk: str) -> str:
    """'triage' or 'full' (D18), from the card's prose frontmatter."""
    return cardmod.card_stage(ds, risk)


def _settings(cf: str, seed: int, n: int, fixed: dict | None = None) -> dict:
    return {
        "counterfactual": cf,
        "counterfactual_label": cardmod.ALL_COUNTERFACTUALS.get(cf, cf),
        "seed": seed,
        "draws": n,
        "fixed_parameters": fixed or {},
    }


def _settings_line(s: dict) -> str:
    out = f"Compared with: {s['counterfactual_label']} · seed {s['seed']} · {s['draws']:,} draws"
    if s["fixed_parameters"]:
        out += " · your settings: " + ", ".join(
            f"{k}={v}" for k, v in s["fixed_parameters"].items()
        )
    return out


def _check_component(model: engine.Model, component: str | None, as_json: bool) -> None:
    if component is not None and component not in model.components:
        known = ", ".join(model.components) or "none (not a net card)"
        _fail(f"{model.risk} has no component {component}; components: {known}", as_json)


def _summarise(model: engine.Model, cf: str, seed: int, fixed=None, component=None):
    """(draws, summary): the net (signed, D17), one component, or a single-quantity risk."""
    if component is not None:
        y, _ = model.run(cf, seed=seed, fixed=fixed, component=component)
        return y, engine.summarise(y)
    comps, _ = model.run_components(cf, seed=seed, fixed=fixed)
    return model.net(comps), engine.summarise_model(model, comps)


def _label(model: engine.Model, component: str | None) -> str:
    if component is None:
        return model.module.TITLE + (" (net: harms − benefits)" if model.is_net else "")
    role, label = model.components[component]
    return f"{model.module.TITLE}: {label} ({role}, DALYs {'averted' if role == 'benefit' else 'lost'})"


def _check_cf(model: engine.Model, cf: str, as_json: bool) -> None:
    if cf not in model.counterfactuals:
        reason = getattr(model.module, "NOT_MODELLED", {}).get(cf, "unknown counterfactual")
        _fail(f"{model.risk}: counterfactual '{cf}' is not modelled: {reason}", as_json)


# ---- data commands -------------------------------------------------------------


@app.command()
def validate(as_json: JsonOpt = False) -> None:
    """Check every source, claim and baseline against its schema and the cross-file rules."""
    problems = data.validate()
    ok = not problems
    text = "All sources and claims are valid." if ok else "\n".join(problems)
    _emit({"ok": ok, "problems": problems}, as_json, text)
    raise typer.Exit(0 if ok else 1)


@app.command(name="check-quotes")
def check_quotes(
    risk: Annotated[str | None, typer.Argument(help="risk/<id>; all claims if omitted")] = None,
    as_json: JsonOpt = False,
) -> None:
    """Check every claim's quote against the text of its source file (verbatim rule)."""
    ds = data.load()
    rows = quotes.check(ds, _risk_id(risk) if risk else None)
    statuses = ("found", "found-loose", "missing", "unchecked")
    counts = {s: sum(r["status"] == s for r in rows) for s in statuses}
    lines = [
        f"{r['status']:11s}  {r['claim']}  ({r['source']})" for r in rows if r["status"] != "found"
    ]
    text = "\n".join(
        lines
        + [
            f"{counts['found']} found, {counts['found-loose']} found-loose, {counts['missing']} "
            f"missing, {counts['unchecked']} unchecked (found-loose: same letters and digits, "
            "spacing or punctuation differ; unchecked: no readable local file)."
        ]
    )
    _emit({"rows": rows, "counts": counts}, as_json, text)
    raise typer.Exit(1 if counts["missing"] else 0)


@app.command(name="sample-check")
def sample_check(
    seed: Annotated[int, typer.Option(help="Fixed seed, recorded with the run (e.g. its date)")],
    size: Annotated[int, typer.Option(help="Number of claims to draw")] = 10,
    counterfactual: CfOpt = DEFAULT_CF,
    as_json: JsonOpt = False,
) -> None:
    """Draw claims for the human check, weighted by how much they move their card (docs/human-check.md)."""
    ds = data.load()
    rows = checkmod.sample(ds, size, seed, counterfactual)
    lines = [
        f"Claims for the human check: seed {seed}, {len(rows)} claims, "
        f"weights under '{counterfactual}' (docs/human-check.md, part 2).",
        "",
    ]
    for i, r in enumerate(rows, 1):
        loc = ", ".join(f"{k} {v}" for k, v in (r["locator"] or {}).items())
        lines += [
            f"{i}. {r['claim']}  (weight {r['weight']:.3f}; risk/{r['risk']}, "
            f"parameter {', '.join(r['params'])})",
            f"   source {r['source']}: {loc}",
            f'   quote: "{r["quote"]}"',
            f"   value: {json.dumps(r['value'], ensure_ascii=False)} {r['units'] or ''}".rstrip(),
            f"   check: aiwelfare claims risk/{r['risk']} --param {r['params'][0]}",
            "",
        ]
    _emit(
        {"seed": seed, "size": size, "counterfactual": counterfactual, "rows": rows},
        as_json,
        "\n".join(lines).rstrip(),
    )


@app.command()
def sources(
    risk: Annotated[str | None, typer.Argument(help="e.g. risk/environmental-footprint")] = None,
    as_json: JsonOpt = False,
) -> None:
    """List sources, optionally only those cited by one risk's claims."""
    ds = data.load()
    ids = sorted(ds.sources)
    if risk:
        rid = _risk_id(risk)
        ids = sorted(
            {c["source"] for c in ds.claims.values() if c["risk"] == rid and c.get("source")}
        )
    rows = [ds.sources[i] for i in ids]
    lines = [
        f"{s['id']}  [{s['type']}, {s['version']}, {s['redistribution']}]\n    {s['title']}\n"
        f"    {s['url']}"
        for s in rows
    ]
    _emit({"sources": rows}, as_json, "\n".join(lines) or "No sources.")


@app.command()
def claims(
    risk: RiskArg,
    param: Annotated[
        str | None, typer.Option(help="Only claims behind this model parameter.")
    ] = None,
    quantity: Annotated[str | None, typer.Option(help="Only claims about this quantity.")] = None,
    tag: Annotated[
        str | None, typer.Option(help="Only claims with this tag (prefix match).")
    ] = None,
    evidence_type: Annotated[str | None, typer.Option()] = None,
    as_json: JsonOpt = False,
) -> None:
    """List the claims behind a risk."""
    ds = data.load()
    rid = _risk_id(risk)
    rows = cardmod.risk_claims(ds, rid)
    if param:
        model = _load_model(ds, rid, as_json)
        p = next((p for p in model.params if p.name == param), None)
        if p is None:
            _fail(f"{rid} has no parameter {param}; see `aiwelfare model {risk}`", as_json)
        rows = [ds.claims[c] for c in p.claims]
    if quantity:
        rows = [c for c in rows if c["quantity"] == quantity]
    if tag:
        rows = [c for c in rows if any(t.startswith(tag) for t in c.get("tags", []))]
    if evidence_type:
        rows = [c for c in rows if c["evidence_type"] == evidence_type]

    def show(c: dict) -> str:
        v = c.get("value") or {}
        val = (
            v["point"]
            if "point" in v
            else "{low}–{high} ({kind})".format(**v["interval"])
            if "interval" in v
            else v.get("quantiles", "(qualitative)")
        )
        head = f"{c['id']}  {c['quantity']} = {val} {c['units']}"
        if c["claim_type"] == "assumption":
            head = "⚠️ ASSUMPTION  " + head
        src = c.get("source") or "no source"
        loc = ", ".join(f"{k} {x}" for k, x in (c.get("locator") or {}).items())
        out = [head, f"    {src}  {loc}".rstrip()]
        if c.get("description"):
            out.append(f"    {c['description']}")
        if c.get("quote"):
            out.append(f'    "{c["quote"]}"')
        if c.get("rationale"):
            out.append(f"    rationale: {c['rationale']}")
        return "\n".join(out)

    text = "\n\n".join(show(c) for c in rows) or "No claims match."
    _emit(
        {
            "risk": rid,
            "claims": rows,
            "stage": _risk_stage(ds, rid),
        },
        as_json,
        text,
    )


# ---- results commands ------------------------------------------------------------


@app.command()
def show(
    risk: RiskArg,
    counterfactual: CfOpt = DEFAULT_CF,
    seed: SeedOpt = engine.DEFAULT_SEED,
    as_json: JsonOpt = False,
) -> None:
    """Show a risk card in the terminal."""
    ds = data.load()
    rid = _risk_id(risk)
    model = _load_model(ds, rid, as_json)
    _check_cf(model, counterfactual, as_json)
    a = cardmod.analyse(ds, rid, counterfactual, seed=seed)
    text = cardmod.render(a, cardmod.load_card_source(ds, rid))
    plot = dotplot.text_signed if model.is_net else dotplot.text
    text = text.replace(
        "![Quantile dotplot](dotplot.svg)",
        "```\n" + plot(a["summary"]["dotplot_quantiles"]) + "\n```",
    )
    for k, c in a["summary"].get("components", {}).items():
        text = text.replace(
            f"![{c['label']}](dotplot-{k}.svg)",
            f"{c['label']} ({c['role']}):\n```\n" + dotplot.text(c["dotplot_quantiles"]) + "\n```",
        )
    if as_json:
        _emit(a, True, "")
    else:
        typer.echo(text)  # the rendered card carries its own triage banners


@app.command()
def dist(
    risk: RiskArg,
    counterfactual: CfOpt = DEFAULT_CF,
    component: ComponentOpt = None,
    seed: SeedOpt = engine.DEFAULT_SEED,
    as_json: JsonOpt = False,
) -> None:
    """Quantile dotplot and percentiles of a risk's distribution (net cards: the net, D17)."""
    ds = data.load()
    model = _load_model(ds, _risk_id(risk), as_json)
    _check_cf(model, counterfactual, as_json)
    _check_component(model, component, as_json)
    y, s = _summarise(model, counterfactual, seed, component=component)
    signed = model.is_net and component is None
    pct = {
        f"p{int(q * 100):02d}": float(np.quantile(y, q))
        for q in (0.01, 0.05, 0.25, 0.5, 0.75, 0.95, 0.99)
    }
    st = _settings(counterfactual, seed, len(y))
    if signed:
        tails = s["tail_dominated_components"]
        last = (
            f"expected value: {dotplot.fmt_net(s['expected_value'])} · net harm in "
            f"{s['share_net_harm']:.0%} of futures · tail-dominated components (D11): "
            + (", ".join(tails) if tails else "none")
        )
        fv = dotplot.fmt_net
    else:
        last = (
            f"expected value: {fmt(s['expected_value'])} · nothing happens in "
            f"{s['share_zero']:.0%} of futures · top 5% give {s['top5_share_of_ev']:.0%} of the "
            "expected value" + (" (TAIL-DOMINATED, D11)" if s["tail_dominated"] else "")
        )
        fv = fmt
    text = "\n".join(
        [
            f"{_label(model, component)}: DALYs {model.module.WINDOW[0]}–{model.module.WINDOW[1]}",
            _settings_line(st),
            "",
            (dotplot.text_signed if signed else dotplot.text)(s["dotplot_quantiles"]),
            "",
            "  ".join(f"{k}: {fv(v)}" for k, v in pct.items()),
            last,
        ]
    )
    _emit(
        {
            "risk": model.risk,
            "component": component,
            "settings": st,
            "summary": s,
            "percentiles": pct,
            "stage": _risk_stage(ds, model.risk),
        },
        as_json,
        text,
    )


@app.command()
def cruxes(
    risk: RiskArg,
    counterfactual: CfOpt = DEFAULT_CF,
    component: ComponentOpt = None,
    seed: SeedOpt = engine.DEFAULT_SEED,
    as_json: JsonOpt = False,
) -> None:
    """Sensitivity analysis: which parameters drive the estimate (one at a time, 5th → 95th).

    Swings are ratios, except for the net of a net card (D17): there they are absolute
    changes in DALYs, since the net can change sign.
    """
    ds = data.load()
    model = _load_model(ds, _risk_id(risk), as_json)
    _check_cf(model, counterfactual, as_json)
    _check_component(model, component, as_json)
    _, s = _summarise(model, counterfactual, seed, component=component)
    rows = engine.cruxes(model, counterfactual, seed=seed, component=component)
    conf = engine.confidence(s, rows)
    st = _settings(counterfactual, seed, 20_000)
    lines = [
        _label(model, component),
        _settings_line(st),
        "",
        f"{'parameter':26s} {'swing':>8s}  {'EV low':>12s} {'EV high':>12s}  basis",
    ]
    for r in rows:
        sw = fmt(r["swing"]) if r["swing_kind"] == "absolute" else f"×{r['swing']:.2f}"
        lines.append(
            f"{r['param']:26s} {sw:>8s}  {fmt(r['ev_low']):>12s} {fmt(r['ev_high']):>12s}  "
            f"{r['basis']}"
        )
    if model.is_net and component is None:
        lines += ["", "EV in DALYs lost (negative = net benefit); swing = |EV high − EV low|."]
    lines += [
        "",
        f"confidence (D12): {conf['level']} · measured share of swing "
        f"{conf['swing_share_measured']:.0%} · expert/speculation share "
        f"{conf['swing_share_expert_or_speculation']:.0%}",
    ]
    _emit(
        {
            "risk": model.risk,
            "component": component,
            "settings": st,
            "cruxes": rows,
            "confidence": conf,
            "stage": _risk_stage(ds, model.risk),
        },
        as_json,
        "\n".join(lines),
    )


@app.command()
def whatif(
    risk: RiskArg,
    set_: Annotated[
        list[str],
        typer.Option(
            "--set",
            help="PARAM=VALUE; repeatable. Categorical parameters take a variant name or index.",
        ),
    ],
    counterfactual: CfOpt = DEFAULT_CF,
    component: ComponentOpt = None,
    seed: SeedOpt = engine.DEFAULT_SEED,
    as_json: JsonOpt = False,
) -> None:
    """Rerun a model with your own parameter values."""
    ds = data.load()
    model = _load_model(ds, _risk_id(risk), as_json)
    _check_cf(model, counterfactual, as_json)
    _check_component(model, component, as_json)
    params = {p.name: p for p in model.params}
    fixed: dict = {}
    for item in set_:
        if "=" not in item:
            _fail(f"--set expects PARAM=VALUE, got {item}", as_json)
        k, v = item.split("=", 1)
        if k not in params:
            _fail(f"unknown parameter {k}; known: {', '.join(params)}", as_json)
        p = params[k]
        if p.categorical:
            idx = p.categories.index(v) if v in p.categories else int(v) if v.isdigit() else None
            if idx is None or not 0 <= idx < len(p.categories):
                _fail(f"{k} takes one of: {p.categories}", as_json)
            fixed[k] = idx
        else:
            fixed[k] = float(v)
    new, n = _summarise(model, counterfactual, seed, fixed, component)
    _, b = _summarise(model, counterfactual, seed, None, component)
    signed = model.is_net and component is None
    fv = dotplot.fmt_net if signed else fmt
    st = _settings(
        counterfactual, seed, len(new), {k: set_[i].split("=", 1)[1] for i, k in enumerate(fixed)}
    )
    text = "\n".join(
        [
            _label(model, component),
            _settings_line(st),
            "",
            f"{'':16s} {'default':>14s} {'yours':>14s}",
            *[
                f"{lab:16s} {fv(b[k]):>14s} {fv(n[k]):>14s}"
                for lab, k in (
                    ("expected value", "expected_value"),
                    ("median", "median"),
                    ("5th percentile", "p05"),
                    ("95th percentile", "p95"),
                )
            ],
            "",
            (
                f"expected value moves {dotplot.fmt_net(n['expected_value'] - b['expected_value'])}"
                if signed
                else f"expected value ×{n['expected_value'] / b['expected_value']:.2g}"
            )
            if b["expected_value"]
            else "",
        ]
    )
    _emit(
        {
            "risk": model.risk,
            "component": component,
            "settings": st,
            "default": b,
            "yours": n,
            "stage": _risk_stage(ds, model.risk),
        },
        as_json,
        text,
    )


@app.command()
def compare(
    a: Annotated[str, typer.Argument(help="risk/<id>")],
    b: Annotated[str, typer.Argument(help="risk/<id> or baseline/<id>")],
    counterfactual: CfOpt = DEFAULT_CF,
    component: ComponentOpt = None,
    seed: SeedOpt = engine.DEFAULT_SEED,
    as_json: JsonOpt = False,
) -> None:
    """Compare a risk with another risk or a baseline.

    For a net card (D17) the first row is the net in DALYs lost (negative = net benefit),
    and the ratio compares sizes (|net|), or use --component for one component.
    """
    ds = data.load()
    ma = _load_model(ds, _risk_id(a), as_json)
    _check_cf(ma, counterfactual, as_json)
    _check_component(ma, component, as_json)
    ya, sa = _summarise(ma, counterfactual, seed, component=component)
    years = ma.module.WINDOW[1] - ma.module.WINDOW[0] + 1
    rows = [
        {
            "id": a,
            "label": _label(ma, component),
            "geography": getattr(ma.module, "GEOGRAPHY", "global"),
            **{k: sa[k] for k in ("expected_value", "median", "p05", "p95")},
        }
    ]
    stages = [_risk_stage(ds, _risk_id(a))]
    if b.startswith("baseline/"):
        bid = b.removeprefix("baseline/")
        if bid not in ds.baselines:
            _fail(
                f"unknown baseline {bid}; known: {', '.join(ds.baselines) or 'none'}",
                as_json,
            )
        bl = ds.baselines[bid]
        v = bl["dalys_per_year"] * years
        rows.append(
            {
                "id": b,
                "label": bl["label"],
                "geography": bl["geography"],
                "expected_value": v,
                "median": v,
                "p05": None,
                "p95": None,
                "source": bl["source"],
            }
        )
    else:
        mb = _load_model(ds, _risk_id(b), as_json)
        _check_cf(mb, counterfactual, as_json)
        _, sb = _summarise(mb, counterfactual, seed)
        rows.append(
            {
                "id": b,
                "label": mb.module.TITLE,
                "geography": getattr(mb.module, "GEOGRAPHY", "global"),
                **{k: sb[k] for k in ("expected_value", "median", "p05", "p95")},
            }
        )
        stages.append(_risk_stage(ds, _risk_id(b)))
    ratio = (
        abs(rows[0]["expected_value"]) / abs(rows[1]["expected_value"])
        if rows[1]["expected_value"]
        else None
    )
    st = _settings(counterfactual, seed, len(ya))
    lines = [
        f"DALYs {ma.module.WINDOW[0]}–{ma.module.WINDOW[1]} · {_settings_line(st)}",
        "",
        f"{'':44s} {'EV':>8s} {'median':>8s} {'90% interval':>16s}  geography",
    ]
    for r in rows:
        iv = f"{fmt(r['p05'])} – {fmt(r['p95'])}" if r["p05"] is not None else "(point value)"
        lines.append(
            f"{r['label'][:44]:44s} {fmt(r['expected_value']):>8s} {fmt(r['median']):>8s} "
            f"{iv:>16s}  {r['geography']}"
        )
    if ratio:
        lines += [
            "",
            f"{rows[0]['label']} is {fmt_ratio(ratio)}"
            + ("" if ratio >= 1 else " of")
            + f" {rows[1]['label']} (expected values)",
        ]
    if rows[0]["geography"] != rows[1]["geography"]:
        lines.append("note: the two rows cover different geographies.")
    stage = "triage" if "triage" in stages else "full"
    _emit(
        {"rows": rows, "ratio": ratio, "settings": st, "stage": stage},
        as_json,
        "\n".join(lines),
    )


@app.command()
def flip(
    a: RiskArg,
    b: RiskArg,
    counterfactual: CfOpt = DEFAULT_CF,
    seed: SeedOpt = engine.DEFAULT_SEED,
    as_json: JsonOpt = False,
) -> None:
    """What must change for the ranking of two risks to flip (one parameter at a time)."""
    ds = data.load()
    for r in (a, b):
        _check_cf(_load_model(ds, _risk_id(r), as_json), counterfactual, as_json)
    f = cardmod.flip(ds, _risk_id(a), _risk_id(b), counterfactual, seed=seed)
    st = _settings(counterfactual, seed, 20_000)
    lines = [
        _settings_line(st),
        "",
        f"{f['higher']} is {fmt_ratio(f['ratio'])} larger than {f['lower']} in expected value.",
    ]
    if f["single_parameter_flips"]:
        lines.append("Any one of these, at its 5th/95th-percentile value, flips the order:")
        lines += [
            f"  {x['risk']}: {x['param']} → "
            f"{fmt(x['to']) if isinstance(x['to'], float) else x['to']}  ({x['description']})"
            for x in f["single_parameter_flips"]
        ]
    else:
        lines.append(
            "No single parameter at its 5th or 95th percentile flips the order; "
            "try `whatif` with several at once."
        )
    stages = {_risk_stage(ds, _risk_id(r)) for r in (a, b)}
    _emit(
        {**f, "settings": st, "stage": "triage" if "triage" in stages else "full"},
        as_json,
        "\n".join(lines),
    )


@app.command()
def stress(
    risk: Annotated[str, typer.Argument(help="risk/<id>, or 'all' for every card")],
    counterfactual: CfOpt = DEFAULT_CF,
    seed: SeedOpt = engine.DEFAULT_SEED,
    as_json: JsonOpt = False,
) -> None:
    """Does the verdict survive the card's own speculation? Pins speculative inputs at the
    ends of their ranges and reapplies the D18 verdict rule (docs/checking.md, section III)."""
    ds = data.load()
    risks = checkmod.risks(ds) if risk == "all" else [_risk_id(risk)]
    for r in risks:
        _check_cf(_load_model(ds, r, as_json), counterfactual, as_json)
    results = [stressmod.stress_test(ds, r, counterfactual, seed=seed) for r in risks]
    for res in results:
        res["changed"] = stressmod.changed(res)
    st = _settings(counterfactual, seed, engine.DEFAULT_DRAWS)

    def v(run):
        return run["verdict"] if run else "—"

    lines = [
        _settings_line(st),
        "",
        f"{'card':30s} {'published':16s} {'decider low':16s} {'decider high':16s} "
        f"{'all spec. down':16s} {'all spec. up':16s}",
    ]
    for res in results:
        d, s = res["deciding"] or {}, res["speculation"]
        lines.append(
            f"{res['risk']:30s} {v(res['published']):16s} {v(d.get('low')):16s} "
            f"{v(d.get('high')):16s} {v(s['down']):16s} {v(s['up']):16s}"
        )
    n_changed = sum(any(r["changed"].values()) for r in results)
    lines += [
        "",
        f"Verdict changes in at least one pinned run: {n_changed} of {len(results)} card(s).",
        "Decider = the top crux (`cruxes`). 'All spec.' fixes every speculative input at the "
        "end of its range that lowers (down) or raises (up) the expected value.",
    ]
    stages = {r["stage"] for r in results}
    _emit(
        {
            "settings": st,
            "results": results,
            "stage": "triage" if "triage" in stages else "full",
        },
        as_json,
        "\n".join(lines),
    )


@app.command()
def breakdown(
    risk: RiskArg,
    by: Annotated[str, typer.Option(help="Only access-mode for now.")] = "access-mode",
    counterfactual: CfOpt = DEFAULT_CF,
    seed: SeedOpt = engine.DEFAULT_SEED,
    as_json: JsonOpt = False,
) -> None:
    """Break a risk down by access mode."""
    if by != "access-mode":
        _fail("only --by access-mode is supported", as_json)
    ds = data.load()
    model = _load_model(ds, _risk_id(risk), as_json)
    _check_cf(model, counterfactual, as_json)
    bd = engine.breakdown(model, counterfactual, seed=seed)
    st = _settings(counterfactual, seed, engine.DEFAULT_DRAWS)
    if bd is None:
        msg = getattr(model.module, "BREAKDOWN_NOT_MODELLED", "not modelled")
        _emit(
            {
                "risk": model.risk,
                "breakdown": None,
                "reason": msg,
                "settings": st,
                "stage": _risk_stage(ds, model.risk),
            },
            as_json,
            f"Breakdown not modelled yet: {msg}",
        )
        return
    lines = [_settings_line(st), ""] + [
        f"{r['label']:44s} {r['share_of_ev']:>5.0%}   "
        f"(90% range {r['share_p05']:.0%} – {r['share_p95']:.0%})"
        for r in bd["rows"]
    ]
    _emit(
        {"risk": model.risk, "breakdown": bd, "settings": st},
        as_json,
        "\n".join(lines),
    )


@app.command()
def model(risk: RiskArg, as_json: JsonOpt = False) -> None:
    """Print a risk's model and its declared parameters."""
    ds = data.load()
    m = _load_model(ds, _risk_id(risk), as_json)
    x = m.draw(20_000)
    rows = cardmod.param_table(m, x)
    lines = [
        f"{m.path.relative_to(ds.root)}",
        "",
        (m.module.__doc__ or "").strip(),
        "",
        "Parameters (value = 90% interval as simulated):",
    ]
    for r in rows:
        lines += [
            f"  {r['param']}: {r['description']}",
            f"      value {r['value']} · basis {r['basis']} · claims {', '.join(r['claims'])}",
            f"      fit: {r['fit']}",
        ]
    lines += ["", "Counterfactuals: " + ", ".join(m.counterfactuals)]
    for cf, why in getattr(m.module, "NOT_MODELLED", {}).items():
        lines.append(f"  not modelled: {cf}: {why}")
    _emit(
        {
            "risk": m.risk,
            "path": str(m.path.relative_to(ds.root)),
            "doc": m.module.__doc__,
            "parameters": rows,
            "counterfactuals": m.counterfactuals,
            "not_modelled": getattr(m.module, "NOT_MODELLED", {}),
        },
        as_json,
        "\n".join(lines),
    )


# ---- prose-backed commands -------------------------------------------------------


def _all_card_sources(ds) -> list[cardmod.CardSource]:
    ids = sorted(p.stem for p in (ds.root / "cards").glob("*.md"))
    return [cardmod.load_card_source(ds, i) for i in ids]


def _ref_lines(refs: list[dict]) -> list[str]:
    out = []
    for r in refs:
        loc = ", ".join(f"{k} {v}" for k, v in (r.get("locator") or {}).items())
        out.append(f"      {r['source']} ({loc}) [{r['claim']}]")
        if r.get("quote"):
            out.append(f'        "{r["quote"]}"')
    return out


@app.command()
def work(
    risk: Annotated[str | None, typer.Argument(help="risk/<id>")] = None,
    kind: Annotated[
        str | None, typer.Option(help="List every risk this kind of work targets.")
    ] = None,
    refs: Annotated[bool, typer.Option("--refs", help="Include sources.")] = False,
    as_json: JsonOpt = False,
) -> None:
    """Kinds of work that target a risk, with sources (descriptive only; no ratings)."""
    ds = data.load()
    if kind:
        hits = []
        for cs in _all_card_sources(ds):
            for w in cs.meta.get("kinds_of_work", []):
                if w["slug"] == kind:
                    hits.append(
                        {
                            "risk": cs.meta["id"],
                            "name": w["name"],
                            "refs": cardmod.refs_for_tag(ds, cs.meta["id"], f"work/{kind}"),
                        }
                    )
        lines = [f"risk/{h['risk']}: {h['name']}" for h in hits] or [f"No card lists {kind}."]
        _emit(
            {"kind": kind, "risks": hits},
            as_json,
            "\n".join(lines),
        )
        return
    if not risk:
        _fail("give a risk, or --kind", as_json)
    rid = _risk_id(risk)
    cs = cardmod.load_card_source(ds, rid)
    rows = [
        {**w, "refs": cardmod.refs_for_tag(ds, rid, f"work/{w['slug']}")}
        for w in cs.meta.get("kinds_of_work", [])
    ]
    lines = ["Descriptive only: no tractability ratings (out of scope, VISION.md).", ""]
    for w in rows:
        lines.append(f"{w['slug']}: {w['name']}  [close to ML: {w['close_to_ml']}; {w['where']}]")
        if refs:
            lines += _ref_lines(w["refs"]) or ["      (no source linked yet)"]
    _emit({"risk": rid, "kinds_of_work": rows}, as_json, "\n".join(lines))


@app.command()
def refs(
    risk: RiskArg,
    work_: Annotated[str, typer.Option("--work", help="Kind-of-work slug.")],
    as_json: JsonOpt = False,
) -> None:
    """Sources behind one kind of work for a risk."""
    ds = data.load()
    rid = _risk_id(risk)
    rows = cardmod.refs_for_tag(ds, rid, f"work/{work_}")
    text = "\n".join(_ref_lines(rows)).strip() or f"No source linked to {work_} for {rid} yet."
    _emit(
        {"risk": rid, "work": work_, "refs": rows},
        as_json,
        text,
    )


@app.command(name="not-captured")
def not_captured(
    risk: RiskArg,
    refs: Annotated[bool, typer.Option("--refs", help="Include sources.")] = False,
    as_json: JsonOpt = False,
) -> None:
    """Harms a risk's DALY number leaves out, with sources."""
    ds = data.load()
    rid = _risk_id(risk)
    cs = cardmod.load_card_source(ds, rid)
    rows = [
        {**nc, "refs": cardmod.refs_for_tag(ds, rid, f"not-captured/{nc['slug']}")}
        for nc in cs.meta.get("not_captured", [])
    ]
    lines = []
    for nc in rows:
        lines.append(f"{nc['slug']}: {nc['text']}")
        if refs:
            lines += _ref_lines(nc["refs"]) or ["      (no source linked)"]
    _emit({"risk": rid, "not_captured": rows}, as_json, "\n".join(lines))


def _wrap(text: str, indent: int = 4) -> list[str]:
    import textwrap

    return textwrap.wrap(
        text, width=96, initial_indent=" " * indent, subsequent_indent=" " * indent
    )


def _entry_text(e: dict) -> list[str]:
    """An entry's text in the database: its description, or where to look when it has none."""
    page = f", p. {e['page']}" if e["page"] else ""
    if e["description"] not in ("", "-"):
        quoted = e["description"][:1] in "\"“'‘"
        label = (
            f"  Description, quoted from the framework{page}:"
            if quoted
            else f"  Description in the database (not in quotation marks: may be a paraphrase){page}:"
        )
        lines = [label, *_wrap(e["description"])]
    else:
        lines = [f"  Description: none in the database; see the framework{page}"]
    for i, a in enumerate(e["additional"], 1):
        p = f", p. {a['page']}" if a["page"] else ""
        lines += [f"  Additional evidence {i}{p}:", *_wrap(a["text"])]
    return lines


@app.command()
def index(
    ref: Annotated[
        str, typer.Argument(help="risk/<id> for a card's entries, or entry/<key> for one entry")
    ],
    text: Annotated[
        bool, typer.Option("--text", help="With risk/<id>: each entry's text from the database.")
    ] = False,
    as_json: JsonOpt = False,
) -> None:
    """Entries of the MIT AI Risk Repository that map to a risk (D3), or one entry in full:
    its text in the source framework, its page, and the framework's reference."""
    ds = data.load()
    if ref.startswith("entry/"):
        key = ref.removeprefix("entry/")
        try:
            e = mit_index.entry(ds.root, key)
        except KeyError:
            _fail(f"no entry {key} in the mapping (keys look like 24.11.03)", as_json)
        how = "by its subdomain's default" if e["basis"] == "subdomain default" else "one by one"
        lines = [
            f"{e['key']}  {e['name']}",
            f"  Framework: {mit_index.reference_line(e['reference'])}",
            f"  Subdomain: {e['subdomain'] or 'none'} {e['subdomain_name']}",
            f"  Mapped {how} to: {', '.join(e['to'])}" + (f" ({e['why']})" if e["why"] else ""),
            "",
            *_entry_text(e),
            "",
            f"Source: {e['source']}",
        ]
        _emit(e, as_json, "\n".join(lines))
        return
    rid = _risk_id(ref)
    try:
        cardmod.load_card_source(ds, rid)
    except FileNotFoundError as e:
        _fail(str(e), as_json)
    ix = mit_index.card_index(ds.root, rid)
    all_texts = mit_index.texts(ds.root) if text else {}
    if text:
        ix["list"] = [{**e, **all_texts[e["key"]]} for e in ix["list"]]
    lines = [mit_index.summary_line(ix).replace("**", ""), ""]
    for e in ix["list"]:
        how = "by subdomain" if e["basis"] == "subdomain default" else "one by one"
        lines.append(f"{e['key']:<10} {e['subdomain'] or 'none':<5} {e['framework']}: {e['name']}")
        lines.append(f"{'':<16} mapped {how}" + (f": {e['why']}" if e["why"] else ""))
        if text:
            lines += [*_entry_text(e), ""]
    lines += ["", f"Mapping: {ix['mapping']} (source {ix['source']})."]
    lines.append(
        "One entry in full: aiwelfare index entry/<key>."
        if not text
        else f"Source: {mit_index.attribution(ds.root)}"
    )
    _emit({"risk": rid, **ix}, as_json, "\n".join(lines))


@app.command(name="literature")
def literature_cmd(ref: RiskArg, as_json: JsonOpt = False) -> None:
    """Complementary perspectives in previous literature for a card (D18, amended 2026-12-14):
    the Lancet Commission, the MIT AI Risk Repository and Saeri et al.'s severity ratings."""
    ds = data.load()
    rid = _risk_id(ref)
    try:
        cardmod.load_card_source(ds, rid)
    except FileNotFoundError as e:
        _fail(str(e), as_json)
    lit = literature.for_card(ds, rid)
    lan, sae, fig = lit["lancet"], lit["saeri"], lit["lancet"]["figure"]
    lines = [
        "Lancet Commission on 21st-century threats to health (amenable DALYs, "
        f"{fig['window'][0]}-{fig['window'][1]}; juxtaposed, not compared)",
        *(
            f"  {t['label']} ({t['claim']}): {lancet.fmt_theirs(t['full']['dalys'])}; 2027-2031: "
            + (
                f"{fmt(t['five_year']['dalys'])} (median forecaster "
                f"{fmt(t['five_year']['median_forecaster'])})"
                if t["five_year"]["status"] == "computed"
                else f"* requested from IHME, {lan['requested_on']}"
            )
            for t in lan["threats"]
        ),
        *([] if lan["threats"] else ["  None of its threats corresponds to this card."]),
        f"  Pairings and scope: {lan['mapping']}; all threats: aiwelfare lancet",
        "",
        f"MIT AI Risk Repository: aiwelfare index risk/{rid}",
        "",
        "Saeri et al. (2026): the panel's mean probability of each severity level, %",
        f"  Not comparable with DALYs: {', '.join(sae['caveat_claims'])}.",
    ]
    for sub in sae["subdomains"]:
        lines.append(f"  {sub['id']} {sub['name']}")
        for k, label in literature.SAERI_SCENARIOS.items():
            row = sub["scenarios"][k]
            vals = "  ".join(
                f"{x} {literature.pct(row[x]['mid'])}" for x in literature.SAERI_LEVELS
            )
            first, last = row["negligible"]["claim"], row["catastrophic"]["claim"]
            lines.append(f"    {label:<22} {vals}  ({first}..{last.rsplit('-', 1)[1]})")
    if not sae["subdomains"]:
        lines.append("  No MIT subdomain of this card was rated.")
    if sae["not_rated"]:
        lines.append(f"  Not rated in the study: {', '.join(sae['not_rated'])}.")
    lines += ["", "Descriptions: the Related work tab, " + literature.SITE_URL]
    _emit({"risk": rid, **lit}, as_json, "\n".join(lines))


@app.command(name="lancet")
def lancet_cmd(
    threat: Annotated[
        str | None,
        typer.Option(
            help="malicious-use-of-ai | nuclear-conflict: how its figure is put on 2027-2031."
        ),
    ] = None,
    as_json: JsonOpt = False,
) -> None:
    """The Lancet Commission's threats beside the cards and baselines (related_work/
    lancet-commission/threats.yaml), with its figures for 2025-2100 and, where its method allows,
    for 2027-2031 (docs/reference/lancet-commission-ai.md)."""
    ds = data.load()
    if threat is None:
        t = lancet.table(ds)
        w0, w1 = t["window"]
        lines = [
            "The Lancet Commission's threats, amenable DALYs (plausible worst minus plausible best), "
            f"beside this repo's estimates for {w0}-{w1}. Juxtaposed, not compared.",
            "",
        ]
        for r in t["rows"]:
            f, fy = r["full"], r["five_year"]
            ft = lancet.fmt_theirs
            five = (
                f"{fmt(fy['dalys'])} (median forecaster {fmt(fy['median_forecaster'])}), "
                "computed with the Commission's method"
                if fy["status"] == "computed"
                else f"* not published; requested from IHME, {t['requested_on']}"
            )
            lines += [
                f"{r['label']}  ({r['claim']})",
                f"  Theirs, {f['window'][0]}-{f['window'][1]}: {ft(f['dalys'])} "
                f"({ft(f['low'])} to {ft(f['high'])})",
                f"  Theirs, {w0}-{w1}: {five}",
                *(f"  Ours: {lancet.ours_name(o)}: {lancet.ours_value(o)}" for o in r["ours"]),
                f"  Scope: {' '.join(r['scope'].split())}",
                "",
            ]
        ft = lancet.fmt_theirs
        big = ", ".join(f"{x['label'].lower()} ({ft(x['dalys'])})" for x in t["largest"])
        lines += [
            "Left out (no counterpart here): "
            + "; ".join(f"{x['label']} ({ft(x['dalys'])}): {x['reason']}" for x in t["left_out"])
            + ".",
            f"The Commission's three largest threats are {big}"
            + ("; none has a counterpart here." if t["largest_left_out"] else "."),
            f"Mapping and reasons: {t['mapping']}. One row in detail: aiwelfare lancet --threat <id>.",
            "",
            "Check: our baselines beside the Commission's reference-scenario burden attributable to "
            "the same risk factors (its Figure 9, read from the drawing; DALYs per year):",
            *(
                f"  {r['label']}: theirs {fmt(r['theirs_per_year'])} (average "
                f"{r['theirs_window'][0]}-{r['theirs_window'][1]}, {r['claim']}), ours "
                f"{fmt(r['ours_per_year'])} (GBD {r['ours_year']}); theirs / ours {r['ratio']:.2f}"
                for r in t["reference_check"]["rows"]
            ),
            "  Below 1: the Commission forecasts a falling burden; above 1, a rising one "
            f"({t['reference_check']['trends_claim']}).",
        ]
        _emit(t, as_json, "\n".join(lines))
        return
    if threat not in lancet.HAZARD:
        _fail(f"--threat must be one of {', '.join(lancet.HAZARD)}", as_json)
    w = lancet.window(ds, threat)
    w0, w1 = w["window"]
    lines = []
    for r in w["rows"]:
        b, x = r["by_2100"], r["window"]
        head = b.get("headline")
        lines += [
            r["label"],
            f"  By 2100:    catastrophe {b['catastrophe']:.1%}, extinction {b['extinction']:.1%}"
            + (
                f"; {head['value']:g} {head['units']}, {head['window'][0]}-{head['window'][1]}"
                f" ({head['claim']})"
                if head
                else ""
            )
            + f"  ({', '.join(b['claims'])})",
            f"  {w0}-{w1}:  catastrophe {x['catastrophe']:.2%}, extinction {x['extinction']:.3%}; "
            f"expected deaths {fmt(x['deaths'])}, DALYs {fmt(x['dalys'])}",
            "",
        ]
    py = w["per_year"]
    lines += [
        "Population and mean remaining reference life expectancy, by year:",
        *(
            f"  {y}  {v['population'] / 1e9:.2f} billion  {v['mean_remaining_life_expectancy']:.1f}"
            " years"
            for y, v in py.items()
        ),
        "",
        f"Method claims: {', '.join(w['claims']['method'])}; life table "
        f"{w['claims']['life_table'][0]}..{w['claims']['life_table'][-1].rsplit('-', 1)[1]}; "
        f"population {w['claims']['population'][0]}..{w['claims']['population'][-1].rsplit('-', 1)[1]}.",
        f"Left out: {w['left_out']}.",
        f"Pessimistic row: {w['pessimistic_row']}.",
    ]
    tc = lancet.timing_check(ds, threat)
    w["timing_check"] = tc
    lines += [
        "",
        f"Timing check: the Commission spreads each probability by 2100 evenly over the century. "
        f"The same tournament also asked for 2030 and 2050; each group's own answers give for "
        f"{w0}-{w1}:",
    ]
    for g in tc["groups"]:
        for kind in ("catastrophe", "extinction"):
            x = g[kind]
            lines.append(
                f"  {g['label']}, {kind}: even spreading {x['window_even']:.3%}, own timing "
                f"{x['window_own']:.3%} (x{x['ratio']:.2f})  ({', '.join(x['claims'])})"
            )
    lines += [
        f"  With these ratios, the Commission's {w0}-{w1} DALYs would be:",
        *(
            f"    {a['key']}: {fmt(a['dalys'])} -> {fmt(a['low'])} to {fmt(a['high'])}"
            for a in tc["adjusted"]
        ),
        "  (each group's 2030 and 2050 answers read as a constant yearly risk within 2023-2030 "
        "and 2031-2050; a range, since the Commission pools the groups)",
    ]
    _emit(w, as_json, "\n".join(lines))


@app.command()
def log(risk: RiskArg, as_json: JsonOpt = False) -> None:
    """Change history of a risk, with reasons (from commit messages)."""
    ds = data.load()
    rid = _risk_id(risk)
    m = _load_model(ds, rid, as_json)
    cs = cardmod.load_card_source(ds, rid)
    rows = cardmod.changelog(ds, cardmod.input_paths(ds, m, cs, rid), limit=200)
    lines = [
        f"{r['date']}  {r['commit']}  {r['change']}" + (f"\n    {r['why']}" if r["why"] else "")
        for r in rows
    ]
    _emit({"risk": rid, "log": rows}, as_json, "\n".join(lines) or "No history yet.")


# ---- build and rerun ---------------------------------------------------------------


@build_app.command("card")
def build_card(
    risk: RiskArg,
    counterfactual: CfOpt = DEFAULT_CF,
    seed: SeedOpt = engine.DEFAULT_SEED,
    as_json: JsonOpt = False,
) -> None:
    """Generate a card in results/<risk>/."""
    ds = data.load()
    rid = _risk_id(risk)
    _check_cf(_load_model(ds, rid, as_json), counterfactual, as_json)
    out, _ = cardmod.build(ds, rid, counterfactual, seed=seed)
    rel = out.relative_to(ds.root)
    _emit(
        {
            "risk": rid,
            "output": str(rel),
            "files": ["card.md", "dotplot.svg", "card.json"],
        },
        as_json,
        f"Wrote {rel}/card.md, dotplot.svg, card.json",
    )


@build_app.command("site")
def build_site(
    out: Annotated[
        str | None, typer.Option(help="Output folder (default: site/ in the repository).")
    ] = None,
    allow_regional: Annotated[
        bool,
        typer.Option(
            "--allow-regional",
            help="Development only: also show non-global cards. Needs --out outside site/.",
        ),
    ] = False,
    as_json: JsonOpt = False,
) -> None:
    """Generate the static website in site/: every global card in results/ (D8, D18)."""
    from pathlib import Path

    from . import site

    root = data.repo_root()
    try:
        res = site.build(root, Path(out).resolve() if out else None, allow_regional)
    except (ValueError, FileExistsError) as e:
        _fail(str(e), as_json)
    s = res["site"]
    lines = [
        f"Wrote {s['output']}: {len(s['cards'])} card(s) on the canonical chart"
        + (f" ({', '.join(s['cards'])})" if s["cards"] else ""),
        *[f"  not shown: {e['risk']}: {e['reason']}" for e in s["excluded"]],
        f"Open {s['output']}/index.html to read the chart and cards; for the sliders, serve it: "
        "python -m http.server --directory " + s["output"],
    ]
    _emit(res, as_json, "\n".join(lines))


@app.command()
def rerun(risk: RiskArg, as_json: JsonOpt = False) -> None:
    """Reproduce every number on a card. Real risks run through `datalad run` (D1)."""
    ds = data.load()
    rid = _risk_id(risk)
    m = _load_model(ds, rid, as_json)
    cs = cardmod.load_card_source(ds, rid)
    if not shutil.which("datalad"):
        _fail("datalad is not installed", as_json)
    # Inputs: the risk's model, prose and claims, the engine, and the baselines cards compare against.
    inputs = [*cardmod.input_paths(ds, m, cs, rid), "src/aiwelfare", "baselines"]
    outdir = f"results/{rid}"
    cmd = [
        "datalad",
        "run",
        "--explicit",  # save only the declared outputs; unrelated work in progress is left alone
        "-m",
        f"Rebuild card {rid}",
        *[a for p in inputs for a in ("--input", p)],
        "--output",
        outdir,
        f"uv run aiwelfare build card {rid}",  # uv: the recorded command works on any clone
    ]
    proc = subprocess.run(cmd, cwd=ds.root, capture_output=True, text=True)
    ok = proc.returncode == 0
    _emit(
        {
            "risk": rid,
            "command": cmd,
            "ok": ok,
            "stdout": proc.stdout[-2000:],
            "stderr": proc.stderr[-2000:],
        },
        as_json,
        (proc.stdout + proc.stderr).strip() or ("done" if ok else "failed"),
    )
    raise typer.Exit(0 if ok else 1)


def main() -> None:  # pragma: no cover
    sys.exit(app())


if __name__ == "__main__":  # pragma: no cover
    main()
