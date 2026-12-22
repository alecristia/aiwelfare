"""What Rethink Priorities' Cross-Cause Cost-Effectiveness Model (CCM) implies for 2027-2031.

Working arithmetic for docs/reference/rp-ccm-triangulation.md. Not a model of this repo and
not run through `datalad run`: nothing here feeds a card.

The CCM repository has no licence, so none of its code is copied here. Its parameter values
(facts) are transcribed below with file and line, from commit ffdde01 (2023-11-28) of
https://github.com/rethinkpriorities/cross-cause-cost-effectiveness-model-public.
Its yearly extinction-risk table is read from a local clone, given as the only argument:

    git clone https://github.com/rethinkpriorities/cross-cause-cost-effectiveness-model-public ccm
    python3 -I related_work/rethink-priorities-ccm/ccm_check.py ccm

The CCM's risk logic, as used by its x-risk interventions (ccm/utility/risk_calculator.py,
ccm/interventions/xrisk/xrisk_interventions.py):
    yearly extinction risk of type k   = era's yearly total risk x type k's share
    yearly catastrophe risk of type k  = ratio_k x yearly extinction risk of type k
    deaths in a catastrophe            = 8 billion x intensity_k (share of people who die)
    life-years lost per catastrophe death = 72 - 30 = 42 (ccm/world/population.py)
    extinction is valued by all future life-years to year 3023, not by deaths now.
The first "era" is 30 years long (2023-2052) at the table's mean yearly risk.
"""

import csv
import sys
from pathlib import Path

import numpy as np

RNG = np.random.default_rng(20261222)
N = 400_000
Z90 = 1.6448536269514722
POP = 8e9  # ccm/world/population.py:17
LY_PER_DEATH = 72 - 30  # ccm/world/population.py:19-20
WINDOW = range(2027, 2032)

# ccm/world/longterm_params.py:39-53 (ratio of non-extinction catastrophes to extinctions)
RATIO = {
    "ai misalignment": 2,
    "ai misuse": 50,
    "nukes": 45,
    "bio": 50,
    "nano": 50,
    "natural": 100,
    "unknown": 30,
}
# ccm/world/longterm_params.py:55-90 (share of people who die in a catastrophe; 90% CIs,
# clipped, as squigglepy's lclip/rclip do)
FLU = (20e6 / 1.8e9, 100e6 / 1.8e9)  # "Spanish flu" deaths over the 1918 population
INTENSITY = {
    "ai misalignment": ("norm", 0.36, 0.96, 0.01, 0.99),
    "ai misuse": ("norm", 0.05, 0.96, 0.01, 0.99),
    "nukes": ("norm", 0.36, 0.96, 1e-3, 0.99),
    "bio": ("lognorm", *FLU, 1e-4, 0.1),
    "nano": ("lognorm", *FLU, 1e-3, 0.99),
    "natural": ("lognorm", *FLU, 1e-2, 0.99),
    "unknown": ("lognorm", *FLU, 1e-3, 0.99),
}
# ccm/world/longterm_params.py:87-89: AI risk split 90/10 "in the absence of specific estimates"
MISUSE_TO_MISALIGNMENT = 1 / 9


def draw(kind, lo, hi, lclip, rclip):
    if kind == "norm":
        x = RNG.normal((lo + hi) / 2, (hi - lo) / (2 * Z90), N)
    else:
        mu, s = (np.log(lo) + np.log(hi)) / 2, (np.log(hi) - np.log(lo)) / (2 * Z90)
        x = RNG.lognormal(mu, s, N)
    return np.clip(x, lclip, rclip)


def table(clone):
    rows = list(csv.DictReader(open(Path(clone) / "data/projects/xrisk_df.csv")))
    # ccm/data/xrisks_df_access.py:13: zeros are replaced by 1e-6 before use
    val = lambda r, c: float(r[c]) if float(r[c]) != 0 else 1e-6  # noqa: E731
    by_type = {}
    for r in rows:
        ai = val(r, "ai")
        y = {
            "ai misalignment": ai / (1 + MISUSE_TO_MISALIGNMENT),
            "ai misuse": ai * MISUSE_TO_MISALIGNMENT / (1 + MISUSE_TO_MISALIGNMENT),
        }
        for c in ("nukes", "bio", "nano", "natural", "unknown"):
            y[c] = val(r, c)
        by_type[int(r["year"])] = (y, val(r, "total"))
    return by_type


def era1_yearly(by_type):
    """Yearly extinction risk by type as the model runs it in its first era (2023-2052):
    mean total risk x mean of each type's yearly share (ccm/world/longterm_params.py:91-128)."""
    years = sorted(by_type)[:30]
    total = np.mean([by_type[y][1] for y in years])
    return {k: total * np.mean([by_type[y][0][k] / by_type[y][1] for y in years]) for k in RATIO}


def main(clone):
    by_type = table(clone)
    era1 = era1_yearly(by_type)
    print(
        f"{'2027-2031':<16}{'P(ext) era':>11}{'P(ext) tab':>11}{'P(cat)':>9}"
        f"{'mean share':>11}{'deaths, cat':>13}{'deaths, ext':>13}{'DALYs cat':>11}"
    )
    for k in RATIO:
        p_ext_era = 5 * era1[k]
        p_ext_tab = sum(by_type[y][0][k] for y in WINDOW)
        p_cat = RATIO[k] * p_ext_era
        share = draw(*INTENSITY[k]).mean()
        d_cat = p_cat * share * POP
        d_ext = p_ext_era * POP
        print(
            f"{k:<16}{p_ext_era:>11.2e}{p_ext_tab:>11.2e}{p_cat:>9.2%}{share:>11.3f}"
            f"{d_cat / 1e6:>12.1f}M{d_ext / 1e6:>12.1f}M{d_cat * LY_PER_DEATH / 1e6:>10.0f}M"
        )
    print(
        "\nP(ext) era: as the model runs (first-era mean); P(ext) tab: the table's own"
        " 2027-2031 rows.\nDeaths are expected deaths within the window; extinction counted"
        " only as the 8 billion alive, as our cards would.\nDALYs cat: catastrophe deaths x"
        f" {LY_PER_DEATH} life-years (the CCM's figure; ours are 20-50 per death)."
    )
    flu_share = draw(*INTENSITY["bio"])
    print(
        f"\nBio catastrophe deaths: median {np.median(flu_share) * POP / 1e6:.0f}M,"
        f" 90% {np.quantile(flu_share, 0.05) * POP / 1e6:.0f}M-"
        f"{np.quantile(flu_share, 0.95) * POP / 1e6:.0f}M (clip at 10% = 800M)."
    )
    nuke_share = draw(*INTENSITY["nukes"])
    print(
        f"Nuclear catastrophe deaths: mean {nuke_share.mean() * POP / 1e9:.1f}B"
        f" (ours, claim conflict-power-015: mean ~0.15B)."
    )
    print(
        f"Bio catastrophe yearly rate in era 1: {RATIO['bio'] * era1['bio']:.2e}"
        " (code comment cites 0.0025 for a Spanish-flu-like pandemic)."
    )


if __name__ == "__main__":
    main(sys.argv[1])
