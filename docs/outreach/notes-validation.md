# Notes for the report: how we tried to check and triangulate the estimates

Working notes (2026-12-14) for a report section on validation, to be folded into `report.qmd` by its author. Facts and pointers only; nothing here is computed for the report.

## 1. A human check, attempted and paused

- **Method** decided by the maintainer on 2026-12-14 (`docs/checking.md`, section VI): one human check; one card audited in full (conflict and power concentration), including a blind re-derivation of the formula and a reflection on the evidence one would expect, written before seeing the model; and a random sample of 10 claims across all cards.
- **What happened** (`docs/checks/2026-12-14.md`, "Outcome of this attempt"): the checker, a scientist without expertise in the card's topics, stopped after about an hour, during the second parameter. Values stated in a source's abstract could be checked. The links that decide the card could not:
  - `survey_group`, a parameter that picks whose forecasts are used (experts or superforecasters), does not appear in the formula as written;
  - "AI's share of nuclear risk" is one minus the relative risk experts gave for a policy that keeps risky AI out of nuclear command and control. Reading a policy's effect as AI's share of the risk is the model's choice, not the survey's, and only an expert can judge it.
- **Two findings anyway:** a per-event quantity labelled "per year" (claim `conflict-power-015`; the arithmetic is right), and a quote that is only a table caption and does not support its value (`conflict-power-004`).
- **What it says about the tool:** the readers (ML engineers and people in adjacent roles) are in the checker's position. If the maintainer cannot follow the deciding number back to its sources in an hour, those readers cannot either. Traceability exists in the files, but not yet in a form a non-expert can follow.
- **What follows:** a traceability pass on the CLI and the site; a claim check by double extraction (a fresh agent session re-extracts each sampled value without seeing the claims); the human keeps the judgement calls; experts later, with targeted questions.

## 2. Saeri et al. (2026): why it cannot check the cards' magnitudes

Saeri et al. asked 272 experts, in a Delphi study, for a probability distribution over five severity levels for each of the MIT repository's 24 subdomains, late 2025 to late 2030, under "business as usual" and "pragmatic mitigations" (`sources/saeri-2026-delphi-ai-risks`, data in `sources/saeri-2026-delphi-ai-risks-data`).

It was planned as the main triangulation. Reading the paper and the data showed three problems:
- **The scale mixes harms.** Each level is defined across ten areas of harm. "Catastrophic" means more than 1 million deaths, *or* more than USD 100B, *or* civilisation-scale intangible harm such as "authoritarian lock-in". The authors note that experts may have focused on any one of these (paper, footnote b to "Risk Severity").
- **The distributions barely separate the subdomains.** Under business as usual, the panel's mean probability of "catastrophic" ranges from about 8% to 22% across the 24 subdomains (about 5% to 12% under pragmatic mitigations). Environmental harm and inequality and unemployment both get about 17%; the corresponding cards are around 10⁵ DALYs, the conflict card around 10⁶.
- **The lower levels do not match health either.** "Substantial" means 1–99 casualties (or USD 1M–100M). For environmental harm, the panel put about 21% on "negligible" or "minor", fewer than one casualty, where the card is almost certain of far more deaths from air pollution.

So the study cannot confirm or contradict a card's order of magnitude. At most it supports a loose comparison of rankings, and the flat distributions make even that weak. (Panel means from `severity_aggregate` in the OSF snapshot, recorded as claims `saeri-delphi-101`–`340` by `related_work/saeri-delphi/extract_claims.R`; every card shows them for its subdomains.)

## 3. Independent estimates that could check magnitudes

Estimates in deaths, from sources the cards do not use, in the prior-work catalogue (`related_work/catalog.yaml`):
- **Bio misuse:** Forecasting Research Institute, *Forecasting LLM-Enabled Biorisk and the Efficacy of Safeguards* (2025): the median expert's annual probability of a human-caused epidemic killing 100,000 or more, with and without certain LLM capabilities (catalogue `williams-fri-llm-biorisk-2025`; full text not yet read). Only partly independent: Righetti, whose model the bio-misuse card uses, is a co-author.
- **Catastrophic tails (bio, conflict):** LEAP wave 9 (2026): experts' probability of an AI-related catastrophe killing more than 10% of humans by 2030, under slow and rapid progress (`fri-leap-wave9-risks-2026`; summary only read).
- **Malicious use, lumped:** the *Lancet* Commission (2026), 10.4 billion amenable DALYs for 2025–2100, with no breakdown by year or pathway (`docs/reference/lancet-commission-ai.md`).
- **No independent estimate found** for environmental footprint, labour displacement, chatbots and mental health, autonomous vehicles, cyberattacks, clinical AI or biomedical research. Those cards are, as far as the search went, the only estimates of their quantity.

Not independent: Righetti (2025) and the Forecasting Research Institute's nuclear survey already feed the bio-misuse and conflict cards.

## 4. Mechanical checks (for completeness)

Quotes found in their sources (`aiwelfare check-quotes`), schemas (`aiwelfare validate`), reproducible builds (`datalad rerun`), 148 tests. On 2026-12-14, on a clone without the encrypted copies of paywalled sources, 95 quotes were found, 2 found with spacing differences, none missing, 65 not checkable there.
