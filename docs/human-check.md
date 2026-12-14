# The human check

Every number in this repo traces to a claim, and every quote is checked against its source by machine (`aiwelfare check-quotes`). Nothing mechanical checks that a claim says what its source *means*, or that a model does what its card says. **Status (2026-12-14): paused and to be redesigned.** The first attempt stopped in part 1 (`docs/checks/2026-12-14.md`, "Outcome of this attempt"): a non-expert could not follow the deciding links back to the source in the time this procedure assumes. Part 2 is to become double extraction by a fresh agent session, with the human keeping the judgement calls (`docs/roadmap.md`, "Pick up here").

This procedure is that check. A person follows it in about five to six hours and leaves a record in `docs/checks/`.

Why the check looks at what it does, and what it cannot catch: `docs/checking.md`. The maintainer's decisions on it (2026-12-14) are in its section VI.

**Phase 1 has one human check** (maintainer, 2026-12-04 and 2026-12-14; `VISION.md`, scope decision 6). It has two parts that matter most:
- **One card, audited in full:** **conflict and power concentration**. The audit covers the formula as well as the inputs, and starts with two steps done before the model or the sources are opened.
- **A random sample of 10 claims** across all cards.

Not part of this check: formula checks on the other eight cards, new literature searches, and expert review. Single cards are better checked by experts in their fields, later. **No mark on the cards:** the check is recorded in `docs/checks/` only; a "human-checked" mark would change the card layout (D4, D18), so it waits for phase 2.

## Before you start

```
git pull
uv sync
uv run pytest -q
uv run aiwelfare validate
uv run aiwelfare check-quotes
```

On a new machine, install the tools first (README, "Get the code"). All three should pass. You need the source files of the claims you check. Papers that may not be redistributed live only in your local annex (`datalad get sources/<id>` fetches the open ones). A source missing from your clone can be read at its URL in a browser; note in the record which claims you checked that way, and which claims `check-quotes` reported as unchecked. Copy `docs/checks/TEMPLATE.md` to `docs/checks/<YYYY-MM-DD>.md` and fill it in as you go. Fill in its "Checker's background" first: your expertise, your role in the project, and what you already knew about the audited card (decisions you took on it; whether you had seen its formula, sources, numbers or verdict). Steps 1 and 2 of part 1 test the agent's anchoring only if the checker has not seen the card's reasoning; a checker who has should say so, so that readers can judge how independent those steps were.

## Part 1. Full audit of one card (about 4 h)

### Before you open the model or the sources (about 40 min)

Read only the card's `title` and `scope_note` (frontmatter of `cards/<id>.md`) and the three counterfactuals (`VISION.md`, Modelling decisions 1). Do not run `show`, `model` or `cruxes` yet. Write both answers in the record before going on.

1. **Your own formula (blind re-derivation).** Sketch how you would compute the card's number: which quantities, multiplied or added how, and which counterfactual each term depends on.
2. **The evidence you would expect.** For the quantity you expect to matter most, write down what evidence should exist, who would produce it (which fields, which institutions, which kinds of study), and what form it would take (a trial, a survey of experts, a dataset, a model).

### Each parameter

For each parameter, in the order `aiwelfare cruxes risk/<id>` lists them, most influential first:

3. **Claim against source.** Run `aiwelfare claims risk/<id> --param <name>`. Open each claim's source at its locator. Check:
   - **value:** the number the passage gives;
   - **units and denominator:** e.g. per year or cumulative, per 10,000 or per person;
   - **population and geography:** whom and where the number covers;
   - **scenario or row:** the right one;
   - **time window:** the years it covers;
   - **interval kind:** e.g. a 95% CI, a scenario range, a range across models.
   
   Check also that the quote supports the value, and that the source record states author interests.
