"""Flowcharts for the outreach report (`docs/outreach/report.qmd`), as SVG text.

- `meta_analysis_tools`, `funnel_plot`: Figure 1, panels b and c (panel a is an image): tools that
  judge a meta-analysis, and a schematic funnel plot whose points are invented.
- `mapping_flow`: Figure 2, where the cards' pathways came from, and where each entry of the
  MIT AI Risk Repository went (a card, a scope cut, not counted in DALYs, not mapped, excluded
  by the repository, or a gap).
- `search_flow`: Figure 3, a PRISMA-style flow of how sources and claims were found.

Counts the repository holds are computed from its files. Counts that exist only in the search
log are typed in SEARCH_LOG below, each with where it comes from; update them by hand when the
log changes. Search flow first drawn by another session (2026-12-08); moved here 2026-12-10.
"""

from __future__ import annotations

import collections
import csv
import json
import random
from html import escape
from pathlib import Path

import yaml

from . import mit_index

# Only in related_work/search_log.md: update by hand when the log changes (checked 2026-12-10).
SEARCH_LOG = {
    "rounds_1_4_date": "2026-11-25",  # search_log.md, header
    "rounds_1_4_queries": 57,  # rounds 1-4 tables, q1-q57
    "rounds_1_4_screened": "about 620",  # "Totals": about 700 overall, minus round 5
    "round_5_queries": 8,  # Round 5 table, q58-q65
    "round_5_screened": "about 80",  # Round 5 table, sum of "Screened" (83)
    "round_5_catalogued": 3,  # "Round 5 result"
    "not_read": 13,  # docs/related-work.md, "Not accessed"
    "card_search_dates": "2026-12-03 to 08",  # search_log.md, "Card searches"
}

INK, QUIET, EDGE = "#1f1f1f", "#5f5f5f", "#8a8a8a"
ACCENT, ACCENT_FILL = "#2f6fd6", "#e6eefb"


# ---- drawing ---------------------------------------------------------------------------


def _h(box: dict) -> int:
    return 40 + 16 * len(box["lines"])


def _box(x, y, w, b) -> str:
    acc = b.get("accent")
    out = [
        f'<g id="{b["id"]}"><rect x="{x}" y="{y}" width="{w}" height="{_h(b)}" rx="8" '
        f'fill="{ACCENT_FILL if acc else "white"}" stroke="{ACCENT if acc else EDGE}" '
        f'stroke-width="{2 if acc else 1.25}"/>',
        f'<text x="{x + 14}" y="{y + 24}" font-weight="600" '
        f'fill="{INK}">{escape(b["name"])}</text>',
    ]
    for i, line in enumerate(b["lines"]):
        out.append(
            f'<text x="{x + 14}" y="{y + 40 + 16 * i}" font-size="12" '
            f'fill="{INK if acc else QUIET}">{escape(line)}</text>'
        )
    return "".join(out) + "</g>"


def _svg(width: int, height: int, title: str, arrows: list[str], parts: list[str]) -> str:
    path = "".join(f'<path d="{d}" marker-end="url(#arrow)"/>' for d in arrows)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" font-family="Helvetica, Arial, sans-serif" '
        f'font-size="13" role="img" aria-label="{escape(title)}">'
        f'<rect width="{width}" height="{height}" fill="white"/>'
        f'<defs><marker id="arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="6" '
        f'markerHeight="6" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{EDGE}"/>'
        f"</marker></defs>"
        f'<text x="24" y="32" font-size="15" font-weight="600" fill="{INK}">{escape(title)}</text>'
        f'<g fill="none" stroke="{EDGE}" stroke-width="1.25">{path}</g>'
        + "".join(parts)
        + "</svg>\n"
    )


# ---- Figure 3: the search ---------------------------------------------------------------


