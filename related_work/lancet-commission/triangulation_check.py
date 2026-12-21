"""Arithmetic behind docs/reference/lancet-triangulation.md (working note, 2026-12-21).

Not a published estimate: inputs are typed from claims and from the Commission's appendix
(not yet claims). Run with `python3 -I related_work/lancet-commission/triangulation_check.py`.
"""

import math

Z90 = 1.6448536
POP = 8.5e9  # world population, 2027-2031 (reference page: 8.37-8.63 billion)
LIFE = 55.8  # mean remaining reference life expectancy (reference page: 56.2-55.4)


def lognormal_mean(low, high):
    mu = (math.log(low) + math.log(high)) / 2
    sigma = (math.log(high) - math.log(low)) / (2 * Z90)
    return math.exp(mu + sigma**2 / 2)


def lancet_five_year(p_cat, p_ext, n=75):
    """The Commission's equations 117-126 over 2027-2031, split into extinction and catastrophe."""
    pe = 1 - (1 - p_ext) ** (1 / n)
    pc = 1 - (1 - p_cat) ** (1 / n)
    ext = cat = 0.0
    for k in range(1, 6):
        alive = (1 - pe) ** k
        ext += alive * pe * POP * LIFE
        cat += alive * (1 - pe) * (pc - pe) * 0.1 * POP * LIFE
    return ext, cat, 1 - (1 - pc) ** 5


def air_weight(t, horizon=50):
    """Appendix eq. 110: share of the way from reference to frontier, t years after 2023."""
    raw = lambda u: 1 / (1 + math.exp(-0.1 * (u - horizon / 2)))  # noqa: E731
    return min(1.0, (raw(t) - raw(0)) / (raw(horizon) - raw(0)))


def main():
    rows = [
        ("AI, median", 0.03, 0.005),
        ("AI, pessimistic", 0.13, 0.018),
        ("Nuclear, median", 0.047, 0.0008),
        ("Nuclear, pessimistic", 0.12, 0.014),
    ]
    for name, p_cat, p_ext in rows:
        ext, cat, p5 = lancet_five_year(p_cat, p_ext)
        print(
            f"{name:22s} extinction {ext / 1e6:5.0f}M  catastrophe {cat / 1e6:5.0f}M  "
            f"total {(ext + cat) / 1e6:5.0f}M  P(catastrophe in window) {p5:.2%}"
        )

    deaths = lognormal_mean(12e6, 500e6)  # conflict-power-015
    dalys = lognormal_mean(25, 50)  # conflict-power-018
    print(f"Ours: deaths per catastrophe {deaths / 1e6:.0f}M, DALYs/death {dalys:.1f}")
    for group, p in [("experts", 0.05), ("superforecasters", 0.01)]:  # conflict-power-001, -002
        p5 = p / 21 * 5
        print(f"  {group}: all nuclear {p5 * deaths * dalys / 1e6:.0f}M, P={p5:.2%}")

    weights = {y: air_weight(y - 2023) for y in range(2025, 2101)}
    window = [weights[y] for y in range(2027, 2032)]
    share = sum(window) / sum(weights.values())
    print("Air pollution weights 2027-2031:", [round(w, 3) for w in window])
    print(f"Share of 2025-2100 total in window: {share:.2%} -> {share * 1640:.0f}M DALYs")


if __name__ == "__main__":
    main()
