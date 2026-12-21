"""The Lancet Commission's AI figure on this repo's window, with the Commission's own method.

The Commission (appendix section 3.11) turns forecasters' probabilities of an AI catastrophe (at
least 10% of humanity dies) and of AI-caused extinction by 2100 into DALYs, 2026-2100. This module
applies the same equations to the cards' window, 2027-2031, so that the Commission's figure can be
read beside the cards. It does not check any card, and nothing here is added to a card.

For each forecaster (the pessimistic one behind the headline figure, and the median one), with
P_cat and P_ext the probabilities by 2100 and n = 75 years (claims 013/014, 011/010, 022):

    p_ext = 1 - (1 - P_ext)^(1/n)                  yearly chance of extinction    (their eq. 117)
    p_cat = 1 - (1 - P_cat)^(1/n)                  yearly chance of a catastrophe (their eq. 118)
    p_nc  = p_cat - p_ext                          ... that is not an extinction

    For each year y of the window, k = y - 2026 years after the process starts (claim 015):
    alive_k   = (1 - p_ext)^k                      not extinct before y            (eq. 120)
    pop_y     = population(y) * (1 - s * p_nc)^k   expected population after past catastrophes,
                                                   s = 10% killed by each (claim 023)
    deaths_y  = alive_k * [p_ext + (1 - p_ext) * p_nc * s] * pop_y      (eq. 119, 121, 123-124)
    DALYs_y   = deaths_y * L_y                                                  (eq. 125-126)
    L_y       = mean remaining reference life expectancy of the population of year y: deaths fall
                evenly across ages (claim 024) and each costs the reference life table's remaining
                life expectancy (claim 025; GBD 2023 table, claims demography-101..124), weighted by
                the UN's population by age (claims demography-201..305)

Two of the Commission's terms are left out: the ordinary illness and death that the reference
scenario counts, and that no longer happen among people killed by an earlier catastrophe or
extinction. They make the total smaller, but within five years they are small: each person killed
would have had at most four more years of ordinary illness and death inside the window, against
about 54 years of reference life expectancy counted as lost for their death.

The pessimistic row applies the formula to the probabilities the Commission says its figure
corresponds to (claims 013-014). The Commission itself took the median plus three median absolute
deviations of the burden computed for each forecaster (claim 018), which needs the individual
answers; the two are close but not the same.

`aiwelfare lancet` gives the same numbers (D10).
"""

from __future__ import annotations

import json

import yaml

FIGURE = "lancet-commission-ai-001"  # 10.4 billion amenable DALYs, 2025-2100
YEARS = "lancet-commission-ai-022"  # 75
START = "lancet-commission-ai-015"  # the process starts in 2026 (its time window)
CATASTROPHE_SHARE = "lancet-commission-ai-023"  # 10%
METHOD = ["lancet-commission-ai-015", "lancet-commission-ai-024", "lancet-commission-ai-025"]
# The two threats the Commission models as a constant yearly risk from forecasters' probabilities
# (appendix sections 3.11-3.12): only for these can its figure be cut to the cards' window.
HAZARD = {
    "malicious-use-of-ai": [
        {
            "key": "pessimistic",
            "label": "Pessimistic forecaster (median + 3 MAD), behind the headline figure",
            "catastrophe": "lancet-commission-ai-014",
            "extinction": "lancet-commission-ai-013",
            "headline": FIGURE,
        },
        {
            "key": "median",
            "label": "Median forecaster (all 117 answers pooled)",
            "catastrophe": "lancet-commission-ai-011",
            "extinction": "lancet-commission-ai-010",
            "headline": None,
        },
    ],
    "nuclear-conflict": [
        {
            "key": "pessimistic",
            "label": "Pessimistic forecaster (95th percentile), behind the headline figure",
            "catastrophe": "lancet-commission-ai-046",
            "extinction": "lancet-commission-ai-045",
            "headline": "lancet-commission-ai-037",
        },
        {
            "key": "median",
            "label": "Median forecaster (all 102 answers pooled)",
            "catastrophe": "lancet-commission-ai-044",
            "extinction": "lancet-commission-ai-043",
            "headline": None,
        },
    ],
}
FORECASTERS = HAZARD["malicious-use-of-ai"]
WINDOW = (2027, 2031)  # the cards' window (every model's WINDOW)
LIFE_TABLE = "reference_life_expectancy"
POPULATION = "world_population_by_age"
GROUP_SPAN = 5  # the UN's age groups; the open group 100+ is read as 100-110, the table's end


