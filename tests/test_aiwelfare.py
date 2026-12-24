"""Tests: schemas, engine, CLI contract (D10), cards (D4), net cards (D17), triage (D18), quotes.

The invented mock data (D13) was removed on 2026-12-03; tests use real cards, all triage
estimates (D18), with bio misuse as the tail-dominated risk. Full cards (D4) are phase 2
(VISION.md, scope decision 6): the D4 renderer is tested on the environmental-footprint card
with its stage set to full in the test only (fixture `as_full_card`).
"""

from __future__ import annotations

import dataclasses
import json
import shutil
from pathlib import Path

import numpy as np
import pytest
import yaml
from typer.testing import CliRunner

from aiwelfare import card, check, data, dotplot, engine, literature, mit_index, site
from aiwelfare.cli import TRIAGE_BANNER, app

ROOT = Path(__file__).resolve().parents[1]
REAL = "risk/environmental-footprint"  # a triage card; rendered as a full D4 card by `as_full_card`
TAIL = "risk/bio-misuse"  # a triage card, tail-dominated
TRIAGE_RISKS = (
    "bio-misuse",
    "chatbots-mental-health",
    "autonomous-vehicles",
    "labour-displacement",
    "cyber-health-infrastructure",
    "conflict-power",
    "biomedical-research",
    "clinical-ai",
    "environmental-footprint",
)
runner = CliRunner()


# ---- validation ------------------------------------------------------------------


def test_repository_is_valid():
    assert data.validate(ROOT) == []


@pytest.fixture
def scratch(tmp_path):
    """A copy of the repo's data tree, safe to break.

    Annexed files missing from this clone are dangling symlinks; they are skipped.
    """
    for d in ("sources", "claims"):
        shutil.copytree(
            ROOT / d,
            tmp_path / d,
            ignore=shutil.ignore_patterns("*.pdf", "build"),
            ignore_dangling_symlinks=True,
        )
    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "decisions.md").write_text("")
    (tmp_path / "pyproject.toml").write_text("")
    return tmp_path


def _edit(path: Path, **changes):
    d = yaml.safe_load(path.read_text())
    d.update(changes)
    path.write_text(yaml.safe_dump(d, sort_keys=False, allow_unicode=True))


def test_rejects_long_quote(scratch):
    f = scratch / "claims/environmental-footprint/environmental-footprint-001.yaml"
    _edit(f, quote=" ".join(["word"] * 25))
    assert any("must be under 25" in p for p in data.validate(scratch))


def test_rejects_invented_data(scratch):
    f = scratch / "claims/environmental-footprint/environmental-footprint-001.yaml"
    _edit(f, mock=True)  # the field D13 used; any unknown key is rejected
    assert any("'mock' was unexpected" in p for p in data.validate(scratch))


def test_rejects_assumption_without_rationale(scratch):
    f = scratch / "claims/environmental-footprint/environmental-footprint-040.yaml"
    d = yaml.safe_load(f.read_text())
    del d["rationale"]
    f.write_text(yaml.safe_dump(d, sort_keys=False))
    assert any("rationale" in p for p in data.validate(scratch))


def test_rejects_unknown_source(scratch):
    f = scratch / "claims/environmental-footprint/environmental-footprint-001.yaml"
    _edit(f, source="no-such-source")
    assert any("unknown source" in p for p in data.validate(scratch))


def test_every_model_parameter_cites_existing_claims():
    ds = data.load(ROOT)
    for risk in TRIAGE_RISKS:
        m = engine.Model.load(ds, risk)  # raises KeyError on unknown claims
        assert all(p.claims for p in m.params)


# ---- engine ----------------------------------------------------------------------


@pytest.mark.parametrize("risk", ["environmental-footprint", "bio-misuse"])
def test_seeded_runs_are_reproducible(risk):
    m = engine.Model.load(data.load(ROOT), risk)
    a, _ = m.run("frozen-2026", n=5000, seed=7)
    b, _ = m.run("frozen-2026", n=5000, seed=7)
    c, _ = m.run("frozen-2026", n=5000, seed=8)
    assert np.array_equal(a, b)
    assert not np.array_equal(a, c)