4. **Fit against claim.** Read the parameter's `fit` text (`aiwelfare model risk/<id>`). Does the distribution match what the claim says? For example, a lognormal "through a 90% range" should rest on a claim whose interval is a 90% range. Does the fit text say how a scope mismatch was bridged (a US figure used for the world, a 2017 figure used for 2030)?
5. **Assumptions.** For each `assumption` claim, read its rationale and `replace_with`. Would you sign the range? If not, write down the range you would sign.

### The card as a whole

6. **Your formula against the model's.** Compare your sketch (step 1) with the formula in the model's docstring (top of `models/<risk_id>.py`). List every difference. A difference is not necessarily an error, but each needs a reason, and the reason should appear on the card.
7. **Formula against code.** Check that `simulate()` computes the docstring's formula, term by term, under each counterfactual.
8. **Units.** Write each term's units and check that they multiply out to DALYs over 2026–2031. Most formula errors are unit errors, for example a per-year rate summed as though it were cumulative.
9. **Limiting cases.** With no exposure, or no AI effect, the result should be zero. "No modern AI" should give at least as large an effect as "frozen at 2026". Doubling an input that enters linearly should double the result. Run each case with `aiwelfare whatif`.
10. **Triangulation.** Compare the card with any independent estimate of the same or a nearby quantity (the prior-work catalogue, `related_work/catalog.yaml`, lists some). A disagreement of more than a factor of 10 needs an explanation, not necessarily a fix.
11. **Missing components.** Read "What a full card would add". Could any listed item, or anything unlisted, change the verdict on its own? If so, the triage verdict should say so.
12. **The evidence you expected against the evidence used.** Compare your list (step 2) with the card's sources. Record each mismatch: evidence you expected that the card does not use, and sources the card uses that you would not have thought of. Do not search now: each mismatch is an item for a later search or for an expert.
13. **Reproducibility.** Find the card's last `[DATALAD RUNCMD] Rebuild card <id>` commit (`git log --oneline -- results/<id>`) and run `datalad rerun --explicit <commit>`. It should finish with no changes (`git status` shows nothing new under `results/`).
14. **Prose against numbers.** Read `results/<id>/card.md` top to bottom. Does every sentence of the prose agree with the generated numbers? Do "What it rests on" and "What a full card would add" agree with what you found? Does every dig-deeper command run?

## Part 2. A sample of claims (about 30–60 min)

```
uv run aiwelfare sample-check --seed <YYYYMMDD of the run> --size 10
```

The command draws claims across all cards. A claim's chance of being drawn grows with how much the parameters it feeds move its card's estimate, so the time goes where an error would change a verdict. Every card counts equally. Assumptions are not drawn: part 3 covers them. Anyone can redraw the same sample with the same seed, as long as the claims and models are unchanged; the record names the commit.

For each claim, do step 3 of part 1, looking for the usual extraction errors:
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
- if it rests on sourced claims, check them as in part 1, step 3.

## Part 4. The open-questions log

Work through "Open questions for human or expert review" in `docs/roadmap.md`. For each item you can settle, record the answer (and the commit that applies it) and delete the item. Items that need an expert stay, with a note of what you found.

## Afterwards

- **The record.** Fill in `docs/checks/<date>.md`: the commit checked, the seed, the sample, every finding, and the error rate of the sample (errors ÷ claims checked). With 10 claims, the error rate is a rough signal: one error in ten is consistent with true rates from under 1% to over 40%.
- **Fixes.** Fix every error through an ordinary commit whose message cites the check (e.g. "Human check 2026-12-10: …"). A claim already published is not edited in place to fix an error (CLAUDE.md, "Ask the maintainer before"): add a corrected claim, point the model at it, and say so in the old claim's `notes`, as claims `clinical-ai-011` and `-042` do. A newer version of the same estimate (e.g. the authors' revised paper) is different: it updates the existing claim, keeping its ID, with a note in `notes`, and the commit message records the old and new values (maintainer, 2026-12-08; first case `cyber-health-infrastructure-009`). Rebuild the affected cards with `aiwelfare rerun`.
- **After this check.** No second check is planned in phase 1. Checks of single cards by experts in their fields come later (`docs/checking.md`, section VI).