def _value(c: dict) -> float:
    v = c["value"]
    if "point" in v:
        return v["point"]
    if "quantiles" in v:
        return v["quantiles"]["0.5"]
    return v["interval"]["mid"]


def _tag(c: dict, prefix: str) -> str:
    return next(t.split("/", 1)[1] for t in c.get("tags", []) if t.startswith(prefix + "/"))


def life_table(ds) -> tuple[list[int], list[float], list[str]]:
    rows = sorted(
        (int(_tag(c, "age")), _value(c), c["id"])
        for c in ds.claims.values()
        if c.get("quantity") == LIFE_TABLE
    )
    return [r[0] for r in rows], [r[1] for r in rows], [r[2] for r in rows]


def _interp(x: float, xs: list[int], ys: list[float]) -> float:
    if x >= xs[-1]:
        return ys[-1]
    i = max(j for j in range(len(xs)) if xs[j] <= x)
    return ys[i] + (ys[i + 1] - ys[i]) * (x - xs[i]) / (xs[i + 1] - xs[i])


def mean_remaining(start: int, end: int, xs: list[int], ys: list[float], steps: int = 100) -> float:
    """Mean remaining reference life expectancy of people spread evenly over ages [start, end),
    interpolating linearly between the table's exact ages."""
    return (
        sum(_interp(start + (i + 0.5) * (end - start) / steps, xs, ys) for i in range(steps))
        / steps
    )


def population(ds) -> dict[int, list[tuple[int, float, str]]]:
    """year -> [(age group start, people, claim id)]; the claims give thousands."""
    out: dict[int, list] = {}
    for c in ds.claims.values():
        if c.get("quantity") == POPULATION:
            out.setdefault(int(_tag(c, "year")), []).append(
                (int(_tag(c, "age")), _value(c) * 1000, c["id"])
            )
    return {y: sorted(v) for y, v in out.items()}


def window(ds, threat: str = "malicious-use-of-ai") -> dict:
    """The Commission's figure for a constant-risk threat (AI or nuclear) over the cards' window."""
    xs, ys, lt_ids = life_table(ds)
    pop = population(ds)
    n = _value(ds.claims[YEARS])
    start = ds.claims[START]["time_window"]["start"]
    share = _value(ds.claims[CATASTROPHE_SHARE]) / 100
    years = list(range(WINDOW[0], WINDOW[1] + 1))
    pop_ids: list[str] = []
    per_year = {}
    for y in years:
        groups = pop[y]
        total = sum(p for _, p, _ in groups)
        last = groups[-1][0]  # the open group, 100+
        lbar = (
            sum(
                p * mean_remaining(a, a + GROUP_SPAN if a < last else xs[-1], xs, ys)
                for a, p, _ in groups
            )
            / total
        )
        per_year[y] = {"population": total, "mean_remaining_life_expectancy": lbar}
        pop_ids += [i for _, _, i in groups]
    rows = []
    for f in HAZARD[threat]:
        P_cat = _value(ds.claims[f["catastrophe"]]) / 100
        P_ext = _value(ds.claims[f["extinction"]]) / 100
        p_ext = 1 - (1 - P_ext) ** (1 / n)
        p_cat = 1 - (1 - P_cat) ** (1 / n)
        p_nc = p_cat - p_ext
        deaths = dalys = dalys_ext = 0.0
        for y in years:
            k = y - start
            alive = (1 - p_ext) ** k
            pop_y = per_year[y]["population"] * (1 - share * p_nc) ** k
            d = alive * (p_ext + (1 - p_ext) * p_nc * share) * pop_y
            deaths += d
            dalys += d * per_year[y]["mean_remaining_life_expectancy"]
            dalys_ext += alive * p_ext * pop_y * per_year[y]["mean_remaining_life_expectancy"]
        alive_at_start = (1 - p_ext) ** (WINDOW[0] - start)
        span = len(years)
        row = {
            "key": f["key"],
            "label": f["label"],
            "by_2100": {
                "catastrophe": P_cat,
                "extinction": P_ext,
                "claims": [f["catastrophe"], f["extinction"]],
            },
            "window": {
                "catastrophe": 1 - (1 - p_cat) ** span,
                "extinction": 1 - (1 - p_ext) ** span,
                "deaths": deaths,
                "dalys": dalys,
                "dalys_extinction": dalys_ext,
                "dalys_catastrophe": dalys - dalys_ext,
                "alive_at_start": alive_at_start,
            },
        }
        if f["headline"]:
            fig = ds.claims[f["headline"]]
            row["by_2100"]["headline"] = {
                "claim": fig["id"],
                "value": _value(fig),
                "units": fig["units"],
                "window": [fig["time_window"]["start"], fig["time_window"]["end"]],
            }
        rows.append(row)
    lbar_first = per_year[years[0]]["mean_remaining_life_expectancy"]
    return {
        "threat": threat,
        "window": list(WINDOW),
        "rows": rows,
        "per_year": per_year,
        "claims": {
            "method": [YEARS, START, CATASTROPHE_SHARE, *METHOD[1:]],
            "life_table": lt_ids,
            "population": pop_ids,
        },
        "left_out": (
            "the reference scenario's ordinary illness and death among people already killed by "
            "an earlier catastrophe or extinction: at most four years of ordinary burden per "
            f"person killed, against the ~{lbar_first:.0f} years counted as lost for each death"
        ),
        "pessimistic_row": (
            "the formula applied to the probabilities the Commission says its figure corresponds "
            "to, not the percentile of each forecaster's burden that it reports, which needs the "
            "answers"
        ),
    }