@pytest.mark.parametrize(
    "v, expected", [(1, "10⁰"), (3_000, "10³"), (3_200, "10⁴"), (72_611, "10⁵"), (0.002, "10⁻³")]
)
def test_power_of_ten_rounds_to_nearest_on_a_log_scale(v, expected):
    """D18: the order of magnitude is the nearest power of ten (switching at about 3.16×10ⁿ)."""
    assert dotplot.power_of_ten(v) == expected


def test_tail_flag_and_confidence():
    y = np.zeros(1000)
    y[-10:] = 1e6
    s = engine.summarise(y)
    assert s["tail_dominated"] and s["share_zero"] == 0.99
    assert engine.confidence(s, [])["level"] == "low"
    s2 = engine.summarise(np.full(1000, 5.0))
    assert not s2["tail_dominated"]


def test_frozen_is_below_no_ai_for_air_pollution():
    ds = data.load(ROOT)
    m = engine.Model.load(ds, "environmental-footprint")
    assert m.run("frozen-2026", n=5000)[0].mean() < m.run("no-ai", n=5000)[0].mean()


# ---- CLI contract ------------------------------------------------------------------

JSON_COMMANDS = [
    ["validate"],
    ["sources", REAL],
    ["claims", REAL],
    ["claims", REAL, "--param", "dc_case"],
    ["show", REAL],
    ["dist", REAL],
    ["cruxes", REAL],
    ["whatif", REAL, "--set", "dc_case=0.5"],
    ["breakdown", REAL],
    ["model", REAL],
    ["work", REAL, "--refs"],
    ["work", "--kind", "workload-scheduling"],
    ["refs", REAL, "--work", "workload-scheduling"],
    ["not-captured", REAL, "--refs"],
    ["index", REAL],
    ["index", REAL, "--text"],
    ["index", "entry/52.02.03"],
    ["log", REAL],
    ["check-quotes", TAIL],
    ["sample-check", "--seed", "1", "--size", "3"],
    ["show", TAIL],
    ["dist", TAIL],
    ["breakdown", TAIL],
    ["compare", TAIL, "baseline/air-pollution"],
    ["compare", TAIL, REAL],
    ["flip", TAIL, REAL],
    ["stress", REAL],
    ["show", "risk/chatbots-mental-health"],
    ["dist", "risk/chatbots-mental-health", "--component", "therapy"],
]


@pytest.mark.parametrize("args", JSON_COMMANDS, ids=lambda a: " ".join(a[:2]))
def test_every_command_supports_json(args):
    r = runner.invoke(app, [*args, "--json"])
    assert r.exit_code == 0, r.output
    payload = json.loads(r.output)
    assert isinstance(payload, dict)


@pytest.mark.parametrize(
    "args", [["dist", REAL], ["cruxes", REAL], ["show", REAL], ["show", TAIL], ["dist", TAIL]]
)
def test_real_outputs_are_not_labelled_invented(args):
    r = runner.invoke(app, args)
    assert "INVENTED" not in r.output


def test_sample_check_is_reproducible_and_draws_sourced_claims():
    """The human check's sample (docs/human-check.md): same seed, same claims; no assumptions."""
    args = ["sample-check", "--seed", "7", "--size", "5", "--json"]
    a = json.loads(runner.invoke(app, args).output)["rows"]
    b = json.loads(runner.invoke(app, args).output)["rows"]
    c = json.loads(runner.invoke(app, [*args[:2], "8", *args[3:]]).output)["rows"]
    ids = [r["claim"] for r in a]
    assert ids == [r["claim"] for r in b] and ids != [r["claim"] for r in c]
    assert len(set(ids)) == 5
    ds = data.load(ROOT)
    assert all(ds.claims[i]["source"] and ds.claims[i]["claim_type"] != "assumption" for i in ids)


