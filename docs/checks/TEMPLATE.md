# Human check, YYYY-MM-DD

Procedure: `docs/human-check.md`. Copy this file to `docs/checks/<YYYY-MM-DD>.md` and fill it in.

- **Checked by:**
- **Commit checked:** (`git rev-parse --short HEAD` before starting)
- **Seed:** (the run's date, YYYYMMDD)
- **Time spent:** part 1 … · part 2 … · part 3 … · part 4 …

## Part 1. Full audit: risk/<id>

| Parameter | Claims | Claim matches source? | Fit matches claim? | Notes |
|---|---|---|---|---|
| | | | | |

- **Assumptions you would not sign** (claim, range you would sign):
- **Formula against `simulate()`:**
- **`datalad rerun` of the last build reproduces it:** yes / no
- **Prose against numbers:**
- **Dig-deeper commands all run:** yes / no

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
