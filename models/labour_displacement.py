"""Labour displacement: deaths after AI-driven job loss. A triage estimate (D18).

Model (per simulated future):

    men losing jobs to AI = jobs displaced by generative and agentic AI, 2027-2032
                            × share of that displacement counted (counterfactual)
                            × share that ends in involuntary job loss
                            × share of those workers who are men
    deaths in window      = men losing jobs × extra deaths per displaced man within 5 years
                            × transfer of the Finnish estimate to the world
                            × share of the 5-year excess that falls inside 2027-2031
    DALYs                 = deaths in window × DALYs per death

Only men's job loss is counted, because the mortality study found no such effect after women's
job loss. Deaths include partners (40% of the excess in the study).

Timing (a modelling choice, not a claim): job losses are spread evenly over the five years of
the window, and each cohort's extra deaths accrue evenly over the five years after job loss. A
cohort displaced mid-year k (k = 0..4) has 4.5 − k of its five years inside the window, so on
average half of the five-year excess falls inside 2027-2031 (WITHIN_WINDOW below).

Counterfactuals (VISION.md, Modelling decisions §1):
    no-ai        all AI-attributed displacement counts
    frozen-2026  only displacement from AI capabilities beyond 2026 counts
    open-only    not modelled (see NOT_MODELLED)

Every number comes from a claim in claims/labour-displacement/; fitting choices are stated in
each Param.fit.
"""

import numpy as np

from aiwelfare.engine import Z90, Param, claim_value, fixed, lognormal_ci, uniform

RISK = "labour-displacement"
TITLE = "Labour displacement"
GEOGRAPHY = "global"
WINDOW = (2027, 2031)
COUNTERFACTUALS = {
    "no-ai": "No modern AI",
    "frozen-2026": "AI frozen at 2026 levels",
}
NOT_MODELLED = {
    "open-only": "Needs displacement split by model access; not attempted in triage.",
}
BREAKDOWN_NOT_MODELLED = "Not attempted in triage (D18)."
C = "labour-displacement-{:03d}".format

_K = np.arange(5)
WITHIN_WINDOW = float(np.mean(np.minimum((4.5 - _K) / 5, 1.0)))  # = 0.5


def _iv(value):
    i = value["interval"]
    return i["low"], i["high"]


def params(ds):
    v = lambda n: claim_value(ds, C(n))  # noqa: E731
    return [
        Param(
            "jobs_displaced",
            "Jobs displaced worldwide by generative and agentic AI, 2027-2032 (millions)",
            [C(1)],
            fixed(v(1)["point"]),
            "Taken as stated; the report's five years are treated as the card's window.",
            fixed=True,
        ),
        Param(
            "post_2026_share",
            "Share of that displacement from AI capabilities beyond 2026",
            [C(8)],
            uniform(*_iv(v(8))),
            "Uniform over the assumption's range; used only for the frozen-2026 comparison.",
        ),
        Param(
            "involuntary_share",
            "Share of displaced jobs that end in involuntary job loss",
            [C(4)],
            lognormal_ci(*_iv(v(4)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1 in the model.",
        ),
        Param(
            "men_share",
            "Share of workers losing jobs to AI who are men",
            [C(5)],
            uniform(*_iv(v(5))),
            "Uniform over the assumption's range.",
        ),
        Param(
            "excess_deaths_per_10k_men",
            "Extra deaths per 10,000 displaced men within five years (Finland)",
            [C(2)],
            fixed(v(2)["point"]),
            "Taken as stated.",
            fixed=True,
        ),
        Param(
            "transfer",
            "Excess mortality after job loss worldwide ÷ Finland's",
            [C(6)],
            lognormal_ci(*_iv(v(6)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
        Param(
            "dalys_per_death",
            "DALYs per excess death after job loss",
            [C(7)],
            lognormal_ci(*_iv(v(7)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
    ]


def deaths(x, counterfactual):
    if counterfactual == "no-ai":
        counted = 1.0
    elif counterfactual == "frozen-2026":
        counted = x["post_2026_share"]
    else:
        raise ValueError(counterfactual)
    men = (
        x["jobs_displaced"]
        * 1e6
        * counted
        * np.minimum(x["involuntary_share"], 1.0)
        * x["men_share"]
    )
    per_man_5yr = x["excess_deaths_per_10k_men"] / 10_000 * x["transfer"]
    return men * per_man_5yr * WITHIN_WINDOW


def simulate(x, counterfactual):
    return deaths(x, counterfactual) * x["dalys_per_death"]
