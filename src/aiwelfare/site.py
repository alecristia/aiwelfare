"""The static website (VISION.md layers 2–3; D6, D8, D10, D18).

`aiwelfare build site` is the only way the site is produced. It reads:
- the CLI's results: results/<risk>/card.json;
- the hand-written card sources and the models, for groups and sliders;
- baselines/;
- docs/roadmap.md, for the scope cuts and the list of planned cards.

It writes site/: global cards only, triage estimates tagged as such (D18). A card appears as
soon as `aiwelfare rerun` has built it. The chart and the card pages are static and open from
disk; the explorer (sliders) needs the folder served over HTTP.

Numbers on the canonical chart come from card.json, i.e. from the CLI. The explorer reruns
the same model files in the browser (Pyodide) with the same seed and draw count, so every
number it shows is what `aiwelfare whatif` prints (D10). Output is deterministic.
"""

from __future__ import annotations

import html
import json
import re
import shutil
from importlib import resources
from pathlib import Path

import numpy as np

from . import card as cardmod
from . import data, engine, explorer, lancet, literature, mit_index

PYODIDE_VERSION = "314.0.8"  # bundles NumPy 2.4.6
PYODIDE_URL = f"https://cdn.jsdelivr.net/pyodide/v{PYODIDE_VERSION}/full/"
PYODIDE_SRI = "sha384-0Tw0jFeRF+UzB1HbzjzDi5ZNMyMclQPHmYkEquv9V+lAj/rZBHxu1c35Uq28kDPo"
MARKER = ".generated-by-aiwelfare"
PY_PACKAGE_FILES = ("__init__.py", "engine.py", "dotplot.py", "explorer.py")  # numpy-only
DEFAULT_WINDOW = (2027, 2031)  # used only when no card exists yet; models sum late 2026–2031
REGIONAL_BANNER = (
    "⚠️ DEVELOPMENT BUILD: includes cards that are not global. Not for citing or sharing."
)
# On every page, permanently (maintainer, 2026-12-18: the human check was discarded).
DRAFT_BANNER = "Research by a non-expert and AI"
DRAFT_BANNER_TAIL = "Please do not cite these numbers. Corrections and comments are welcome."
REPO_URL = "https://github.com/alecristia/aiwelfare"
REPORT_URL = f"{REPO_URL}/blob/main/docs/outreach/report.pdf"
ISSUES_URL = f"{REPO_URL}/issues"
VISION_URL = f"{REPO_URL}/blob/main/VISION.md"

LANCET_URL = "https://doi.org/10.1016/S0140-6736(26)01714-9"
DALY_URL = "https://ourworldindata.org/burden-of-disease"
RISK_FACTORS_URL = "https://ourworldindata.org/grapher/disease-burden-by-risk-factor"
COUNTERFACTUALS_URL = f"{VISION_URL}#1-what-ai-is-compared-against-the-counterfactual"

