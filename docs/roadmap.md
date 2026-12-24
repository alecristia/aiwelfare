# Roadmap

What we are working on **now**, and what we will **circle back to**. Update this file when a strand starts, finishes or changes status. Decisions themselves stay in `docs/decisions.md`; this file only tracks work.

Last updated: 2026-12-21 (Lancet vs baselines gap added to the top of "Pick up here"). Before that, 2026-12-08 (site published and reworked after feedback; private encrypted copies of non-downloadable files; two supplied papers used; checking rationale written; **coverage work added before the human check: the MIT AI Risk Repository mapping and Saeri et al.**; time spent and time left; see "Pick up here"). Progress notes added 2026-12-18 (*Lancet* threats table merged, PR #23; IHME data requested).

**Two phases (decided 2026-12-04; `VISION.md`, scope decision 6).** **Phase 1, now,** is a minimum viable product at triage depth: a triage estimate (D18) for every card, a human check, then reader feedback. **Phase 2, later and in this repo,** builds full cards (D4), in the order the feedback suggests. Everything below about full cards belongs to phase 2.

---

## The cards

Nine cards, defined from the top down (D2, amended 2026-11-27). The pathways listed under each card are **components of its model**, not separate cards. Harms and benefits of the same technology share a card and are shown as a net effect.

| Group (D7) | Card | Components | Status |
|---|---|---|---|
| Malicious use | **Biological misuse** | AI-assisted design or synthesis of pathogens | Triage built: **plausibly large**, tail-dominated |
| | **Cyberattacks on health and critical infrastructure** | AI-enabled cyberattacks, ransomware on hospitals; AI malfunctions in critical infrastructure | Triage built: **small** (hospital ransomware only; the infrastructure tail is not modelled) |
| | **Conflict and power concentration** | Autonomous weapons and AI targeting; AI-driven escalation, incl. nuclear; AI-enabled autocratisation and repression; mass political deepfakes | Triage built: **plausibly large**, driven by AI's share of nuclear risk (deepfakes not modelled). The card must say that the measured health effects of autocratisation build up over about ten years (Wigley et al. 2020), so most of them fall after 2031 |
| Malfunctions and everyday use | **Clinical AI and chatbot medical advice (net)** | Benefit: diagnostics and monitoring. Harm: errors in clinical care, hallucinations entering clinical guidelines, consumer chatbot medical-advice errors, biased clinical algorithms | Triage built: **unknown**, net harmful in 15% of futures (early warning vs chatbot advice and device errors; diagnostics not modelled) |
| | **Chatbots and mental health (net)** | Harm: worse mental health from heavy use. Benefit: therapy chatbots | Triage built: **unknown**, sign unsettled |
| | **Autonomous vehicles (net)** | Road injuries averted and caused | Triage built: **small** |
| Systemic | **Environmental footprint** | Air pollution from data-centre electricity (more components possible, e.g. water) | Triage built (global, 2026-12-04): **plausibly large**, only just (upper end 330k against a line of 307k); replaced the US-only card |
| | **Labour displacement** | Job loss → mortality | Triage built: **borderline** (small vs frozen-2026, plausibly large vs no AI) |
| Benefits | **Faster biomedical research** | AI-accelerated drug discovery and research | Triage built: **small**. AI-discovered drugs barely reach patients by 2031; faster trials, repurposing and vaccines not modelled |

### Not covered: scope cuts

The repo does not estimate these for now. Every output that lists the cards should list them too, so readers see what is and is not covered.

| Not covered | Why |
|---|---|
| **Loss of control** (misaligned autonomous AI) | Within 2026–2031 it is almost entirely a tail risk. The *Lancet* Commission treats it as one of three AI pathways, so it is the most important cut for readers deciding whether to work in AI safety |
| **Health misinformation** (e.g. vaccine misinformation at scale) | Cut to keep the number of cards manageable; evidence not yet searched |
| **Disruption of financial institutions** | Reaches health only indirectly, through recessions |

Harms that fall inside a card but outside DALYs (e.g. loss of rights under autocracy) are listed on each card under "What this number leaves out".

---

## Task briefs (launch each in its own session)

| Brief | Use |
|---|---|
| `docs/tasks/build-a-card.md` | Build one card end to end. Launch once per card: "Read `docs/tasks/build-a-card.md` and build the card **<name>**." |
| `docs/tasks/website-and-explorer.md` | Build the static site and parameter explorer |
| `docs/tasks/card-literature-sections.md` | **Done 2026-12-14.** Reorder the card sections and add "Complementary perspectives in previous literature" (*Lancet*, MIT, Saeri et al.), with tabs on card pages (D18, amended 2026-12-14) |
| `docs/tasks/prior-work-search.md` | The literature search (done; kept for reference and for follow-up rounds) |

---

## Done

- **Milestone 1 (2026-11-27):** schemas, `aiwelfare` package and CLI (every command, all with `--json`), Monte Carlo engine, card builder with quantile dotplots, tests. Two demonstration cards: data-centre air pollution (real data, US only, built through `datalad run`) and bio misuse (invented data, `mock/`).
- **Prior-work search, rounds 1–5** (PRs #1, #2): catalogue, search log and summary in `related_work/` and `docs/related-work.md`. The *Lancet* Commission main text and appendix are registered as sources.
- **Card list:** nine cards defined top-down, and three scope cuts (D2, amended 2026-11-27).
- **Baselines (D16):** six global GBD 2023 risk factors in `baselines/`, all at level 2 of the GBD risk hierarchy (checked against GBD's published naming: their level-3 children, e.g. particulate matter pollution and smoking, carry different names; the two metabolic risks are the same at levels 2 and 3), from the GBD subdataset `baselines/gbd/` (every file annexed, never pushed). Cards show their size against each one ("about 1/35,000 of air pollution"). Global deaths and DALYs from ambient particulate matter are recorded as claims for the environmental-footprint card.
- **VISION.md:** global scope (scope decision 5) and "estimates do not add up" (modelling decision 7).
- **2026-12-03 to 12-04:** all nine triage cards (D18), the mock data removed, the *Lancet* reference page, the human-check procedure (PRs #3–#6).
- **2026-12-06 (second computer):** the site published on GitHub Pages as a marked draft, at <https://acristia.org/aiwelfare/> (D8, PR #10). The overview rewritten for newcomers. Cards cite their sources and show how the number is made (D18, amended). Install instructions in the README. `datalad push --to origin` made the push rule (the `git-annex` branch had not been pushed since 2026-11-27, so clones could not fetch sources). A draft EA Forum post (`docs/outreach/`, not posted).
- **2026-12-08:**
  - The `git-annex` branch pushed. Files that no URL provides (supplied PDFs, the GBD subdataset) are also kept in the maintainer's Dropbox, encrypted with the maintainer's GPG key (D1, amended; `docs/sources.md`, section 6).
  - Site, after the maintainer's feedback (PRs #11–#13): tabs (Overview, Results, What is left out, References, Change the assumptions), filters removed (D7, amended), the card table in the chart's order, a References tab, a new opening text with credits. Cards: "How the number is made" first, with why inputs are ranges; claim numbers linked to sources; "speculation" as the reader-facing label (D6, D18, amended). README: how outside contributors fork and push with DataLad.
  - Two supplied papers used (PR #13): McGlave et al.'s revised manuscript updates the cyberattacks death count (claim 009 updated in place; new rule in `docs/human-check.md`); Jayatunga et al. 2024 turns the biomedical launch count from pure speculation into pipeline × success rate × a narrower speculation. Both cards stay small.
  - `docs/checking.md` (proposal): what could make the estimates wrong, layer by layer, and checks for each. Speculation decides 8 of the 9 verdicts. `VISION.md` gets a reading guide and a summary (PR #14).
  - `aiwelfare stress` (for the write-up): pins each card's deciding input, then all its speculative inputs, at the ends of their own ranges and reapplies the D18 verdict rule. 6 of 9 verdicts change when all speculation moves together (`docs/checking.md`, section III). Added as a command rather than a script, so the write-up's numbers can be reproduced without the maintainer.

---

## Pick up here (2026-12-08)

**Top of the list (added 2026-12-21, maintainer): use the *Lancet* Commission to check our estimates.** Started because our baselines look 10–100× larger than the Commission's figures for the same threats on the Related work tab. **Findings so far (2026-12-21, PDFs read): `docs/reference/lancet-triangulation.md`** (working note; arithmetic in `related_work/lancet-commission/triangulation_check.py`). In short:
1. **Baselines pass.** The Commission's own reference-scenario attributable burden for the same GBD level-2 risks (main text, Fig. 9) is 0.56–1.05× ours per year over 2025–2100, as its trends predict (1.9× for rising glucose). Nothing is wrong with the "× 5".
2. **The gap in the table is a difference of measure, now sized.** Amenable = worst minus best future; both futures start from the 2025 reference and pull apart slowly (acceleration-bounded frontiers; for air pollution a 50-year logistic ramp, weight 0.04–0.09 in 2027–2031). Air pollution's amenable burden in 2027–2031 is ~10M DALYs, ~1% of its attributable burden. Over 75 years, amenable is 9–54% of attributable.
3. **The useful check is AI and nuclear**, where "amenable" is a whole expected burden (best = 0). Within 2027–2031 the median forecaster's AI burden (239M) is ~20× air pollution's amenable burden, the reverse of the 75-year ranking.
4. **Nuclear:** our forecasters' probabilities are similar to the Commission's, but our deaths per catastrophe (claim `conflict-power-015`, an assumption, mean 147M) are far below its 850M or extinction. If it is right, the conflict card's nuclear pathway is low by ~3–13×. The verdict holds; the magnitude does not.
5. **AI catastrophe:** the Commission's catastrophe-only part (80M, median forecaster) is ~60× the bio card's expected value. Mostly scope (loss of control, extinction, the card's single scenario), plus even spreading over 75 years, which likely overstates the near term.

**To do:**
- ~~(a) Record as claims~~ **Done 2026-12-21:** Figure 9 as claims 049–054 (read by script from the figure's vector drawing, through `datalad run`), the scenario construction 055–057, competing risks 058, the reference trends 059.
- ~~(b) The baselines in the *Lancet* table~~ **Done 2026-12-21 (maintainer's counteroffer):** baseline cells relabelled "burden attributable to …, against ideal exposure"; the note under the table explains amenable vs attributable and the AI/nuclear exception; a second table, "Checking our baselines", sets each baseline beside the Commission's Figure 9 value (`lancet.reference_check`, `aiwelfare lancet`, site Related work tab).
- (c) ~~Reconsider `conflict-power-015`~~ **Not for now (maintainer, 2026-12-21).** The nuclear lead is tentative: it compares two different surveys (different people, questions and years), and the Commission's "exactly 10% die" is its own simplification. It needs direct evidence (e.g. nuclear-famine studies) before any card change. The comparison itself goes into the paper, as an example of how the resource can be used to triangulate.
- ~~(d) Even spreading vs the forecasters' own timing~~ **Done 2026-12-21** (branch `xpt-near-term`): the tournament report registered (`fri-2023-xpt-existential-risk`), its 2030/2050/2100 answers as claims 060–083, `lancet.timing_check` and a "Timing check" section in `aiwelfare lancet --threat <id>`. AI: even spreading overstates 2027–2031 about 2–7× (median forecaster 240M → 33–89M DALYs); nuclear catastrophe: it fits. Not on the site yet (maintainer to decide).
- **Site changes (maintainer, 2026-12-21; branch `xpt-near-term`):** the AI row of the *Lancet* table shows the range with the forecasters' own timing (‡); Results is the first tab, with the chart above the card table; the "only open-weight" comparison is gone from the site (it stays in VISION.md and the CLI); the chart's triage line is replaced by a faint diagonal watermark, "AI-estimated · orders of magnitude only", behind the rows; the sticky banner is smaller on phones; the "Canonical default chart" link is removed.
- **Third round (same day):** card pages say "Switch the comparison in the Results tab"; on Change the assumptions, the sliders come before the chart, cards in the chart's order (`spec.chart_order`).
- **Card prose, accumulated before one rebuild (maintainer, 2026-12-21):** new one-liners on all nine cards ("what happens, then what drives the estimate"); "Global." removed from every scope note; on triage cards the scope note is no longer shown above the table, its unique content merged into "In short" below it; Clinical AI renamed "Clinical AI and chatbot medical advice (net)" (maintainer chose renaming over moving the chatbot-advice component), and it and the chatbots card each say what the other covers. **Not yet rebuilt.**
- **Traceability pass: done (2026-12-21).** The maintainer read the local site as a newcomer, card by card; every point they raised is fixed on PR #26 (see the bullets above).
- ~~New to-do~~ **Done 2026-12-22 (maintainer, 2026-12-21): dig into Rethink Priorities' Cross-Cause Cost-Effectiveness Model code** (<https://github.com/rethinkpriorities/cross-cause-cost-effectiveness-model-public>; Python core in `ccm/`, last pushed 2023-11-28; the repository states no licence, so reuse of its code needs asking). Question: can its AI existential-risk module, or its parameter distributions, be used to triangulate the conflict and bio-misuse cards, as the *Lancet* Commission was? The maintainer found the web tool hard to use; the site now points to its overview and code (Related work tab). **Read 2026-12-22: `docs/reference/rp-ccm-triangulation.md`** (arithmetic in `related_work/rethink-priorities-ccm/ccm_check.py`). In short: a weak check, because its near-term inputs (yearly extinction-risk table, catastrophe ratios, death shares) are unsourced in public. Nuclear: similar probability to our experts, but a mean of 5.3B deaths per catastrophe (ours 0.15B, *Lancet* 0.85B). AI misuse: its defaults imply ~660M expected deaths in 2027–2031, not usable. Bio: consistent in order of magnitude. **Maintainer, 2026-12-22:** exported RP's x-risk model document (registered as `rp-2023-ccm-xrisk-model`; it explains the method but gives no values or sources); the code is registered as `rp-2023-ccm-code`; access to the private catastrophe-parameters document requested; no Marani bio base rate; the comparison added to the paper (section 3.5) and to the Related work tab. Questions for RP logged in §6 of the note but not sent: the work is from 2023 and its lead developer has left RP, so no reply is expected. **Closed.** Only if access to the catastrophe-parameters document is granted: read it and add it to the note. The funding-landscape spreadsheet the maintainer also exported (project costs) is out of scope and not registered.
- (e) When IHME's yearly results arrive, check that air pollution's 2027–2031 amenable figure is near 10M.

**Where we are: tools to judge the quality of what we have done (task of 2026-12-24).** The question: is there an equivalent of PRISMA, funnel plots, p-curves and critiques such as Ioannidis's for "literature review + estimation"? Brief, with the maintainer's request quoted: `docs/tasks/quality-tools-for-evidence-integration.md`.

1. **Literature review: done 2026-12-24, awaiting the maintainer's reading.** `docs/reference/quality-tools-review.md` (88 journal articles; catalogue and search log in `related_work/quality-tools/`). No single accepted tool found. Close parallels for reporting (GATHER, STROBOD) and for certainty (GRADE Guidelines 30); partial ones for judging a finished model; none that detects bias from a single estimate, as a funnel plot does for many. Nearest in topic: Beard, Rowe and Fox (2020), who rate the methods behind estimates of existential risk; supplied by the maintainer as a book chapter (source `beard-2024-anthology-global-risk`).
2. **Next: the maintainer reads it** and decides whether the parallels fit. Optional: fetch the items under "Not accessed".
3. **Then: a separate agent proposes an evaluation framework** for this kind of work, from the meta-analysis tools and this review (the maintainer's plan; no brief written yet). The review deliberately proposes none and does not score this project.
4. **Separate effort, not planned:** quality problems specific to reviews done by AI.

**Left from the same session:**
- **Dropbox copy of the book** (needs the maintainer's passphrase): `git annex copy --to dropbox sources/beard-2024-anthology-global-risk`.
- **`docs/outreach/report.pdf` is out of date:** the six `@claude` notes in `report.qmd` were addressed and `report.md` rendered, but this computer has neither LaTeX nor `rsvg-convert`. The site banner links to the PDF, so render it before the next site release (`docs/outreach/README.md`).
- **One sentence of the report to revise (maintainer):** the introduction says the search for tools equivalent to quality assessments for meta-analyses "failed". The review found partial equivalents.

**Next session (note of 2026-12-18).**
1. **First, check what the maintainer committed.** Left uncommitted on `main` at the end of 2026-12-18:
   - the maintainer's report work (`docs/outreach/report.qmd`, `README.md`, `references.bib`, `apa.csl`, `report.pdf`, `src/aiwelfare/flowcharts.py`);
   - `docs/outreach/notes-discussion-2026-12-16.md`, the maintainer's notes from a claude.ai discussion, moved here from `docs/tasks/`, for possible use in the paper;
   - this roadmap update;
   - the new banner (`src/aiwelfare/site.py`, `tests/test_site.py`).
2. **The banner:** it now stays on every page permanently: "Research by a non-expert and AI (read more). Please do not cite these numbers. Corrections and comments are welcome. Open an issue." "Read more" links to `docs/outreach/report.pdf` on GitHub, which exists only once the PDF is committed.
3. **Then the traceability pass** (item 2 of the 2026-12-14 order below).
4. **Still parked, for the maintainer to decide:** the gap issues, the framework seed list and the supplied clinical-AI papers.
5. **Discarded:** the human check, the spot-check, the redesigned claim check, the triangulation table and full cards. The maintainer expects to close the project at triage depth.
6. **Waiting on IHME:** its results by year, to fill the * cells of the *Lancet* table.

**Where things are.** Everything is merged into `main` (PR #14). Tests (122), lint, `validate` and `check-quotes` pass; each card reproduces under `datalad rerun`. The site is live as a draft at <https://acristia.org/aiwelfare/>, rebuilt from `main` on every merge. A human-check record was started on 2026-12-08 (commit, seed, sample) but the check was paused, so that its method could be thought through first (`docs/checking.md`) and the coverage work below done before it. The record was never committed and was deleted on 2026-12-10: the cards and the method have changed since, and a new record is drawn when the check runs.

| Card | Triage verdict (vs AI frozen at 2026) | Decided by |
|---|---|---|
| Autonomous vehicles | small: median ~10⁴ DALYs averted (nearest power of ten since 2026-12-04; ~10³ before) | growth in driverless miles |
| Labour displacement | borderline: upper end 300k (line: 307k); plausibly large vs no AI | transfer of the Finnish job-loss effect |
| Chatbots and mental health (net) | unknown: net harmful in 68% of futures | causal share of the depression link |
| Bio misuse | plausibly large, tail-dominated: up to 4.8M | uplift realised past safeguards by 2031 |
| Cyberattacks (built 2026-12-04) | small: median ~10³ DALYs, upper end 25k (also small vs no AI; death count updated 2026-12-08) | AI growth in successful attacks on hospitals after 2026. Only hospital ransomware is modelled: attacks on grids and other infrastructure have no death estimate, so they are listed under "What a full card would add" (maintainer, 2026-12-04) |
| Conflict and power concentration (built 2026-12-04) | plausibly large: median ~10⁶ DALYs, 90% range 200k–9.4M (vs no AI: median 3.7M) | deaths given a nuclear catastrophe; then experts vs superforecasters. Nuclear escalation dominates; AI targeting and autocratisation add little within the window. Three pathways modelled (maintainer, 2026-12-04) |
| Clinical AI, net (finished as triage 2026-12-04) | unknown: median ~10⁶ DALYs averted (370k), 90% range 3.5M averted → 320k lost; net harmful in 15% of futures | AI early-warning coverage of global sepsis deaths in 2026, then its growth to 2031 (both assumptions). The coverage artefact was fixed (claim 042 replaces 011, maintainer 2026-12-04); the five supplied papers are listed under 'What a full card would add' |
| Environmental footprint (built 2026-12-04, global) | plausibly large, only just: median ~7×10⁴ DALYs, 90% range 9k–330k (line: 307k); vs no AI: median 150k | how fast data-centre electricity grows across the IEA's cases; then whether the world-average power sector or the US data-centre studies give the right deaths per TWh (equal mix, maintainer 2026-12-04). Air pollution only; climate and water listed under 'What a full card would add' |
| Faster biomedical research (built 2026-12-04) | small: median ~5k DALYs averted, 90% range 380–73k (vs no AI: median 68k, upper end 650k; launches from the 2023 pipeline since 2026-12-08) | which diseases the AI-discovered drugs treat; then AI progress after 2026, and how many drugs launch. Sourced inputs: Lichtenberg's effect of a new drug on premature deaths, and the 2023 AI drug pipeline and its trial success rates (Jayatunga et al.); five assumptions |

**Next, in order:**
1. ~~Finish removing mock code~~ **Done 2026-12-04** (code paths, schema field, the field in all source, claim and baseline files; cards rebuilt).
2. ~~Open the pull request~~ **Done 2026-12-04:** PR #3 (`triage` → `main`), merged the same day.
3. ~~*Lancet* reference page~~ **Done 2026-12-04:** `docs/reference/lancet-commission-ai.md`, 21 claims in `claims/lancet-commission-ai/` (a reference set, not a card). Main finding: the "malicious use of AI" figure is built from forecasts of AI-caused catastrophe in general, including loss of control.
4. **Remaining triage cards** (Now, 2): ~~cyberattacks~~, ~~conflict and power concentration~~ ~~faster biomedical research~~ (all done 2026-12-04), ~~clinical AI~~ (finished as triage 2026-12-04), ~~environmental footprint~~ (global, built 2026-12-04). **All nine triage cards are built.** **Environmental footprint, decided 2026-12-04:** redo it at the global level; the repo keeps nothing US-specific. The US card (`data-centre-air-pollution`) is replaced, not kept beside the global one; it stays in git history. **Done 2026-12-04:** the US card is removed (it stays in git history); the tests that used it as the full D4 card now render the environmental-footprint card's own prose with its stage set to full in the test only (fixture `as_full_card` in `tests/test_aiwelfare.py`), so the D4 renderer stays tested for phase 2.
5. ~~**Human-check procedure**~~ **Done 2026-12-04:** `docs/human-check.md`, the record template `docs/checks/TEMPLATE.md`, and `aiwelfare sample-check --seed N`. Agreed with the maintainer: the first full audit is **conflict and power concentration**; **10 claims** per sample; **no mark** on the cards (records only).
6. **Coverage, before the check (added 2026-12-08; Now, 5):** map the MIT AI Risk Repository to the cards (D3, never done), and extract Saeri et al.'s expert severity estimates and compare them with the cards. Either may reveal a missing pathway or a card far from expert judgement, which the check should see. On a fresh branch; a different method from the card work, so it gets its own PR.
   - **MIT mapping drafted 2026-12-08** (branch `coverage-mit-saeri`, not yet committed): all 1,835 entries mapped (`related_work/mit-ai-risk-repository/`, summary in `docs/coverage-mit-ai-risk-repository.md`). **Five gaps** (chemical and radiological weapons; help with violence and crime; child sexual abuse; embodied-AI physical harm; sexual image abuse) and four decisions for the maintainer. **Decided 2026-12-10:** causes and mechanisms are "not mapped" (D3, amended); each gap is folded into an existing card (bio misuse widened to chemical; terrorism and malicious drones to conflict; sexual image abuse to the chatbots card, widened to generative AI and mental health; robot and lab accidents to autonomous vehicles, widened to robots) or a scope cut (interpersonal crime, child sexual abuse); the spot-check (30 entries, fixed seed).
   - **Done 2026-12-10, same branch:** the chatbots card counts the suicide burden carried by depression (Ferrari et al., GBD 2010; claims 026–028); the website has a **"Related work" tab** (MIT table generated from the mapping's `summary.json`, the *Lancet* Commission, a placeholder for Saeri et al.; prose in `docs/related-work-tab.md`). The *Lancet* appendix was checked: it publishes the total by region and cause (Table S2, Figures S19–S20) and a list of published AI-risk estimates (Table S4), but nothing by year or pathway, so no card can be checked against it.
   - **Next, after this PR (new session), in order:**
     1. ~~**What a card lists from the repository**~~ (decided 2026-12-10) **Code done 2026-12-10, branch `card-index-entries`:** `src/aiwelfare/mit_index.py` reads `mapping.csv` and gives each card's `index_entries` (number of entries and frameworks, the three main subdomains, every entry); triage cards gain a section "In the MIT AI Risk Repository", full cards an "Index" part under "For checking", each with the list collapsed; `aiwelfare index risk/<id>` (with `--json`). The frontmatter key `index_entries` is gone: counts come from the mapping, so they follow its changes (item 2 below). The mapping is now a card input (`input_paths`). Cards rebuilt and merged (PR #18).
     2. ~~**Re-read the 4.1 entries**~~ **Done 2026-12-10, branch `reread-4-1-entries`:** the subdomain's default is now the health-misinformation scope cut only; 48 entries about politics, elections or repression stay on the conflict card, mapped one by one (with the scope cut too when they are about political disinformation); 23 general ones left it. Conflict card: 148 → 125 entries, 48 → 46 frameworks. Reasons in `entries.yaml`; summary in `docs/coverage-mit-ai-risk-repository.md`.
     3. The spot-check (30 entries, fixed seed, 15 mapped one by one and 15 by subdomain default). **Not yet** (maintainer, 2026-12-10). When it runs, `aiwelfare index entry/<key>` shows each sampled entry's text in its framework.
     4. One issue per new component (the agreed homes of the five gaps); the components themselves wait for phase 2 or a triage update, maintainer to decide.
     5. **Saeri et al.:** extract the severity estimates (R step), compare with the cards, and fill in the Related work tab's section.
     6. The framework seed list (D3).
**Order changed (maintainer, 2026-12-14), twice.** In the morning the human check (items 7–8) was moved ahead of the rest of the coverage work. It started and stopped after about an hour (`docs/checks/2026-12-14.md`, "Outcome of this attempt"): a non-expert checker could not follow the conflict card's deciding links back to the source. **New order, before the outreach report circulates:**
   1. ~~**Triangulation with Saeri et al.**~~ **Found 2026-12-14 not to work for magnitudes:** their severity scale mixes deaths, money and intangible harm, and gives every subdomain 8–22% "catastrophic" (`docs/outreach/notes-validation.md`). **Decided instead (maintainer, 2026-12-14):** Saeri et al., the *Lancet* Commission and the MIT repository appear on every card as "Complementary perspectives in previous literature", and card pages get the site's tabs (D18 amended; brief `docs/tasks/card-literature-sections.md`). **Done 2026-12-14, branch `card-literature-sections`:** Saeri et al.'s ratings as 240 claims (all 24 subdomains × 2 scenarios × 5 levels, maintainer) extracted by script through `datalad run`; the new section on every card; `aiwelfare literature risk/<id>`; the Related work tab reordered, with anchors and a table of all 24 subdomains; card pages carry the tabs. **Withdrawn before merging (maintainer, 2026-12-14):** which cards the *Lancet* Commission's pathways touch. The agent's matching rested only on the paraphrase in claim `lancet-commission-ai-007`, without rereading the main text or the appendix (neither file was on this computer), so the cards now say it is not yet assessed. **To do, on `Alex.local`** (both PDFs are there): match the pathways to the cards as described in `docs/reference/lancet-commission-ai.md`, section "Matching its pathways to the cards (not done yet)". **Started 2026-12-18, branch `lancet-comparison`:** the Commission's figure over 2027–2031 with its own equations (`aiwelfare lancet`, `src/aiwelfare/lancet.py`; reasoning and maths in the reference page, section "Its figure over this repo's window"), with GBD 2023's reference life table (supplied by the maintainer) and the UN's population by age as claims (`claims/demography/`, by script). Maintainer, 2026-12-18: pool the forecasters as the Commission did; no summing across cards; leave out the two small reference-burden terms; the pessimistic row applies the formula to the probabilities behind the figure. **Then, same day (maintainer's design):** the Related work table starts from the Commission's 17 threats and keeps the ten with a counterpart here (cards, card pathways, baselines), with its 2025–2100 figure, its 2027–2031 figure where its method allows (AI and nuclear, computed; the rest marked *), our estimate and the scope difference (`related_work/lancet-commission/threats.yaml`; Table 2 as claims 026–042; nuclear claims 043–047; pandemics 048). Income inequality dropped (loose link to labour displacement), pandemics kept. Each card's "Complementary perspectives" section now shows its own threat rows instead of "not yet assessed"; all nine cards rebuilt, no estimate moved. **Done and merged 2026-12-18 (PR #23).** The GBD life table is copied to the encrypted Dropbox remote (maintainer). **Waiting:** the maintainer emailed IHME (data@healthdata.org, 2026-12-18; GHDx record "The Lancet Commission on 21st Century Threats to Health") for the Commission's results by year; when they arrive, fill the * cells (`five_year` in `threats.yaml`, then a rebuild of the cards and the site).
   2. **Next: the traceability pass on the CLI and the site** (maintainer, 2026-12-18): a reader can follow every deciding number from the card back to its claim, quote and source, which is what stopped the human check of 2026-12-14.
   3. Experts later, with targeted questions.

   **Discarded (maintainer, 2026-12-18):**
   - *The human check* (items 7–8 below) and *the MIT repository spot-check* (30 entries): the maintainer would not trust someone with the maintainer's own background to check this work, so neither would add confidence.
   - *A redesigned claim check* (double extraction by a fresh agent session): the maintainer is not convinced it would be informative.
   - *A separate triangulation table* (each card against an independent estimate in deaths): not feasible.
   - *Full cards (phase 2):* the maintainer expects to close the project at triage depth, not being convinced the project is useful enough to justify more time and compute on it.

   Still parked, pending the maintainer: the gap issues (item 4 of the coverage list above), the framework seed list (item 6), and the clinical-AI papers supplied on 2026-12-03 ("Circle back to").

7. ~~**Settle how the check is done**~~ **Done 2026-12-14:** one check, one card audited in full with the formula checks and a reflection on the evidence base instead of a new search; 10 claims; no `flip-point` command (to be discussed in the outreach report); expert review later (`docs/checking.md`, section VI). `docs/human-check.md` and the record template revised to match.
8. **Maintainer runs the human check** on the triage set, following the revised `docs/human-check.md`. **Started 2026-12-14 and paused** (see the order note above). Then remove the draft banner from the public site (`DRAFT_BANNER` in `src/aiwelfare/site.py` and its test).
9. **Then stop for reader feedback** (Now, 4). In parallel (maintainer, 2026-12-08): a write-up for people the maintainer will share it with, explaining the method, where the project stands and the path forward, drafted with another Claude session. **2026-12-10, branch `outreach-report`:** the draft became a Quarto document, `docs/outreach/report.qmd` (maintainer's choice of format), whose numbers and tables are computed from the cards when it is rendered (`src/aiwelfare/report.py`), with the MIT mapping added and the other session's `aiwelfare stress` command applied. The rendered `report.md` is committed, rendered through `datalad run` (`docs/outreach/README.md`). Three figures, all computed: the flow from ideas and MIT entries to the cards and other destinations (new), the search flow (drawn by the other session, moved into `src/aiwelfare/flowcharts.py`), and the stress test. Also on this branch: `aiwelfare index entry/<key>` shows an MIT entry's text in its framework, its page and the reference (CLI only, not on cards or the site; maintainer), and frameworks are counted by paper ID (74). Still open: the author's bullet sections (abstract, introduction, discussion) are the author's to write.

**Waiting on the maintainer:** contacts' feedback; later, running the human check. Questions that need a human or an expert are logged under "Open questions for human or expert review" below.

**Used 2026-12-04:** Salomon et al. 2015 (GBD disability weights) and the Therabot full text (`heinz-2025-therabot-rct-fulltext`, supersedes the abstract-only record) replaced the chatbot card's assumptions 015 (disability weight) and 020 (baseline symptom score).

**Small known issues:** the clinical-AI coverage artefact and minor CLI quirks (`docs/tasks/build-a-card.md`, "In progress: Clinical AI"); 2 GBD claims that `check-quotes` cannot read (data files, not text).

---

## Now

**Phase 1 (2026-12-04):** triage is now the goal of this phase, not a step before full cards (see the top of this file).

**Change of plan, 2026-12-03.** Before spending 20+ more hours on full cards, the maintainer will check with contacts in the target audience whether the cards help them decide. Until then the work is the cheapest way to show the whole picture: a reference page on the *Lancet* Commission's AI figure, and a quick order-of-magnitude triage of every card. Full cards resume only where triage and the feedback say they matter. A long-horizon section on the overview (the *Lancet* figure, loss of control) was considered and **not** adopted: the scope stays 2026–2031.

### 1. Reference page: the *Lancet* Commission's AI figure (done 2026-12-04)
Read the appendix's AI method (section 3.11, from PDF page 110; source `lancet-2026-commission-21-health-appendix`, already downloaded) and write a short page for readers: what "10.4 billion amenable DALYs for malicious use of AI, 2025–2100" measures, what it leaves out (benefits, malfunctions, systemic risks, the split by pathway), how "amenable" DALYs differ from an expected burden, and how it relates to this repo's cards. Claims extracted as usual. About 1–2 hours.
- **Unblocked** (2026-12-03): poppler is installed, so `pdftotext` reads the appendix.

### 2. Triage: an order of magnitude for every card
For each card without a real estimate, a quick estimate from 3–5 parameters, each traced to a claim or a flagged assumption as usual, reusing existing published numbers where they exist (Righetti for bio misuse, IIHS and Waymo for autonomous vehicles, the air-pollution studies for the environmental footprint). Output: for each card, plausibly large, small or unknown, and which single assumption decides it. Labour displacement is triaged with the others rather than built first. About one working day for all eight.
- **Format:** D18 (agreed 2026-12-03): same pipeline, a one-screen output with a verdict and the deciding assumption, a triage banner everywhere, shown on the website with a distinct tag. Template built.
- **Done 2026-12-03:** autonomous vehicles, labour displacement, chatbots and mental health, bio misuse (see "Pick up here"). **Done 2026-12-04:** cyberattacks, conflict and power concentration, faster biomedical research, clinical AI (finished as triage). environmental footprint (global). **Nothing left.**

### 2b. Remove the mock data (agreed 2026-12-03): data removed, code next
**Done 2026-12-03:** `mock/` deleted; tests moved onto real cards; D13 retired; CLAUDE.md and task briefs updated. **Done 2026-12-04:** the code paths and the `mock` field.

Original plan: real cards now replace the invented bio-misuse card, so the mock tree goes, after the real bio-misuse triage card is built, so tests that need a tail-dominated risk can use it. One focused change: retire or amend D13 and the CLAUDE.md mock-labelling rule; delete `mock/` and the mock code paths (`--include-mock`, banners, validator rules); move tests onto real cards; replace `docs/examples/risk-card-bio-misuse.md` with a real example or a note. The parked `website-explorer` branch uses mock data (`site.py`, `explorer.py`, `tests/test_site.py`) and is adapted when it resumes. Everything stays in git history.

### 3. A procedure for a human check (added 2026-12-04; written 2026-12-04, see `docs/human-check.md`)
The parts below were the proposal; the written procedure follows them, with the maintainer's choices (first audit: conflict and power concentration; 10 claims; no mark on the cards). The sample weights every card equally; within a card, a claim's weight is its parameter's share of the card's crux swing, and fixed inputs are weighted by the swing a factor-of-two error would cause.

Every number is traced and every quote is checked mechanically, but nothing yet checks that a claim says what its source means, or that a model does what its card says. The goal is a written procedure (`docs/human-check.md`) that a person can follow in a few hours, and a record of each run. Proposed parts, to agree with the maintainer when it is written:
- **Full audit of one card.** Follow every parameter of one card to its claims and the source passage: value, units, population, scenario and time window; the fit choice (`Param.fit`) against what the claim says; the docstring formula against `simulate()`; `aiwelfare rerun` reproduces the numbers; the prose says what the numbers say. Which card: the one most likely to change a reader's decision (bio misuse is the candidate), or one drawn at random; the maintainer decides.
- **Importance-weighted random sample of claims.** Draw about 20 claims across all cards with a fixed seed, each with probability proportional to how much its parameter moves its card's estimate (`aiwelfare cruxes`), so the check falls where an error would change a verdict. For each claim, check it against the source for the usual extraction errors: wrong units or denominator, the wrong scenario or row, a population or region swapped, a rate read as a total, a range read as a CI. A small CLI command (`aiwelfare sample-check --seed N --json`) would make the draw reproducible.
- **The deciding assumption of every card.** Each triage card turns on one assumption ("Decided by"). The checker reads its rationale and records whether they would sign the range, and if not, what range they would.
- **A record.** Each run is saved (`docs/checks/<date>.md`: seed, sample, findings, error rate) and errors are fixed through ordinary commits that cite the run. Whether cards show a "human-checked" mark is a D4 change, so it needs a decision.
- **The open-questions log.** Each run also works through "Open questions for human or expert review" (below) and closes what it can.
- **Cost:** writing the procedure and the sampling command, about 1.5–2 h of session time; running it, about 3–5 h of maintainer time (full card audit 2–3 h, sample 1–2 h).

### 4. Feedback from readers
The maintainer shows the triage results, the reference page and the clinical-AI card to contacts in the target audience. What they find useful decides which cards get the full treatment, and in what order.

### 5. Coverage: the MIT AI Risk Repository and Saeri et al. (added 2026-12-08)
The search that found the cards' sources started from a list of pathways named in its brief, and the search log says so: other pathways may be missing, and the D3 mapping is the systematic check for them (`docs/related-work.md`, "Limitations of this search"). It was never done: every card has `index_entries: []`. The maintainer decided on 2026-12-08 to do it now, before the human check, with Saeri et al.'s study, which uses the same taxonomy.
- **The MIT AI Risk Repository** (v4, December 2025: 1,600+ risks from 65 frameworks, in 7 domains and 24 subdomains, plus a causal taxonomy). Register the repository's database as a source (pinned version, D1). Then map:
  - **each of the 24 subdomains** to one or more cards, to a card's "leaves out" list, to a scope cut, or to "not a health pathway in 2026–2031", with a one-line reason. This is the quick, readable layer;
  - **every entry** (D3), in batches, the same way. Entries that map nowhere are coverage gaps, logged as issues (D3). The maintainer spot-checks a sample.
  - Outputs: a mapping file (proposed: `related_work/mit-ai-risk-repository-mapping.yaml`, one row per entry), each card's `index_entries`, a summary page, and the gaps. A gap may lead to a new card or scope cut, which is the maintainer's decision (D2).
  - The repository's 65 source frameworks are also a seed list for the literature: check which of them our search found.
- **Saeri et al. 2026** (already in the prior-work catalogue, never extracted): a Delphi study of experts giving, for each of the 24 subdomains, probability distributions over five severity levels in 2025–2030 (catastrophic = more than a million deaths). Register it as a source, extract the distributions as claims (expert judgement), and set each card against its subdomains. Two uses: an independent check of each card's order of magnitude (`docs/checking.md`, check 5: triangulation), and a list of subdomains experts rate as severe that have no card.
- **Estimate:** see "Time estimates" below.

### Clinical AI (net): finished as a triage card (2026-12-04)
About 75% of a full card was done (D17 machinery, 9 sources, 41 claims, model, prose); the ungenerated card already gives its order of magnitude (a net of about 10⁵ DALYs averted). It is now finished as a triage card (phase 1); the full card waits for phase 2. What was left for the full card, and one known model problem (2031 coverage drawn independently of 2026, which gives zero benefit in about 16% of futures), are in `docs/tasks/build-a-card.md`, section "In progress: Clinical AI". The maintainer supplied the papers from the fetch list on 2026-12-03; they are annexed but not yet read: Rossetti et al. 2025, the CONCERN randomised trial (`rossetti-2025-concern-trial`: a fourth effect variant, and part of the effect-transfer assumption); Bean et al. 2026, the published version of the arXiv preprint the card cites (`bean-2026-llm-medical-assistants-nature-medicine`); Escobar et al. 2020, Kaiser early warning (`escobar-2020-kaiser-early-warning`); Wong et al. 2021, external validation of the Epic Sepsis Model, with its erratum (`wong-2021-epic-sepsis-model-validation`: effect transfer); and Nong et al. 2025, US hospitals' use of predictive models (`nong-2025-us-hospital-predictive-models`: an uptake anchor for coverage).

### Website and explorer (D6, D8): published as a draft 2026-12-06; reworked 2026-12-08
**Published** on GitHub Pages at <https://acristia.org/aiwelfare/>, built from `main` by `.github/workflows/pages.yml`, with a draft banner until the human check. **Reworked 2026-12-08** after the maintainer's feedback: tabs, no filters, a References tab, the card table in chart order (see "Done"). The history below is kept for reference.

Merged from branch `website-explorer` into `more-triage-cards` (the old worktree `../aiwelfare-website` was removed on 2026-12-04; the branch stays). `uv run aiwelfare build site` writes `site/` (not committed) from every global card in `results/`, so the site gains each card as it is built: the overview chart, one page per card, the scope cuts. The four triage cards show, tagged (hollow dots, "triage", D18); benefit cards sit on the benefit side of the mirrored axis. **To look at it:** see `README.md`, "Look at the website"; in short, open `site/index.html`. The sliders and counterfactual switch need the folder served: `python -m http.server --directory site`, then `http://localhost:8000` (the explorer loads Python in the browser, D8 as amended). The demo build with invented data is gone. **Still open:** publishing (GitHub Pages and a CI build are new external services: the maintainer decides); D7's visual details (colours, layout) for the maintainer to settle; D7 group summary rows and the access-mode filter, not built. Brief: `docs/tasks/website-and-explorer.md`.

### Questions for after the feedback (phase 2)
- **Biological misuse and faster biomedical research: one net card or two?** D2 says harms and benefits of the same technology share a card. Against merging: the two are modelled from mostly different evidence (uplift studies and Righetti's model vs drug-pipeline timelines; D2, criterion 2), and they sit in different D7 groups (malicious use vs benefits). Merging is a card change, so it needs the maintainer's decision and an update to the card table above. Either way, building them back to back lets them share the searches on AI biological capability.
- Which full cards to build, and in what order. The order before 2026-12-03, for reference: bio misuse (replacing the mock card, starting from Righetti's model, GovAI 2025), then chatbots and mental health, cyberattacks, autonomous vehicles, labour displacement, conflict and power concentration, environmental footprint (global), faster biomedical research. That order mixed how much evidence was ready with having harms and benefits early; it was not a judgement of importance.
- Whether to read the clinical-AI papers the maintainer supplied on 2026-12-03 (all annexed), which may justify a clinical-AI update.

### Time spent so far (updated 2026-12-08)
Session time, estimated from the first and last commit of each day (all branches), plus some reading and planning before the first commit. Parallel sessions on the same day are counted once. The maintainer's own time (reviews, decisions, downloads) is not tracked separately. **Each session adds its own row at the end.**

| Day | Commits (first → last) | Main work | Session time (est.) |
|---|---|---|---|
| 2026-11-25 | 12:26 → 15:44 | Prior-work search, rounds 1–4 | ~3.5 h |
| 2026-11-27 | 11:44 → 16:04 | Milestone 1 (package, CLI, engine, cards, tests); search round 5; the nine-card list; clinical AI to ~75% | ~5 h |
| 2026-12-03 | 16:57 → 18:59 | Four triage cards, the D18 format, `check-quotes`; change of plan to triage first (commits cover only the end of a full day) | ~5 h |
| 2026-12-04 | 10:54 → 18:01 | Five more triage cards; mock data removed; *Lancet* page; two phases; human-check procedure | ~6–7 h |
| 2026-12-06 | 01:48 → 03:59 | Site published; overview for newcomers; cards cite sources; push rule | ~2.5 h |
| 2026-12-08 | 12:12 → (ongoing) | Annex fix and encrypted private copies; site feedback; two papers used; checking rationale; this update | ~3.5 h so far |
| 2026-12-08 (later session) | uncommitted | MIT AI Risk Repository registered and every entry mapped (D3); Saeri data located | ~2 h |
| 2026-12-10 | branch `coverage-mit-saeri` | Mapping decisions (D3 amended, gaps assigned); suicide on the chatbots card; Saeri sources registered; Related work tab; *Lancet* appendix checked | ~2 h |
| 2026-12-18 | 08:58 → 10:55 (session log; branch `lancet-comparison`, PR #23) | Outreach report cited through `references.bib` (APA 7); *Lancet* Commission: its AI and nuclear figures over 2027–2031 with its own equations, life table and population as claims, its 17 threats set beside the cards and baselines on the Related work tab and every card; IHME data request drafted | ~2 h |
| 2026-12-21 | 15:20 → 17:55 (system clock) | *Lancet* threats vs baselines: the gap sized, then the PDFs read (key imported on this computer) and the Commission used to check baselines and cards (`docs/reference/lancet-triangulation.md`); Figure 9 as claims and the "Checking our baselines" table (PR #25); the forecasters' own timing vs even spreading, and site changes from the maintainer's review (PR #26); then the traceability pass with the maintainer (newcomer read of the local site: card prose, overview sections, chart key, verdict rule; cards rebuilt, no estimate changed) and a pointer to Rethink Priorities' model | ~2.6 h by the clock (step-by-step estimates during the session added up to more; the clock is the better record) |
| 2026-12-22 | ~30 min (maintainer's estimate) | Rethink Priorities' CCM read (code and x-risk documentation, all risk types) and set beside the bio and conflict cards (`docs/reference/rp-ccm-triangulation.md`); two sources registered (the documentation as a private source, in Dropbox); Related work tab and paper section 3.5 updated; questions for RP logged, not sent | ~0.5 h |
| 2026-12-24 | 13:18 → 14:25 (system clock) | Roadmap total and stale entries corrected; explorer's "Return to the default values" button; brief and literature review on quality tools for "review + estimation" (`docs/reference/quality-tools-review.md`); the maintainer's notes in the report addressed (abstract, Figure 1, forecasting, triangulation methods, cross-references) | ~1.1 h |
| **Total** | | | **~35.7–36.7 h over eleven recorded days** (days without a row, such as 2026-12-14, not counted) |

Speed for planning: with the pipeline in place, a triage card takes about 15–60 minutes; a round of site changes about 30–60 minutes; filing and using a supplied paper about 30–45 minutes.

### Time left (revised 2026-12-08)
**To the feedback point** (the next milestone; the coverage work comes first, by the maintainer's decision of 2026-12-08):

| Work | Session time | Maintainer time |
|---|---|---|
| MIT AI Risk Repository: register it, map its 24 subdomains | ~1 h | review: ~20 min |
| MIT AI Risk Repository: map every entry (1,600+, in batches; D3) | ~3–5 h (uncertain: depends on how many entries need reading rather than sorting by subdomain) | spot-check a sample: ~1 h; decide on gaps |
| Saeri et al.: register, extract the 24 subdomain distributions, compare with the cards | ~1.5–2 h | review: ~30 min |
| Follow-up on gaps found (new triage cards or scope cuts, if any) | ~30–60 min per triage card | one decision per gap (D2) |
| Settle the check (`docs/checking.md`, six questions), revise the procedure; optional `flip-point` command | ~1 h, +1 h for `flip-point` | ~30 min |
| Running the human check | ~0–3 h, if fresh-agent literature searches are chosen | 3.5–5 h as written; up to ~10 h with every proposed addition |
| Write-up for people (a separate session) | ~1–2 h | review: ~1 h |
| Reader feedback | n/a | elapsed time, depends on contacts |
| **Total left** | **~8–14 h** | **~7–14 h, plus waiting for feedback** |

The estimates for the entry-level mapping and for gap follow-up are the least certain: they depend on what the mapping finds.

**Phase 2: if every card were built in full** (the upper bound; the feedback may cut it). Not part of phase 1:

| Work | Session time |
|---|---|
| Nine full cards from their triage versions | ~16–21 h (triage already gathered sources and claims) |
| A second human check on the full cards | 1 h session, 3–5 h maintainer |
| **Total** | **~17–22 h, about four working days** |

As before, the limit is likely to be maintainer time (decisions, paywalled papers, the human check, reader feedback), not session time.

---

## Open questions for human or expert review

Points where an agent's reading of a source or a modelling choice needs a person to confirm it, and sometimes a domain expert. Agents add to this list whenever they flag something on a page or card as their own reading; whoever resolves an item records the answer and the commit, then deletes it. The human check (Now, 3) works through the list.

| Added | Question | Where it shows | Who could settle it |
|---|---|---|---|
| 2026-12-04 | *Lancet* appendix, equation 125 (p. 113): after an extinction, the worst scenario's DALYs are zero while the reference scenario's are not, so post-extinction years seem to *reduce* amenable DALYs. Is that the right reading, and does it matter for the 10.4 billion? | `docs/reference/lancet-commission-ai.md`, flagged as our reading | Someone at ease with the IHME forecasting method; or a question to the authors |
| 2026-12-04 | The *Lancet* main text gives superforecasters' figures as medians, and says AI domain experts "estimated" 12.0% and 3.0%. We read the experts' figures as medians too. Check against the FRI tournament report | claims `lancet-commission-ai-004`, `-005` | Anyone, with the FRI report |
| 2026-12-04 | ~~Does the website's explorer start in a real browser?~~ **Done:** yes, it starts and the sliders work (checked by the maintainer, reported 2026-12-24) | `site/index.html` | Settled |
| 2026-12-04 | Conflict card: AI's share of nuclear risk is read from how much respondents expected an AI-in-NC3 policy (risk framework plus moratorium on high-risk AI) to cut the risk of nuclear catastrophe. Is that a fair proxy? It leaves out AI risks the policy does not touch, and could include relief from P5 cooperation that is not about AI | `models/conflict_power.py`, `ai_share_nuclear_*`; claims `conflict-power-004`, `-005` | Someone who knows the FRI survey or nuclear command and control |
| 2026-12-04 | Conflict card: DALYs per person-year in early autocratisation (assumption 014) converts Wigley's life-expectancy gap into DALYs by rough reasoning. A demographer could do the conversion properly with GBD life tables | claim `conflict-power-014` | A demographer or GBD analyst |
| 2026-12-04 | Chatbot card: the average disability weight for people with a PHQ-9 of 10 or more is spread from GBD's mild-episode weight to its severe-episode weight (0.145–0.658), because the severity mix is unknown. Is there a better mapping from PHQ-9 bands to GBD severity levels? | `models/chatbots_mental_health.py`, parameter `disability_weight` | A psychiatric epidemiologist |

## Circle back to

### Items for the maintainer to fetch (bot checks, paywalls)
Agents cannot pass bot checks or paywalls, so these wait for the maintainer to download them. The maintainer drops them in `sources/new-pdfs-to-integrate/`; the agent files each into its own `sources/<id>/`, annexes it, records its URL or DOI with `git annex registerurl`, and **deletes its line here**.
- *None waiting.* The two papers supplied on 2026-12-08 (McGlave et al.'s revised manuscript, Jayatunga et al. 2024) are filed and used by the cyberattacks and biomedical research cards.

### Traceability for non-expert readers (added 2026-12-14; future work)
The human check's first attempt (`docs/checks/2026-12-14.md`) showed that a non-expert cannot follow a card's deciding links back to the source. Three changes to the CLI and the site, driven by what blocked it:
- for each parameter, how it enters the formula, in words (e.g. "`survey_group` picks whose forecasts, experts' or superforecasters', the other parameters use");
- the conversion from source to value, step by step (e.g. "relative risk 0.8 under the policy → AI's share 1 − 0.8 = 0.2"), visible from the card, not only in `aiwelfare model`;
- the passage behind each value, not only a caption (claim `conflict-power-004` quotes only a table's title).

### Clinical AI: components not modelled in v1
Agreed with the maintainer on 2026-11-27: diagnostics and screening (AI mammography, TB chest X-ray CAD), hallucinations entering clinical guidelines, and biased clinical algorithms are listed on the card as not modelled. Diagnostics is the one to add next: it needs global screening volumes and a detection-to-death chain.

### Literature review (prior-work search)
Rounds 1–5 are done and merged (PRs #1, #2). Open items:
- ~~Read the *Lancet* Commission appendix, section 3.11~~ Done 2026-12-04 (reference page).
- ~~Extract Saeri et al.'s subdomain figures~~ Moved to Now, 5 (2026-12-08), for all 24 subdomains.
- Retry the items under "Not accessed" in `docs/related-work.md`.
- Targeted searches each card will need: therapy chatbots, global data-centre electricity and health.
- Known blind spots: non-English literature.

### D3: map the MIT AI Risk Repository to the cards
Moved to Now, 5 (2026-12-08).

### Environmental footprint: from US to global
**Done 2026-12-04.** The global triage card replaced the US-only card (maintainer's decision; the US card stays in git history). For a full card: regional deaths per TWh (China, Europe), ozone and illness in the global variant, a grid-emissions projection to 2031, and climate and water (listed on the card).

### Overview chart details (D7)
Row counts, colours and layout: deferred by D7 until real estimates exist.
