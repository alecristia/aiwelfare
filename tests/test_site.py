"""Tests for the static site and explorer (D6, D8, D10, D18; docs/tasks/website-and-explorer.md).

They run on the real cards in results/: four triage cards (D18), one of them a net card (D17) and
one a benefit, and the US-only air-pollution card, which must not appear.
"""

from __future__ import annotations

import hashlib
import html
import json
import re
import shlex
import subprocess
import sys
from pathlib import Path

import pytest
from typer.testing import CliRunner

from aiwelfare import data, explorer, site
from aiwelfare.cli import app

ROOT = Path(__file__).resolve().parents[1]
runner = CliRunner()
NET, BENEFIT, TAIL = "chatbots-mental-health", "autonomous-vehicles", "bio-misuse"


@pytest.fixture(scope="module")
def built(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("site") / "site"
    site.build(ROOT, out)
    return out


def _spec(out: Path) -> dict:
    return json.loads((out / "data/spec.json").read_text())


def _card(spec: dict, risk: str) -> dict:
    return next(c for c in spec["cards"] if c["risk"] == risk)


# ---- which cards appear ----------------------------------------------------------------


def test_every_global_card_in_results_appears(built):
    spec = _spec(built)
    shown = {c["risk"] for c in spec["cards"]}
    index = (built / "index.html").read_text()
    for p in (ROOT / "results").glob("*/card.json"):
        c = json.loads(p.read_text())
        assert (c["risk"] in shown) == (c["geography"] == "global"), c["risk"]
        if c["geography"] == "global":
            assert f'href="cards/{c["risk"]}.html"' in index  # a row on the chart
            assert (built / f"cards/{c['risk']}.html").exists()
            for cf in explorer.COUNTERFACTUALS:
                assert c["risk"] in (built / f"overview-{cf}.svg").read_text()


def test_no_us_only_card_and_no_invented_data(built):
    spec = _spec(built)
    assert all(c["geography"] == "global" for c in spec["cards"])
    for f in [built / "index.html", *built.glob("overview-*.svg"), *built.glob("cards/*")]:
        text = f.read_text()
        assert "data-centre-air-pollution.html" not in text, f
        assert "INVENTED" not in text and "MOCK" not in text, f
    assert not (built / "demo").exists()


def test_regional_build_cannot_overwrite_site():
    with pytest.raises(ValueError):
        site.build(ROOT, ROOT / "site", allow_regional=True)


# ---- the chart (D6, D17, D18) ------------------------------------------------------------


def test_net_card_gets_a_mirrored_axis(built):
    spec = _spec(built)
    assert explorer.signed_axis(spec)
    svg = (built / "overview-frozen-2026.svg").read_text()
    assert "net benefit (DALYs averted, log)" in svg and "net harm in" in svg
    x = explorer.scale(3, 9, True)
    assert x(-1e5) < x(0) < x(1e5) and abs((x(1e5) - x(0)) - (x(0) - x(-1e5))) < 1e-9


def _zero_x(svg: str) -> float:
    """Centre of the signed axis's zero column."""
    m = re.search(
        r'<rect x="([0-9.]+)" y="[0-9.]+" width="32" height="[0-9.]+" fill="#f2f2f2"', svg
    )
    return float(m.group(1)) + explorer.COL


def _median_x(svg: str, risk: str) -> float:
    """x of the median dot in the row that links to `risk`."""
    row = svg.split(f'href="cards/{risk}.html"', 1)[1]
    return float(re.search(r'<circle cx="([0-9.]+)"', row).group(1))


def test_baselines_are_drawn_on_the_harm_side_only(built):
    svg = (built / "overview-frozen-2026.svg").read_text()
    assert "For scale: well-known health risks" in svg
    for m in re.finditer(r'<line x1="([0-9.]+)"[^>]*stroke="#7a7a7a"', svg):
        assert float(m.group(1)) > _zero_x(svg)  # burdens: no mirrored copy on the benefit side


def test_benefit_card_sits_on_the_benefit_side_of_a_mirrored_axis(built):
    svg = (built / "overview-frozen-2026.svg").read_text()
    zero = _zero_x(svg)
    assert _median_x(svg, BENEFIT) < zero  # DALYs averted: left of zero
    for risk in (TAIL, "labour-displacement"):
        assert _median_x(svg, risk) > zero  # DALYs lost: right of zero


def test_benefit_side_runs_only_as_far_as_benefits_reach():
    # Same width per decade on both sides; the benefit side stops at its own top decade.
    x = explorer.scale(2, 10, True, hi_neg=7)
    assert x(-1e3) < x.zero < x(1e3)
    assert abs((x(1e5) - x(1e4)) - (x(-1e4) - x(-1e5))) < 1e-9
    assert x(-1e7) == explorer.LABEL_W + 20  # the benefit side's end is the plot's left edge
    assert x(-1e9) == x(-1e7)  # clamped, never drawn past the axis


def test_chart_legend_wording_of_2026_12_21(built):
    """No per-row tobacco ratios (the cards give them); the median's symbol in the key; log
    scale named on the axis labels."""
    svg = (built / "overview-frozen-2026.svg").read_text()
    assert "of tobacco<" not in svg and "Dot: median" not in svg
    assert "○ median · ◇ expected value" in svg and "(DALYs lost, log)" in svg
    assert "overlapping, not additive" not in svg and "single assumption" not in svg


def test_triage_rows_are_tagged(built):
    spec = _spec(built)
    assert all(c["stage"] == "triage" for c in spec["cards"])  # all four are triage (D18)
    svg = (built / "overview-frozen-2026.svg").read_text()
    for c in spec["cards"]:
        row = svg.split(f'href="cards/{c["risk"]}.html"', 1)[1].split("</a>", 1)[0]
        assert ">triage · " in row, c["risk"]
    assert svg.count('fill="#fff" stroke=') >= len(spec["cards"])  # hollow median dots
    assert "a triage estimate, order of magnitude only" in svg  # the legend line
    # A translucent grey watermark drawn last, over the rows and group bands, so every
    # screenshot or crop carries it (maintainer, 2026-12-21).
    tail = svg.rsplit('href="cards/', 1)[1]
    assert f">{explorer.WATERMARK}<" in tail and 'fill="#555" fill-opacity=' in tail


# ---- URL state (D6) ---------------------------------------------------------------------

_CATEGORY = "Fatal crashes per mile in Waymo's cities (Waymo benchmark)"


@pytest.mark.parametrize(
    "state",
    [
        explorer.State(),
        explorer.State("no-ai"),
        explorer.State("no-ai", {TAIL: {"deaths_scenario_author": "1e06"}}),
        explorer.State(
            "frozen-2026",
            {BENEFIT: {"death_rate_source": _CATEGORY}, NET: {"causal_share": "0.25"}},
        ),
    ],
)
def test_url_round_trip(built, state):
    spec = _spec(built)
    q = explorer.encode(state)
    back, problems = explorer.decode(q, spec)
    assert problems == []
    assert back.to_dict() == state.to_dict()
    assert explorer.encode(back) == q
    assert (q == "") == state.is_default


def test_url_numbers_survive_query_string_parsing(built):
    spec = _spec(built)
    s, _ = explorer.decode(f"{TAIL}.deaths_scenario_author=1000000", spec)
    q = explorer.encode(s)
    assert "+" not in q  # "+" would read back as a space
    assert explorer.decode(q, spec)[0].settings == {TAIL: {"deaths_scenario_author": "1e06"}}


def test_url_rejects_unknown_settings(built):
    s, problems = explorer.decode(
        f"cf=nope&{TAIL}.nope=1&{BENEFIT}.death_rate_source=x", _spec(built)
    )
    assert s.is_default and len(problems) == 3


def test_old_filter_addresses_still_open(built):
    """The filters were removed (2026-12-08); an address that has one shows the canonical chart."""
    s, problems = explorer.decode("filter=tail&filter=ml", _spec(built))
    assert s.is_default and len(problems) == 2


# ---- the explorer computes what the CLI computes (D10) ----------------------------------

_BROWSER_CHECK = """
import json, sys
root = sys.argv[1]
sys.path.insert(0, root + "/py")
from aiwelfare import explorer as ex
assert ex.__file__.startswith(root), ex.__file__   # the site's copies, as the browser loads them
spec = json.load(open(root + "/data/spec.json"))
E = ex.Explorer(spec, json.load(open(root + "/data/claims.json")), root + "/py")
out = {"diffs": E.check_defaults(), "views": {}}
for q in sys.argv[2:]:
    state = ex.decode(q, spec)[0]
    out["views"][q] = {r["risk"]: r["summary"] for r in ex.compute(E.models, spec, state)}
print(json.dumps(out))
"""


def _browser(root: Path, *queries: str) -> dict:
    proc = subprocess.run(
        [sys.executable, "-I", "-B", "-c", _BROWSER_CHECK, str(root), *queries],
        capture_output=True,
        text=True,
        check=True,
    )
    return json.loads(proc.stdout)


def test_explorer_defaults_equal_cli(built):
    res = _browser(built, "", "cf=no-ai")
    assert res["diffs"] == []
    for q, cf in (("", "frozen-2026"), ("cf=no-ai", "no-ai")):
        for risk in (TAIL, NET):
            cli = json.loads(
                runner.invoke(app, ["dist", f"risk/{risk}", "-c", cf, "--json"]).output
            )["summary"]
            mine = res["views"][q][risk]
            for k in ("expected_value", "median", "p05", "p95", "tail_dominated"):
                assert mine[k] == cli[k], (q, risk, k)


def test_explorer_equals_whatif_on_a_net_card(built):
    q = explorer.encode(explorer.State("no-ai", {NET: {"causal_share": "0.5"}}))
    mine = _browser(built, q)["views"][q][NET]
    args = ["--set", "causal_share=0.5", "-c", "no-ai", "--json"]
    cli = json.loads(runner.invoke(app, ["whatif", f"risk/{NET}", *args]).output)["yours"]
    for k in ("expected_value", "median", "p05", "p95", "share_net_harm"):
        assert mine[k] == cli[k], k


def test_explorer_equals_whatif_with_a_categorical_setting(built):
    q = explorer.encode(explorer.State("no-ai", {BENEFIT: {"death_rate_source": _CATEGORY}}))
    mine = _browser(built, q)["views"][q][BENEFIT]
    args = ["--set", f"death_rate_source={_CATEGORY}", "-c", "no-ai", "--json"]
    cli = json.loads(runner.invoke(app, ["whatif", f"risk/{BENEFIT}", *args]).output)["yours"]
    for k in ("expected_value", "median", "p05", "p95"):
        assert mine[k] == cli[k], k


def test_whatif_commands_reproduce_settings(built):
    spec = _spec(built)
    s, _ = explorer.decode(
        explorer.encode(explorer.State(settings={BENEFIT: {"death_rate_source": _CATEGORY}})),
        spec,
    )
    cmds = explorer.whatif_commands(s, spec)
    av = next(c for c in cmds if f"risk/{BENEFIT}" in c)
    assert shlex.split(av) == [
        "aiwelfare",
        "whatif",
        f"risk/{BENEFIT}",
        "--set",
        f"death_rate_source={_CATEGORY}",
        "--counterfactual",
        "frozen-2026",
    ]
    assert f"aiwelfare dist risk/{TAIL} --counterfactual frozen-2026" in cmds


def test_static_chart_is_the_explorer_at_default(built):
    """The canonical chart (from card.json) and the explorer's default chart are identical."""
    code = (
        "import json,sys; sys.path.insert(0, sys.argv[1]); from aiwelfare import explorer as ex;"
        "spec=json.load(open(sys.argv[2]+'/data/spec.json'));"
        "E=ex.Explorer(spec, json.load(open(sys.argv[2]+'/data/claims.json')), sys.argv[1]);"
        "print(json.dumps({cf: E.update('' if cf==ex.DEFAULT_COUNTERFACTUAL else 'cf='+cf)['svg']"
        " for cf in ex.COUNTERFACTUALS}))"
    )
    proc = subprocess.run(
        [sys.executable, "-I", "-B", "-c", code, str(built / "py"), str(built)],
        capture_output=True,
        text=True,
        check=True,
    )
    svgs = json.loads(proc.stdout)
    for cf, svg in svgs.items():
        assert svg == (built / f"overview-{cf}.svg").read_text(), cf
        assert "YOUR SETTINGS" not in svg  # a counterfactual is canonical; parameters are not


# ---- pages and reproducibility ----------------------------------------------------------


def test_every_page_carries_the_draft_banner(built):
    # Permanently (maintainer, 2026-12-18): no page may look citable, and each says who made it.
    pages = list(built.glob("*.html")) + list(built.glob("cards/*.html"))
    assert len(pages) > 1
    for page in pages:
        text = page.read_text()
        assert "Please do not cite these numbers" in text, page.name
        assert "Research by a non-expert and AI" in text and site.REPORT_URL in text, page.name


def test_overview_explains_itself_to_a_cold_reader(built):
    # Readers may arrive without VISION.md: the question, unit, scope and status are on the page.
    index = (built / "index.html").read_text()
    for phrase in (
        "Are you an ML/AI engineer/scientist",
        "prompted by Alex Cristia",
        'id="about"',
        'id="limitations"',
        "Lancet",
        "ourworldindata.org",
        "reference lines",
        "Compared with what",
        "Size only",
        "Never added up",
        "triage estimate",
        "VISION.md",
    ):
        assert phrase in index, phrase
    # No internal shorthand (decision numbers, repo paths) on the overview.
    text = re.sub(r"<[^>]+>", " ", re.sub(r"<script.*?</script>", "", index, flags=re.S))
    assert not re.search(r"\(D\d+\)|docs/roadmap|Modelling decisions", text)
    card = (built / f"cards/{NET}.html").read_text()
    assert "index.html#overview" in card  # the Overview tab holds "What this is"


def test_card_pages_carry_the_tabs_and_link_to_related_work(built):
    """D18, amended 2026-12-14: card pages reach every tab without the back button, and their
    literature section links to the three works on the Related work tab of this copy."""
    page = (built / f"cards/{NET}.html").read_text()
    for k, _ in site.TABS:
        assert f'href="../index.html#{k}"' in page, k
    for anchor in ("related-lancet", "related-mit", "related-saeri"):
        assert f'href="../index.html#{anchor}"' in page, anchor
        assert f'id="{anchor}"' in (built / "index.html").read_text(), anchor
    assert "acristia.org/aiwelfare/index.html" not in page


def test_triage_card_page(built):
    page = (built / f"cards/{NET}.html").read_text()
    assert "TRIAGE ESTIMATE" in page
    assert (built / f"cards/{NET}-dotplot.svg").exists()  # the one-screen page (D18) omits it
    assert '<pre class="cmd">' in page  # dig-deeper commands stay visible


def test_overview_lists_scope_cuts_and_not_captured(built):
    index = (built / "index.html").read_text()
    for cut in ("Loss of control", "Health misinformation", "Disruption of financial institutions"):
        assert cut in index
    cards = _spec(built)["cards"]
    with_items = [c for c in cards if c["not_captured"]]
    for c in with_items:
        assert html.escape(c["not_captured"][0]["text"]) in index
    if not with_items:  # triage cards (D18) list what a full card would add instead
        assert "do not list these yet" in index
    assert "<strong>Chatbots and mental health (net)</strong>: (" not in index  # no empty items
    # Said once, in the chart's own legend, not repeated under it (maintainer, 2026-12-21).
    assert 'class="not-summed"' not in index
    assert explorer.NOT_SUMMED in (built / "overview-frozen-2026.svg").read_text()


def test_file_opened_page_explains_how_to_start_the_explorer(built):
    assert "python -m http.server --directory site" in (built / "index.html").read_text()
    assert 'location.protocol === "file:"' in (built / "assets/explorer.js").read_text()


def _tree(root: Path) -> dict[str, str]:
    return {
        str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(root.rglob("*"))
        if p.is_file()
    }


def test_build_is_deterministic(built, tmp_path):
    again = tmp_path / "site"
    site.build(ROOT, again)
    assert _tree(again) == _tree(built)


def test_cli_build_site_json(tmp_path):
    res = runner.invoke(app, ["build", "site", "--out", str(tmp_path / "s"), "--json"])
    assert res.exit_code == 0, res.output
    payload = json.loads(res.output)
    assert sorted(payload["site"]["cards"]) == sorted(
        c["risk"] for c in _spec(tmp_path / "s")["cards"]
    )
    assert "demo" not in payload
    res = runner.invoke(app, ["build", "site", "--allow-regional", "--json"])
    assert res.exit_code == 1 and "error" in json.loads(res.output)


def test_refuses_to_clear_a_folder_it_did_not_write(tmp_path):
    (tmp_path / "mine.txt").write_text("keep me")
    with pytest.raises(FileExistsError):
        site.build(ROOT, tmp_path)
    assert (tmp_path / "mine.txt").exists()


def test_results_tab_first_chart_above_cards_and_no_filters(built):
    """Results is the first tab, so it shows by default; the chart comes before the card table
    (maintainer, 2026-12-21); no reset link and no open-only option."""
    index = (built / "index.html").read_text()
    for tab in ("overview", "results", "left-out", "references", "assumptions"):
        assert f'<a href="#{tab}">' in index and f'class="tab-panel" id="{tab}"' in index
    assert index.index('<a href="#results">') < index.index('<a href="#overview">')
    assert index.index('id="results"') < index.index('id="chart"') < index.index('id="planned"')
    assert index.index('id="planned"') < index.index('id="using"') < index.index('id="left-out"')
    assert 'class="reset"' not in index and "open-only" not in index
    assert "open-weight" not in index.split('id="about"')[1].split("</section>")[0]
    assert index.index('id="left-out"') < index.index('id="sliders"')
    assert index.index('id="sliders"') < index.index('id="chart-assumptions"')  # inputs first
    assert 'name="filter"' not in index and "Nine cards are planned" not in index
    assert "Why each estimate is a range" in index  # the variability is explained by the sliders
    assert (built / "assets/tabs.js").exists()


def test_card_pages_explain_the_number_first_and_link_claims_to_sources(built):
    for page in sorted(built.glob("cards/*.html")):
        text = page.read_text()
        made, rests = text.index('id="how-the-number-is-made"'), text.index('id="what-it-rests-on"')
        assert made < rests, page.name
        targets = set(re.findall(r'href="#(claim-[\w-]+)"', text))
        anchors = set(re.findall(r'<a id="(claim-[\w-]+)"></a>', text))
        assert targets and targets <= anchors, (page.name, targets - anchors)
        assert "Assumptions (no source" not in text  # the reader-facing label is "speculation"


def test_references_tab_lists_every_source_with_the_cards_that_use_it(built):
    index = (built / "index.html").read_text()
    panel = index[index.index('class="tab-panel" id="references"') :]
    panel = panel[: panel.index('class="tab-panel" id="assumptions"')]
    ds = data.load(ROOT)
    for sid in ds.sources:
        assert f'id="ref-{sid}"' in panel
    # a source a card cites links to that card's sources section
    assert 'href="cards/bio-misuse.html#sources"' in panel


def test_card_table_follows_the_chart_order(built):
    index = (built / "index.html").read_text()
    spec = _spec(built)
    cf = spec["default_counterfactual"]
    chart = [r["href"] for _, m in explorer.ordered(explorer.canonical_rows(spec, cf)) for r in m]
    table = index[index.index('id="planned"') : index.index('id="using"')]
    assert [h for h in re.findall(r'href="(cards/[\w-]+\.html)"', table)] == chart


def test_reader_feedback_of_2026_12_21(built):
    """The report is linked from the lede; card links open a new tab; 'why a range' lives in
    the overview and the sliders link to it; the way back from custom settings lands on Results."""
    index = (built / "index.html").read_text()
    lede = index.split('class="lede">', 1)[1].split("</p>", 1)[0]
    assert "report.pdf" in lede
    assert re.search(r'<a href="cards/[\w-]+\.html">', index) is None  # every card link: new tab
    assert 'href="cards/bio-misuse.html" target="_blank"' in index
    method = index.split('id="method"', 1)[1].split("</section>", 1)[0]
    assert 'id="why-a-range"' in method
    sliders = index.split('class="tab-panel" id="assumptions"', 1)[1]
    assert 'href="#why-a-range"' in sliders and "Why each estimate is a range" not in sliders
    assert "Every setting is in the page address" not in index
    assert (
        'href="index.html#results">Back to the canonical'
        in (built / "assets/explorer.js").read_text()
    )


def test_sliders_follow_the_chart_order(built):
    spec = _spec(built)
    cf = spec["default_counterfactual"]
    rows = [r["risk"] for _, m in explorer.ordered(explorer.canonical_rows(spec, cf)) for r in m]
    assert spec["chart_order"] == rows
    assert "spec.chart_order" in (built / "assets/explorer.js").read_text()
    page = (built / "cards/bio-misuse.html").read_text()
    assert "Switch the comparison in the <a" in page


def test_overview_sections_and_card_method_link(built):
    """Overview: how to use the site, what this is, how the estimates are made, limitations;
    cards link to the overview's explanation of ranges instead of repeating it."""
    index = (built / "index.html").read_text()
    order = [index.index(f'id="{k}"') for k in ("using", "about", "method", "limitations")]
    assert order == sorted(order)
    using = index.split('id="using"', 1)[1].split("</section>", 1)[0]
    assert "Check it yourself" in using and 'href="#references"' in using
    assert 'href="#related-work"' in using
    page = (built / "cards/conflict-power.html").read_text()
    assert 'href="../index.html#why-a-range"' in page
    assert "Each input below is uncertain" not in page