# ---- does even spreading fit the forecasters' own timing? ------------------------------------

XPT_THREATS = {"malicious-use-of-ai": "ai", "nuclear-conflict": "nuclear"}
XPT_GROUPS = {"superforecasters": "Superforecasters", "domain-experts": "Domain experts"}


def _xpt(ds, threat: str, kind: str, group: str, year: int) -> dict:
    tags = {f"xpt/{threat}-{kind}", f"group/{group}", f"by/{year}"}
    c = next(c for c in ds.claims.values() if tags <= set(c.get("tags", [])))
    return {"p": _value(c) / 100, "claim": c["id"], "start": c["time_window"]["start"]}


def _window_from_horizons(p30: float, p50: float, start: int) -> float:
    """P(event in the cards' window) from answers 'by 2030' and 'by 2050', with a constant yearly
    risk within each span (start-2030, 2031-2050)."""
    n1, n2 = 2030 - start + 1, 2050 - 2030
    h1 = 1 - (1 - p30) ** (1 / n1)
    h2 = 1 - (1 - (p50 - p30) / (1 - p30)) ** (1 / n2)
    in1 = min(WINDOW[1], 2030) - WINDOW[0] + 1
    in2 = WINDOW[1] - max(WINDOW[0], 2031) + 1
    return 1 - (1 - h1) ** in1 * (1 - h2) ** max(in2, 0)


def timing_check(ds, threat: str = "malicious-use-of-ai") -> dict:
    """The Commission spreads each probability by 2100 evenly over 75 years (claims 015, 022).
    The tournament its forecasts come from also asked for 2030 and 2050 (FRI 2023, Tables 13 and
    15). For each group, this compares the window's probability under even spreading of the
    group's by-2100 answer with the one implied by the group's own 2030 and 2050 answers.

    The ratio (own timing / even spreading) says how far even spreading moves the window's
    figure; `adjusted` applies the two groups' ratios, separately for catastrophe and extinction,
    to the Commission's five-year DALYs, giving a range rather than an estimate (the Commission
    pools the groups, whose 2030 and 2050 answers are not pooled in the report)."""
    t = XPT_THREATS[threat]
    n = _value(ds.claims[YEARS])
    span = WINDOW[1] - WINDOW[0] + 1
    groups = []
    for g, label in XPT_GROUPS.items():
        row = {"group": g, "label": label}
        for kind in ("catastrophe", "extinction"):
            a = {y: _xpt(ds, t, kind, g, y) for y in (2030, 2050, 2100)}
            even = 1 - (1 - a[2100]["p"]) ** (span / n)
            own = _window_from_horizons(a[2030]["p"], a[2050]["p"], a[2030]["start"])
            row[kind] = {
                "by": {y: a[y]["p"] for y in a},
                "claims": [a[y]["claim"] for y in a],
                "window_even": even,
                "window_own": own,
                "ratio": own / even,
            }
        groups.append(row)
    w = window(ds, threat)
    adjusted = []
    for r in w["rows"]:
        x = r["window"]
        options = [
            x["dalys_catastrophe"] * g["catastrophe"]["ratio"]
            + x["dalys_extinction"] * g["extinction"]["ratio"]
            for g in groups
        ]
        adjusted.append(
            {"key": r["key"], "dalys": x["dalys"], "low": min(options), "high": max(options)}
        )
    return {"threat": threat, "window": list(WINDOW), "groups": groups, "adjusted": adjusted}


