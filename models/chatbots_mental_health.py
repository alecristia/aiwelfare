"""Chatbots and mental health (net): depression linked to heavy personal chatbot use (harm)
against therapy-like support for people with depression (benefit). A triage estimate (D18) and
a net card (D17).

Model (per simulated future, per year t in WINDOW; both components are magnitudes in DALYs):

    heavy users(t) = ChatGPT weekly users × all chatbots / ChatGPT
                     × share of weekly users who use chatbots daily for personal purposes
                     × growth to 2031, geometric from 2026, counted(t)

    harm (depression)
        extra cases(t) = heavy users(t) × (prevalence of at least moderate depression at the
                         observed odds ratio − prevalence among lighter users)
                         × share of that association that use causes
        DALYs          = Σ_t extra cases(t) × disability weight

    benefit (therapy-like support)
        DALYs = Σ_t heavy users(t) × prevalence of at least moderate depression among them
                × share who use chatbots for support
                × disability weight × (trial effect in points × share retained ÷ baseline score)

    suicide (harm) and suicide averted (benefit), through depression
        suicide DALYs per depression YLD = suicide DALYs (GBD 2010)
                                           × share attributable to major depression
                                           ÷ major depression's YLDs (GBD 2010)
        DALYs = depression harm (or therapy benefit) × suicide DALYs per depression YLD

Both depression components are prevalence-based: a case lasting a year counts its disability
weight once. The suicide components assume that depression caused (or relieved) by chatbots
carries the average suicide risk of depression, per year lived with it. Direct effects of
chatbots on suicide (encouragement, or referral to crisis lines) are not modelled; nor are
psychosis and other outcomes (see the card).

Counterfactuals (VISION.md, Modelling decisions §1):
    no-ai        all heavy use counts
    frozen-2026  only heavy use above its 2026 level counts
    open-only    not modelled (see NOT_MODELLED)

Every number comes from a claim in claims/chatbots-mental-health/; fitting choices are stated
in each Param.fit.
"""

import numpy as np

from aiwelfare.engine import Z90, Param, claim_value, fixed, lognormal_ci

RISK = "chatbots-mental-health"
TITLE = "Chatbots and mental health (net)"
GEOGRAPHY = "global"
WINDOW = (2027, 2031)
BASE_YEAR = 2026
COUNTERFACTUALS = {
    "no-ai": "No modern AI",
    "frozen-2026": "AI frozen at 2026 levels",
}
NOT_MODELLED = {
    "open-only": (
        "Needs the share of heavy personal chatbot use served by frontier versus open-weight or "
        "older models; not attempted in triage."
    ),
}
BREAKDOWN_NOT_MODELLED = "Not attempted in triage (D18); not yet supported for net cards (D17)."
COMPONENTS = {
    "depression": ("harm", "depression linked to heavy personal chatbot use"),
    "therapy": ("benefit", "therapy-like support for people with depression"),
    "suicide": ("harm", "suicide burden of the extra depression"),
    "suicide_averted": ("benefit", "suicide burden of the depression relieved"),
}
C = "chatbots-mental-health-{:03d}".format


def _iv(value):
    i = value["interval"]
    return i["low"], i["high"]