def search_counts(root: Path) -> dict:
    """What the repository's files say."""
    cat = yaml.safe_load((root / "related_work" / "catalog.yaml").read_text())
    items = cat if isinstance(cat, list) else cat.get("items", cat.get("entries", []))
    tiers = collections.Counter(i.get("tier") for i in items)
    sources = list((root / "sources").glob("*/source.yaml"))
    # Claims behind the cards: claim folders with a published card. Reference sets with no
    # card (e.g. lancet-commission-ai) are counted separately.
    cards = {p.name for p in (root / "results").iterdir() if (p / "card.json").exists()}
    by_type: collections.Counter = collections.Counter()
    cited, reference = set(), 0
    for f in (root / "claims").glob("*/*.yaml"):
        if f.parent.name in cards:
            claim = yaml.safe_load(f.read_text())
            by_type[claim.get("claim_type")] += 1
            if claim.get("source"):
                cited.add(claim["source"])
        else:
            reference += 1
    n_claims = sum(by_type.values())
    return {
        "catalogue": len(items),
        "tiers": " · ".join(f"{t} {tiers[t]}" for t in sorted(tiers)),
        "sources": len(sources),
        "cited": len(cited),
        "cards": len(cards),
        "claims": n_claims,
        "speculation": by_type["assumption"],
        "sourced": n_claims - by_type["assumption"],
        "reference_claims": reference,
    }


def search_flow(root: Path) -> str:
    c, s = search_counts(root), SEARCH_LOG
    title = f"Two stages of searching led to {c['claims']} claims, {c['speculation']} of them speculation"
    main = [
        {
            "id": "rounds-1-4",
            "name": f"Stage 1: search rounds 1–4 ({s['rounds_1_4_date']})",
            "lines": [
                f"{s['rounds_1_4_queries']} queries · {s['rounds_1_4_screened']} results screened"
            ],
        },
        {
            "id": "catalogue",
            "name": f"Catalogue of prior work: {c['catalogue']} items read",
            "lines": [
                f"{c['catalogue'] - s['round_5_catalogued']} from rounds 1–4, "
                f"{s['round_5_catalogued']} from round 5",
                f"Tiers: {c['tiers']}",
            ],
        },
        {
            "id": "card-searches",
            "name": "Stage 2: a short search per card",
            "lines": [f"for the values each model needs ({s['card_search_dates']})"],
        },
        {
            "id": "sources",
            "name": f"Registered sources: {c['sources']}",
            "lines": [
                f"{c['cited']} cited by the cards' claims",
                "URL, checksum, type, date, interests, evidence basis",
            ],
        },
        {
            "id": "claims",
            "name": f"Claims behind the {c['cards']} cards: {c['claims']}",
            "lines": [
                f"{c['sourced']} taken from sources, each with a short quote",
                f"{c['speculation']} speculation, each with a written rationale",
            ],
            "accent": True,
        },
    ]
    side = [
        # "at": the main box it sits beside; "dir": "in" feeds into it, "out" leaves it.
        # "row": "above" puts it beside the main box before "at" (for inputs that join).
        {
            "id": "round-5",
            "at": "catalogue",
            "dir": "in",
            "row": "above",
            "name": "Round 5, after review",
            "lines": [f"{s['round_5_queries']} queries · {s['round_5_screened']} screened"],
        },
        {
            "id": "not-read",
            "at": "catalogue",
            "dir": "out",
            "name": f"Not read: {s['not_read']} items",
            "lines": ["paywalls or blocked pages;", "listed, not catalogued"],
        },
    ]
    L, LW, R, RW = 60, 400, 500, 240  # left/right column x and width
    GAP, TOP = 40, 80
    y, pos = TOP, {}
    for i, b in enumerate(main):
        row_h = _h(b)
        nxt = main[i + 1]["id"] if i + 1 < len(main) else None
        for sb in side:
            if sb.get("row") == "above" and sb["at"] == nxt:
                row_h = max(row_h, _h(sb))
            if sb.get("row") != "above" and sb["at"] == b["id"]:
                row_h = max(row_h, _h(sb))
        pos[b["id"]] = y
        y += row_h + GAP
    height = y - GAP + 32
    parts, arrows = [], []
    cx = L + LW // 2
    for i, b in enumerate(main):
        by = pos[b["id"]]
        parts.append(_box(L, by, LW, b))
        if i + 1 < len(main):
            arrows.append(f"M{cx} {by + _h(b)}V{pos[main[i + 1]['id']] - 2}")
    for sb in side:
        ty = pos[sb["at"]]
        target = next(b for b in main if b["id"] == sb["at"])
        if sb.get("row") == "above":
            prev = main[[b["id"] for b in main].index(sb["at"]) - 1]
            sy = pos[prev["id"]]
            parts.append(_box(R, sy, RW, sb))
            mid = ty - GAP // 2
            arrows.append(f"M{R + RW // 2} {sy + _h(sb)}V{mid}H{L + LW - 60}V{ty - 2}")
        else:
            parts.append(_box(R, ty, RW, sb))
            yy = ty + min(_h(target), _h(sb)) // 2
            arrows.append(
                f"M{L + LW} {yy}H{R - 2}" if sb["dir"] == "out" else f"M{R} {yy}H{L + LW + 2}"
            )
    return _svg(760, height, title, arrows, parts)