# ---- the Commission's threats beside the cards and baselines ------------------------------

THREATS = "related_work/lancet-commission/threats.yaml"
REQUESTED_ON = "December 2026"  # results by year requested from IHME (data@healthdata.org)


def fmt_theirs(v: float) -> str:
    """The Commission's figures, with the three significant figures it reports: '10.4B'."""
    if v == 0:
        return "0"
    if abs(v) >= 1e9:
        return f"{v / 1e9:.3g}B"
    return f"{v / 1e6:.3g}M"


def _card_entry(ds, risk: str, pathway: str | None, not_modelled: bool) -> dict:
    """One card, or one pathway of it, over the window, as the card reports it (frozen-2026)."""
    from . import engine

    card = json.loads((ds.root / "results" / risk / "card.json").read_text())
    out = {
        "kind": "card",
        "risk": risk,
        "title": card["title"],
        "card_kind": card["kind"],
        "counterfactual": card["counterfactual"],
        "pathway": pathway,
        "not_modelled": not_modelled,
    }
    if not_modelled:
        return out
    if pathway is None:
        s = card["summary"]
    else:  # the model's own split, on the card's draws (same seed and counterfactual)
        model = engine.Model.load(ds, risk)
        x = model.draw(engine.DEFAULT_DRAWS, engine.DEFAULT_SEED)
        s = engine.summarise(model.module.pathway_dalys(x, card["counterfactual"])[pathway])
    out.update({k: s[k] for k in ("median", "p05", "p95", "expected_value")})
    return out


def _baseline_entry(ds, bid: str) -> dict:
    b = ds.baselines[bid]
    years = WINDOW[1] - WINDOW[0] + 1
    return {
        "kind": "baseline",
        "id": bid,
        "label": b["label"],
        "year": b["year"],
        "dalys_window": b["dalys_per_year"] * years,
        "source": b["source"],
    }


PATHWAY_LABELS = {"war": "war deaths part", "nuclear": "nuclear part"}


def ours_name(o: dict) -> str:
    """'Card: Conflict and power concentration, war deaths part' / 'Baseline: burden attributable
    to tobacco (…)'."""
    if o["kind"] == "baseline":
        return (
            f"Baseline: burden attributable to {o['label']}, against ideal exposure "
            f"(GBD {o['year']}, held for five years)"
        )
    name = f"Card: {o['title']}"
    if o["pathway"]:
        name += f", {PATHWAY_LABELS.get(o['pathway'], o['pathway'])}"
    return name


def ours_value(o: dict) -> str:
    """The estimate as the card or baseline reports it, DALYs over the window."""
    from .dotplot import fmt, fmt_net

    if o["kind"] == "baseline":
        return f"{fmt(o['dalys_window'])}"
    if o["not_modelled"]:
        return "not modelled"
    if o["card_kind"] == "net":
        return (
            f"median {fmt_net(o['median'])} (90% range {fmt_net(o['p05'])} to {fmt_net(o['p95'])})"
        )
    return f"median {fmt(o['median'])} (90% range {fmt(o['p05'])}–{fmt(o['p95'])})"


def _threat_label(ds, claim: str) -> str:
    return ds.claims[claim]["quote"]


def for_card(ds, risk: str) -> list[dict]:
    """The Commission's threats that sit beside one card, with the Commission's figures only (a
    card's own build must not read other cards' results)."""
    spec = yaml.safe_load((ds.root / THREATS).read_text())
    out = []
    for t in spec["threats"]:
        mine = [o for o in t["ours"] if o.get("card") == risk]
        if not mine:
            continue
        c = ds.claims[t["claim"]]
        iv = c["value"]["interval"]
        five: dict = {"status": t["five_year"]}
        if t["five_year"] == "computed":
            pess, med = window(ds, t["threat"])["rows"]
            five.update(
                {"dalys": pess["window"]["dalys"], "median_forecaster": med["window"]["dalys"]}
            )
        out.append(
            {
                "threat": t["threat"],
                "label": c["quote"],
                "claim": c["id"],
                "full": {
                    "dalys": iv["mid"] * 1e6,
                    "low": iv["low"] * 1e6,
                    "high": iv["high"] * 1e6,
                },
                "five_year": five,
                "pathway": mine[0].get("pathway"),
                "not_modelled": mine[0].get("not_modelled", False),
                "scope": " ".join(t["scope"].split()),
            }
        )
    return out


