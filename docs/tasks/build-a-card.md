# Task: build one card

A self-contained brief for a separate session that builds **one** card end to end: sources → claims → model → prose → generated card. Launch it once per card, naming the card in the prompt, e.g.:

> Read `docs/tasks/build-a-card.md` and build the card **Clinical AI (net)**.

**Phase 1 (decided 2026-12-04; `VISION.md`, scope decision 6): build cards as triage estimates (D18), not full D4 cards.** The steps below describe a full card. For a triage card, follow them at D18's lighter depth, set `stage: triage` in the prose frontmatter, and copy the shape of an existing triage card (e.g. `cards/cyber-health-infrastructure.md`, `models/cyber_health_infrastructure.py`) instead of the US air-pollution card. Full cards are phase 2.

Written 2026-11-27. Work on a branch named after the card (`git switch -c card/<risk-id>`) then push with `datalad push --to origin`, never with `git push` alone: it sends your branch **and** the `git-annex` branch (source URLs and checksums, never the files), and open a pull request; do not merge it.

## Read first

1. `CLAUDE.md`: hard rules (never invent a number, atomic claims, quotes under 25 words and checked with `aiwelfare check-quotes`, DataLad provenance).
2. `VISION.md`: the question, the scope decisions (DALYs, 2026–2031, **global**, net effects, scale only), and the modelling decisions. In particular:
   - the three counterfactuals
   - probability × severity with Monte Carlo
   - no hidden weighting of evidence
   - estimates are never summed
3. `docs/decisions.md`. These are binding:
   - **D2:** cards are defined top-down; finer pathways are *components* of a card, and harm and benefit of one technology share a card
   - **D4:** card structure
   - **D11, D12:** tail flag and confidence, both computed
   - **D14:** combining evidence
   - **D15:** how sources enter
   - **D16:** baselines
4. `docs/roadmap.md`: your card's row in "The cards" table gives its components; check its status and the scope cuts.
5. `docs/sources.md`: the step-by-step procedure for sources and claims, with a worked example.
6. **The worked example:** the environmental-footprint card (it replaced the US-only data-centre air-pollution card on 2026-12-04, which stays in git history). Read its source records (`sources/iea-2025-*`, `mcduffie-2021-*`, `ember-2026-*`, `han-2026-*`, `chen-2026-*`, `muller-2026-*`), its claims (`claims/environmental-footprint/`), its model (`models/environmental_footprint.py`), its prose (`cards/environmental-footprint.md`, which carries both the triage fields and the full-card fields) and its output (`results/environmental-footprint/card.md`). Copy its shape.

## Starting points per card

From the prior-work catalogue (`related_work/catalog.yaml`; read each entry's `accessed` field, since several were read only at abstract level). Treat these as a starting list, not as complete: search further for your card (see step 1).

| Card | Risk ID | Catalogue entries to start from | Notes |
|---|---|---|---|
| Clinical AI (net) | `clinical-ai` | Benefit: `masai-mammography-trial-2026`, `verma-chartwatch-2024`, `boussina-composer-sepsis-2024`, `el-arab-ai-cost-effectiveness-review-2025`, `vithlani-ai-economic-evaluations-2023`, `deloitte-ai-healthcare-europe-2020` (upper bound only). Harm: `lin-fda-ai-device-reporting-2025`, `handley-ai-fda-device-reports-2024`, `susanto-ml-cds-scoping-review-2023`, `draelos-llm-unsafe-medical-answers-2025`. Both: `fri-leap-wave10-benefits-2026` | Per-patient effects need an uptake figure (how many patients actually get the tool, globally) to become population DALYs |
| Biological misuse | `bio-misuse` | `righetti-govai-bioterrorism-2025` (already an expected-deaths Monte Carlo model), `williams-fri-llm-biorisk-2025`, `saeri-delphi-272-experts-2026`, `fri-leap-wave9-risks-2026`, `lancet-commission-threats-2026` | Triage card built 2026-12-03 (claims start at `bio-misuse-101`; the former mock card used 001–012) |
| Chatbots and mental health (net) | `chatbots-mental-health` | Harm: `perlis-genai-depression-2026`, `olsen-chatbot-psychiatric-records-2026`. Benefit: `heinz-therabot-rct-2025`. Both: `fang-chatbot-psychosocial-rct-2025`, `fri-leap-introduction-2025` (exposure) | The prior-work search did not search therapy chatbots: do so |
| Cyberattacks on health and critical infrastructure | `cyber-health-infrastructure` | `barrett-saferai-cyber-2025`, `murray-saferai-methodology-2025`, `mcglave-ransomware-hospitals-2023`, `longtermwiki-ai-cyber-tail-2026` (weak), `saeri-delphi-272-experts-2026` | |
| Autonomous vehicles (net) | `autonomous-vehicles` | `iihs-waymo-crash-rates-2026`, `fri-leap-introduction-2025` (adoption) | Global deployment is small within the window; say so |
| Labour displacement | `labour-displacement` | `obrien-death-by-robots-2022`, `fri-leap-wave9-risks-2026` | Most harm is "not captured in DALYs"; list it there |
| Conflict and power concentration | `conflict-power` | `saeri-delphi-272-experts-2026` (weapons, power-centralisation subdomains), `wigley-autocratisation-uhc-2020`, `bollyky-democracy-mortality-2019`, `lancet-commission-threats-2026`, `rivera-llm-escalation-wargames-2024`, `karger-xpt-2023` | The card must say that autocratisation's measured health effects build up over about ten years, so most fall after 2031 |
| Environmental footprint | `environmental-footprint` | **Triage built 2026-12-04.** The former US card's sources and claims; GBD claims 036–037 (global deaths and DALYs from ambient PM: use the GBD ratio, about 25 DALYs per death); `hsph-cork-datacentre-sites-2026` | Must be **global**. Decided 2026-12-04: the repo keeps nothing US-specific. Build it under the new ID `environmental-footprint` (reusing the US card's sources where they help), then remove the US card (`data-centre-air-pollution`: model, prose, results and US-only claims; it stays in git history). First move the tests that use the US card as their full D4 card onto another card |
| Faster biomedical research | `biomedical-research` | `fri-leap-wave10-benefits-2026` | Evidence within the window is thin (roadmap); say so rather than stretch |

