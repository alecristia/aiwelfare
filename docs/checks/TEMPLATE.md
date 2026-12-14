# Human check, YYYY-MM-DD

Procedure: `docs/human-check.md`. Copy this file to `docs/checks/<YYYY-MM-DD>.md` and fill it in.

- **Checked by:**
- **Commit checked:** (`git rev-parse --short HEAD` before starting)
- **Seed:** (the check's start date, YYYYMMDD)
- **Sources read in a browser, not from the annex:** · **claims `check-quotes` left unchecked:**
- **Time spent:** part 1 … · part 2 … · part 3 … · part 4 …

## Part 1. Full audit: risk/<id>

### Before opening the model or the sources

Written before running `show`, `model` or `cruxes`; not edited afterwards.

- **1. Your own formula:**
- **2. The evidence you would expect** (what, from whom, in what form):

### Each parameter (steps 3–5)

| Parameter | Claims | Claim matches source? | Fit matches claim? | Notes |
|---|---|---|---|---|
| | | | | |

- **Assumptions you would not sign** (claim, range you would sign):

### The card as a whole

- **6. Your formula against the model's** (each difference, and whether the card gives its reason):
- **7. Formula against `simulate()`:**
- **8. Units:**
- **9. Limiting cases** (each case, the `whatif` command, the result):
- **10. Triangulation** (estimate compared, factor of difference):
- **11. Missing components that could change the verdict:**
- **12. Expected evidence against evidence used** (each mismatch, for later):
- **13. `datalad rerun` of the last build reproduces it:** yes / no
- **14. Prose against numbers:** · **dig-deeper commands all run:** yes / no

## Part 2. Claim sample

Command: `uv run aiwelfare sample-check --seed <seed> --size 10`

| # | Claim | Result (correct / minor / error) | What is wrong |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |
| 6 | | | |
| 7 | | | |
| 8 | | | |
| 9 | | | |
| 10 | | | |

**Error rate:** … errors ÷ 10 claims (a rough signal at this sample size; see the procedure).

## Part 3. Deciding assumptions

| Card | Decided by | Would you sign it? | Range you would sign instead |
|---|---|---|---|
| autonomous-vehicles | | | |
| bio-misuse | | | |
| biomedical-research | | | |
| chatbots-mental-health | | | |
| clinical-ai | | | |
| conflict-power | | | |
| cyber-health-infrastructure | | | |
| environmental-footprint | | | |
| labour-displacement | | | |

## Part 4. Open questions

| Question (from the roadmap log) | Settled? | Answer, or what is still needed | Commit |
|---|---|---|---|
| | | | |

## Fixes

| Finding | Commit |
|---|---|
| | |
