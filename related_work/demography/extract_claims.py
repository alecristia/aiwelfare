"""Demographic inputs as claims: GBD 2023's reference life table and the UN's population by age.

Writes claims/demography/:
  demography-101 ... -124  remaining life expectancy at each exact age of GBD 2023's theoretical
                           minimum risk life table (source ihme-gbd-2023-tmrlt), one claim per row;
  demography-201 ... -305  world population on 1 July by five-year age group, 2027-2031, UN World
                           Population Prospects 2024, medium variant (source
                           un-2024-wpp-population-by-age): 200 + (year - 2027) * 21 + group number
                           (1 = 0-4 ... 21 = 100+).

IDs follow from the data, so a rerun rewrites the same files. Each quote is the whole CSV row the
value was read from, which `aiwelfare check-quotes` matches line by line. Values are copied as the
files give them (life expectancy in years; population in thousands); nothing is converted.

Used by src/aiwelfare/lancet.py, which puts the Lancet Commission's AI figure on this repo's
window. Run from the repository root through `datalad run`:

  datalad run -m "Extract GBD reference life table and UN world population as claims" \
    --input sources/ihme-gbd-2023-tmrlt --input sources/un-2024-wpp-population-by-age \
    --output claims/demography \
    "uv run python related_work/demography/extract_claims.py"
"""

from __future__ import annotations

import csv
import gzip
from pathlib import Path

TMRLT = Path(
    "sources/ihme-gbd-2023-tmrlt/IHME_GBD_2023_DEMOGRAPHICS_1950_2023_TMRLT_Y2025M06D09.csv"
)
WPP = Path("sources/un-2024-wpp-population-by-age/WPP2024_PopulationByAge5GroupSex_Medium.csv.gz")
OUT = Path("claims/demography")
YEARS = range(2027, 2032)
WORLD = "900"  # LocID
GROUPS = [f"{a}-{a + 4}" for a in range(0, 100, 5)] + ["100+"]
TODAY = "2026-12-18"
BY = (
    "Script related_work/demography/extract_claims.py (written by Claude Code, Opus 5.5), "
    "for review"
)
NOTE = "Row of the CSV quoted (a data file has no prose). Value read by script, not by hand."


def q(s: str) -> str:
    """YAML single-quoted string."""
    return "'" + s.replace("'", "''") + "'"


def write(cid: str, lines: list[str]) -> None:
    (OUT / f"{cid}.yaml").write_text("\n".join([f"id: {cid}", "risk: demography", *lines]) + "\n")


def life_table() -> int:
    raw = TMRLT.read_text().splitlines()
    assert raw[0] == "Age,Life Expectancy", raw[0]
    for i, line in enumerate(raw[1:], start=1):
        age, ex = line.split(",")
        locator = f"{TMRLT.name}, row Age = {age}, column Life Expectancy"
        desc = (
            f"Remaining life expectancy at exact age {age} in the GBD 2023 theoretical minimum "
            "risk (reference) life table, the life expectancy GBD counts as lost for a death at "
            "that age."
        )
        write(
            f"demography-{100 + i:03d}",
            [
                "claim_type: estimate",
                "source: ihme-gbd-2023-tmrlt",
                "locator:",
                f"  table: {q(locator)}",
                f"quote: {q(line)}",
                "quantity: reference_life_expectancy",
                f"description: {q(desc)}",
                "value:",
                f"  point: {float(ex)}",
                "units: years",
                "geography: global",
                "time_window:",
                "  start: 2023",
                "  end: 2023",
                "  per: year",
                "counterfactual: not-applicable",
                "conditions: The same table for every location, sex and year.",
                "evidence_type: measured-data",
                "evidence_basis: modelled",
                "tags:",
                f"- age/{age}",
                f"notes: {q(NOTE)}",
                f"extracted_by: {BY}",
                f"extracted_on: '{TODAY}'",
            ],
        )
    return len(raw) - 1


def population() -> int:
    n = 0
    with gzip.open(WPP, "rt", encoding="utf-8-sig", newline="") as f:
        header = f.readline().rstrip("\r\n")
        cols = header.split(",")
        for line in f:
            if not line.startswith("1,900,"):  # the World rows come first
                if n:
                    break
                continue
            row = dict(zip(cols, next(csv.reader([line])), strict=True))
            assert row["LocID"] == WORLD and row["Variant"] == "Medium", row
            year = int(row["Time"])
            if year not in YEARS:
                continue
            grp = row["AgeGrp"]
            g = GROUPS.index(grp) + 1
            cid = f"demography-{200 + (year - YEARS[0]) * len(GROUPS) + g:03d}"
            locator = (
                f"{WPP.name}, row Location = World, Variant = Medium, Time = {year}, "
                f"AgeGrp = {grp}; column PopTotal"
            )
            desc = (
                f"World population aged {grp} on 1 July {year}, both sexes "
                "(UN projection, medium variant)."
            )
            write(
                cid,
                [
                    "claim_type: estimate",
                    "source: un-2024-wpp-population-by-age",
                    "locator:",
                    f"  table: {q(locator)}",
                    f"quote: {q(line.rstrip(chr(13) + chr(10)))}",
                    "quantity: world_population_by_age",
                    f"description: {q(desc)}",
                    "value:",
                    f"  point: {float(row['PopTotal'])}",
                    "units: thousands of people",
                    "geography: global",
                    "time_window:",
                    f"  start: {year}",
                    f"  end: {year}",
                    "  per: year",
                    "counterfactual: not-applicable",
                    "conditions: Medium variant of the projections.",
                    "evidence_type: measured-data",
                    "evidence_basis: modelled",
                    "tags:",
                    f"- year/{year}",
                    f"- age/{row['AgeGrpStart']}",
                    f"notes: {q(NOTE + ' The value is the last column, PopTotal.')}",
                    f"extracted_by: {BY}",
                    f"extracted_on: '{TODAY}'",
                ],
            )
            n += 1
    assert n == len(YEARS) * len(GROUPS), n
    return n


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    print(f"{life_table()} life-table claims, {population()} population claims -> {OUT}/")