Risk IDs above are proposals; confirm with the maintainer if unsure.

## Prerequisite for net cards: done (D17)

**Done 2026-11-27** on branch `clinical-ai-card`; see D17 in `docs/decisions.md`. Net models declare `COMPONENTS`, `simulate()` returns one magnitude per component, and the net (harms − benefits) is shown on a mirrored log axis. The original brief for this step is kept below for reference.

### Original brief

Four cards are **net** (D2): clinical AI, chatbots and mental health, autonomous vehicles, and any other card with both a harm and a benefit component. The engine and card format do not support this yet: a model returns one quantity (DALYs lost), and the dotplot uses a log axis that cannot show a negative or zero-straddling net.

The first session that builds a net card must:
1. **Propose a design** to the maintainer before implementing. A suggested starting point:
   - Models may declare `COMPONENTS` (name → harm or benefit), and `simulate()` returns one array per component.
   - The engine reports each component and the net (harms − benefits), all in DALYs.
   - The card shows every component's distribution separately (each on its own log-scale dotplot) and the net as a signed figure with its interval.
   - The overview row is the net (D6 will need a symmetric-log or split axis; flag it for the website task).
2. **Record the agreed design** as a new decision in `docs/decisions.md`, and update the D5 text if the dotplot rule changes.
3. **Implement and test it** (`src/aiwelfare/engine.py`, `card.py`, `cli.py`, `tests/`) in the same pull request, with the existing cards still building unchanged.

## Steps

### 1. Find and read the evidence
- Start from the table above, then search for what it misses. In particular:
  - population-scale estimates
  - global (not single-country) figures
  - uptake or exposure numbers
  - independent estimates of the same quantity
- Log what you searched, as in `related_work/search_log.md`: add a short section for this card.
- **Read every source before extracting from it.** Cite the primary source, never press coverage (D15). Pin versions.
- If a key source is paywalled or blocked, **ask the maintainer to supply the PDF** (that is how the *Lancet* Commission was obtained). Do not work around access controls.

### 2. Register sources (D15, `docs/sources.md` §2)
- Use `datalad download-url` where the source can be downloaded; record `redistribution` honestly (most papers are `url-only`).
- For files the maintainer supplies, save them with `datalad save` and record the URL with `git annex registerurl`. See the *Lancet* sources for the pattern.
- **Never** commit IHME data, or anything else that may not be redistributed, into git. GBD lives in the `baselines/gbd/` subdataset, where every file is annexed.

### 3. Extract claims (`docs/sources.md` §3)
- **Atomic:** one quantity, one value or range, one condition set. Record units, geography, time window and conditions as the source states them; never convert in a claim.
- **Quote:** verbatim, under 25 words. Check every quote mechanically against the source text: extract the PDF text (e.g. with PyMuPDF, into the scratchpad, not the repo) and search for the quote, allowing only line-break hyphenation and whitespace differences.
- **Assumptions:** where no source gives a needed value (e.g. extrapolating a national figure to the world), write an `assumption` claim with a rationale and `replace_with`. Assumptions show up flagged on the card.
- **Tags:**
  - `work/<slug>` for passages that link a kind of work to the card
  - `not-captured/<slug>` for harms the DALY number leaves out
  - `access-mode/<mode>` for evidence on open-weight, API or locally-run frontier models

