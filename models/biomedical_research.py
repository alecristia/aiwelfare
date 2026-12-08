"""Faster biomedical research: years of life saved by drugs discovered with AI that reach the
market by 2031. A triage estimate (D18) with one benefit component.

Model (per simulated future):

    life-years per launch per year (22 countries)
        = (1 − exp(−reduction per launch)) × YLL85 in the 22 countries ÷ number of diseases
          × target disease's burden relative to the average disease
    AI-discovered launches in 2027–2031
        = molecules in clinical trials in 2023 × chance of success across all phases
          × launches in 2027–2031 per eventual approval
    DALYs averted
        = life-years per launch per year × worldwide reach
          × AI-discovered launches in 2027–2031 × mean years on the market within the window
          × AI's share of the benefit × counted(counterfactual)

Launches are spread evenly over 2027–2031, each from the start of its year, so the average
launch is on the market for three of the window's five years (computed from WINDOW, not an
input). The effect per launch is Lichtenberg's estimate for drugs launched 0–5 years before,
an average over all drugs and diseases in his sample. Years of life lost before age 85 count as
DALYs; years lived with illness or disability, and deaths after 85, are not counted.

Counterfactuals (VISION.md, Modelling decisions §1):
    no-ai        AI's whole share of the benefit counts
    frozen-2026  only the part due to AI progress after 2026 counts
    open-only    not modelled (see NOT_MODELLED)

Every number comes from a claim in claims/biomedical-research/; fitting choices are stated in
each Param.fit.
"""

import numpy as np

from aiwelfare.engine import Z90, Param, claim_value, fixed, lognormal_ci, uniform

RISK = "biomedical-research"
TITLE = "Faster biomedical research"
GEOGRAPHY = "global"
WINDOW = (2027, 2031)
COUNTERFACTUALS = {
    "no-ai": "No modern AI",
    "frozen-2026": "AI frozen at 2026 levels",
}
NOT_MODELLED = {
    "open-only": (
        "Drug developers mostly use their own or specialised models, not general open-weight "
        "ones; not attempted in triage."
    ),
}
BREAKDOWN_NOT_MODELLED = "Not attempted in triage (D18)."
C = "biomedical-research-{:03d}".format


def _iv(value):
    i = value["interval"]
    return i["low"], i["high"]


def _normal(mean, sd):
    return lambda rng, n: rng.normal(mean, sd, n)


def params(ds):
    v = lambda n: claim_value(ds, C(n))  # noqa: E731
    return [
        Param(
            "reduction_per_launch",
            "Fall in log years of life lost per new drug (launched 0–5 years before)",
            [C(1), C(2)],
            _normal(-v(1)["point"], v(2)["point"]),
            "Normal with the regression's estimate (sign flipped, so higher means more "
            "benefit) and standard error.",
        ),
        Param(
            "yll85_sample",
            "Years of life lost before 85 in Lichtenberg's 22 countries, per year",
            [C(3)],
            fixed(v(3)["point"]),
            "The 2013 total, taken as stated.",
            fixed=True,
        ),
        Param(
            "n_diseases",
            "Diseases in Lichtenberg's set",
            [C(4)],
            fixed(v(4)["point"]),
            "Taken as stated; years of life lost per average disease = total ÷ this.",
            fixed=True,
        ),
        Param(
            "target_burden_ratio",
            "Burden of the diseases AI drugs treat, relative to the average disease",
            [C(9)],
            lognormal_ci(*_iv(v(9)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
        Param(
            "global_reach",
            "Life-years saved worldwide per life-year saved in the 22 countries",
            [C(10)],
            lognormal_ci(*_iv(v(10)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
        Param(
            "molecules_in_trials_2023",
            "AI-discovered molecules in clinical trials in 2023",
            [C(12)],
            fixed(v(12)["point"]),
            "The stated count, taken as stated (AI-native biotechs and their partners only).",
            fixed=True,
        ),
        Param(
            "p_success",
            "Chance an AI-discovered molecule in trials succeeds in every phase",
            [C(15)],
            uniform(*_iv(v(15))),
            "Uniform across the authors' scenario range (it is not a confidence interval), which "
            "combines the observed Phase I and II rates (claims 013, 014) with historic Phase III "
            "rates. It is the rate from Phase I; molecules already further on in 2023 have a "
            "higher chance, which claim 016 absorbs.",
        ),
        Param(
            "launch_share_2031",
            "Launches in 2027–2031 per eventual approval from the 2023 cohort",
            [C(16)],
            lognormal_ci(*_iv(v(16)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
        Param(
            "ai_share",
            "Share of these drugs' benefit due to AI",
            [C(8)],
            lognormal_ci(*_iv(v(8)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1.",
        ),
        Param(
            "post_2026_share",
            "Share of AI's contribution due to progress after 2026",
            [C(11)],
            lognormal_ci(*_iv(v(11)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1.",
        ),
    ]


def mean_years_on_market():
    """Average years within WINDOW of a drug launched at the start of a year in WINDOW."""
    years = np.arange(WINDOW[0], WINDOW[1] + 1)
    return float(np.mean(WINDOW[1] - years + 1))


def life_years_per_launch_year(x):
    """Worldwide life-years saved per year by one AI-discovered drug on the market."""
    reduction = 1 - np.exp(-x["reduction_per_launch"])
    per_disease = x["yll85_sample"] / x["n_diseases"]
    return reduction * per_disease * x["target_burden_ratio"] * x["global_reach"]


def counted(x, counterfactual):
    share = np.minimum(x["ai_share"], 1.0)
    if counterfactual == "no-ai":
        return share
    if counterfactual == "frozen-2026":
        return share * np.minimum(x["post_2026_share"], 1.0)
    raise ValueError(counterfactual)


def n_launches(x):
    """AI-discovered drugs launched in 2027–2031 (continuous: an expected count)."""
    return x["molecules_in_trials_2023"] * x["p_success"] * x["launch_share_2031"]


def simulate(x, counterfactual):
    launch_years = n_launches(x) * mean_years_on_market()
    return life_years_per_launch_year(x) * launch_years * counted(x, counterfactual)