def test_sample_check_weights_cards_equally():
    w = check.weights(data.load(ROOT), "frozen-2026", n=2_000, seed=1)
    per_card = {}
    for row in w.values():
        per_card[row["risk"]] = per_card.get(row["risk"], 0) + row["weight"]
    assert set(per_card) == set(check.risks(data.load(ROOT)))
    assert all(abs(v - 1 / len(per_card)) < 1e-9 for v in per_card.values())


def test_numeric_outputs_state_counterfactual():
    for cmd in (["dist", REAL], ["cruxes", REAL], ["whatif", REAL, "--set", "dc_case=0.5"]):
        out = runner.invoke(app, cmd).output
        assert "Compared with: AI frozen at 2026 levels" in out


def test_unmodelled_counterfactual_is_refused():
    r = runner.invoke(app, ["dist", REAL, "--counterfactual", "open-only"])
    assert r.exit_code != 0 and "not modelled" in r.output


# ---- cards ---------------------------------------------------------------------------

D4_HEADINGS = [
    "## Is this big?",
    "## Why it might be much bigger, or much smaller",
    "## Which AI does it come from?",
    "## What kinds of work target this risk?",
    "## What this number leaves out",
    "For checking",
]


@pytest.fixture
def as_full_card(monkeypatch):
    """Phase 2 (VISION.md, scope decision 6): no published card is a full D4 card yet. To keep
    the D4 renderer tested, this fixture serves the environmental-footprint card's own prose with
    its stage set to full. The repository's card stays triage."""
    real = card.load_card_source

    def full(ds, risk):
        cs = real(ds, risk)
        if risk == REAL.removeprefix("risk/"):
            cs = dataclasses.replace(cs, meta={**cs.meta, "stage": "full"})
        return cs

    monkeypatch.setattr(card, "load_card_source", full)


def test_card_has_d4_sections_in_order_with_commands(as_full_card):
    ds = data.load(ROOT)
    risk = REAL.removeprefix("risk/")
    assert card.card_stage(ds, risk) == "full"
    a = card.analyse(ds, risk, with_changelog=False)
    text = card.render(a, card.load_card_source(ds, risk))
    pos = [text.index(h) for h in D4_HEADINGS]
    assert pos == sorted(pos)
    # every section ends with dig-deeper commands
    sections = text.split("\n## ")[1:]
    assert all("```\naiwelfare " in s for s in sections)


@pytest.mark.parametrize("risk", TRIAGE_RISKS)
def test_index_entries_match_the_mapping_summary(risk):
    """D3: a card's counts are those of the mapping's summary (the Related work tab's table)."""
    ix = mit_index.card_index(ROOT, risk)
    summary = json.loads((ROOT / mit_index.SUMMARY).read_text())
    d = summary["destination_detail"].get(
        f"card:{risk}", {"entries": 0, "frameworks": 0, "top_subdomains": []}
    )
    assert ix["entries"] == d["entries"] == len(ix["list"])
    assert ix["frameworks"] == d["frameworks"]
    assert ix["frameworks_total"] == summary["frameworks"]
    assert [s["entries"] for s in ix["top_subdomains"]] == [n for _, n in d["top_subdomains"]]


def test_cards_show_index_summary_and_collapsed_list(as_full_card):
    ds = data.load(ROOT)
    risk = REAL.removeprefix("risk/")
    a = card.analyse(ds, risk, with_changelog=False)
    full = card.render(a, card.load_card_source(ds, risk))
    triage = card.render(
        card.analyse(ds, "clinical-ai", with_changelog=False),
        card.load_card_source(ds, "clinical-ai"),
    )
    for text in (full, triage):
        assert "frameworks** in the MIT AI Risk Repository" in text
        assert "<details>\n<summary>All " in text
        assert "`aiwelfare index risk/" in text
    assert "### Index" in full
    assert "### Relevant entries in the MIT AI Risk Repository" in triage
    page = site.markdown(triage)  # the site shows the list collapsed, as a table
    assert "<details>\n<summary>All 13 entries</summary>\n<table>" in page
    r = runner.invoke(app, ["index", "risk/biomedical-research", "--json"])
    assert json.loads(r.output)["entries"] == 0  # the repository lists only harms