# ---- Figure 2: from ideas and MIT entries to cards ---------------------------------------


def mapping_counts(root: Path) -> dict:
    s = json.loads((root / mit_index.SUMMARY).read_text())
    with open(root / mit_index.MAPPING, newline="") as fh:
        rows = list(csv.DictReader(fh))
    on_cards = [r for r in rows if any(d.startswith("card:") for d in r["to"].split())]
    per_card = sorted(
        ((k[5:], n) for k, n in s["destinations"].items() if k.startswith("card:")),
        key=lambda kv: -kv[1],
    )
    cuts = {k[10:]: n for k, n in s["destinations"].items() if k.startswith("scope-cut:")}
    cat = yaml.safe_load((root / "related_work" / "catalog.yaml").read_text())
    items = cat if isinstance(cat, list) else cat.get("items", [])
    return {
        "entries": s["entries"],
        "frameworks": s["frameworks"],
        "read_one_by_one": s["entries_by_basis"].get("entry", 0),
        "subdomains": sum(
            1 for k in s["subdomain_names"] if k[:1].isdigit() and not k.endswith(".0")
        ),
        "cards": len({p.name for p in (root / "results").iterdir() if (p / "card.json").exists()}),
        "on_cards": len(on_cards),
        "frameworks_on_cards": len({r["paper_id"] for r in on_cards}),
        "per_card": per_card,
        "cuts": cuts,
        "not_dalys": s["destinations"].get("not-dalys", 0),
        "not_mapped": s["destinations"].get("not-mapped", 0),
        "excluded": s["destinations"].get("excluded-by-source", 0),
        "gaps": len(s["gaps"]),
        "gap_mentions": sum(len(v) for v in s["gaps"].values()),
        "only_gaps": s["entries_mapping_only_to_gaps"],
        "catalogue": len(items),
    }


SHORT_CARD = {
    "conflict-power": "conflict",
    "cyber-health-infrastructure": "cyber",
    "bio-misuse": "bio",
    "chatbots-mental-health": "chatbots",
    "environmental-footprint": "environment",
    "labour-displacement": "labour",
    "clinical-ai": "clinical AI",
    "autonomous-vehicles": "vehicles",
    "biomedical-research": "biomedical",
}