# For readers who arrive without VISION.md. Plain prose, no numbers (every number is generated).
# HTML (it carries links), written here, not escaped.
LEDE = (
    "Are you an ML/AI engineer/scientist concerned that AI could harm human health worldwide "
    "over the next few years? This site was built to give you a first overview of the largest "
    "categories of risk, and of benefit, with every number traced to its sources. Both code and "
    "research were done by Claude (Opus 5.5) in early December 2026, prompted by Alex Cristia "
    '(<a href="mailto:alecristia@gmail.com">alecristia@gmail.com</a>, '
    '<a href="https://acristia.org">acristia.org</a>). '
    f'A report is accessible <a href="{REPORT_URL}" target="_blank" rel="noopener">here</a>.'
)
ABOUT_SECTION = f"""<section id="using" class="about">
<h2>How to use this site</h2>
<ul>
<li><strong>How to use this page.</strong> Get the overview from the chart under
<a href="#results">Results</a>: one row per category of risk or benefit. Click a name to open
its card, which shows how the number is made, the inputs and the sources behind each one. The tab
<a href="#left-out">What is left out</a> lists what is not covered and what the numbers miss;
<a href="#assumptions">Change the assumptions</a> lets you rerun every estimate with your own
values; <a href="#references">References</a> lists every source, with the cards that use it; and
<a href="#related-work">Related work</a> sets these estimates beside other attempts to size AI's
risks: the <em>Lancet</em> Commission's, the MIT AI Risk Repository, a survey of experts and
Rethink Priorities' cost-effectiveness model.</li>
<li><strong>Check it yourself.</strong> Every number on this site traces back to a short quote
from its source: on a card, each input lists the claims it rests on, and each claim gives the
quote and the page it comes from. Nothing is computed here that you cannot recompute: code, data
and the list of sources are public on <a href="{REPO_URL}">GitHub</a>, and the project's
command-line tool, <code>aiwelfare</code>, reproduces every number (each section of a card ends
with the commands). The method and the reasoning behind each choice are in
<a href="{VISION_URL}">VISION.md</a>.</li>
</ul>
</section>
<section id="about" class="about">
<h2>What this is</h2>
<ul>
<li><strong>The question.</strong> Between 2026 and 2031, how much health could AI cost or save
worldwide, risk by risk and benefit by benefit, and how confident can we be in each estimate?</li>
<li><strong>The next five years, on purpose.</strong> The risks of AI are often discussed over
the long term: decades away, up to human extinction. For estimates over that horizon, to 2100,
see the <a href="{LANCET_URL}"><em>Lancet</em> Commission on 21st-century global threats to
health</a> (2026), which compares AI with sixteen other threats to health, including nuclear war. This site
looks at the short term instead, where the estimates can rest on systems that already exist and
on trends that can be measured.</li>
<li><strong>The unit: DALYs.</strong> A DALY (disability-adjusted life-year) is one year of
healthy life lost, to early death or to illness and disability. It is the standard unit of global
health, so a harm from AI can be set beside any disease or risk. A short introduction:
<a href="{DALY_URL}">Our World in Data, "Burden of disease"</a>.</li>
<li><strong>The grey reference lines.</strong> Beside the AI estimates, the chart draws the
burden of six well-known health risks from the Global Burden of Disease study, such as air
pollution, tobacco and high blood pressure (<a href="{RISK_FACTORS_URL}">what these are</a>).
They give a sense of scale: they are problems humanity already understands very well, and on
which there is a great deal of evidence about what works to reduce them. They are risk factors
rather than diseases because an AI pathway acts like one: an exposure that causes harm through
many different illnesses. Each line is read on its own; they overlap and do not add up.</li>
</ul>
</section>
<section id="method" class="about">
<h2>How the estimates are made</h2>
<ul>
<li><strong>Compared with what.</strong> To say AI causes some harm, the real world has to be
compared with an imagined one without it. The chart offers two, because each answers a
different question: <em>no modern AI</em> (the whole effect of AI, including systems already in
use) and <em>AI frozen at its 2026 level</em> (the effect of the next five years of progress, the
default). These are this project's choice, not taken from another study. Neither world can be
observed, so each estimate rests on stated assumptions.
<a href="{COUNTERFACTUALS_URL}">Why these</a>.</li>
<li><strong>How the numbers are made.</strong> Each card has a small model: a few inputs,
each a range taken from published studies and data (or, where none exists, a value flagged as speculation),
combined by a stated formula, such as people exposed × extra risk × years of healthy life lost
per case.</li>
<li id="why-a-range"><strong>Why each estimate is a range.</strong> Every input to a card's
model is uncertain: studies disagree, measure something close to but not exactly what the model
needs, or do not exist (the input is then speculation, flagged on the card). So each input is a
range fitted to the claims it cites, not one value.</li>
<li id="futures"><strong>Simulated futures.</strong> The model simulates
{engine.DEFAULT_DRAWS:,} possible futures. In each, every input takes one value from its range,
and the card's formula combines them into one number for that future.</li>
<li id="reading-the-chart"><strong>Reading the chart.</strong> The circle is the
<em>median</em> future: half the futures give a larger number, half a smaller one. The line
covers the middle 90% of futures: the uncertainty of all the inputs together, so a wide line
means the evidence leaves the size open.</li>
<li id="expected-value"><strong>The expected value.</strong> The diamond is the average over
all the futures, so a rare future with a very large toll counts in proportion to its chance.
Where most futures are mild but a few are catastrophic, as for a deliberate epidemic, it sits
well above the median; the line is dashed when the rarest 5% of futures make up more than half of
it. Each card's comparison with the grey reference lines uses the expected value, because it
weighs rare disasters.</li>
<li id="verdicts"><strong>How each card's verdict is set.</strong> Every card is a triage
estimate, and a fixed rule gives it one of three verdicts from its 90% range. For a card that
weighs harms against benefits, the verdict is <em>unknown</em> if the net is harmful in between
{cardmod.TRIAGE_NET_SIGN_BAND[0]:.0%} and {cardmod.TRIAGE_NET_SIGN_BAND[1]:.0%} of futures, since
even its direction is unsettled. Otherwise it is <em>small</em> if even the upper end of the range
is below 1/{round(1 / cardmod.TRIAGE_LARGE_SHARE):,} of the smallest grey reference line over the
same years; <em>unknown</em> if the range spans a factor of {cardmod.TRIAGE_UNKNOWN_SPAN:,.0f} or
more; and <em>plausibly large</em> in every other case. A verdict says whether a card is big
enough to matter at this depth; it does not say whether the risk is worth working on.</li>
</ul>
</section>
<section id="limitations" class="about">
<h2>Limitations</h2>
<ul>
<li><strong>How far along.</strong> Every estimate here is a <em>triage estimate</em>: an order
of magnitude from a handful of parameters. Fuller estimates come later, starting with the
categories readers need most. A program checks every quote against its source, but no person has
yet checked the estimates.</li>
<li><strong>DALYs leave out much that matters</strong>: fairness, autonomy, rights, concentration
of power, wellbeing beyond health, and the long-term future. Each card lists what its number
misses; a summary is under <a href="#left-out">What is left out</a>.</li>
<li><strong>Some risks are not covered at all</strong>, notably loss of control over advanced AI.
They are listed under <a href="#left-out">What is left out</a>, with the reason.</li>
<li><strong>Size only.</strong> A large risk is not necessarily the best one to work on: it may
already be crowded, or hard to change. The site does not rate how tractable or neglected
the work is.</li>
<li><strong>Never added up.</strong> The categories overlap and rest on different evidence, so
their estimates are not summed into one total for AI.</li>
</ul>
</section>"""


# ---- which cards appear ------------------------------------------------------------


def select_cards(root: Path, allow_regional: bool = False) -> tuple[list, list]:
    """(included, excluded) card.json dicts. Cards need a global estimate."""
    found = [json.loads(p.read_text()) for p in sorted((root / "results").glob("*/card.json"))]
    included, excluded = [], []
    for c in found:
        if c["geography"] != "global" and not allow_regional:
            excluded.append(
                {"risk": c["risk"], "reason": f"not global ({c['geography']}); global only"}
            )
        else:
            included.append(c)
    return included, excluded


# ---- the explorer's spec ------------------------------------------------------------


def _slider(p: engine.Param, values: np.ndarray) -> dict:
    lo, med, hi = (float(v) for v in np.quantile(values, [0.01, 0.5, 0.99]))
    log = lo > 0 and hi / lo >= 20
    return {"min": lo, "max": hi, "median": med, "log": bool(log)}


