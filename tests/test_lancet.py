"""The Lancet Commission's AI figure over the cards' window (src/aiwelfare/lancet.py), and the
whole-row quote check for compressed data files (src/aiwelfare/quotes.py)."""

from __future__ import annotations

import gzip
import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from aiwelfare import data, lancet, quotes
from aiwelfare.cli import app

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def win():
    return lancet.window(data.load(ROOT))


def test_window_matches_the_commissions_annualisation(win):
    """Five years of the Commission's constant yearly risk (eq. 117-118), from the claims."""
    for row in win["rows"]:
        for event in ("catastrophe", "extinction"):
            P = row["by_2100"][event]
            assert row["window"][event] == pytest.approx(1 - (1 - P) ** (5 / 75))


def test_window_dalys_are_deaths_times_remaining_life_expectancy(win):
    lbar = [v["mean_remaining_life_expectancy"] for v in win["per_year"].values()]
    for row in win["rows"]:
        w = row["window"]
        assert min(lbar) * w["deaths"] <= w["dalys"] <= max(lbar) * w["deaths"]
    pess, med = (r["window"] for r in win["rows"])
    assert pess["dalys"] > med["dalys"] > 0


def test_mean_remaining_life_expectancy_is_within_the_table(win):
    xs, ys, ids = lancet.life_table(data.load(ROOT))
    assert xs[0] == 0 and len(ids) == len(xs)
    for v in win["per_year"].values():
        assert ys[-1] < v["mean_remaining_life_expectancy"] < ys[0]
        assert 8e9 < v["population"] < 9e9


def test_lancet_command_json_matches_module(win):
    out = CliRunner().invoke(app, ["lancet", "--threat", "malicious-use-of-ai", "--json"])
    assert out.exit_code == 0, out.output
    assert json.loads(out.output)["rows"][1]["window"]["dalys"] == pytest.approx(
        win["rows"][1]["window"]["dalys"]
    )


def test_threat_table_follows_the_mapping():
    """Every threat of Table 2 is either in the table or left out with a reason; the five-year
    figure exists exactly for the constant-risk threats; nothing is summed."""
    t = lancet.table(data.load(ROOT))
    shown = {r["threat"] for r in t["rows"]}
    left = {r["threat"] for r in t["left_out"]}
    assert not shown & left and len(shown | left) == 17
    for r in t["rows"]:
        assert ("dalys" in r["five_year"]) == (r["threat"] in lancet.HAZARD)
        assert r["ours"]
    assert t["largest_left_out"]  # obesity, education, inequality (maintainer, 2026-12-18)
    out = CliRunner().invoke(app, ["lancet", "--json"])
    assert out.exit_code == 0, out.output
    assert [r["threat"] for r in json.loads(out.output)["rows"]] == [r["threat"] for r in t["rows"]]


def test_reference_check_covers_every_baseline_and_matches_its_claims():
    """Each baseline has one Figure 9 claim beside it; per-year values are the cumulative figure
    over the claim's own years, and the ratio is theirs over ours; the CLI and the site show it."""
    ds = data.load(ROOT)
    t = lancet.reference_check(ds)
    assert {r["baseline"] for r in t["rows"]} == set(ds.baselines)
    for r in t["rows"]:
        c = ds.claims[r["claim"]]
        years = c["time_window"]["end"] - c["time_window"]["start"] + 1
        assert r["theirs_per_year"] == pytest.approx(c["value"]["point"] * 1e6 / years)
        assert r["ours_per_year"] == ds.baselines[r["baseline"]]["dalys_per_year"]
        assert r["ratio"] == pytest.approx(r["theirs_per_year"] / r["ours_per_year"])
        assert 0.3 < r["ratio"] < 3  # same quantity, so the same order of magnitude
    out = CliRunner().invoke(app, ["lancet", "--json"])
    assert out.exit_code == 0, out.output
    assert json.loads(out.output)["reference_check"]["rows"] == json.loads(json.dumps(t["rows"]))
    from aiwelfare import site

    html_out = site.lancet_baselines_table(ROOT, {"cards": []})
    for r in t["rows"]:
        assert r["claim"] in html_out


def test_compressed_data_quotes_must_be_whole_rows(tmp_path):
    f = tmp_path / "table.csv.gz"
    with gzip.open(f, "wt") as g:
        g.write("a,b\n1,900,World,2027,642333.9\n")
    assert quotes.is_compressed_text(f)
    found = quotes.rows_found([f], {"1,900,World,2027,642333.9", "1,900,World", "2,1"})
    assert found == {"1,900,World,2027,642333.9"}
    assert quotes.rows_found([tmp_path / "absent.csv.gz"], {"x"}) is None


def test_timing_check_reproduces_even_spreading_and_the_horizon_answers():
    """Even spreading over the window matches window(); a group whose answers follow a constant
    yearly risk gets a ratio near 1; the adjusted range brackets the groups' ratios."""
    ds = data.load(ROOT)
    t = lancet.timing_check(ds, "malicious-use-of-ai")
    n = 75
    for g in t["groups"]:
        for kind in ("catastrophe", "extinction"):
            x = g[kind]
            assert x["window_even"] == pytest.approx(1 - (1 - x["by"][2100]) ** (5 / n))
            assert x["ratio"] == pytest.approx(x["window_own"] / x["window_even"])
    p = 0.01  # constant yearly risk: by 2030 (8 years from 2023) and by 2050 (28 years)
    own = lancet._window_from_horizons(1 - (1 - p) ** 8, 1 - (1 - p) ** 28, 2023)
    assert own == pytest.approx(1 - (1 - p) ** 5)
    for a in t["adjusted"]:
        assert 0 < a["low"] <= a["high"] < a["dalys"]  # every AI ratio is below 1
    out = CliRunner().invoke(app, ["lancet", "--threat", "nuclear-conflict", "--json"])
    assert out.exit_code == 0, out.output
    assert "timing_check" in json.loads(out.output)
