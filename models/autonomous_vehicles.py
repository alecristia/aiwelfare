"""Autonomous vehicles: road-injury DALYs averted by driverless vehicles. A triage estimate (D18).

Model (per simulated future, per year t in WINDOW):

    driverless miles(t) = Waymo's 2026 annual rider-only miles (second quarter × 4)
                          × all operators' driverless miles / Waymo's
                          × growth to 2031, interpolated geometrically from 2026, counted(t)
    deaths averted(t)   = driverless miles(t) × human road-death rate per mile (one variant per
                          future, D14) × (1 − injury-crash rate ratio, one variant per future)
    DALYs               = Σ_t deaths averted(t) × road-injury DALYs per road death

Crashes caused by driverless vehicles are already inside the measured rate ratio, which compares
all of their crashes with human drivers' in the same areas. So the triage model has one benefit
component; a full card would split harms out (D17). Driver-assistance systems in cars with a
human driver (e.g. SAE level 2) are not modelled.

Counterfactuals (VISION.md, Modelling decisions §1):
    no-ai        all driverless miles count
    frozen-2026  only driverless miles above the 2026 level count
    open-only    not modelled (see NOT_MODELLED)

Every number comes from a claim in claims/autonomous-vehicles/; fitting choices are stated in
each Param.fit.
"""

import numpy as np

from aiwelfare.engine import Z90, Param, choice, claim_value, fixed, lognormal_ci

RISK = "autonomous-vehicles"
TITLE = "Autonomous vehicles"
GEOGRAPHY = "global"
WINDOW = (2027, 2031)
BASE_YEAR = 2026
COUNTERFACTUALS = {
    "no-ai": "No modern AI",
    "frozen-2026": "AI frozen at 2026 levels",
}
NOT_MODELLED = {
    "open-only": (
        "Driverless vehicles run their developers' own models, not open-weight ones, so the "
        "comparison needs a different framing; not attempted in triage."
    ),
}
BREAKDOWN_NOT_MODELLED = (
    "Not attempted in triage (D18): driverless systems are developed and run by their operators."
)
C = "autonomous-vehicles-{:03d}".format

DEATH_RATES = [
    "US national road deaths per mile (NHTSA)",
    "Fatal crashes per mile in Waymo's cities (Waymo benchmark)",
]
EFFECTS = [
    "Injury crashes, independent study (IIHS)",
    "Injury crashes, Waymo's own comparison",
]


def _iv(value):
    i = value["interval"]
    return i["low"], i["high"]


def params(ds):
    v = lambda n: claim_value(ds, C(n))  # noqa: E731
    return [
        Param(
            "waymo_cumulative_miles_june_2026",
            "Waymo cumulative rider-only miles through June 2026 (millions)",
            [C(1)],
            fixed(v(1)["point"]),
            "Taken as stated.",
            fixed=True,
        ),
        Param(
            "waymo_cumulative_miles_march_2026",
            "Waymo cumulative rider-only miles through March 2026 (millions)",
            [C(9)],
            fixed(v(9)["point"]),
            "Taken as stated; the difference from June is the second quarter's miles, times "
            "four for the 2026 annual rate.",
            fixed=True,
        ),
        Param(
            "global_to_waymo",
            "All operators' driverless miles ÷ Waymo's",
            [C(6)],
            lognormal_ci(*_iv(v(6)), z=Z90),
            "Lognormal through the assumption's range, read as a 90% range.",
        ),
        Param(
            "growth_2031",
            "Global driverless miles in 2031 ÷ 2026",
            [C(7)],
            lognormal_ci(*_iv(v(7)), z=Z90),
            "Lognormal through the assumption's range (90%); geometric growth from 2026.",
        ),
        Param(
            "death_rate_source",
            "Which human road-death rate per mile this future uses",
            [C(10), C(4)],
            choice(len(DEATH_RATES)),
            "Equal-weight choice between the two rates (D14).",
            categories=DEATH_RATES,
        ),
        Param(
            "deaths_per_100m_miles_us",
            "US road deaths per 100 million vehicle miles (2024)",
            [C(10)],
            fixed(v(10)["point"]),
            "Taken as stated.",
            fixed=True,
        ),
        Param(
            "fatal_crashes_per_m_miles_waymo_areas",
            "Human fatal crashes per million miles in Waymo's operating areas",
            [C(4)],
            lognormal_ci(*_iv(v(4))),
            "Lognormal through the stated 95% CI.",
        ),
        Param(
            "effect_source",
            "Which measured injury-crash rate ratio this future uses",
            [C(11), C(2)],
            choice(len(EFFECTS)),
            "Equal-weight choice between the independent and the developer's estimate (D14).",
            categories=EFFECTS,
        ),
        Param(
            "rr_iihs",
            "Injury-crash rate ratio, driverless vs human (IIHS)",
            [C(11)],
            lognormal_ci(*_iv(v(11))),
            "Lognormal through the stated 95% CI.",
        ),
        Param(
            "rr_waymo",
            "Injury-crash rate ratio, driverless vs human (Waymo)",
            [C(2)],
            lognormal_ci(*_iv(v(2))),
            "Lognormal through the stated 95% CI.",
        ),
        Param(
            "dalys_per_road_death",
            "Road-injury DALYs per road death, non-fatal injuries included",
            [C(8)],
            lognormal_ci(*_iv(v(8)), z=Z90),
            "Lognormal through the assumption's range, read as a 90% range.",
        ),
    ]


def _years():
    return np.arange(WINDOW[0], WINDOW[1] + 1)


def driverless_miles(x, counterfactual):
    """Global driverless miles per year (millions), per draw and year, as counted."""
    t = (_years() - BASE_YEAR) / (2031 - BASE_YEAR)
    quarter = x["waymo_cumulative_miles_june_2026"] - x["waymo_cumulative_miles_march_2026"]
    base = quarter * 4 * x["global_to_waymo"]
    level = base[:, None] * x["growth_2031"][:, None] ** t[None, :]
    if counterfactual == "no-ai":
        return level
    if counterfactual == "frozen-2026":
        return np.maximum(level - base[:, None], 0.0)
    raise ValueError(counterfactual)


def deaths_per_mile(x):
    rates = np.stack(
        [x["deaths_per_100m_miles_us"] / 1e8, x["fatal_crashes_per_m_miles_waymo_areas"] / 1e6],
        axis=1,
    )
    return rates[np.arange(len(rates)), x["death_rate_source"].astype(int)]


def reduction(x):
    rr = np.stack([x["rr_iihs"], x["rr_waymo"]], axis=1)
    chosen = rr[np.arange(len(rr)), x["effect_source"].astype(int)]
    return np.clip(1 - chosen, 0.0, 1.0)


def deaths(x, counterfactual):
    miles = driverless_miles(x, counterfactual).sum(axis=1) * 1e6
    return miles * deaths_per_mile(x) * reduction(x)


def simulate(x, counterfactual):
    return deaths(x, counterfactual) * x["dalys_per_road_death"]