def build_spec(ds, cards: list[dict], allow_regional: bool) -> dict:
    draws = {c["provenance"]["draws"] for c in cards} or {engine.DEFAULT_DRAWS}
    seeds = {c["provenance"]["seed"] for c in cards} or {engine.DEFAULT_SEED}
    windows = {tuple(c["window"]) for c in cards} or {DEFAULT_WINDOW}
    if len(draws) > 1 or len(seeds) > 1 or len(windows) > 1:
        raise ValueError(f"cards disagree on draws {draws}, seeds {seeds} or windows {windows}")
    window = windows.pop()
    years = window[1] - window[0] + 1
    out_cards = []
    for c in cards:
        model = engine.Model.load(ds, c["risk"])
        cs = cardmod.load_card_source(ds, c["risk"])
        if c["counterfactual"] != explorer.DEFAULT_COUNTERFACTUAL:
            raise ValueError(f"{c['risk']}: card.json built for {c['counterfactual']}, not default")
        x = model.draw(20_000, c["provenance"]["seed"])
        crux_order = [r["param"] for r in c["cruxes"]]
        swing = {r["param"]: r["swing"] for r in c["cruxes"]}
        shown = {r["param"]: r["value"] for r in c["params"]}
        params = []
        for p in model.params:
            if p.fixed:
                continue
            entry = {
                "name": p.name,
                "description": p.description,
                "categorical": p.categorical,
                "categories": p.categories,
                "basis": p.basis,
                "claims": p.claims,
                "distribution": shown.get(p.name, ""),
                "swing": swing.get(p.name),
            }
            if not p.categorical:
                entry.update(_slider(p, x[p.name]))
            params.append(entry)
        params.sort(key=lambda e: crux_order.index(e["name"]) if e["name"] in crux_order else 1e9)
        out_cards.append(
            {
                "risk": c["risk"],
                "title": c["title"],
                "kind": c["kind"],
                "group": cs.meta.get("group", "other"),
                "geography": c["geography"],
                "href": f"cards/{c['risk']}.html",
                "stage": c.get("stage", "full"),  # D18: triage estimates are tagged
                "counterfactuals": [k for k, v in c["by_counterfactual"].items() if v["modelled"]],
                "not_modelled": {
                    k: v["reason"] for k, v in c["by_counterfactual"].items() if not v["modelled"]
                },
                "results": {
                    k: {kk: v[kk] for kk in _SUMMARY_KEYS if kk in v}
                    for k, v in c["by_counterfactual"].items()
                    if v["modelled"]
                },
                "not_captured": [{"slug": n["slug"], "text": n["text"]} for n in c["not_captured"]],
                "params": params,
                "model_path": str(model.path.relative_to(ds.root)),
            }
        )
    baselines = [
        {
            "id": b["id"],
            "label": b["label"],
            "dalys_window": b["dalys_per_year"] * years,
            "year": b["year"],
        }
        for b in sorted(ds.baselines.values(), key=lambda b: b["id"])
    ]
    return {
        "regional": allow_regional,
        "draws": draws.pop(),
        "seed": seeds.pop(),
        "window": list(window),
        "default_counterfactual": explorer.DEFAULT_COUNTERFACTUAL,
        "counterfactuals": explorer.COUNTERFACTUALS,
        "baselines": baselines,
        "cards": out_cards,
        "pyodide": {"url": PYODIDE_URL, "version": PYODIDE_VERSION},
    }


_SUMMARY_KEYS = (
    "expected_value",
    "median",
    "p05",
    "p95",
    "share_zero",
    "top5_share_of_ev",
    "tail_dominated",
    "share_net_harm",  # net cards only (D17)
)


def claims_for_browser(ds, spec: dict) -> dict:
    """Only what models and Model.load read (D8): values, time windows (e.g. a forecast's
    horizon, models/conflict_power.py), evidence basis and type."""
    risks = {c["risk"] for c in spec["cards"]}
    fields = ("value", "time_window", "evidence_basis", "evidence_type")
    return {
        k: {f: v[f] for f in fields if f in v}
        for k, v in sorted(ds.claims.items())
        if v["risk"] in risks
    }


# ---- Markdown (the subset card.render and roadmap tables use) -----------------------


