"""Environmental footprint (triage): deaths from air pollution caused by generating the
electricity that AI uses in data centres, worldwide.

Model (per simulated future, per year t in WINDOW):

    total(t)  = global data-centre electricity: IEA 2024 estimate, then geometric paths to the
                IEA's 2030 and 2035 figures for one point in the range of its cases
    non-AI(t) = 2024 electricity × (1 − AI share in 2024) × (1 + conventional growth)^(t − 2024)
    AI(t)     = max(total(t) − non-AI(t), 0)
    deaths(t) = AI electricity counted under the counterfactual(t)
                × deaths per TWh (one variant per future, D14) × grid trend(t)
    DALYs     = Σ_t deaths(t) × DALYs per death (global GBD ratio)

Deaths per TWh, two variants with equal weight (agreed with the maintainer, 2026-12-04):
    global average   PM2.5 deaths from the energy sector worldwide (McDuffie et al. 2021, 2017)
                     ÷ world electricity generation in 2017 (Ember)
    US transfer      the three US studies of data-centre electricity (COBRA, GEOS-Chem, AP4;
                     one third each), applied to the world unchanged (flagged assumption)

Counterfactuals (VISION.md, Modelling decisions §1):
    no-ai        all AI electricity counts
    frozen-2026  only AI electricity above its 2026 level counts
    open-only    not modelled (see NOT_MODELLED)

Only air pollution is modelled (maintainer, 2026-12-04). Climate damage and water use are listed
under what a full card would add. Every number comes from a claim in
claims/environmental-footprint/; fitting choices are stated in each Param.fit.
"""

import numpy as np

from aiwelfare.engine import Param, choice, claim_value, fixed, lognormal_ci, uniform

RISK = "environmental-footprint"
TITLE = "Environmental footprint: air pollution from AI's electricity"
GEOGRAPHY = "global"
WINDOW = (2027, 2031)  # "late 2026 to late 2031": five annual steps
COUNTERFACTUALS = {
    "no-ai": "No modern AI",
    "frozen-2026": "AI frozen at 2026 levels",
}
NOT_MODELLED = {
    "open-only": (
        "Needs the share of AI electricity used by frontier versus open-weight or older models; "
        "no source read gives it."
    ),
}
BREAKDOWN_NOT_MODELLED = (
    "No source read splits AI data-centre electricity by access mode "
    "(open-weight, API frontier, locally-run frontier)."
)
C = "environmental-footprint-{:03d}".format

RATE_SOURCES = [
    "Global average of the power sector (McDuffie et al., Ember)",
    "US studies of data centres, transferred (Han, Chen, Muller)",
]
US_STUDIES = ["COBRA (Han et al.)", "GEOS-Chem (Chen et al.)", "AP4 (Muller)"]
STUDY_YEAR = {"global": 2017, "us": 2023}


def _iv(value):
    i = value["interval"]
    return i["low"], i["high"]