def params(ds):
    v = lambda n: claim_value(ds, C(n))  # noqa: E731
    return [
        Param(
            "chatgpt_users",
            "ChatGPT weekly users (millions)",
            [C(1)],
            fixed(v(1)["point"]),
            "Taken as stated (a lower bound).",
            fixed=True,
        ),
        Param(
            "all_to_chatgpt",
            "Weekly users of any chatbot ÷ ChatGPT's",
            [C(13)],
            lognormal_ci(*_iv(v(13)), z=Z90),
            "Lognormal through the assumption's range, read as a 90% range.",
        ),
        Param(
            "daily_personal_share",
            "Share of weekly users who use chatbots daily for personal purposes",
            [C(12)],
            lognormal_ci(*_iv(v(12)), z=Z90),
            "Lognormal through the assumption's range (90%).",
        ),
        Param(
            "growth_2031",
            "Heavy personal users in 2031 ÷ 2026",
            [C(21)],
            lognormal_ci(*_iv(v(21)), z=Z90),
            "Lognormal through the assumption's range (90%); geometric growth from 2026.",
        ),
        Param(
            "prev_lighter_users",
            "Prevalence of at least moderate depression among less-than-daily users",
            [C(4)],
            fixed(v(4)["point"]),
            "Taken as stated; the baseline the odds ratio applies to.",
            fixed=True,
        ),
        Param(
            "odds_ratio",
            "Odds ratio of at least moderate depression with heavier AI use",
            [C(6)],
            lognormal_ci(*_iv(v(6))),
            "Lognormal through the stated 95% CI.",
        ),
        Param(
            "causal_share",
            "Share of the depression association that chatbot use causes",
            [C(14)],
            lognormal_ci(*_iv(v(14)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1 in the model.",
        ),
        Param(
            "disability_weight",
            "Average disability weight with a PHQ-9 of 10 or more (DALYs per person-year)",
            [C(23), C(24), C(25)],
            lognormal_ci(v(23)["interval"]["mid"], v(25)["interval"]["mid"], z=Z90),
            "Lognormal with a 90% range from GBD's mild-episode to its severe-episode weight "
            "(median about 0.31, near the moderate-episode weight of 0.40). A PHQ-9 of 10 or more "
            "mixes severities, and the mix among heavy chatbot users is unknown, so the average "
            "is read as lying between all mild and all severe.",
        ),
        Param(
            "prev_heavy_users",
            "Prevalence of at least moderate depression among daily users",
            [C(5)],
            fixed(v(5)["point"]),
            "Taken as stated.",
            fixed=True,
        ),
        Param(
            "seeking_support",
            "Share of depressed heavy users who use chatbots for support",
            [C(18)],
            lognormal_ci(*_iv(v(18)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1 in the model.",
        ),
        Param(
            "trial_change_therabot",
            "Therabot trial: depressive symptom change at 8 weeks, Therabot group",
            [C(16)],
            fixed(v(16)["point"]),
            "Taken as stated; the trial effect is this minus the control group's change.",
            fixed=True,
        ),
        Param(
            "trial_change_control",
            "Therabot trial: depressive symptom change at 8 weeks, waitlist control",
            [C(17)],
            fixed(v(17)["point"]),
            "Taken as stated.",
            fixed=True,
        ),
        Param(
            "effect_transfer",
            "Share of the trial effect retained with general chatbots in everyday use",
            [C(19)],
            lognormal_ci(*_iv(v(19)), z=Z90),
            "Lognormal through the assumption's range (90%), capped at 1 in the model.",
        ),
        Param(
            "baseline_score",
            "Therabot trial: baseline PHQ-9 score, Therabot group",
            [C(22)],
            fixed(v(22)["point"]),
            "Taken as stated: the trial effect is read as a share of the trial participants' "
            "symptoms, assuming disability falls in proportion to PHQ-9 points.",
            fixed=True,
        ),
        Param(
            "suicide_dalys_2010",
            "Global suicide DALYs, GBD 2010",
            [C(26)],
            fixed(v(26)["interval"]["mid"]),
            "Central value; its uncertainty is carried by the attributable share, which GBD "
            "estimated from the same data.",
            fixed=True,
        ),
        Param(
            "mdd_suicide_share",
            "Share of suicide DALYs attributable to major depression, GBD 2010",
            [C(27)],
            lognormal_ci(*_iv(v(27))),
            "Lognormal through the stated 95% uncertainty interval.",
        ),
        Param(
            "mdd_ylds_2010",
            "Global YLDs from major depression, GBD 2010",
            [C(28)],
            fixed(v(28)["point"]),
            "Taken as stated. Dividing suicide DALYs attributable to depression by depression's "
            "YLDs gives the suicide burden per year lived with depression (about 0.26).",
            fixed=True,
        ),
    ]


def _years():
    return np.arange(WINDOW[0], WINDOW[1] + 1)


def heavy_users(x, counterfactual):
    """Heavy personal chatbot users per year, per draw and year, as counted."""
    t = (_years() - BASE_YEAR) / (2031 - BASE_YEAR)
    base = x["chatgpt_users"] * 1e6 * x["all_to_chatgpt"] * x["daily_personal_share"]
    level = base[:, None] * x["growth_2031"][:, None] ** t[None, :]
    if counterfactual == "no-ai":
        return level
    if counterfactual == "frozen-2026":
        return np.maximum(level - base[:, None], 0.0)
    raise ValueError(counterfactual)


def excess_prevalence(x):
    """Extra prevalence of at least moderate depression implied by the odds ratio."""
    p0 = x["prev_lighter_users"]
    odds = p0 / (1 - p0) * x["odds_ratio"]
    return np.maximum(odds / (1 + odds) - p0, 0.0)


def simulate(x, counterfactual):
    users = heavy_users(x, counterfactual).sum(axis=1)
    dw = x["disability_weight"]
    harm = users * excess_prevalence(x) * np.minimum(x["causal_share"], 1.0) * dw
    effect_points = np.abs(x["trial_change_therabot"] - x["trial_change_control"])
    relief = np.minimum(
        effect_points * np.minimum(x["effect_transfer"], 1.0) / x["baseline_score"], 1.0
    )
    benefit = users * x["prev_heavy_users"] * np.minimum(x["seeking_support"], 1.0) * dw * relief
    suicide_per_yld = x["suicide_dalys_2010"] * x["mdd_suicide_share"] / x["mdd_ylds_2010"]
    return {
        "depression": harm,
        "therapy": benefit,
        "suicide": harm * suicide_per_yld,
        "suicide_averted": benefit * suicide_per_yld,
    }
