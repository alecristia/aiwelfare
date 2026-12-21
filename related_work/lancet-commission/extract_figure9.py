"""The Lancet Commission's reference-scenario burden by risk factor (main text, Figure 9) as claims.

Figure 9 (p. 1617) shows cumulative DALYs attributable to GBD level-2 risk factors, worldwide,
2025-2100, in the Commission's reference scenario, as stacked bars; the numbers are not printed.
The figure is vector graphics, so this script reads each bar from the PDF's drawing instructions
instead of from pixels:

  scale      the x positions of the axis labels "0" and "25" (billion DALYs), taken as the centres
             of the label text; the "10" label is checked against the scale
  bar        the rectangles on the bar's row (matched to its label by vertical position):
             value = (right end - zero) - (zero - left end), in billions, so segments drawn left
             of zero (negative attributable burden) count against the total

Writes claims/lancet-commission-ai/lancet-commission-ai-049 ... -054, one per risk factor that
has a baseline here (BASELINES). IDs are fixed, so a rerun rewrites the same files. Values are
rounded to 10 million DALYs: the drawing is more precise than the figure is meant to be read.

Run from the repository root through `datalad run` (needs pdfplumber, fetched by uv for this run
only; it is not a dependency of the package):

  datalad run -m "Read the Lancet Commission's Figure 9 (reference burden by risk) as claims" \
    --input sources/lancet-2026-commission-21-health \
    --output claims/lancet-commission-ai \
    "uv run --with pdfplumber python related_work/lancet-commission/extract_figure9.py"
"""

from __future__ import annotations

from pathlib import Path

import pdfplumber

PDF = Path("sources/lancet-2026-commission-21-health/PIIS0140673626017149.pdf")
PAGE = 15  # PDF page; printed page 1617
OUT = Path("claims/lancet-commission-ai")
TODAY = "2026-12-21"
BY = (
    "Script related_work/lancet-commission/extract_figure9.py (written by Claude Code, Opus 5.5), "
    "for review"
)
# Figure 9's row label -> (claim number, this repo's baseline ID)
BASELINES = {
    "Air pollution": (49, "air-pollution"),
    "Malnutrition": (50, "child-maternal-malnutrition"),
    "High fasting plasma glucose": (51, "high-fasting-plasma-glucose"),
    "High blood pressure": (52, "high-systolic-blood-pressure"),
    "Tobacco": (53, "tobacco"),
    "WASH": (54, "unsafe-wash"),
}
CHART_BOTTOM = 372  # points from the top of the page: the axis labels sit just below
LABEL_RIGHT = 150  # row labels end left of this x


def q(s: str) -> str:
    return "'" + s.replace("'", "''") + "'"


def read_bars() -> tuple[dict[str, float], dict]:
    page = pdfplumber.open(PDF).pages[PAGE - 1]
    words = page.extract_words()
    ticks = {
        w["text"]: (w["x0"] + w["x1"]) / 2
        for w in words
        if CHART_BOTTOM < w["top"] < CHART_BOTTOM + 5 and w["text"] in {"0", "10", "25"}
    }
    zero, per_billion = ticks["0"], (ticks["25"] - ticks["0"]) / 25
    check = (ticks["10"] - zero) / per_billion
    assert abs(check - 10) < 0.05, f"axis label 10 sits at {check:.3f}"
    labels: dict[float, list[str]] = {}
    for w in words:
        if w["x1"] < LABEL_RIGHT and w["top"] < CHART_BOTTOM:
            labels.setdefault(round(w["top"], 1), []).append(w["text"])
    rows = {" ".join(v): top for top, v in labels.items()}
    bars = {}
    for name in BASELINES:
        top = rows[name]
        rects = [r for r in page.rects if abs(r["top"] - (top - 1.3)) < 3 and r["height"] < 15]
        assert rects, name
        left = min(r["x0"] for r in rects)
        right = max(r["x1"] for r in rects)
        bars[name] = ((right - zero) - max(0.0, zero - left)) / per_billion
    return bars, {"zero": zero, "per_billion": per_billion, "check_10": check}


def main() -> None:
    bars, scale = read_bars()
    for name, (n, baseline) in BASELINES.items():
        cid = f"lancet-commission-ai-{n:03d}"
        value = round(bars[name] * 100) * 10  # million DALYs, to the nearest 10 million
        lines = [
            f"id: {cid}",
            "risk: lancet-commission-ai",
            "claim_type: estimate",
            "source: lancet-2026-commission-21-health",
            "locator:",
            "  page: 1617 (PDF p. 15)",
            f"  figure: {q(f'Figure 9, bar {name} (total of all causes)')}",
            f"quote: {q(name)}",
            "quantity: reference_attributable_dalys_by_risk_2025_2100",
            "description: "
            + q(
                "The Commission's reference scenario: cumulative DALYs attributable to "
                f"{name.lower()} (a GBD level-2 risk factor), worldwide, 2025-2100."
            ),
            "value:",
            f"  point: {value}",
            "units: million DALYs, cumulative",
            "geography: global",
            "time_window:",
            "  start: 2025",
            "  end: 2100",
            "  per: period",
            "counterfactual: not-applicable",
            "conditions: "
            + q(
                "Reference scenario (most likely future); attributable burden, i.e. against the "
                "theoretical minimum exposure, as in GBD. No uncertainty interval is shown."
            ),
            "evidence_type: epidemiological-model",
            "evidence_basis: modelled",
            "tags:",
            "- figure-9",
            f"- baseline/{baseline}",
            "notes: "
            + q(
                "Row label quoted (a figure has no prose). The figure prints no numbers: the value "
                "is the bar's length, read by script from the PDF's vector drawing (axis labels 0 "
                f"and 25 at x = {scale['zero']:.2f} and "
                f"{scale['zero'] + 25 * scale['per_billion']:.2f} pt; the label 10 falls at "
                f"{scale['check_10']:.3f}), rounded to 10 million. Worth checking against IHME's "
                "own numbers, which were requested in December 2026."
            ),
            f"extracted_by: {BY}",
            f"extracted_on: '{TODAY}'",
        ]
        (OUT / f"{cid}.yaml").write_text("\n".join(lines) + "\n")
        print(f"{cid}  {name:28s} {value:>6d} million DALYs")


if __name__ == "__main__":
    main()