### 4. Write the model (`models/<risk_id>.py`)
- Follow the module contract at the top of `src/aiwelfare/engine.py`: `RISK`, `TITLE`, `GEOGRAPHY` (must be `"global"`), `WINDOW`, `COUNTERFACTUALS`, `NOT_MODELLED` (with a reason for each counterfactual you cannot model), `params(ds)`, `simulate(...)`. Optional: `ACCESS_MODES` and `access_shares()`, `STOCHASTIC`, `deaths()`.
- **Every parameter cites claims.** State in its `fit` text how the claims became a distribution. Fixed inputs are declared parameters too (`fixed(...)`, `fixed=True`), never hidden constants.
- **Probability × severity**, with distributions, not point values.
- **Where several sources estimate the same quantity**, keep one variant per source and mix them with equal weight (D14). Do not average them.
- **Keep it small and readable** (VISION.md: "a small, readable model"). Components are the card's sub-pathways; don't add a component the evidence cannot support. Say so in the card's limitations instead.

### 5. Write the prose (`cards/<risk-id>.md`)
Copy the frontmatter keys of `cards/environmental-footprint.md`: `one_line`, `group` (D7), `scope_note`, `neighbour_for_flip`, `index_entries`, `cruxes` (plain-language high/low readings of the main parameters), `kinds_of_work` (descriptive only: **no tractability or neglectedness ratings**), `not_captured`, `limitations`. Plain-language sections: "Is this big?" and "Which AI does it come from?".

**Put no numbers in the prose:** every number on the card is generated. Quote `close_to_ml` values (`"yes"`, `"no"`): YAML reads bare yes/no as booleans.

### 6. Build and check
- `uv run aiwelfare validate`, `uv run pytest`, `uv run ruff check src tests models`.
- Commit the inputs, then build through DataLad: `uv run aiwelfare rerun risk/<risk-id>`. It records a `datalad run` commit with the card in `results/<risk-id>/`. Then check that `datalad rerun <that commit>` reproduces it with no changes.
- Read the generated card top to bottom as a reader would:
  - Does every section make sense?
  - Are the cruxes plausible?
  - Is the tail flag right?
  - Do the "dig deeper" commands work?
- Add tests for anything new you built (e.g. the net-card support).
- Rebuild the website, `uv run aiwelfare build site`, and open `site/index.html`: the card should appear on the overview chart (global cards only; triage rows hollow and tagged "triage") and have its own page. `site/` is not committed. The site tests (`tests/test_site.py`) run on whatever is in `results/`, so they check the new card too.

### 7. Update the docs
- `docs/roadmap.md`: the card's status; anything you are parking goes under "Circle back to".
- `CLAUDE.md` "Current status", briefly.
- Commit messages say **why** the estimate is what it is (they feed the card's changelog).

## Ask the maintainer before

- **Changing the card's components or scope** (D2): e.g. dropping a component, or wanting to split the card.
- **Adding a decision or changing one:** the net-card design above, for instance.
- **Renaming or moving existing files** (as for the US air-pollution card, which the environmental-footprint card replaced on 2026-12-04).
- **Adding a dependency or external service.**
- **Modifying a source file or claim that has already been published.** Add a new source or claim instead and supersede the old one.

## Done when

- The card builds through `aiwelfare rerun`, with every number traceable to claims and every assumption flagged.
- Its estimate is global and labelled with its counterfactual.
- It shows on the website (`uv run aiwelfare build site`).
- Tests, validation and lint pass.
- The pull request explains what drives the estimate, what the main assumptions are, and what is parked.

## Lessons from the first card session (2026-11-27)

- **Bot checks and paywalls:** do not work around them. Add the item to "Items for the maintainer to fetch" in `docs/roadmap.md`, carry on with what can be read, and record the gap in the card's limitations.
- **Full text from Europe PMC:** when the PDF links sit behind a bot check, the REST endpoint `https://www.ebi.ac.uk/europepmc/webservices/rest/<PMCID>/fullTextXML` often works for open-access papers. Use it as the source `url`.
- **Annex text files explicitly.** This repo's `.gitattributes` annexes binary files only, so an XML or HTML full text would be committed to git itself. Download with `datalad download-url --nosave`, then `git annex add --force-large <file>` and `git annex registerurl <key> <url>`.
- **Checking quotes:** the generator used for clinical-AI claims, which checks each quote against the source text with whitespace and hyphens normalised, was a scratch script (not in the repo). Re-create one, or promote it into `src/aiwelfare` if a second card needs it.
- **Evidence basis of assumption parameters:** cite only the `assumption` claim in the parameter's `claims`, and put supporting context in the assumption's rationale. Citing a measured context claim would make the parameter count as "measured" for D12.
- **Known quirk, not fixed:** for single-quantity cards, `card._crux_rows` assumes a parameter's high end raises the estimate. Net cards check the direction; harm cards do not, and no crux currently shown on a harm card is affected (air pollution's `conventional_growth` would be, if it ranked in the top three).

