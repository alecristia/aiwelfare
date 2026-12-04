"""Conflict and power concentration: AI's share of nuclear risk, of autocratisation and of
deaths in war. A triage estimate (D18) with three pathways, summed within the card.

Model (per simulated future, per year t in WINDOW):

    AI factor(t)       = post-2026 share × (t − 2026) / 5                      [frozen-2026]
                         (1 − post-2026 share) + post-2026 share × (t − 2026) / 5  [no-ai]
    nuclear(t)         = P(nuclear catastrophe before 2045) ÷ years in the survey horizon
                         × AI share of that risk (1 − relative risk under the AI policy)
                         × deaths given a catastrophe × AI factor(t) × DALYs per death
    autocratisation(t) = people in autocratising countries × AI share of autocratisation
                         × DALYs per person-year × AI factor(t)
    war(t)             = deaths in organised violence/yr × AI share of those deaths
                         × AI factor(t) × DALYs per death
    DALYs = Σ_t nuclear(t) + autocratisation(t) + war(t)

The nuclear probability and AI share come from one survey group per future, the experts' or
the superforecasters' (D14), and the AI share is the relief respondents expected from an AI
risk-assessment framework and a moratorium on high-risk AI in nuclear command and control, read
as AI's share of nuclear risk. The probability is spread evenly over the survey horizon.
The AI share is drawn uniformly across each group's interquartile range (the middle half of
its forecasters).
Autocratisation's health effects build up over about ten years (Wigley et al. 2020), so most
fall after 2031; DALYs per person-year are for the first years after onset. Deaths in war are
held at the 2024 level apart from AI.

Counterfactuals (VISION.md, Modelling decisions §1):
    no-ai        AI's whole contribution counts
    frozen-2026  only the part due to AI progress after 2026 counts
    open-only    not modelled (see NOT_MODELLED)

Every number comes from a claim in claims/conflict-power/; fitting choices are stated in each
Param.fit.
"""

import numpy as np

from aiwelfare.engine import Z90, Param, choice, claim_value, fixed, lognormal_ci, uniform

RISK = "conflict-power"
TITLE = "Conflict and power concentration"
GEOGRAPHY = "global"
WINDOW = (2027, 2031)
BASE_YEAR = 2026
COUNTERFACTUALS = {
    "no-ai": "No modern AI",
    "frozen-2026": "AI frozen at 2026 levels",
}
NOT_MODELLED = {
    "open-only": (
        "States and militaries mostly build or buy their own systems; how much of AI's share "
        "would remain with only open-weight models is not attempted in triage."
    ),
}
BREAKDOWN_NOT_MODELLED = "Not attempted in triage (D18)."
C = "conflict-power-{:03d}".format

GROUPS = ["Nuclear-policy experts", "Superforecasters"]


def _iv(value):
    i = value["interval"]
    return i["low"], i["high"]


def _share_from_rr(value):
    """AI share of risk (1 − relative risk) at the IQR ends: (1 − q75, 1 − q25)."""
    q = value["quantiles"]
    return 1 - q["0.75"], 1 - q["0.25"]