def _inline(s: str) -> str:
    codes: list[str] = []

    def keep(m):
        return keep_raw(f"<code>{html.escape(m.group(1))}</code>")

    def keep_raw(h: str) -> str:
        codes.append(h)
        return f"\x00{len(codes) - 1}\x00"

    s = re.sub(r"`([^`]+)`", keep, s)
    # Anchors the cards set on claims, so links from the tables land on them (card.py)
    s = re.sub(r'<a id="([\w-]+)"></a>', lambda m: keep_raw(f'<a id="{m.group(1)}"></a>'), s)
    s = html.escape(s, quote=False)
    s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)", r'<img alt="\1" src="\2">', s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"&lt;(https?://\S+?)&gt;", r'<a href="\1">\1</a>', s)  # <url> autolinks
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
    return re.sub(r"\x00(\d+)\x00", lambda m: codes[int(m.group(1))], s)


def _cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def markdown(text: str) -> str:
    out: list[str] = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        s = line.strip()
        if not s:
            i += 1
        elif s.startswith("```"):
            j = i + 1
            while j < len(lines) and not lines[j].strip().startswith("```"):
                j += 1
            body = "\n".join(lines[i + 1 : j])
            cls = ' class="cmd"' if body.lstrip().startswith("aiwelfare ") else ""
            out.append(f"<pre{cls}><code>{html.escape(body)}</code></pre>")
            i = j + 1
        elif s.startswith("<"):
            out.append(s)  # raw HTML from the card template: comments, <details>, <summary>
            i += 1
        elif m := re.match(r"(#{1,4}) (.*)", s):
            n = len(m.group(1))
            anchor = re.sub(r"[^a-z0-9]+", "-", m.group(2).lower()).strip("-")
            out.append(f'<h{n} id="{anchor}">{_inline(m.group(2))}</h{n}>')
            i += 1
        elif s == "---":
            out.append("<hr>")
            i += 1
        elif s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            head, body = (
                rows[0],
                [r for r in rows[1:] if not all(re.fullmatch(r":?-+:?", c) for c in r)],
            )
            t = ["<table>"]
            if any(head):
                t.append(
                    "<thead><tr>"
                    + "".join(f"<th>{_inline(c)}</th>" for c in head)
                    + "</tr></thead>"
                )
            t.append(
                "<tbody>"
                + "".join(
                    "<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>" for r in body
                )
                + "</tbody></table>"
            )
            out.append("".join(t))
        elif s.startswith("> "):
            buf = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                buf.append(lines[i].strip()[1:].strip())
                i += 1
            out.append(f"<blockquote>{_inline(' '.join(buf))}</blockquote>")
        elif s.startswith("- "):
            # One level of nesting: "  - " items belong to the item above them.
            items: list[tuple[str, list[str]]] = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                text = lines[i].strip()[2:]
                if lines[i].startswith(" ") and items:
                    items[-1][1].append(text)
                else:
                    items.append((text, []))
                i += 1
            out.append(
                "<ul>"
                + "".join(
                    f"<li>{_inline(x)}"
                    + (
                        "<ul>" + "".join(f"<li>{_inline(y)}</li>" for y in sub) + "</ul>"
                        if sub
                        else ""
                    )
                    + "</li>"
                    for x, sub in items
                )
                + "</ul>"
            )
        else:
            buf = []
            while (
                i < len(lines)
                and lines[i].strip()
                and not re.match(r"(```|<|#{1,4} |---$|\||> |- )", lines[i].strip())
            ):
                buf.append(lines[i].strip())
                i += 1
            out.append(f"<p>{_inline(' '.join(buf))}</p>")
    return "\n".join(out)


def roadmap_table(root: Path, heading: str) -> list[dict]:
    """The first Markdown table under a heading of docs/roadmap.md, as dicts."""
    text = (root / "docs/roadmap.md").read_text()
    m = re.search(rf"^#+ {re.escape(heading)}\s*$", text, re.M)
    if not m:
        raise ValueError(f"docs/roadmap.md has no heading {heading!r}")
    rows = []
    for line in text[m.end() :].splitlines():
        if line.startswith("|"):
            rows.append(_cells(line))
        elif rows:
            break
    head = rows[0]
    return [
        dict(zip(head, r, strict=False))
        for r in rows[1:]
        if not all(re.fullmatch(r":?-+:?", c) for c in r)
    ]


# ---- references ----------------------------------------------------------------


def _sort_name(source: dict) -> str:
    """Surname of the first author (the last word of a person's name; organisations as written)."""
    first = (source.get("authors") or [source["id"]])[0]
    return (first.split()[-1] if " " in first and "," not in first else first).lower()


def references(ds, spec: dict) -> list[dict]:
    """Every source record, with the cards on the site whose claims cite it (D1: by URL only)."""
    cards = {c["risk"]: c for c in spec["cards"]}
    used: dict[str, dict[str, int]] = {}
    for claim in ds.claims.values():
        if claim.get("source") and claim["risk"] in cards:
            n = used.setdefault(claim["source"], {})
            n[claim["risk"]] = n.get(claim["risk"], 0) + 1
    baseline_sources = {b.get("source") for b in ds.baselines.values()}
    out = []
    for sid, src in ds.sources.items():
        out.append(
            {
                "id": sid,
                "authors": cardmod._authors(src.get("authors") or []),
                "year": str(src.get("published", ""))[:4],
                "title": src["title"],
                "publisher": src.get("publisher", ""),
                "link": src.get("landing_page") or src.get("url", ""),
                "type": src.get("type", ""),
                "cards": [
                    {"risk": r, "title": cards[r]["title"], "href": cards[r]["href"], "claims": k}
                    for r, k in sorted(used.get(sid, {}).items())
                ],
                "baselines": sid in baseline_sources,
                "sort": (_sort_name(src), str(src.get("published", "")), sid),
            }
        )
    return sorted(out, key=lambda r: r["sort"])


def references_section(refs: list[dict]) -> str:
    items = []
    for r in refs:
        uses = [
            f'<a href="{html.escape(c["href"])}#sources">{html.escape(c["title"])}</a>'
            f" ({c['claims']} claim{'s' if c['claims'] != 1 else ''})"
            for c in r["cards"]
        ]
        if r["baselines"]:
            uses.append("the baselines (grey reference lines)")
        used = "Used by: " + "; ".join(uses) if uses else "On file; no card uses it yet"
        link = (
            f' <a href="{html.escape(r["link"])}">{html.escape(r["link"])}</a>' if r["link"] else ""
        )
        items.append(
            f'<li id="ref-{html.escape(r["id"])}"><strong>{html.escape(r["authors"])} '
            f"({html.escape(r['year'])}).</strong> <em>{html.escape(r['title'])}</em>."
            + (f" {html.escape(r['publisher'])}." if r["publisher"] else "")
            + link
            + f'<br><span class="small">{html.escape(r["type"])} · {used}</span></li>'
        )
    n_used = sum(1 for r in refs if r["cards"] or r["baselines"])
    return f"""<h2>References</h2>
<p>Every source the project has recorded: {len(refs)} in all, {n_used} of them used by a card or by
the baselines. Each card page lists, under "Sources", the claims it takes from each one, with the
page and a short quote. The repository tracks sources by URL and checksum and does not
redistribute them.</p>
<p>How sources were found: each card's searches are logged in the
<a href="{REPO_URL}/blob/main/related_work/search_log.md">search log</a>. Earlier estimates of AI's
health effects that the search found, including ones no card uses, are in the
<a href="{REPO_URL}/blob/main/docs/related-work.md">prior-work catalogue</a>.</p>
<ul class="references">{"".join(items)}</ul>"""


# ---- pages -----------------------------------------------------------------------


# ---- related work ---------------------------------------------------------------

MIT_SUMMARY = "related_work/mit-ai-risk-repository/summary.json"


def mit_table(root: Path, spec: dict) -> str:
    """One row per card, plus the entries left unmapped, from the mapping's summary (D3)."""
    s = json.loads((root / MIT_SUMMARY).read_text())
    detail, names = s["destination_detail"], s["subdomain_names"]

    def row(label: str, dest: str) -> str:
        d = detail.get(dest, {"entries": 0, "frameworks": 0, "top_subdomains": []})
        subs = ", ".join(
            f"{html.escape(k)} {html.escape(names.get(k, ''))} ({n})"
            for k, n in d["top_subdomains"]
        )
        return (
            f"<tr><td>{label}</td><td>{d['entries']}</td>"
            f"<td>{d['frameworks']}</td><td>{subs or 'none'}</td></tr>"
        )

    cards = sorted(
        spec["cards"],
        key=lambda c: -detail.get(f"card:{c['risk']}", {"entries": 0})["entries"],
    )
    rows = [
        row(f'<a href="{c["href"]}">{html.escape(c["title"])}</a>', f"card:{c['risk']}")
        for c in cards
    ]
    rows.append(row("<em>Not mapped: causes and mechanisms, not pathways</em>", "not-mapped"))
    other = sum(
        n for k, n in s["destinations"].items() if not k.startswith("card:") and k != "not-mapped"
    )
    return f"""<table class="mit">
<thead><tr><th>Card</th><th>Entries</th><th>Frameworks (of {s["frameworks"]})</th>
<th>Main subdomains (entries)</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table>
<p class="small"><strong>Reading the table.</strong> The repository holds {s["entries"]:,}
entries. An <em>entry</em> is one risk as one framework states it; frameworks often state the same
risk several times in different words, so entries measure how much is written about a risk.
<em>Frameworks</em> counts the distinct publications (of the {s["frameworks"]} in the repository)
that name the risk at least once: a better measure of how widely it is recognised. The repository
sorts every entry into 7 domains and 24 subdomains, numbered as domain.subdomain: 4.1 is the first
subdomain of domain 4, "Malicious actors". A code ending in .0 (4.0) marks entries the repository
placed in a domain but no subdomain; X.1 marks entries it judged out of its own scope, which this
project read one by one. <em>Main subdomains</em> are the three that contribute most entries to the
row. An entry can go to more than one card. Not shown: {other:,} assignments
to pathways the project leaves out (such as loss of control), to harms not counted in DALYs (such
as privacy or fairness), to gaps, and entries the repository itself excludes; all are on the
coverage page linked below. The faster-biomedical-research card has no entries because the
repository lists only harms.</p>"""


def saeri_table(root: Path, spec: dict) -> str:
    """Saeri et al.'s ratings for all 24 subdomains, business as usual, from the claims
    (`aiwelfare claims risk/saeri-delphi`); each subdomain linked to the cards that point to it."""
    table = literature.saeri_table(data.load(root))
    names = json.loads((root / MIT_SUMMARY).read_text())["subdomain_names"]
    pointing: dict[str, list[str]] = {}
    for c in spec["cards"]:
        for sub in mit_index.card_index(root, c["risk"])["top_subdomains"]:
            pointing.setdefault(sub["id"], []).append(
                f'<a href="{c["href"]}">{html.escape(c["title"])}</a>'
            )
    levels = literature.SAERI_LEVELS

    def key(k: str) -> list[int]:
        return [int(x) for x in k.split(".")]

    rows = []
    for k in sorted(table, key=key):
        row = table[k]["bau"]
        rows.append(
            f"<tr><td>{html.escape(k)} {html.escape(names.get(k, ''))}</td>"
            + "".join(f"<td>{literature.pct(row[x]['mid'])}</td>" for x in levels)
            + f"<td>{', '.join(pointing.get(k, [])) or '—'}</td></tr>"
        )
    cat = [table[k]["bau"]["catastrophic"]["mid"] for k in table]
    return f"""<table class="saeri">
<thead><tr><th>Subdomain</th>{"".join(f"<th>{x.capitalize()}</th>" for x in levels)}
<th>Cards</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table>
<p class="small">Business as usual. Panel means; each row sums to about 100%. Across the
{len(table)} subdomains, the probability of "catastrophic" runs from {literature.pct(min(cat))}
to {literature.pct(max(cat))}.</p>"""


def lancet_table(root: Path, spec: dict) -> str:
    """The Lancet Commission's threats beside the cards and baselines (`aiwelfare lancet`)."""
    from .dotplot import fmt

    ds = data.load(root)
    t = lancet.table(ds)
    w0, w1 = t["window"]
    href = {c["risk"]: c["href"] for c in spec["cards"]}
    timing = {th: lancet.timing_check(ds, th) for th in lancet.XPT_THREATS}
    ft = lancet.fmt_theirs

    def ours(o: dict) -> str:
        name = html.escape(lancet.ours_name(o))
        if o["kind"] == "card" and o["risk"] in href:
            name = f'<a href="{href[o["risk"]]}">{name}</a>'
        return f"{name}: {html.escape(lancet.ours_value(o))}"

    rows = []
    for r in t["rows"]:
        f, fy = r["full"], r["five_year"]
        five = (
            f'{fmt(fy["dalys"])}&nbsp;† <span class="small">(median forecaster: '
            f"{fmt(fy['median_forecaster'])})</span>"
            if fy["status"] == "computed"
            else "*"
        )
        if r["threat"] in timing:
            adj = {a["key"]: a for a in timing[r["threat"]]["adjusted"]}
            five += (
                f'<br><span class="small">‡ with the forecasters\' own timing: '
                f"{fmt(adj['pessimistic']['low'])}–{fmt(adj['pessimistic']['high'])} "
                f"(median forecaster: {fmt(adj['median']['low'])}–"
                f"{fmt(adj['median']['high'])})</span>"
            )
        rows.append(
            f"<tr><td>{html.escape(r['label'])}</td>"
            f'<td>{ft(f["dalys"])}<br><span class="small">({ft(f["low"])} to '
            f"{ft(f['high'])})</span></td>"
            f"<td>{five}</td>"
            f"<td>{'<br>'.join(ours(o) for o in r['ours'])}</td>"
            f'<td class="small">{html.escape(" ".join(r["scope"].split()))}</td></tr>'
        )
    names = [x["label"].lower() for x in t["largest"]]
    big = f"{', '.join(names[:-1])} and {names[-1]}"
    left = ", ".join(
        f"{x['label'].lower()} ({ft(x['dalys'])}"
        + ("; only a loose link to the labour-displacement card" if "loose" in x["reason"] else "")
        + ")"
        for x in sorted(t["left_out"], key=lambda x: -x["dalys"])
    )
    return f"""<table class="lancet">
<thead><tr><th>Their threat</th><th>Theirs, 2025–2100</th><th>Theirs, {w0}–{w1}</th>
<th>This project, {w0}–{w1}</th><th>How they differ</th></tr></thead>
<tbody>{"".join(rows)}</tbody></table>
<p class="small"><strong>Reading the table.</strong> The Commission's figures are amenable DALYs
for the whole threat, with 95% uncertainty intervals. This project's are DALYs lost (or averted)
over {w0}–{w1}: a card's median and 90% range against AI frozen at 2026 levels, or a baseline.
The columns are set side by side, not compared, and never added.
<strong>†</strong> For malicious use of AI and nuclear conflict the Commission models a constant
yearly risk from forecasters' probabilities, so its own equations give {w0}–{w1}: the figure is for
the pessimistic forecaster behind its headline, with the median forecaster in brackets.
<strong>‡</strong> That even spreading is the Commission's choice. The forecasting tournament its
probabilities come from also asked for 2030 and 2050: read with each group's own answers
(superforecasters and domain experts give the two ends of the range), AI's risk falls mostly after
2030, so its {w0}–{w1} figure is 2–7 times lower; nuclear catastrophe risk does not move much
(<code>aiwelfare lancet --threat malicious-use-of-ai</code>).
<strong>*</strong> For the other threats the Commission publishes only the 2025–2100 total, and
it cannot be divided by years: its plausible best and worst futures start from the same 2025
forecast and pull apart only from 2026, as fast as history allows (for air pollution, over 50
years; claims <code>lancet-commission-ai-055</code>–<code>057</code>), so the gap is small in the
first years. We have requested its results by year from IHME
({t["requested_on"]}).
<strong>Amenable is not attributable.</strong> A baseline here is GBD's burden attributable to a
risk factor: the health lost against a world at the ideal exposure. The Commission's figure for
the same risk is the gap between two realistic futures, both of which keep most of the exposure,
so it is far smaller, especially in the first years; the next table checks the baselines against
the Commission's own attributable burden instead. For malicious use of AI and nuclear conflict,
the Commission's best future has no burden at all, so its figure is the whole expected burden in
a pessimistic forecaster's world (claim <code>lancet-commission-ai-016</code>): the closest
thing it offers to a card's estimate.
<strong>Left out</strong>, because nothing here corresponds to them: {left}. They include the
Commission's three largest threats, {big}.</p>"""


def lancet_baselines_table(root: Path, spec: dict) -> str:
    """Our baselines beside the Commission's reference-scenario attributable burden (Figure 9)."""
    from .dotplot import fmt

    t = lancet.reference_check(data.load(root))
    w0, w1 = t["rows"][0]["theirs_window"]
    rows = "".join(
        f"<tr><td>{html.escape(r['label'][:1].upper() + r['label'][1:])}</td>"
        f"<td>{lancet.fmt_theirs(r['theirs_cumulative'])}</td>"
        f"<td>{fmt(r['theirs_per_year'])}</td>"
        f"<td>{fmt(r['ours_per_year'])}</td>"
        f"<td>{r['ratio']:.2f}</td>"
        f'<td class="small"><code>{r["claim"]}</code></td></tr>'
        for r in t["rows"]
    )
    year = t["rows"][0]["ours_year"]
    return f"""<table class="lancet">
<thead><tr><th>Risk factor (GBD level 2)</th><th>Commission, reference scenario,
{w0}–{w1}</th><th>Theirs, per year (average)</th><th>Ours: GBD {year}, per year</th>
<th>Theirs ÷ ours</th><th>Claim</th></tr></thead>
<tbody>{rows}</tbody></table>
<p class="small"><strong>Reading the table.</strong> Both columns are DALYs attributable to the
risk factor in GBD's sense, worldwide. The Commission's are read from its Figure 9, which prints
no numbers: each value is the length of the bar, read by script from the figure's drawing (exact
to the drawing, but worth checking against IHME's numbers, which we have requested). Its
cumulative figure is spread evenly over its {w1 - w0 + 1} years. A ratio below 1 means the
Commission forecasts the burden to fall over the century, above 1 to rise: in its reference
scenario most risks decline, while high fasting plasma glucose rises (claim
<code>{t["trends_claim"]}</code>). Over {lancet.WINDOW[0]}–{lancet.WINDOW[1]} its burden is close
to today's, so holding GBD {year} for five years is a reasonable yardstick.</p>"""


def related_work_section(root: Path, spec: dict) -> str:
    text = (root / "docs/related-work-tab.md").read_text().replace("REPO/", f"{REPO_URL}/")
    out = markdown(text)
    for marker, fn in (
        ("{{lancet_table}}", lancet_table),
        ("{{lancet_baselines_table}}", lancet_baselines_table),
        ("{{mit_table}}", mit_table),
        ("{{saeri_table}}", saeri_table),
    ):
        table = fn(root, spec)
        out = out.replace(f"<p>{marker}</p>", table).replace(marker, table)
    return out


TABS = (  # the overview page's tabs; every other page links to them (D18, amended 2026-12-14)
    ("results", "Results"),
    ("overview", "Overview"),
    ("left-out", "What is left out"),
    ("references", "References"),
    ("assumptions", "Change the assumptions"),
    ("related-work", "Related work"),
)


def _page(title: str, body: str, spec: dict, depth: int, scripts: str = "") -> str:
    up = "../" * depth
    banners = (
        f'<div class="banner draft">{html.escape(DRAFT_BANNER)} '
        f'(<a href="{REPORT_URL}">read more</a>). {html.escape(DRAFT_BANNER_TAIL)} '
        f'<a href="{ISSUES_URL}">Open an issue</a>.</div>'
    )
    alerts = ""
    if spec["regional"]:
        alerts = f'<div class="banner alert">{html.escape(REGIONAL_BANNER)}</div>'
    banners += alerts
    nav = (
        "<nav>"
        + " · ".join(f'<a href="{up}index.html#{k}">{v}</a>' for k, v in TABS)
        + f' · <a href="{REPO_URL}">GitHub</a></nav>'
    )
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<link rel="stylesheet" href="{up}assets/style.css">
<!-- GENERATED by `aiwelfare build site`. Do not edit: change the data, then rebuild. -->
</head>
<body>
<div class="banners top">{banners}</div>
<header>{nav}</header>
<main>
{body}
</main>
<footer>
<p>Generated by <code>aiwelfare build site</code> from the repository's claims, models and results.
Every number here can be reproduced with the <code>aiwelfare</code> command-line tool.
Baselines: Source: Institute for Health Metrics and Evaluation.</p>
</footer>
{f'<div class="banners">{alerts}</div>' if alerts else ""}
{scripts}
</body>
</html>
"""


def _table(rows: list[dict], cols: list[str]) -> str:
    head = "".join(f"<th>{html.escape(c)}</th>" for c in cols)
    body = "".join(
        "<tr>" + "".join(f"<td>{_inline(r.get(c, ''))}</td>" for c in cols) + "</tr>" for r in rows
    )
    return f"<table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>"


def index_page(root: Path, spec: dict, excluded: list[dict], refs: list[dict]) -> str:
    cf = spec["default_counterfactual"]
    default = explorer.State()
    svg = explorer.forest_svg(explorer.canonical_rows(spec, cf), spec["baselines"], spec, default)

    def cf_label(k: str, v: str) -> str:
        if any(k in c["counterfactuals"] for c in spec["cards"]) or not spec["cards"]:
            return html.escape(v)
        return f'{html.escape(v)} <span class="small">(no card models this yet)</span>'

    cf_radios = "".join(
        f'<label><input type="radio" name="cf" value="{k}"{" checked" if k == cf else ""} disabled> '
        f"{cf_label(k, v)}</label>"
        for k, v in spec["counterfactuals"].items()
    )
    not_captured = "".join(
        f"<li><strong>{html.escape(c['title'])}</strong>: "
        + " · ".join(html.escape(n["text"]) for n in c["not_captured"])
        + f' (<a href="{c["href"]}#what-this-number-leaves-out">card</a>)</li>'
        for c in spec["cards"]
        if c["not_captured"]
    ) or (
        "<li>The cards so far are triage estimates, which do not list these yet; each "
        "triage card says instead what a full card would add.</li>"
        if spec["cards"]
        else "<li>No card exists yet; each card lists what its number leaves out.</li>"
    )
    cuts = roadmap_table(root, "Not covered: scope cuts")
    planned = roadmap_table(root, "The cards")
    titles = {}  # roadmap card names (in bold) → card pages
    for c in spec["cards"]:
        for r in planned:
            name = r["Card"].strip("*")
            if c["title"].lower().startswith(name.lower().split(" (")[0]):
                titles[r["Card"]] = c["href"]
    group = ""
    for r in planned:  # the roadmap leaves the group cell blank under its first row
        group = r["Group (D7)"] or group
        r["Group"] = group
        # The roadmap's status column holds working notes; readers get the stage only.
        r["Status"] = (
            "On the chart (triage)" if r["Status"].startswith("Triage built") else "Planned"
        )
        r["href"] = titles.get(r["Card"], "")
        if r["Card"] in titles:  # link the cards that have pages
            r["Card"] = f"[{r['Card']}]({titles[r['Card']]})"
    # Same order as the chart's rows under the default comparison (groups, then by size)
    chart_order = [
        row["href"]
        for _, members in explorer.ordered(explorer.canonical_rows(spec, cf))
        for row in members
    ]
    planned.sort(
        key=lambda r: chart_order.index(r["href"]) if r["href"] in chart_order else len(chart_order)
    )
    # A column whose cells are all the same says nothing.
    cols = ["Group", "Card", "Components"]
    if len({r["Status"] for r in planned}) > 1:
        cols.append("Status")
    commands = "\n".join(explorer.whatif_commands(default, spec)) or "aiwelfare --help"
    excluded_note = ""
    if excluded:
        excluded_note = (
            "<p class='small'>Built but not shown: "
            + "; ".join(f"{html.escape(e['risk'])} ({html.escape(e['reason'])})" for e in excluded)
            + ".</p>"
        )
    tabs = "".join(f'<a href="#{k}">{v}</a>' for k, v in TABS)
    body = f"""
<h1>The health impact of AI, 2026–2031, card by card</h1>
<p class="lede">{LEDE}</p>
<nav class="tabs" aria-label="Sections of this page">{tabs}</nav>

<div class="tab-panel" id="results">
<h2 id="chart-heading">Results</h2>
<section id="explorer">
<div class="controls">
  <fieldset><legend>Compared with (counterfactual)</legend>{cf_radios}</fieldset>
</div>
<div class="banner settings settings-banner" hidden></div>
<div id="status" class="status">Showing the default chart. The explorer is loading
Python in your browser (about 10&nbsp;MB, once). If this page was opened as a file, the chart and
cards work but the sliders need the folder served: <code>python -m http.server --directory site</code>,
then open <code>http://localhost:8000</code>.</div>
<figure id="chart" class="chart">{svg}</figure>
<div id="not-modelled"></div>
<details class="reproduce" open>
<summary>Reproduce this chart with the CLI</summary>
<pre class="cmd"><code id="commands">{html.escape(commands)}</code></pre>
<p class="small">When you change a setting, the chart is recomputed in your browser with the
repository's own model code (Pyodide {PYODIDE_VERSION}, same seed and number of draws as the CLI),
so it matches these commands. Your settings are saved in the page's web address: copy it to share
or come back to exactly this chart.</p>
</details>
</section>

<section id="planned">
<h2>The cards</h2>
{_table(planned, cols)}
{excluded_note}
</section>
</div>

<div class="tab-panel" id="overview">
{ABOUT_SECTION}
</div>

<div class="tab-panel" id="left-out">
<section id="not-covered">
<h2>Not covered: scope cuts</h2>
<p>These pathways have no card. They are not estimated here, so they are not on the chart.</p>
{_table(cuts, list(cuts[0].keys()))}
</section>

<section id="not-captured">
<h2>Not captured in DALYs</h2>
<p>Harms that fall inside a card but that its DALY number leaves out.</p>
<ul>{not_captured}</ul>
</section>
</div>

<div class="tab-panel" id="references">
{references_section(refs)}
</div>

<div class="tab-panel" id="assumptions">
<h2>Change the assumptions</h2>
<p><strong>What a slider does.</strong> Fixing an input means every simulated future uses your
value, as <code>aiwelfare whatif --set</code> does. Its uncertainty is gone (see
<a href="#why-a-range">why each estimate is a range</a>), so the bar usually
narrows; what remains comes from the other inputs. Inputs are listed by how much they move the
estimate, largest first (★ = top three, from <code>aiwelfare cruxes</code>); the cards are in
the chart's order. The chart below the sliders updates as you change them, under the comparison
chosen on the <a href="#results">Results</a> tab.</p>
<div id="sliders" class="sliders"><p class="status" id="sliders-note">The sliders appear once
Python has loaded in your browser. If this page was opened as a file, they need the folder served:
<code>python -m http.server --directory site</code>, then open
<code>http://localhost:8000</code>.</p></div>
<div class="banner settings settings-banner" hidden></div>
<figure id="chart-assumptions" class="chart">{svg}</figure>
</div>

<div class="tab-panel" id="related-work">
{related_work_section(root, spec)}
</div>
"""
    scripts = (
        f'<script src="{PYODIDE_URL}pyodide.js" integrity="{PYODIDE_SRI}" '
        'crossorigin="anonymous" defer></script>\n'
        '<script src="assets/explorer.js" defer></script>\n'
        '<script src="assets/tabs.js"></script>'
    )
    # Card links open in a new tab, so readers keep their place here (maintainer, 2026-12-21).
    body = re.sub(
        r'<a href="(cards/[^"]+)">', r'<a href="\1" target="_blank" rel="noopener">', body
    )
    return _page("AI and health: overview", body, spec, 0, scripts)


def card_page(root: Path, c: dict, spec: dict, src_dir: Path) -> str:
    md = (src_dir / "card.md").read_text()
    md = md.replace(
        "![Quantile dotplot](dotplot.svg)", f"![Quantile dotplot]({c['risk']}-dotplot.svg)"
    ).replace(literature.SITE_URL, "../")  # links to the published site stay on this copy
    body = markdown(md)
    w0, w1 = c["window"]
    body = (
        f'<p class="small">Card built by <code>aiwelfare build card risk/{c["risk"]}</code>; '
        f"DALYs {w0}–{w1}, compared with {html.escape(c['counterfactual_label'])}. "
        f'Switch the comparison in the <a href="../index.html#results">Results</a> tab, or '
        f'<a href="../index.html#assume-{c["risk"]}">change this card\'s assumptions</a>.</p>\n'
        + body
    )
    return _page(c["title"], f'<article class="card">{body}</article>', spec, 1)


# ---- build ---------------------------------------------------------------------------


def _clean(out: Path) -> None:
    if out.exists():
        if not (out / MARKER).exists() and any(out.iterdir()):
            raise FileExistsError(
                f"{out} exists and was not generated by aiwelfare; not touching it"
            )
        shutil.rmtree(out)
    out.mkdir(parents=True)
    (out / MARKER).write_text("Generated by `aiwelfare build site`. Never edit by hand.\n")


def _write_assets(out: Path) -> None:
    (out / "assets").mkdir()
    for name in ("style.css", "explorer.js", "tabs.js"):
        text = resources.files("aiwelfare.site_assets").joinpath(name).read_text()
        (out / "assets" / name).write_text(text)


def _write_python(ds, out: Path, spec: dict) -> list[str]:
    files = []
    pkg = resources.files("aiwelfare")
    for name in PY_PACKAGE_FILES:
        dest = out / "py/aiwelfare" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(pkg.joinpath(name).read_text())
        files.append(f"aiwelfare/{name}")
    for c in spec["cards"]:
        dest = out / "py" / c["model_path"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text((ds.root / c["model_path"]).read_text())
        files.append(c["model_path"])
    return files


def build_one(root: Path, out: Path, allow_regional: bool = False) -> dict:
    ds = data.load(root)
    cards, excluded = select_cards(root, allow_regional)
    spec = build_spec(ds, cards, allow_regional)
    _clean(out)
    _write_assets(out)
    spec["py_files"] = _write_python(ds, out, spec)
    spec["chart_order"] = [  # the default chart's rows, top to bottom: the sliders follow it
        r["risk"]
        for _, members in explorer.ordered(
            explorer.canonical_rows(spec, spec["default_counterfactual"])
        )
        for r in members
    ]
    (out / "data").mkdir()
    (out / "data/spec.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
    (out / "data/claims.json").write_text(
        json.dumps(claims_for_browser(ds, spec), indent=1, ensure_ascii=False) + "\n"
    )
    (out / "index.html").write_text(index_page(root, spec, excluded, references(ds, spec)))
    (out / "cards").mkdir()
    for c in cards:
        src_dir = cardmod.output_dir(ds, c["risk"])
        shutil.copyfile(src_dir / "dotplot.svg", out / "cards" / f"{c['risk']}-dotplot.svg")
        (out / "cards" / f"{c['risk']}.html").write_text(card_page(root, c, spec, src_dir))
    for cf in explorer.COUNTERFACTUALS:  # the canonical charts, one per comparison, for citing
        svg = explorer.forest_svg(
            explorer.canonical_rows(spec, cf), spec["baselines"], spec, explorer.State(cf)
        )
        (out / f"overview-{cf}.svg").write_text(svg)
    return {
        "output": str(out),
        "cards": [c["risk"] for c in cards],
        "excluded": excluded,
        "regional": allow_regional,
    }


def build(root: Path, out: Path | None = None, allow_regional: bool = False) -> dict:
    """site/: every global card in results/."""
    out = out or root / "site"
    if allow_regional and out.resolve() == (root / "site").resolve():
        raise ValueError("a build with non-global cards must go elsewhere than site/ (use --out)")
    res = build_one(root, out, allow_regional=allow_regional)
    return {"site": res, "counterfactual_default": explorer.DEFAULT_COUNTERFACTUAL}