## In progress: Clinical AI (`clinical-ai`), paused 2026-11-27

Branch `clinical-ai-card`. Decisions agreed with the maintainer:
- **Modelled:** hospital early warning (benefit); unsafe chatbot advice, counted only as the **excess over people's usual sources** (harm); errors from AI medical devices (harm).
- **Listed as not modelled:** diagnostics and screening; hallucinations in guidelines; biased algorithms.

**Done:**
- [x] D17 and engine support, tests (commit `fd3bebd`)
- [x] Nine sources registered and read (commit `7871a28`):
  - COMPOSER, CHARTwatch, the Yuan meta-analysis, Rudd 2020
  - OpenAI's report, Draelos, Bean
  - Lin, Handley
- [x] 41 claims in `claims/clinical-ai/`: quotes checked mechanically; 18 are assumptions with rationale and `replace_with`
- [x] `models/clinical_ai.py`: three components, one effect variant per study (D14); `open-only` is not modelled
- [x] `cards/clinical-ai.md`: prose, cruxes, kinds of work, not captured, limitations
- [x] Reader check (2026-12-03): every "dig deeper" command on the card runs.

**Parked 2026-12-03** until feedback from readers (roadmap, "Now"). The branch `clinical-ai-card` is merged into `main`; resume on a new branch.

**Known problem, to fix before generating the card.** `coverage_2026` and `coverage_2031` are drawn independently, and the model takes the larger of the two for 2031 (`models/clinical_ai.py`, `monitoring`). When the 2031 draw comes out lower (about 15% of draws with the current ranges), coverage does not grow at all, so under the default `frozen-2026` comparison the monitoring benefit is exactly zero in about 16% of futures. No source or assumption says "no growth"; it is an artefact. It also strengthens the top crux and raises the chance that the net is harmful. Proposed fix (not yet agreed with the maintainer): draw 2031 coverage as 2026 coverage × a growth factor, rewriting claim 011 as a flagged growth assumption (e.g. 1.5–8× as a 90% range), and correct the "never below 2026" wording in its rationale.

**Minor, seen in the reader check:** the changelog's "Why" column is cut off mid-word ("beyo"); `claims --tag access-mode` returns nothing although the card suggests it; `cruxes --component chatbot-advice` lists `study`, which does not affect that component (×1.00).

**Next, in order:**
1. Read the whole card in the terminal, as a reader would: `uv run aiwelfare show risk/clinical-ai`, then the same with `--counterfactual no-ai`. Check:
   - the kinds-of-work and not-captured sections
   - that every "dig deeper" command runs, including `--component`
   - the crux wording
2. Add tests:
   - add `clinical-ai` to `test_every_model_parameter_cites_existing_claims`, `test_card_has_d4_sections_in_order_with_commands` (net cards use a different kinds-of-work heading, so adjust `D4_HEADINGS`) and `test_committed_cards_are_current`
   - add JSON-contract entries for `dist`, `cruxes`, `whatif` and `compare` with `--component`
3. Commit the inputs, then `uv run aiwelfare rerun risk/clinical-ai`, and check that `datalad rerun <that commit>` changes nothing.
4. Add a "Clinical AI" section to `related_work/search_log.md`: the searches run this session (global AI health DALY estimates, TB CXR CAD screening volumes, chatbot health usage, RCTs of AI early warning, hospital adoption of sepsis models) and what each found.
5. Update `CLAUDE.md` "Current status" and the roadmap row, then push with `datalad push --to origin` and open the pull request (do not merge).

**Where the estimate stood when paused** (not a published number; regenerate before quoting):
- **Direction:** a net benefit, with the net harmful in a minority of futures.
- **What drives it:** the global coverage of AI early warning, and how much of the developer-site effect transfers. Both are speculation.
- **Confidence:** low. The chatbot-advice component is tail-dominated.
