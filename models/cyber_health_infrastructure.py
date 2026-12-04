"""Cyberattacks on health and critical infrastructure: AI-enabled ransomware on hospitals.
A triage estimate (D18), built on the only measured link from cyberattacks to deaths: McGlave,
Neprash and Nikpay's study of ransomware attacks on US hospitals (Medicare claims, 2016-2021).

Model (per simulated future, per year t in WINDOW):

    deaths per attack on a provider = US Medicare deaths in hospital attacks, 2016-2021
                                      ÷ US ransomware attacks on providers, 2016-2021
                                      × all-patient factor (all payers, all countries)
    deaths/yr at the 2026 level     = attacks on providers recorded worldwide (2025)
                                      × reporting factor (attacks never made public)
                                      × deaths per attack on a provider
    AI-added deaths(t)              = deaths/yr at the 2026 level
                                      × (AI share in 2026 [no-ai only]
                                         + AI growth by 2031 × (t − 2026) / 5)
    DALYs = Σ_t AI-added deaths(t) × DALYs per in-hospital death

Dividing by all US provider attacks (not only the 74 that hit hospitals) applies the US share
of provider attacks that hit hospitals to the worldwide count. Apart from AI, attacks are held
at the 2025 level, which was flat from 2024 (claims 001, 004). Only deaths of patients already in
an attacked hospital are counted, as measured; attacks on power, water and other critical
infrastructure, and AI malfunctions in them, are not modelled (no source gives deaths for them).

Counterfactuals (VISION.md, Modelling decisions §1):
    no-ai        the AI share of 2026's attacks counts, plus the growth after 2026
    frozen-2026  only the growth after 2026 counts
    open-only    not modelled (see NOT_MODELLED)

Every number comes from a claim in claims/cyber-health-infrastructure/; fitting choices are
stated in each Param.fit.
"""

import numpy as np

from aiwelfare.engine import Z90, Param, claim_value, fixed, lognormal_ci, uniform

RISK = "cyber-health-infrastructure"
TITLE = "Cyberattacks on health and critical infrastructure"
GEOGRAPHY = "global"
WINDOW = (2027, 2031)
BASE_YEAR = 2026
COUNTERFACTUALS = {
    "no-ai": "No modern AI",
    "frozen-2026": "AI frozen at 2026 levels",
}
NOT_MODELLED = {
    "open-only": (
        "Needs how much of the uplift to attackers comes from open-weight models, which "
        "developers cannot monitor or withdraw; not attempted in triage."
    ),
}
BREAKDOWN_NOT_MODELLED = "Not attempted in triage (D18)."
C = "cyber-health-infrastructure-{:03d}".format


def _iv(value):
    i = value["interval"]
    return i["low"], i["high"]


def params(ds):
    v = lambda n: claim_value(ds, C(n))  # noqa: E731
    return [
        Param(
            "attacks_recorded",
            "Ransomware attacks on healthcare providers recorded worldwide per year",
            [C(1)],
            fixed(v(1)["point"]),
            "The 2025 count, confirmed and unconfirmed; taken as the 2026 level.",
            fixed=True,
        ),
        Param(
            "reporting_factor",
            "All attacks on providers ÷ attacks publicly recorded",
            [C(16)],
            lognormal_ci(*_iv(v(16)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
        Param(
            "provider_attacks_us",
            "US ransomware attacks on providers, 2016-2021",
            [C(5)],
            fixed(v(5)["point"]),
            "The stated count; the denominator for deaths per attack.",
            fixed=True,
        ),
        Param(
            "medicare_deaths_us",
            "US Medicare patients killed in hospital ransomware attacks, 2016-2021",
            [C(9)],
            uniform(*_iv(v(9))),
            "Uniform across the authors' range, which spans their two control groups; it is "
            "not a confidence interval.",
        ),
        Param(
            "all_patient_factor",
            "Deaths among all patients worldwide ÷ US Medicare deaths, per attack",
            [C(15)],
            lognormal_ci(*_iv(v(15)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
        Param(
            "ai_share_2026",
            "Share of 2026's attacks that would not happen without modern AI",
            [C(17)],
            lognormal_ci(*_iv(v(17)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1 in the model.",
        ),
        Param(
            "ai_growth_2031",
            "Extra attacks in 2031 from AI progress after 2026, as a share of 2026's",
            [C(18)],
            lognormal_ci(*_iv(v(18)), z=Z90),
            "Lognormal through the assumption's range (90%); linear from 2026.",
        ),
        Param(
            "dalys_per_death",
            "DALYs per in-hospital death",
            [C(19)],
            lognormal_ci(*_iv(v(19)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
    ]


def _years():
    return np.arange(WINDOW[0], WINDOW[1] + 1)


def deaths_2026_level(x):
    """Deaths per year from ransomware on providers worldwide at the 2026 level, per draw."""
    per_attack = x["medicare_deaths_us"] / x["provider_attacks_us"] * x["all_patient_factor"]
    return x["attacks_recorded"] * x["reporting_factor"] * per_attack


def ai_added_share(x, counterfactual):
    """AI-added attacks as a share of the 2026 level, per draw and year."""
    t = (_years() - BASE_YEAR) / (2031 - BASE_YEAR)
    growth = x["ai_growth_2031"][:, None] * t[None, :]
    if counterfactual == "frozen-2026":
        return growth
    if counterfactual == "no-ai":
        return np.minimum(x["ai_share_2026"], 1.0)[:, None] + growth
    raise ValueError(counterfactual)


def deaths(x, counterfactual):
    return deaths_2026_level(x) * ai_added_share(x, counterfactual).sum(axis=1)


def simulate(x, counterfactual):
    return deaths(x, counterfactual) * x["dalys_per_death"]
