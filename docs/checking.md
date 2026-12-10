# Checking the estimates: what could make them wrong, and how we look

Written 2026-12-08, before the first human check, to think the check through. **Status: proposal.** The maintainer decides which checks are adopted (section 6). The procedure itself is in `docs/human-check.md`, and will change to follow those decisions. A short summary is in `VISION.md`, Modelling decisions 8.

This page is for readers who want the detail: why the checks are what they are, and what they cannot catch.

## 1. Why a check is needed here in particular

Every card was researched, modelled and written by an AI agent (Claude), at the maintainer's request. Machines already check two things:
- every quote is found in its source (`aiwelfare check-quotes`);
- every number on a card traces to a claim, and the cards rebuild identically (`datalad rerun`, tests).

Nothing mechanical checks that the *reasoning* is right. Three kinds of error are typical of agent-made research, and none of them leaves a mechanical trace:
- **Plausible misreadings.** A number is quoted correctly, but taken from the wrong row, scenario or population, or read as an annual figure when it is cumulative.
- **Anchoring on what was found first.** The first credible source sets the frame (the formula, the range), and later reading adjusts it only a little. A source that would have changed the frame may never have been looked for.
- **Shared blind spots.** One agent built every card, so the same mistake can recur across cards. Asking an agent with the same context to check its own work is not an independent check.

So the checks below rely on **independence**: a person, or failing that, a fresh agent session that has not seen the card's numbers or reasoning.

## 2. Where a number can go wrong

A card's number is a formula applied to inputs, and the inputs rest on sources. An error at each layer has a different size and needs a different check.

| Layer | What can go wrong | Example | How much it can move a card | Checked now? |
|---|---|---|---|---|
| **A. The question** | The card's boundary or counterfactual is drawn so that it counts the wrong thing | Counting all hospital ransomware rather than the part AI adds | Any amount; often the largest | No |
| **B. The formula** | A missing term, a wrong chain of causes, double counting, a rate used as a total | Multiplying by years twice; leaving out a pathway that dominates | Easily a factor of 10 or more | Partly: the docstring formula against the code (part 1, step 4), for one card per run |
| **C1. Sourced inputs: extraction** | The claim misreports what the source says | Wrong units or denominator, wrong scenario, CI read as a range | Usually a factor of 2–10 on one input | Yes: claim sample (part 2) and full audit (part 1) |
| **C2. Sourced inputs: transfer** | The claim is right, but used for something it doesn't measure | A US 2019 rate used for the world in 2030; a trial effect used for everyday use | A factor of 2–10, sometimes more | Partly: the fit text, in the full audit only |
| **D. Speculative inputs** | No source gives the value; the range is the agent's judgement | The share of a risk that AI adds; how fast uptake grows | Decides most verdicts (section 3) | Partly: the deciding one per card (part 3) |
| **E. The evidence base** | A crucial source was never found, or the sources found lean one way | A meta-analysis that contradicts the one trial used | Unknown until found; can change the frame | No |
| **F. Code and presentation** | A bug in the engine; prose that says something the numbers don't | | Any amount | Yes: tests, rerun, prose check (part 1, step 6) |