def test_index_entry_shows_its_text_page_and_reference():
    """`aiwelfare index entry/<key>`: the database's text with pages, and the framework."""
    e = mit_index.entry(ROOT, "52.02.03")  # Maham2023, politically motivated misuse
    assert e["description"].startswith('"General purpose AI models could exacerbate')
    assert e["page"] == "31" and len(e["additional"]) == 4
    assert e["reference"]["title"].startswith("Governing General Purpose AI")
    assert "CC BY 4.0" in e["source"]
    out = runner.invoke(app, ["index", "entry/46.02.02"]).output  # description is "-"
    assert "none in the database" in out
    r = runner.invoke(app, ["index", "entry/99.99.99"])
    assert r.exit_code != 0 and "no entry" in r.output


def test_every_mapped_entry_has_text_and_a_reference():
    rows = mit_index._rows(ROOT)
    texts = mit_index.texts(ROOT)
    refs = json.loads((ROOT / mit_index.FRAMEWORKS).read_text())["frameworks"]
    papers = {f["paper_id"] for f in refs.values()}
    assert {r["key"] for r in rows} == set(texts)
    assert {r["paper_id"] for r in rows} <= papers
    summary = json.loads((ROOT / mit_index.SUMMARY).read_text())
    assert summary["frameworks"] == len({r["paper_id"] for r in rows})


def test_entry_text_stays_off_the_cards():
    """The database's text is for the CLI only (maintainer, 2026-12-10), not cards or site."""
    for risk in TRIAGE_RISKS:
        ix = mit_index.card_index(ROOT, risk)
        assert all("description" not in e for e in ix["list"])


@pytest.mark.parametrize("risk", TRIAGE_RISKS)
def test_committed_cards_are_current(risk):
    """Generated cards are never hand-edited: committed outputs must match a fresh build."""
    path = ROOT / "results" / risk / "card.json"
    if not path.exists():
        pytest.skip(f"{path} not built yet")
    ds = data.load(ROOT)
    fresh = card.analyse(ds, risk, with_changelog=False)
    stored = json.loads(path.read_text())["summary"]
    new = json.loads(json.dumps(fresh["summary"]))
    if "components" in stored:  # net cards (D17): compare each component's numbers too
        for k, c in stored.pop("components").items():
            n = new["components"][k]
            assert c.pop("dotplot_quantiles") == pytest.approx(n.pop("dotplot_quantiles"))
            assert {k2: v for k2, v in c.items() if not isinstance(v, str)} == pytest.approx(
                {k2: v for k2, v in n.items() if not isinstance(v, str)}
            )
        new.pop("components")
    assert stored.pop("dotplot_quantiles") == pytest.approx(new.pop("dotplot_quantiles"))
    assert {k: v for k, v in stored.items() if not isinstance(v, list | str)} == pytest.approx(
        {k: v for k, v in new.items() if not isinstance(v, list | str)}
    )
    assert {k: v for k, v in stored.items() if isinstance(v, list | str)} == {
        k: v for k, v in new.items() if isinstance(v, list | str)
    }


# ---- net cards (D17) -------------------------------------------------------------------

NET_MODEL = """
import numpy as np
from aiwelfare.engine import Param, uniform

RISK = "toy-net"
TITLE = "Toy net card"
WINDOW = (2027, 2031)
COUNTERFACTUALS = {"no-ai": "No modern AI"}
NOT_MODELLED = {}
COMPONENTS = {"good": ("benefit", "a benefit"), "bad": ("harm", "a harm")}

def params(ds):
    return [
        Param("gain", "benefit size", [], uniform(100, 1000), "toy"),
        Param("loss", "harm size", [], uniform(10, 2000), "toy"),
    ]

def simulate(x, counterfactual):
    return {"good": x["gain"], "bad": x["loss"]}
"""