def params(ds):
    v = lambda n: claim_value(ds, C(n))  # noqa: E731

    # US studies (claims copied from the former US card).
    han = v(1)["interval"]
    han_twh = v(2)["point"]
    backup = v(3)["interval"]
    chen = v(5)["interval"]
    chen_twh = v(6)["point"]
    mul_twh = v(7)["point"]
    mul_lo, mul_hi = v(8)["point"], v(9)["point"]
    vsl = v(10)["point"]

    # Global average.
    coal, noncoal = v(35)["point"] / 100, v(36)["point"] / 100
    gen2017 = v(38)["point"]

    # DALYs per death: GBD 2023, global ambient PM.
    deaths_gbd, dalys_gbd = v(19)["interval"], v(20)["interval"]
    ratios = [dalys_gbd[k] / deaths_gbd[k] for k in ("low", "mid", "high")]

    # Electricity.
    e2030 = sorted(v(n)["point"] for n in (22, 23, 24, 25))

    return [
        # ---- deaths per TWh ----
        Param(
            "rate_source",
            "Which deaths-per-TWh variant this future uses",
            [C(33), C(1), C(39)],
            choice(2),
            "Equal-weight mixture of the global power-sector average and the US studies "
            "transferred to the world (D14; agreed with the maintainer).",
            categories=RATE_SOURCES,
        ),
        Param(
            "energy_share",
            "Share of global PM2.5 deaths from power generation, global variant",
            [C(35), C(36), C(34)],
            uniform(coal, coal + noncoal),
            "Uniform from the energy sector's coal share (power from gas and oil left out) to "
            "the whole energy sector (which also counts fuel production, flaring and fires, "
            "claim 034).",
        ),
        Param(
            "pm_deaths_2017",
            "Global deaths from ambient PM2.5, 2017 (McDuffie et al.)",
            [C(37)],
            lognormal_ci(*_iv(v(37))),
            "Lognormal through the concentration-response interval, read as a 95% range.",
        ),
        Param(
            "generation_2017",
            "World electricity generation, 2017 (TWh)",
            [C(38)],
            fixed(gen2017),
            "Taken as stated.",
            fixed=True,
        ),
        Param(
            "us_study",
            "Which US study's rate the US-transfer variant uses",
            [C(1), C(5), C(8)],
            choice(3),
            "Equal-weight mixture of the three independent US models (D14).",
            categories=US_STUDIES,
        ),
        Param(
            "rate_cobra",
            "Deaths per TWh, COBRA (Han et al.), incl. backup generators",
            [C(1), C(2), C(4)],
            uniform(han["low"] / han_twh, han["high"] / han_twh),
            "Uniform between the low and high CRF results for 2023 divided by 2023 TWh.",
        ),
        Param(
            "rate_geoschem",
            "Deaths per TWh, GEOS-Chem (Chen et al.), grid only",
            [C(5), C(6)],
            lognormal_ci(chen["low"] / chen_twh, chen["high"] / chen_twh),
            "Lognormal through the 95% CI for 2023 divided by 2023 generation.",
        ),
        Param(
            "rate_ap4",
            "Deaths per TWh, AP4 (Muller), grid only",
            [C(7), C(8), C(9), C(10), C(11)],
            uniform(mul_lo / vsl / mul_twh, mul_hi / vsl / mul_twh),
            "Local-air-pollution damages ÷ VSL ÷ TWh (AP4 counts mortality only); uniform "
            "between the default and high dose-response runs.",
        ),
        Param(
            "rate_backup",
            "Deaths per TWh from backup generators (added to the grid-only US studies)",
            [C(3)],
            uniform(backup["low"] / han_twh, backup["high"] / han_twh),
            "Han et al.'s backup-generator deaths per 2023 TWh, uniform between CRF results.",
        ),
        Param(
            "us_transfer",
            "Deaths per TWh worldwide ÷ the US studies' rate (US-transfer variant)",
            [C(39)],
            fixed(v(39)["point"]),
            "Taken as the assumption states (1: no adjustment).",
            fixed=True,
        ),
        Param(
            "grid_trend_2031",
            "Deaths per TWh in 2031 relative to the study year",
            [C(40)],
            uniform(*_iv(v(40))),
            "Uniform over the assumption's range; linear in time from the study year (2017 "
            "global, 2023 US).",
        ),
        Param(
            "dalys_per_death",
            "DALYs per death from ambient PM2.5, global",
            [C(19), C(20)],
            uniform(min(ratios), max(ratios)),
            "GBD 2023 global DALYs ÷ deaths; uniform between the ratios of the lower bounds, "
            "central values and upper bounds.",
        ),
        # ---- electricity ----
        Param(
            "dc_case",
            "Where global data-centre electricity falls in the range of the IEA's cases",
            [C(22), C(23), C(24), C(25), C(26), C(41)],
            uniform(0.0, 1.0),
            "0 = Headwinds, 1 = Lift-Off, in both 2030 and 2035; uniform in between (the IEA "
            "gives no likelihoods). Geometric paths from 2024 to 2030 and from 2030 to 2035.",
        ),
        Param(
            "ai_share_2024",
            "AI's share of global data-centre electricity, 2024",
            [C(27), C(28)],
            uniform(v(28)["point"], v(27)["point"]),
            "Uniform from accelerated servers' share of all data-centre electricity (no "
            "overhead attributed to AI) to their share of server electricity (cooling and "
            "other overhead in proportion).",
        ),
        Param(
            "conventional_growth",
            "Annual growth of non-AI data-centre electricity",
            [C(29)],
            fixed(v(29)["point"]),
            "IEA Base Case growth of conventional servers, 2024–2030, applied to all non-AI "
            "electricity and continued to 2031.",
            fixed=True,
        ),
        Param(
            "e2024",
            "Global data-centre electricity, 2024 (TWh)",
            [C(21)],
            fixed(v(21)["point"]),
            "Taken as stated.",
            fixed=True,
        ),
        Param(
            "e2030_low",
            "Global data-centre electricity, 2030, Headwinds Case (TWh)",
            [C(24)],
            fixed(e2030[0]),
            "Lowest of the IEA's four cases.",
            fixed=True,
        ),
        Param(
            "e2030_high",
            "Global data-centre electricity, 2030, Lift-Off Case (TWh)",
            [C(23)],
            fixed(e2030[-1]),
            "Highest of the IEA's four cases.",
            fixed=True,
        ),
        Param(
            "e2035_low",
            "Global data-centre electricity, 2035, lowest case (TWh)",
            [C(26)],
            fixed(v(26)["interval"]["low"]),
            "Low end of the IEA's 2035 range.",
            fixed=True,
        ),
        Param(
            "e2035_high",
            "Global data-centre electricity, 2035, highest case (TWh)",
            [C(26)],
            fixed(v(26)["interval"]["high"]),
            "High end of the IEA's 2035 range.",
            fixed=True,
        ),
    ]


