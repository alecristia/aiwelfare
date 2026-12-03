"""Biological misuse: lone-wolf epidemics enabled by AI 'lab and operations coaching'.
A triage estimate (D18), built on Righetti (GovAI 2025).

Model (per simulated future, per year t in WINDOW):

    added deaths/yr if the scenario is fully realised
        = expected deaths/yr with the 'AI Lab & Ops Coach' capabilities (one variant per future:
          the author's or the reviewers', D14)
          × (1 − baseline median ÷ scenario median), the share added by AI
    realised share(t) = share realised in 2026
                        + (1 − share realised in 2026) × progress by 2031 × (t − 2026) / 5
    DALYs = Σ_t added deaths/yr × realised share counted(t) × DALYs per epidemic death

The added share uses the medians Righetti reports for the baseline and the scenario (the two
come from one model, so their draws cannot be subtracted independently). Only the Lab & Ops
Coach scenario is modelled; virus discovery (higher) and other actors (states, groups) are not.

Counterfactuals (VISION.md, Modelling decisions §1):
    no-ai        the realised share in each year counts
    frozen-2026  only the realised share above its 2026 level counts
    open-only    not modelled (see NOT_MODELLED)

Every number comes from a claim in claims/bio-misuse/; fitting choices are stated in each
Param.fit. The invented model in mock/models/bio_misuse.py is separate (D13).
"""

import numpy as np

from aiwelfare.engine import Z90, Param, choice, claim_value, fixed, lognormal_ci

RISK = "bio-misuse"
TITLE = "Biological misuse"
GEOGRAPHY = "global"
WINDOW = (2027, 2031)
BASE_YEAR = 2026
COUNTERFACTUALS = {
    "no-ai": "No modern AI",
    "frozen-2026": "AI frozen at 2026 levels",
}
NOT_MODELLED = {
    "open-only": (
        "Needs how much of the uplift open-weight models provide, against which safeguards do "
        "not apply; not attempted in triage."
    ),
}
BREAKDOWN_NOT_MODELLED = "Not attempted in triage (D18)."
C = "bio-misuse-{:03d}".format

ESTIMATES = [
    "Righetti's own estimate",
    "Reviewers' estimate (six experts, five superforecasters)",
]


def _iv(value):
    i = value["interval"]
    return i["low"], i["high"]


def params(ds):
    v = lambda n: claim_value(ds, C(n))  # noqa: E731
    mid = lambda n: v(n)["interval"]["mid"]  # noqa: E731
    return [
        Param(
            "estimate_source",
            "Whose estimate of expected deaths this future uses",
            [C(106), C(108)],
            choice(len(ESTIMATES)),
            "Equal-weight choice between the author's and the reviewers' estimates (D14).",
            categories=ESTIMATES,
        ),
        Param(
            "deaths_scenario_author",
            "Expected deaths/yr with AI Lab & Ops Coach (author)",
            [C(106)],
            lognormal_ci(*_iv(v(106)), z=Z90),
            "Lognormal through the stated 90% range.",
        ),
        Param(
            "deaths_scenario_reviewers",
            "Expected deaths/yr with AI Lab & Ops Coach (reviewers)",
            [C(108)],
            lognormal_ci(*_iv(v(108)), z=Z90),
            "Lognormal through the stated 90% range.",
        ),
        Param(
            "median_scenario_author",
            "Median expected deaths/yr with the scenario (author)",
            [C(106)],
            fixed(mid(106)),
            "The stated median; with the baseline median it gives the share added by AI.",
            fixed=True,
        ),
        Param(
            "median_baseline_author",
            "Median expected deaths/yr without the scenario (author)",
            [C(107)],
            fixed(mid(107)),
            "The stated median.",
            fixed=True,
        ),
        Param(
            "median_scenario_reviewers",
            "Median expected deaths/yr with the scenario (reviewers)",
            [C(108)],
            fixed(mid(108)),
            "The stated median.",
            fixed=True,
        ),
        Param(
            "median_baseline_reviewers",
            "Median expected deaths/yr without the scenario (reviewers)",
            [C(109)],
            fixed(mid(109)),
            "The stated median.",
            fixed=True,
        ),
        Param(
            "realised_2026",
            "Share of the scenario's added risk realised in 2026",
            [C(111)],
            lognormal_ci(*_iv(v(111)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1 in the model.",
        ),
        Param(
            "progress_2031",
            "Share of the remaining added risk realised by 2031",
            [C(112)],
            lognormal_ci(*_iv(v(112)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1; linear from 2026.",
        ),
        Param(
            "dalys_per_death",
            "DALYs per epidemic death",
            [C(113)],
            lognormal_ci(*_iv(v(113)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
    ]


def _years():
    return np.arange(WINDOW[0], WINDOW[1] + 1)


def added_deaths_full(x):
    """Added expected deaths/yr if the scenario were fully realised, per draw."""
    added = np.stack(
        [
            x["deaths_scenario_author"]
            * (1 - x["median_baseline_author"] / x["median_scenario_author"]),
            x["deaths_scenario_reviewers"]
            * (1 - x["median_baseline_reviewers"] / x["median_scenario_reviewers"]),
        ],
        axis=1,
    )
    return added[np.arange(len(added)), x["estimate_source"].astype(int)]


def realised(x, counterfactual):
    """Share of the scenario realised, as counted, per draw and year."""
    r26 = np.minimum(x["realised_2026"], 1.0)[:, None]
    t = (_years() - BASE_YEAR) / (2031 - BASE_YEAR)
    share = r26 + (1 - r26) * np.minimum(x["progress_2031"], 1.0)[:, None] * t[None, :]
    if counterfactual == "no-ai":
        return share
    if counterfactual == "frozen-2026":
        return share - r26
    raise ValueError(counterfactual)


def deaths(x, counterfactual):
    return added_deaths_full(x) * realised(x, counterfactual).sum(axis=1)


def simulate(x, counterfactual):
    return deaths(x, counterfactual) * x["dalys_per_death"]