@pytest.fixture
def net_model(tmp_path):
    path = tmp_path / "toy_net.py"
    path.write_text(NET_MODEL)
    import importlib.util

    spec = importlib.util.spec_from_file_location("toy_net", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return engine.Model(mod, mod.params(None), path)


def test_net_is_harms_minus_benefits(net_model):
    comps, x = net_model.run_components("no-ai", n=2000)
    y, _ = net_model.run("no-ai", n=2000)
    assert np.allclose(y, x["loss"] - x["gain"])
    assert np.allclose(net_model.run("no-ai", n=2000, component="good")[0], x["gain"])
    assert (y < 0).any() and (y > 0).any()  # straddles zero


def test_net_summary_reports_components_and_sign(net_model):
    comps, _ = net_model.run_components("no-ai", n=5000)
    s = engine.summarise_net(net_model, comps)
    assert set(s["components"]) == {"good", "bad"}
    assert s["components"]["good"]["role"] == "benefit"
    assert 0 < s["share_net_harm"] < 1
    assert s["p05"] < 0 < s["p95"]
    assert s["tail_dominated"] == any(c["tail_dominated"] for c in s["components"].values())


def test_net_cruxes_are_absolute_and_component_cruxes_are_ratios(net_model):
    rows = engine.cruxes(net_model, "no-ai", n=2000)
    assert all(r["swing_kind"] == "absolute" for r in rows)
    loss = next(r for r in rows if r["param"] == "loss")
    assert loss["swing"] == pytest.approx(loss["ev_high"] - loss["ev_low"])
    assert rows[0]["param"] == "loss"  # wider range, bigger absolute swing
    comp = engine.cruxes(net_model, "no-ai", n=2000, component="bad")
    assert all(r["swing_kind"] == "ratio" for r in comp)
    conf = engine.confidence(engine.summarise(np.ones(10)), rows)
    assert conf["level"] in {"low", "medium", "high"}


def test_net_component_must_be_magnitude(net_model):
    net_model.module.simulate = lambda x, cf: {"good": -x["gain"], "bad": x["loss"]}
    with pytest.raises(ValueError, match="magnitude"):
        net_model.run("no-ai", n=100)


def test_signed_dotplot_mirrors_log_axis():
    from aiwelfare import dotplot

    q = [-1e5, -1e4, -1e3, 0, 1e3, 1e4] + [-5e3] * 14
    zeros, neg, pos, (lo, hi) = dotplot._signed_layout(q, 2)
    assert zeros == 1 and sum(neg.values()) == 17 and sum(pos.values()) == 2
    assert (lo, hi) == (3, 5)
    svg = dotplot.svg_signed(q, "t")
    assert "net benefit" in svg and "net harm" in svg
    assert "net benefit" in dotplot.text_signed(q)
    assert dotplot.fmt_net(-33000) == "33k averted" and dotplot.fmt_net(1200) == "1.2k lost"


# ---- triage estimates (D18) ----------------------------------------------------------

BASELINE = [{"dalys_window": 1e9}]  # threshold for "plausibly large": 1e9 / 1,000 = 1e6


def _summary(p05, median, p95, share_net_harm=0.0):
    return {"p05": p05, "median": median, "p95": p95, "share_net_harm": share_net_harm}


@pytest.mark.parametrize(
    "summary,is_net,verdict",
    [
        (_summary(1e2, 1e3, 1e4), False, "small"),  # upper end below the threshold
        (_summary(1e5, 1e6, 1e7), False, "plausibly large"),  # spans two orders
        (_summary(1e4, 1e6, 1e7), False, "unknown"),  # spans three orders
        (_summary(0, 1e6, 1e7), False, "unknown"),  # nothing happens in 5%+ of futures
        (_summary(1e1, 1e2, 1e3), False, "small"),  # small wins over a wide span
        (_summary(-3e6, -1e6, 2e6, share_net_harm=0.3), True, "unknown"),  # direction unsettled
        (_summary(-3e6, -1e6, -5e5, share_net_harm=0.02), True, "plausibly large"),
    ],
)
def test_triage_verdict(summary, is_net, verdict):
    assert card.triage_verdict(summary, BASELINE, is_net)["verdict"] == verdict


@pytest.mark.parametrize("risk", TRIAGE_RISKS)
def test_triage_card_is_one_screen_and_labelled(risk):
    ds = data.load(ROOT)
    assert card.card_stage(ds, risk) == "triage"
    a = card.analyse(ds, risk, with_changelog=False)
    assert a["stage"] == "triage" and a["confidence"]["level"] == "low"
    assert a["triage"]["verdict"] in {"plausibly large", "small", "unknown"}
    assert a["triage"]["deciding_assumption"]["param"] == a["cruxes"][0]["param"]
    cs = card.load_card_source(ds, risk)
    text = card.render(a, cs)
    assert text.count(card.TRIAGE_TOP) == 2  # top and bottom
    assert "(triage)" in text and cs.meta["full_card_would_add"][0] in text
    assert "## Is this big?" not in text  # not a D4 card
    assert ("Tail-dominated" in text) == a["summary"]["tail_dominated"]  # D11 stays visible
    assert ("**Components**" in text) == (a["kind"] == "net")


@pytest.mark.parametrize(
    "args",
    [
        ["dist", TAIL],
        ["cruxes", TAIL],
        ["whatif", TAIL, "--set", "progress_2031=0.5"],
        ["claims", TAIL],
        ["compare", TAIL, "baseline/air-pollution"],
        ["flip", TAIL, REAL],
    ],
    ids=lambda a: a[0],
)
def test_triage_outputs_carry_the_banner(args):
    r = runner.invoke(app, args)
    assert r.exit_code == 0, r.output
    assert TRIAGE_BANNER in r.output
    assert json.loads(runner.invoke(app, [*args, "--json"]).output)["stage"] == "triage"


def test_full_cards_carry_no_triage_banner(as_full_card):
    for args in (["dist", REAL], ["show", REAL]):
        assert TRIAGE_BANNER not in runner.invoke(app, args).output
    assert json.loads(runner.invoke(app, ["dist", REAL, "--json"]).output)["stage"] == "full"


# ---- quote checking ------------------------------------------------------------------


def test_normalise_ignores_layout_but_not_wording():
    from aiwelfare.quotes import normalise

    page = "a 17% relative de-\n crease in “in-hospital”   mortality"
    assert normalise('a 17% relative decrease in "in-hospital" mortality') in normalise(page)
    assert normalise("a 18% relative decrease") not in normalise(page)
    from aiwelfare.quotes import skeleton

    assert skeleton("1.45 −2.13 near-facility") in skeleton("1.45−2.13 near-\nfacility")
    assert skeleton("1.45 −2.14") not in skeleton("1.45−2.13")


def _statuses(root, risk):
    from aiwelfare import quotes

    return {r["claim"]: r["status"] for r in quotes.check(data.load(root), risk)}


def test_check_quotes_finds_missing_and_unchecked(scratch):
    page = scratch / "sources" / "baidu-2026-apollo-go-uber-dubai" / "release.html"
    page.unlink(missing_ok=True)  # the annex symlink, if this clone has the file
    page.write_text("<p>including over 240 million fully driverless autonomous kilometers</p>")
    assert _statuses(scratch, "autonomous-vehicles")["autonomous-vehicles-005"] == "found"
    _edit(
        scratch / "claims/autonomous-vehicles/autonomous-vehicles-005.yaml",
        quote="including over 250 million fully driverless autonomous kilometers",
    )
    assert _statuses(scratch, "autonomous-vehicles")["autonomous-vehicles-005"] == "missing"
    page.unlink()
    assert _statuses(scratch, "autonomous-vehicles")["autonomous-vehicles-005"] == "unchecked"


def test_stress_test_pins_the_cards_own_ranges():
    """`stress` (docs/checking.md, section III): its unpinned run is the published verdict, the
    decider is pinned at the values `cruxes` uses, and only speculative inputs are pinned."""
    from aiwelfare import stress

    ds = data.load(ROOT)
    risk = "labour-displacement"
    res = stress.stress_test(ds, risk, n=20_000)
    model = engine.Model.load(ds, risk)
    rows = engine.cruxes(model, "frozen-2026")
    top = rows[0]
    assert res["deciding"]["param"] == top["param"]
    assert res["deciding"]["low"]["fixed"] == {top["param"]: top["settings"]["low"]}
    assert res["deciding"]["high"]["fixed"] == {top["param"]: top["settings"]["high"]}
    spec = {r["param"] for r in rows if r["basis"] == "speculation"}
    assert set(res["speculation"]["params"]) == spec
    assert set(res["speculation"]["down"]["fixed"]) == spec
    assert res["speculation"]["down"]["expected_value"] <= res["published"]["expected_value"]
    assert res["speculation"]["up"]["expected_value"] >= res["published"]["expected_value"]
    published = json.loads((ROOT / "results" / risk / "card.json").read_text())["triage"]
    full = stress.stress_test(ds, risk)
    assert full["published"]["verdict"] == published["verdict"]


def test_stress_changed_flags_only_differing_verdicts():
    from aiwelfare import stress

    run = {"verdict": "small"}
    res = {
        "published": run,
        "deciding": {"low": run, "high": {"verdict": "plausibly large"}},
        "speculation": {"down": run, "up": None},
    }
    assert stress.changed(res) == {
        "deciding_low": False,
        "deciding_high": True,
        "speculation_down": False,
        "speculation_up": False,
    }


# ---- outreach report (docs/outreach/report.qmd) ---------------------------------------------


def test_report_numbers_come_from_the_cards():
    """The report's tables and counts are read from the generated cards, not typed in."""
    from aiwelfare import report

    r = report.load(ROOT)
    assert {c["risk"] for c in r["cards"]} == set(TRIAGE_RISKS)
    order = [report.VERDICT_ORDER[c["triage"]["verdict"]] for c in r["cards"]]
    assert order == sorted(order)
    inv = report.inventory(r)
    assert inv["params"] == sum(len(c["params"]) for c in r["cards"])
    assert sum(inv["params_by_basis"].values()) == inv["params"]
    assert inv["threshold"] == pytest.approx(inv["smallest_baseline"] / 1000)
    table = report.estimates_table(r).splitlines()
    assert len(table) == 2 + len(TRIAGE_RISKS)
    bio = r["by_id"]["bio-misuse"]
    assert report.fmt(bio["summary"]["median"]) in "\n".join(table)
    assert sum(report.verdict_counts(r).values()) == len(TRIAGE_RISKS)


def test_report_whatif_matches_the_cli():
    from aiwelfare import report

    r = report.load(ROOT)
    w = report.whatif(r, "bio-misuse", {"progress_2031": 0.05})
    out = json.loads(
        runner.invoke(app, ["whatif", TAIL, "--set", "progress_2031=0.05", "--json"]).output
    )
    assert w["median"] == pytest.approx(out["yours"]["median"])


def test_report_flowcharts_use_the_repository_counts():
    from aiwelfare import flowcharts, report

    r = report.load(ROOT)
    inv = report.inventory(r)
    c = flowcharts.search_counts(ROOT)
    assert (c["claims"], c["speculation"], c["cited"]) == (
        inv["claims"],
        inv["speculation_claims"],
        inv["sources"],
    )
    # Figure 1, panel c: invented points are labelled, and missing studies raise the average.
    assert "invented points" in flowcharts.funnel_plot()
    every = flowcharts.funnel_points()
    published = [(e, se) for e, se in every if se < 0.1 or e > 0.3]

    def average(points):
        return sum(e / se**2 for e, se in points) / sum(1 / se**2 for _, se in points)

    assert average(published) > average(every) + 0.05
    svg = flowcharts.search_flow(ROOT)
    assert svg.startswith("<svg") and f"{c['claims']} claims" in svg
    m = flowcharts.mapping_counts(ROOT)
    summary = json.loads((ROOT / mit_index.SUMMARY).read_text())
    assert m["entries"] == summary["entries"] and m["frameworks"] == summary["frameworks"]
    assert m["on_cards"] <= sum(n for _, n in m["per_card"])  # an entry can go to two cards
    svg = flowcharts.mapping_flow(ROOT)
    assert f"{m['entries']:,} MIT entries" in svg and f"Not mapped: {m['not_mapped']}" in svg


@pytest.mark.parametrize(
    "v, kind, expected",
    [(2_000, "risk", "2.0k"), (2_000, "benefit", "2.0k averted"), (-2_000, "net", "2.0k averted"),
     (2_000, "net", "2.0k lost")],
)
def test_report_states_direction(v, kind, expected):
    from aiwelfare import report

    assert report.dalys(v, kind) == expected


def _triage_md(ds, risk):
    a = card.analyse(ds, risk, n=2_000, with_changelog=False)
    return a, card.render(a, card.load_card_source(ds, risk))


def test_triage_card_section_order_and_literature():
    """D18, amended 2026-12-14: sources before what a full card would add, then the three works
    of previous literature in the maintainer's order, each linked to the Related work tab."""
    ds = data.load(ROOT)
    a, md = _triage_md(ds, "conflict-power")
    order = [
        "## Why it might be much bigger, or much smaller",
        "## Sources",
        "## What a full card would add",
        "## Complementary perspectives in previous literature",
        "### The *Lancet* Commission on 21st-century threats to health",
        "### Relevant entries in the MIT AI Risk Repository",
        "### Related estimates within Saeri et al.",
    ]
    at = [md.index(h) for h in order]
    assert at == sorted(at)
    assert "## In the MIT AI Risk Repository" not in md
    for k in ("lancet", "mit", "saeri"):
        assert f"({literature.RELATED[k]})" in md
    # The Commission's threats beside this card (2026-12-18): war and nuclear, each by pathway.
    threats = a["literature"]["lancet"]["threats"]
    assert {t["threat"]: t["pathway"] for t in threats} == {
        "conventional-conflict": "war",
        "nuclear-conflict": "nuclear",
    }
    assert "| Nuclear conflict (claim `lancet-commission-ai-037`) |" in md
    assert "requested from IHME" in md and "has not yet been assessed" not in md
    # Saeri's numbers come from claims, with the caveat claims cited next to them.
    sub = a["literature"]["saeri"]["subdomains"][0]
    cat = sub["scenarios"]["bau"]["catastrophic"]
    assert ds.claims[cat["claim"]]["value"]["interval"]["mid"] == cat["mid"]
    assert literature.pct(cat["mid"]) in md
    assert all(f"`{c}`" in md for c in literature.SAERI_CAVEATS)
    assert "cannot be compared with this card's DALYs" in md


def test_literature_for_a_benefit_card_with_no_rated_subdomain():
    ds = data.load(ROOT)
    a, md = _triage_md(ds, "biomedical-research")
    assert a["literature"]["saeri"]["subdomains"] == []
    assert "No MIT subdomain of this card was rated" in md


def test_literature_command_matches_the_card():
    res = runner.invoke(app, ["literature", "risk/chatbots-mental-health", "--json"])
    assert res.exit_code == 0, res.output
    out = json.loads(res.output)
    ds = data.load(ROOT)
    assert out["saeri"] == literature.saeri(ds, "chatbots-mental-health")
    assert out["saeri"]["not_rated"] == ["X.1"]
    assert [t["threat"] for t in out["lancet"]["threats"]] == ["poor-mental-health"]


def test_verdict_grid_matches_the_stress_test():
    """The report's dot grid: every changed verdict is marked, unknown has no direction, and the
    cards are ordered by how often their verdict changes."""
    from aiwelfare import report

    r = report.load(ROOT)
    keys = ("deciding_low", "deciding_high", "speculation_down", "speculation_up")
    results = report.stress_all(r)
    grid = {row["risk"]: row for row in report.verdict_grid(r, results)}
    assert len(grid) == len(r["cards"])
    for res in results:
        row = grid[res["risk"]]
        assert row["cells"][0]["verdict"] == r["by_id"][res["risk"]]["triage"]["verdict"]
        for key, cell in zip(keys, row["cells"][1:], strict=True):
            assert (cell["changed"] if cell else False) == res["changed"][key]
        for c in filter(None, row["cells"]):
            assert (c["verdict"] == "unknown") == (c["direction"] is None)
    changes = [row["changes"] for row in grid.values()]
    assert changes == sorted(changes, reverse=True)