def electricity(x, years):
    """Total and AI data-centre electricity (TWh), arrays of shape (draws, years)."""
    u = x["dc_case"]
    e24 = x["e2024"]
    e30 = x["e2030_low"] + u * (x["e2030_high"] - x["e2030_low"])
    e35 = x["e2035_low"] + u * (x["e2035_high"] - x["e2035_low"])
    t = np.asarray(years)[None, :]
    r1 = np.log(e30 / e24)[:, None] / 6  # 2024–2030, continuous rate
    r2 = np.log(e35 / e30)[:, None] / 5  # 2030–2035
    total = e24[:, None] * np.exp(r1 * np.minimum(t - 2024, 6) + r2 * np.maximum(t - 2030, 0))
    growth = 1 + x["conventional_growth"][:, None]
    non_ai = (e24 * (1 - x["ai_share_2024"]))[:, None] * growth ** (t - 2024)
    return total, np.maximum(total - non_ai, 0.0)


def deaths_per_twh(x):
    """Deaths per TWh in the study year, and that year, per draw."""
    glob = x["energy_share"] * x["pm_deaths_2017"] / x["generation_2017"]
    us = (
        np.stack(
            [
                x["rate_cobra"],
                x["rate_geoschem"] + x["rate_backup"],
                x["rate_ap4"] + x["rate_backup"],
            ],
            axis=1,
        )[np.arange(len(glob)), x["us_study"].astype(int)]
        * x["us_transfer"]
    )
    is_us = x["rate_source"].astype(int) == 1
    rate = np.where(is_us, us, glob)
    year = np.where(is_us, STUDY_YEAR["us"], STUDY_YEAR["global"])
    return rate, year


def simulate(x, counterfactual):
    years = np.arange(WINDOW[0], WINDOW[1] + 1)
    _, ai = electricity(x, np.concatenate([[2026], years]))
    ai_2026, ai_window = ai[:, :1], ai[:, 1:]
    if counterfactual == "no-ai":
        counted = ai_window
    elif counterfactual == "frozen-2026":
        counted = np.maximum(ai_window - ai_2026, 0.0)
    else:
        raise ValueError(counterfactual)
    rate, year = deaths_per_twh(x)
    frac = (years[None, :] - year[:, None]) / (2031 - year[:, None])
    trend = 1 + (x["grid_trend_2031"][:, None] - 1) * frac
    deaths = counted * rate[:, None] * trend
    return deaths.sum(axis=1) * x["dalys_per_death"]


def deaths(x, counterfactual):
    """Deaths over the window (for display alongside DALYs)."""
    return simulate(x, counterfactual) / x["dalys_per_death"]
