# The human check

Every number in this repo traces to a claim, and every quote is checked against its source by machine (`aiwelfare check-quotes`). Nothing mechanical checks that a claim says what its source *means*, or that a model does what its card says. This procedure is that check. A person follows it in a few hours, and each run leaves a record.

Why the check looks at what it does, what it misses, and the checks proposed to cover more (the formula, speculative inputs, missing literature): `docs/checking.md`. That page is a proposal (2026-12-08); this procedure changes once the maintainer has decided.

Agreed with the maintainer on 2026-12-04, for phase 1 (triage cards; `VISION.md`, scope decision 6):
- **Full audit:** the first run audits **conflict and power concentration**.
- **Claim sample:** **10 claims** per run.
- **No mark on the cards.** Each run is recorded in `docs/checks/` only. A "human-checked" mark would change the card layout (D4, D18), so it waits for phase 2.

## Before you start

```
git pull
uv sync
uv run pytest -q
uv run aiwelfare validate
uv run aiwelfare check-quotes
```

On a new machine, install the tools first (README, "Get the code"). All three should pass. You need the source files of the claims you check. Papers that may not be redistributed live only in your local annex (`datalad get sources/<id>` fetches the open ones). Copy `docs/checks/TEMPLATE.md` to `docs/checks/<YYYY-MM-DD>.md` and fill it in as you go.

## Part 1. Full audit of one card (about 2–3 h)

For each parameter of the card, in the order `aiwelfare cruxes risk/<id>` lists them, most influential first:

1. **Claim against source.** Run `aiwelfare claims risk/<id> --param <name>`. Open each claim's source at its locator. Check:
   - **value:** the number the passage gives;
   - **units and denominator:** e.g. per year or cumulative, per 10,000 or per person;
   - **population and geography:** whom and where the number covers;
   - **scenario or row:** the right one;
   - **time window:** the years it covers;
   - **interval kind:** e.g. a 95% CI, a scenario range, a range across models.
   
   Check also that the quote supports the value, and that the source record states author interests.
2. **Fit against claim.** Read the parameter's `fit` text (`aiwelfare model risk/<id>`). Does the distribution match what the claim says? For example, a lognormal "through a 90% range" should rest on a claim whose interval is a 90% range. Does the fit text say how a scope mismatch was bridged (a US figure used for the world, a 2017 figure used for 2030)?
3. **Assumptions.** For each `assumption` claim, read its rationale and `replace_with`. Would you sign the range? If not, write down the range you would sign.

Then, for the card as a whole:

4. **Formula against code.** The model's docstring (top of `models/<risk_id>.py`) states the formula. Check that `simulate()` computes it, term by term, under each counterfactual.
5. **Reproducibility.** Find the card's last `[DATALAD RUNCMD] Rebuild card <id>` commit (`git log --oneline -- results/<id>`) and run `datalad rerun --explicit <commit>`. It should finish with no changes (`git status` shows nothing new under `results/`).
6. **Prose against numbers.** Read `results/<id>/card.md` top to bottom. Does every sentence of the prose agree with the generated numbers? Do "What it rests on" and "What a full card would add" agree with what you found? Does every dig-deeper command run?

## Part 2. A sample of claims (about 30–60 min)

```
uv run aiwelfare sample-check --seed <YYYYMMDD of the run> --size 10
```

The command draws claims across all cards. A claim's chance of being drawn grows with how much the parameters it feeds move its card's estimate, so the time goes where an error would change a verdict. Every card counts equally. Assumptions are not drawn: part 3 covers them. Anyone can redraw the same sample with the same seed, as long as the claims and models are unchanged; the record names the commit.

For each claim, do step 1 of part 1, looking for the usual extraction errors:
- wrong units or denominator;
- the wrong scenario, row or column;
- a population or region swapped;
- a rate read as a total, or the reverse;
- a range read as a confidence interval, or the reverse;
- the wrong year or time window;
- a value the quote does not support.

Record each claim as **correct**, **minor** (wording or locator; the value is right) or **error** (the value, units or scope is wrong).

## Part 3. The deciding assumption of every card (about 30 min)

Each triage card names the one parameter that decides its verdict ("Decided by", `aiwelfare show risk/<id>`). For each card:
- if that parameter rests on an assumption, read the rationale and record whether you would sign the range, and if not, which range you would;
- if it rests on sourced claims, check them as in part 1, step 1.

## Part 4. The open-questions log

Work through "Open questions for human or expert review" in `docs/roadmap.md`. For each item you can settle, record the answer (and the commit that applies it) and delete the item. Items that need an expert stay, with a note of what you found.

## Afterwards

- **The record.** Fill in `docs/checks/<date>.md`: the commit checked, the seed, the sample, every finding, and the error rate of the sample (errors ÷ claims checked). With 10 claims, the error rate is a rough signal: one error in ten is consistent with true rates from under 1% to over 40%.
- **Fixes.** Fix every error through an ordinary commit whose message cites the run (e.g. "Human check 2026-12-10: …"). A claim already published is not edited in place to fix an error (CLAUDE.md, "Ask the maintainer before"): add a corrected claim, point the model at it, and say so in the old claim's `notes`, as claims `clinical-ai-011` and `-042` do. A newer version of the same estimate (e.g. the authors' revised paper) is different: it updates the existing claim, keeping its ID, with a note in `notes`, and the commit message records the old and new values (maintainer, 2026-12-08; first case `cyber-health-infrastructure-009`). Rebuild the affected cards with `aiwelfare rerun`.
- **Next run.** Audit a different card each time. Use a new seed.