def mapping_flow(root: Path) -> str:
    c = mapping_counts(root)
    title = f"Where the cards come from, and where the {c['entries']:,} MIT entries go"
    per = [f"{SHORT_CARD.get(k, k)} {n}" for k, n in c["per_card"]]
    per_lines = [" · ".join(per[i : i + 3]) for i in range(0, len(per), 3)]
    cuts = c["cuts"]
    left = [
        {
            "id": "brief",
            "name": "Search brief and prior work",
            "lines": ["pathways named in the brief;", f"{c['catalogue']} catalogued items"],
        },
        {
            "id": "iasr",
            "name": "International AI Safety Report",
            "lines": ["malicious use · malfunctions ·", "systemic risks; + benefits"],
        },
        {
            "id": "mit",
            "name": "MIT AI Risk Repository v4",
            "lines": [
                f"{c['entries']:,} entries from",
                f"{c['frameworks']} frameworks, {c['subdomains']} subdomains",
            ],
        },
    ]
    centre = [
        {
            "id": "define",
            "name": "Cards defined top-down (D2)",
            "lines": [f"{c['cards']} cards; 3 pathways", "left out on purpose"],
        },
        {
            "id": "map",
            "name": "Mapping (D3)",
            "lines": [
                "a default destination per subdomain;",
                f"{c['read_one_by_one']} entries placed one by one",
            ],
        },
    ]
    right = [
        {
            "id": "cards",
            "name": f"The {c['cards']} cards: {c['on_cards']} entries",
            "lines": [f"from {c['frameworks_on_cards']} frameworks", *per_lines],
            "accent": True,
        },
        {
            "id": "cuts",
            "name": f"Scope cuts: {sum(cuts.values())} entries",
            "lines": [
                f"loss of control {cuts.get('loss-of-control', 0)} · health",
                f"misinformation {cuts.get('health-misinformation', 0)} · financial "
                f"{cuts.get('financial-disruption', 0)}",
            ],
        },
        {
            "id": "gaps",
            "name": f"Gaps: {c['gaps']} pathways, {c['gap_mentions']} entries",
            "lines": [
                "each assigned to a card or a scope cut;",
                "new components not modelled yet",
            ],
        },
        {
            "id": "not-dalys",
            "name": f"Not counted in DALYs: {c['not_dalys']}",
            "lines": ["discrimination, privacy, fraud,", "autonomy, rights"],
        },
        {
            "id": "not-mapped",
            "name": f"Not mapped: {c['not_mapped']}",
            "lines": ["causes and mechanisms,", "not pathways"],
        },
        {
            "id": "excluded",
            "name": f"Excluded by the repository: {c['excluded']}",
            "lines": ["each read; remapped if a", "health pathway"],
        },
    ]
    LX, LW, CX, CW, RX, RW = 24, 230, 300, 250, 610, 340
    GAP, TOP = 16, 64
    ypos, y = {}, TOP
    for b in right:
        ypos[b["id"]] = y
        y += _h(b) + GAP
    height = y - GAP + 24

    def mid(b, top):
        return top + _h(b) // 2

    # Centre: "define" level with the cards; "map" in the middle of the right column.
    ypos["define"] = ypos["cards"] + (_h(right[0]) - _h(centre[0])) // 2
    span_mid = (TOP + height - 24) // 2
    ypos["map"] = span_mid - _h(centre[1]) // 2 + 40
    # Left: the two that define the cards around "define"; the MIT box level with "map".
    ypos["brief"] = TOP
    ypos["iasr"] = TOP + _h(left[0]) + GAP
    ypos["mit"] = ypos["map"]
    parts = [_box(LX, ypos[b["id"]], LW, b) for b in left]
    parts += [_box(CX, ypos[b["id"]], CW, b) for b in centre]
    parts += [_box(RX, ypos[b["id"]], RW, b) for b in right]
    by = {b["id"]: b for b in left + centre + right}

    def link(a, b, xmid):
        ya, yb = mid(by[a], ypos[a]), mid(by[b], ypos[b])
        xa = {"l": LX + LW, "c": CX + CW}["l" if a in ("brief", "iasr", "mit") else "c"]
        xb = CX if b in ("define", "map") else RX
        return f"M{xa} {ya}H{xmid}V{yb}H{xb - 2}"

    trunk = (CX + CW + RX) // 2
    arrows = [
        link("brief", "define", (LX + LW + CX) // 2),
        link("iasr", "define", (LX + LW + CX) // 2),
        link("mit", "map", (LX + LW + CX) // 2),
        link("define", "cards", trunk),  # level with the cards: a straight arrow
    ]
    arrows += [link("map", b["id"], trunk) for b in right]
    # Gaps feed back into cards and scope cuts (assigned 2026-12-10): a dashed return.
    gx = RX + RW + 14
    dashed = (
        f'<path d="M{RX + RW} {mid(by["gaps"], ypos["gaps"])}H{gx}V{mid(by["cards"], ypos["cards"])}'
        f'H{RX + RW + 2}" fill="none" stroke="{EDGE}" stroke-width="1.25" stroke-dasharray="4 3" '
        f'marker-end="url(#arrow)"/>'
    )
    return _svg(RX + RW + 40, height, title, arrows, parts + [dashed])


# ---- Figure 1, panels b and c: judging a meta-analysis -----------------------------------


def meta_analysis_tools() -> str:
    """Four questions about a meta-analysis, and the tools for each. Cited in the caption."""
    steps = [
        (
            "reporting",
            "1. Reporting",
            ["Was every step reported?"],
            "PRISMA",
            "checklist, flow diagram",
        ),
        ("studies", "2. Each study", ["Is each study sound?"], "RoB 2", "risk-of-bias ratings"),
        (
            "field",
            "3. The field",
            ["Are results missing?"],
            "Funnel plot, p-curve",
            "patterns across results",
        ),
        (
            "conclusion",
            "4. The conclusion",
            ["How far can we trust it?"],
            "GRADE, AMSTAR 2",
            "structured ratings",
        ),
    ]
    w, gap, x0, top = 196, 20, 24, 54
    parts, arrows = [], []
    for i, (key, name, lines, tool, form) in enumerate(steps):
        x = x0 + i * (w + gap)
        parts.append(_box(x, top, w, {"id": key, "name": name, "lines": lines}))
        tools = {"id": f"{key}-tools", "name": tool, "lines": [form], "accent": True}
        parts.append(_box(x, top + 90, w, tools))
        arrows.append(f"M{x + w // 2} {top + 56}V{top + 88}")
        if i:
            arrows.append(f"M{x - gap} {top + 28}H{x - 2}")
    title = "Judging a meta-analysis: what is asked, and the tools that help answer"
    return _svg(2 * x0 + 4 * w + 3 * gap, top + 90 + 56 + 24, title, arrows, parts)


def funnel_points(seed: int = 9, n: int = 40) -> list[tuple[float, float]]:
    """Invented studies as (effect, standard error), scattered around a true effect of 0.2."""
    rng = random.Random(seed)
    errors = [0.07 + 0.23 * (i + 0.5) / n for i in range(n)]
    return [(0.2 + rng.gauss(0, 1) * se, se) for se in errors]


def funnel_plot() -> str:
    every = funnel_points()
    # Bias: the less precise half of the studies appears only if the effect looks clearly positive.
    published = [(e, se) for e, se in every if se < 0.1 or e > 0.3]
    pw, ph, top, lo, hi, se_max = 380, 230, 86, -0.7, 1.1, 0.32
    parts = []
    for x0, name, points in (
        (44, "No sign of bias", every),
        (468, "Bias: weak results of small studies are missing", published),
    ):

        def px(e, x0=x0):
            return round(x0 + (e - lo) / (hi - lo) * pw, 1)

        def py(se):
            return round(top + se / se_max * ph, 1)

        mean = sum(e / se**2 for e, se in points) / sum(1 / se**2 for _, se in points)
        spread = 1.96 * se_max
        parts.append(
            f'<text x="{x0}" y="{top - 14}" font-weight="600" fill="{INK}">{escape(name)}</text>'
            f'<rect x="{x0}" y="{top}" width="{pw}" height="{ph}" fill="none" stroke="{EDGE}"/>'
            f'<path d="M{px(0.2 - spread)} {py(se_max)}L{px(0.2)} {top}L{px(0.2 + spread)} {py(se_max)}Z" '
            f'fill="{ACCENT_FILL}" stroke="none"/>'
            f'<path d="M{px(0.2)} {top}V{top + ph}" stroke="{INK}" stroke-dasharray="4 3"/>'
            f'<path d="M{px(mean)} {top}V{top + ph}" stroke="{ACCENT}" stroke-width="2"/>'
        )
        parts += [
            f'<circle cx="{px(e)}" cy="{py(se)}" r="4" fill="none" stroke="{EDGE}" stroke-dasharray="2 2"/>'
            for e, se in every
            if (e, se) not in points
        ]
        parts += [
            f'<circle cx="{px(e)}" cy="{py(se)}" r="4" fill="white" stroke="{INK}" stroke-width="1.25"/>'
            for e, se in points
        ]
        parts.append(
            f'<text x="{x0 + pw // 2}" y="{top + ph + 22}" text-anchor="middle" font-size="12" '
            f'fill="{QUIET}">Effect found by the study (larger to the right)</text>'
        )
    foot = top + ph + 50
    parts.append(
        f'<text transform="translate(30 {top + ph // 2}) rotate(-90)" text-anchor="middle" '
        f'font-size="12" fill="{QUIET}">Small studies · · · large studies</text>'
        f'<path d="M44 {foot}h26" stroke="{INK}" stroke-dasharray="4 3"/>'
        f'<text x="78" y="{foot + 4}" font-size="12" fill="{INK}">true effect</text>'
        f'<path d="M168 {foot}h26" stroke="{ACCENT}" stroke-width="2"/>'
        f'<text x="202" y="{foot + 4}" font-size="12" fill="{INK}">average of the published studies</text>'
        f'<circle cx="412" cy="{foot}" r="4" fill="white" stroke="{INK}" stroke-width="1.25"/>'
        f'<text x="424" y="{foot + 4}" font-size="12" fill="{INK}">published study</text>'
        f'<circle cx="540" cy="{foot}" r="4" fill="none" stroke="{EDGE}" stroke-dasharray="2 2"/>'
        f'<text x="552" y="{foot + 4}" font-size="12" fill="{INK}">unpublished study (a reader never sees it)</text>'
    )
    return _svg(
        892, foot + 24, "A funnel plot can reveal missing studies (invented points)", [], parts
    )