def params(ds):
    v = lambda n: claim_value(ds, C(n))  # noqa: E731
    horizon = ds.claims[C(1)]["time_window"]
    return [
        Param(
            "survey_group",
            "Whose nuclear forecasts this future uses",
            [C(1), C(2), C(4), C(5)],
            choice(len(GROUPS)),
            "Equal-weight choice between the experts' and the superforecasters' forecasts "
            "(D14); each future takes the probability and the AI share from the same group.",
            categories=GROUPS,
        ),
        Param(
            "p_nuclear_experts",
            "P(nuclear catastrophe before 2045), experts",
            [C(1)],
            fixed(v(1)["point"]),
            "The experts' median.",
            fixed=True,
        ),
        Param(
            "p_nuclear_superforecasters",
            "P(nuclear catastrophe before 2045), superforecasters",
            [C(2)],
            fixed(v(2)["point"]),
            "The superforecasters' median.",
            fixed=True,
        ),
        Param(
            "survey_years",
            "Years in the survey's horizon",
            [C(1)],
            fixed(horizon["end"] - horizon["start"]),
            "From the survey year to 2045; the probability is spread evenly over these years.",
            fixed=True,
        ),
        Param(
            "ai_share_nuclear_experts",
            "AI's share of nuclear risk, experts",
            [C(4)],
            uniform(*_share_from_rr(v(4))),
            "One minus the relative risk under the AI policy; uniform across the experts' "
            "interquartile range, i.e. the middle half of experts (the outer quarters' "
            "values are not reported).",
        ),
        Param(
            "ai_share_nuclear_superforecasters",
            "AI's share of nuclear risk, superforecasters",
            [C(5)],
            uniform(*_share_from_rr(v(5))),
            "One minus the relative risk under the AI policy; uniform across the "
            "superforecasters' interquartile range (the middle half of them).",
        ),
        Param(
            "deaths_nuclear",
            "Deaths given a nuclear catastrophe",
            [C(15)],
            lognormal_ci(*_iv(v(15)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
        Param(
            "people_autocratising",
            "People living in autocratising countries",
            [C(8)],
            fixed(v(8)["point"]),
            "The 2025 count, held through 2031.",
            fixed=True,
        ),
        Param(
            "ai_share_autocratisation",
            "Share of that autocratisation caused by AI",
            [C(13)],
            lognormal_ci(*_iv(v(13)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1.",
        ),
        Param(
            "dalys_per_person_year",
            "DALYs per person-year in early autocratisation",
            [C(14)],
            lognormal_ci(*_iv(v(14)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
        Param(
            "deaths_violence",
            "Deaths in organised violence per year",
            [C(11)],
            fixed(v(11)["point"]),
            "The 2024 count, held through 2031.",
            fixed=True,
        ),
        Param(
            "ai_share_violence",
            "Share of those deaths caused by AI",
            [C(17)],
            lognormal_ci(*_iv(v(17)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1.",
        ),
        Param(
            "post_2026_share",
            "Share of AI's 2031 contribution due to progress after 2026",
            [C(16)],
            lognormal_ci(*_iv(v(16)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1.",
        ),
        Param(
            "dalys_per_death",
            "DALYs per death in war or nuclear catastrophe",
            [C(18)],
            lognormal_ci(*_iv(v(18)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
    ]


def _years():
    return np.arange(WINDOW[0], WINDOW[1] + 1)


def ai_factor(x, counterfactual):
    """Share of AI's full (2031) contribution that counts, per draw and year."""
    post = np.minimum(x["post_2026_share"], 1.0)[:, None]
    t = ((_years() - BASE_YEAR) / (2031 - BASE_YEAR))[None, :]
    if counterfactual == "frozen-2026":
        return post * t
    if counterfactual == "no-ai":
        return (1 - post) + post * t
    raise ValueError(counterfactual)


def _pick(x, experts, superforecasters):
    both = np.stack([x[experts], x[superforecasters]], axis=1)
    return both[np.arange(len(both)), x["survey_group"].astype(int)]


def nuclear_deaths_full(x):
    """AI-attributable expected nuclear deaths per year at AI's full contribution."""
    p_year = _pick(x, "p_nuclear_experts", "p_nuclear_superforecasters") / x["survey_years"]
    share = np.minimum(
        _pick(x, "ai_share_nuclear_experts", "ai_share_nuclear_superforecasters"), 1.0
    )
    return p_year * share * x["deaths_nuclear"]


def war_deaths_full(x):
    return x["deaths_violence"] * np.minimum(x["ai_share_violence"], 1.0)


def autocratisation_dalys_full(x):
    share = np.minimum(x["ai_share_autocratisation"], 1.0)
    return x["people_autocratising"] * share * x["dalys_per_person_year"]


def _deaths(x, counterfactual):
    """Deaths over the window from nuclear catastrophe and war. Private: autocratisation is
    estimated in DALYs only, so this is not the card's whole death toll."""
    f = ai_factor(x, counterfactual).sum(axis=1)
    return (nuclear_deaths_full(x) + war_deaths_full(x)) * f


def pathway_dalys(x, counterfactual):
    """DALYs over the window per pathway, per draw (for reading the model; not summed across
    cards)."""
    f = ai_factor(x, counterfactual).sum(axis=1)
    return {
        "nuclear": nuclear_deaths_full(x) * f * x["dalys_per_death"],
        "war": war_deaths_full(x) * f * x["dalys_per_death"],
        "autocratisation": autocratisation_dalys_full(x) * f,
    }


def simulate(x, counterfactual):
    return sum(pathway_dalys(x, counterfactual).values())