The current procedure (`docs/human-check.md`) covers C1 well, and covers C2, D and F in part. It does not check A, B (beyond one card's code), or E.

## 3. Where the uncertainty actually is

What a check is worth depends on how much the checked part can move a verdict. The cruxes (`aiwelfare cruxes`) measure that: how far the expected value moves when one input goes from the low end to the high end of its range.

From the cards built on 2026-12-08 (`confidence` in each `results/<id>/card.json`):
- In **8 of the 9 cards**, the parameter that decides the verdict ("Decided by") is **speculation**. The exception is environmental footprint, decided by a modelled input.
- In 8 of the 9 cards, **70–100% of the swing** comes from inputs based on speculation or expert judgement. The exception is environmental footprint, at 12%.

Being the top crux is not the same as deciding the verdict. `aiwelfare stress all` (added 2026-12-08) applies the D18 verdict rule again with speculative inputs pinned at the ends of each card's own ranges:
- Pinning the deciding input alone at its 5th or 95th percentile changes the verdict of 4 of the 9 cards: labour displacement, chatbots and mental health, and clinical AI (all decided by speculation), and environmental footprint (decided by a modelled input; its one speculative input also moves it across the line).
- Pinning **every** speculative input at once, at the end that lowers and then raises the expected value, changes the verdict of 6 of the 9 cards. Only autonomous vehicles, bio misuse and cyberattacks keep their verdict at both ends. Both net cards change sign.

This is a stress test, not a scenario: a future in which every speculative input sits at a 5th or 95th percentile at once is unlikely if they are independent. It shows that the verdicts rest on speculation as the agent bounded it; it cannot show whether those bounds are wide enough.

So the claim sample, which checks sourced claims against their sources, checks the inputs that move the estimates least. It is still worth doing: an extraction error is cheap to find and embarrassing to publish. But for the verdicts, the checks that matter most are on the speculative inputs (D), the formulas (B), and whether better evidence exists for the deciding quantity (E). Where better evidence exists, a speculative input could become a sourced one.

## 4. Checks, layer by layer

Each check states what it is for, how to do it, and roughly how long it takes for one card.

### A and B. The question and the formula

1. **Blind re-derivation (about 20 min).** Before opening the model, the checker reads only the card's title, scope note and counterfactual. They then sketch how they would compute the number: which quantities, multiplied or added how. Then they compare the sketch with the model's formula and list every difference. A difference is not necessarily an error, but each one needs a reason, and the reason should appear on the card. This is the most direct test of anchoring.
2. **Formula against code (existing part 1, step 4).** Check that `simulate()` computes what the docstring says, term by term, under each counterfactual.
3. **Units (about 10 min, or automated).** Write each term's units and check that they multiply out to DALYs over 2026–2031. Most formula errors are unit errors, for example a per-year rate summed as though it were cumulative. This could later become an automated test (proposal: units declared on each parameter).
4. **Limiting cases (about 10 min).** With no exposure, or no AI effect, the result should be zero. The "no modern AI" comparison should give at least as large an effect as "frozen at 2026". Doubling an input that enters linearly should double the result. Each case can be run with `aiwelfare whatif`.
5. **Triangulation (about 20 min, where possible).** Compare the card with any independent estimate of the same or a nearby quantity, such as a top-down figure when the card is bottom-up. The prior-work catalogue (`related_work/catalog.yaml`) lists some. A disagreement of more than a factor of 10 is a flag that needs an explanation, not necessarily an error.
6. **Missing components (about 10 min).** Read "What a full card would add". Could any listed item, or anything unlisted, change the verdict on its own? If so, the triage verdict should say so.

### C. Sourced inputs

7. **Claim against source (existing part 1, step 1, and part 2).** Unchanged.
8. **Transfer (existing part 1, step 2, extended to the sample).** For each sampled claim, also ask whether the claim measures what the parameter needs (population, setting, years). If not, does the fit text say how the gap was bridged?

### D. Speculative inputs

9. **Would you sign it (existing part 3).** Read the rationale, and record the 90% range you would sign.
10. **The flip point (proposal: a small CLI addition).** For the deciding input, compute the value at which the card's verdict would change (e.g. from "small" to "plausibly large"). The checker then judges how plausible it is that the true value lies beyond that point. This is a sharper question than "is this range right?", because it asks only about the part of the range that matters. `aiwelfare whatif` can already find it by trial; a `flip-point` command would make it one step.
11. **Expert review (later, for the deciding inputs).** A domain expert reads the deciding input's rationale and gives their own range. This is the only check here that brings in knowledge the project lacks. It needs contacts, so it is not part of the routine check.

### E. The evidence base

12. **An independent search for the deciding quantity (about 30 min per card).** The checker, or a fresh agent session that is not shown the card's sources, searches for estimates of the card's deciding quantity. Every relevant source found is compared with the card's list.
    - If an independent search finds nothing new, that is some evidence the search was adequate.
    - If it finds a source that would change the range, the card is updated.
    - With two independent searches (e.g. the maintainer's and a fresh agent's), the overlap between them gives a rough sense of how much both missed: little overlap means much is still unfound. This is the capture–recapture idea used to estimate how complete systematic reviews are.
13. **Citation chaining (about 15 min).** For the one or two sources the deciding input rests on most, look at the works they cite and the works that cite them (e.g. through Google Scholar or Semantic Scholar). Later work that corrects or contradicts a source is easiest to find this way.
14. **The question to an expert.** "What is the one paper you would be embarrassed to see missing from this card?" Cheap to ask; it goes with check 11.

Every search is logged in `related_work/search_log.md`, including searches that find nothing.

### F. Code and presentation

15. **Existing checks.** The tests, `datalad rerun`, prose against numbers, and the dig-deeper commands (part 1, steps 5 and 6).

## 5. What no check here can catch

- **Errors shared by the checker and the agent.** A checker who would make the same misreading won't find it. Expert review (11, 14) is the only partial remedy.
- **Unknown pathways.** A way AI affects health that nobody has written about is outside every card. The scope cuts and "not covered" list name the known gaps only.
- **The future.** The estimates run to 2031. No check can verify a forecast. Checks can only show that it rests on stated evidence and assumptions, and that the arithmetic is right.

## 6. Decisions for the maintainer

The current procedure takes about 3.5–5 hours. Adding every check above to every card would take far longer. The choices below change what the first run covers:

1. **Add formula checks (1, 3, 4, 5, 6) to the full audit of one card per run?** About +1 h per run. Without them, formula errors are found only through the code comparison (step 4).
2. **Add a light formula check to every card?** Checks 1 and 4 only (blind re-derivation and limiting cases), about 30 min per card, so about 4.5 h for nine cards. This is the only way to look for a wrong formula on cards other than the one audited.
3. **Add an independent search for the deciding quantity (12, 13)?** For the audited card only (about 45 min), or for every card decided by speculation (8 cards, about 6 h, or less if a fresh agent session runs the searches and the maintainer reviews what they find).
4. **Build the `flip-point` command (10)?** About an hour of session time. It makes part 3 sharper for every card.
5. **Keep the claim sample at 10 claims, or reduce it** to make room for the checks above? Section 3 suggests it checks the least influential part of each card.
6. **Expert review (11, 14):** leave for after phase 1, or ask contacts now about the deciding inputs?