REFERENCE_QUANTITY = "reference_attributable_dalys_by_risk_2025_2100"  # Figure 9, claims 049-054
REFERENCE_TRENDS = "lancet-commission-ai-059"  # most risks decline; glucose and obesity rise
SCENARIO_METHOD = [  # how the best and worst futures are built, and why they start together
    "lancet-commission-ai-055",
    "lancet-commission-ai-056",
    "lancet-commission-ai-057",
    "lancet-commission-ai-058",
]


def reference_check(ds) -> dict:
    """Our baselines beside the Commission's own reference-scenario burden attributable to the same
    GBD level-2 risk factors (Figure 9): the same quantity from another source, so a check on the
    yardstick. The Commission's cumulative 2025-2100 figure is spread evenly over its years to
    give a yearly average; ours is GBD's latest year."""
    rows = []
    for c in sorted(ds.claims.values(), key=lambda c: c["id"]):
        if c.get("quantity") != REFERENCE_QUANTITY:
            continue
        bid = _tag(c, "baseline")
        b = ds.baselines[bid]
        tw = c["time_window"]
        years = tw["end"] - tw["start"] + 1
        theirs = _value(c) * 1e6
        rows.append(
            {
                "baseline": bid,
                "label": b["label"],
                "claim": c["id"],
                "figure_label": c["quote"],
                "theirs_cumulative": theirs,
                "theirs_window": [tw["start"], tw["end"]],
                "theirs_per_year": theirs / years,
                "ours_per_year": b["dalys_per_year"],
                "ours_year": b["year"],
                "ours_source": b["source"],
                "ratio": theirs / years / b["dalys_per_year"],
            }
        )
    return {
        "rows": sorted(rows, key=lambda r: -r["ours_per_year"]),
        "trends_claim": REFERENCE_TRENDS,
        "method_claims": SCENARIO_METHOD,
    }


def table(ds) -> dict:
    """The Commission's threats that have a counterpart here, each with its figure for 2025-2100,
    its figure for the cards' window where the method allows, and what sits beside it."""
    spec = yaml.safe_load((ds.root / THREATS).read_text())
    rows = []
    for t in spec["threats"]:
        c = ds.claims[t["claim"]]
        iv = c["value"]["interval"]
        row = {
            "threat": t["threat"],
            "label": _threat_label(ds, t["claim"]),
            "claim": c["id"],
            "full": {
                "window": [c["time_window"]["start"], c["time_window"]["end"]],
                "dalys": iv["mid"] * 1e6,
                "low": iv["low"] * 1e6,
                "high": iv["high"] * 1e6,
            },
            "five_year": {"status": t["five_year"]},
            "ours": [],
            "scope": t["scope"],
        }
        if t["five_year"] == "computed":
            w = window(ds, t["threat"])
            pess, med = w["rows"]
            row["five_year"].update(
                {"dalys": pess["window"]["dalys"], "median_forecaster": med["window"]["dalys"]}
            )
        for o in t["ours"]:
            if "card" in o:
                row["ours"].append(
                    _card_entry(ds, o["card"], o.get("pathway"), o.get("not_modelled", False))
                )
            else:
                row["ours"].append(_baseline_entry(ds, o["baseline"]))
        rows.append(row)
    left = []
    for t in spec["left_out"]:
        c = ds.claims[t["claim"]]
        left.append(
            {
                "threat": t["threat"],
                "label": _threat_label(ds, t["claim"]),
                "claim": c["id"],
                "dalys": c["value"]["interval"]["mid"] * 1e6,
                "reason": t["reason"],
            }
        )
    every = [(r["label"], r["full"]["dalys"]) for r in rows] + [
        (r["label"], r["dalys"]) for r in left
    ]
    largest = sorted(every, key=lambda r: -r[1])[:3]
    return {
        "window": list(WINDOW),
        "rows": rows,
        "left_out": left,
        "largest": [{"label": k, "dalys": v} for k, v in largest],
        "largest_left_out": all(k in {r["label"] for r in left} for k, _ in largest),
        "requested_on": REQUESTED_ON,
        "mapping": THREATS,
        "reference_check": reference_check(ds),
    }
