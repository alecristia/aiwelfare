# aiwelfare: a traceable, order-of-magnitude map of AI’s health effects
Lex Cristia

*Draft for the author. Rendered from commit 7aac022 of the repository; every number and table below is computed when the report is rendered, so it follows the cards.*

## Abstract (bullets for the author)

- Problem: the AI-risk literature is flourishing but this same richness makes it indigestible
- Solution: well known problem in scientific literature: metanalyses, CAMA, and with lim, create artifacts that synthesize literature in a traceable and transparent way, so that literature consumers can go from their questions up to sources
- This paper tackles a specific use case: that of ai/ml researchers/engineers who are concerned by short term risks and benefits for human global health in the short term. Today, such a person choosing what to work on cannot tell which risks or benefits are likely to be large.
- Contribution: an open repository and website (aiwelfare) that estimates AI’s effect on global health in DALYs over 2027–2031, risk by risk and benefit by benefit, with every number traced to a quoted source passage or flagged as speculation.
- Phase 1 delivers triage estimates for 9 cards: 3 plausibly large, 4 small, 2 of unknown sign (Table 3).
- Coverage is checked against the MIT AI Risk Repository: all 1,835 of its entries are mapped to a card, a deliberate scope cut, a harm not counted in DALYs, or one of 5 gaps, each now assigned to an existing card or a scope cut.
- Main caveat, stated up front: speculation is the deciding input in 8 of the 9 cards and drives 70%–100% of their sensitivity. When every speculative input is set to one end of its own range, the verdict changes in 6 of 9 cards.
- Future work: going from triage to depth, integrating experts’ views particularly for speculation, mapping out mitigation strategies, estimating neglectedness, using results as conversation starters and/or in career coaching, using them in hackathons as a way to help students integrate scale.

## 1. Introduction (bullets for the author)

- Problem: the AI-risk literature is flourishing but this same richness makes it indigestible
- Solution: well known problem in scientific literature: ma, cama, and with lim, create artifacts that synthesize literature in a traceable and transparent way, so that literature consumers can go from their questions up to sources
- Transition, specific case
- **Who this is for.** ML engineers and people in neighbouring roles who are deciding whether to move into AI safety, and which problems to work on. Also AI-safety researchers who set priorities or advise others.
- **The gap.** The literature gives taxonomies (the International AI Safety Report’s groups, the MIT AI Risk Repository’s 1,835 risks from 74 frameworks) but rarely magnitudes. A taxonomy cannot say which of two risks is larger, by how much, or how either compares with a well-measured burden such as air pollution.
- **Prior work: the pieces exist, the synthesis does not.**
  - The *Lancet* Commission on 21st Century Global Threats to Health (2026) is the nearest DALY-denominated precedent. It reports 10.4 billion “amenable” DALYs for malicious use of AI over 2025–2100. It has one AI row and no benefits, and it measures the gap between best- and worst-case futures, not an expected burden.
  - Rethink Priorities’ Cross-Cause Cost-Effectiveness Model is the methodological precedent: Monte Carlo over parameters users can change. It estimates cost-effectiveness, not risk size, and it is not specific to AI.
  - Single-pathway models already exist (e.g. Righetti 2025 on AI and bioterrorism), as do expert severity distributions for 2025–2030 (Saeri et al. 2026). None of them puts these on one DALY scale.
- **The vision.** A reader should be able to *interrogate* the literature, not read all of it. They ask a question (in code, through a chart, or in plain language through their own agent) and get an answer that is quantified, sourced at every step and honest about uncertainty, and which points directly to its sources for further interrogation. Key design choices to explain:
  - contested choices become parameters the reader can change;
  - extraction is kept apart from judgement;
  - disagreement is kept, not averaged away;
  - the tool is built for agents, so there is no built-in chatbot.
- The goal is to inform our target users, not provide information for governments, ngos and others. Not authoritative. Conversation and thinking tool
- **How it was built.** An AI agent (Claude Opus 5.5) researched, modelled and wrote every card at the maintainer’s direction, in about 25–27 hours of session time over six days. Say this early: it explains both the speed and the main checking problem (Section 4).
- **What this report is.** A snapshot of phase 1 (triage), shared to get feedback before phase 2. It is not a ranking of where to work: the tool estimates scale only, not tractability or neglectedness.

## 2. Methods

### 2.1 Design: a traceable evidence synthesis

The repository applies the logic of meta-analysis to a literature that is mostly not made of effect sizes. Like a meta-analysis, it gathers estimates from many sources into one structured dataset, combines them with explicit models, and reports the result with its uncertainty. It borrows three ideas from community-augmented meta-analysis (CAMA): the dataset is open, anyone can extend it, and readers reach it through an interface rather than a static paper (Tsuji et al., 2014). MetaLab applies these ideas to language development (Bergmann et al., 2018). Like a living systematic review, the repository is meant to be updated as evidence arrives, rather than published once (Elliott et al., 2014). It differs from these models in two ways. Most of its inputs are forecasts, model outputs and speculation rather than measured effects. And an AI agent did most of the searching, extraction and modelling.

**Layers.** The repository separates what a source says from how it is used, in five layers. A reader can start at any layer and move up or down.

| Layer | Folder | Holds | Written for |
|----|----|----|----|
| Sources | `sources/` | One record per source: URL, checksum, type, date of evidence, authors’ interests, evidence basis | Auditors and agents |
| Claims | `claims/` | One YAML file per extracted value: the value or range, units, conditions, locator, and a verbatim quote under 25 words | Auditors and agents |
| Models | `models/` | One short Python model per card; its docstring states the formula | Readers who code, and agents |
| Cards | `cards/`, `results/` | Hand-written prose, and the generated card (Markdown, JSON, figure) | All readers |
| Decisions | `docs/` | The vision, a numbered log of design decisions (D1–D18) with dates and reasons, the roadmap, and the checking rationale | Maintainers, contributors and agents |

Generated files are never edited by hand: a change to a number has to go through a claim or a model and a rebuild. This is the research-compendium pattern: data, code and text kept together in a conventional layout that others can rerun (Noble, 2009; Wilson et al., 2017; Marwick et al., 2018). This report follows the same rule: it is a Quarto document whose numbers and tables are computed from the generated cards when it is rendered, so it cannot drift from them.

**Why GitHub and DataLad.** Version control turns the reasoning into a history. Each commit message says why an estimate moved, and each card’s changelog is generated from those messages. Pull requests give a place for review, and GitHub also hosts the website. DataLad, which builds on git-annex, adds two things git lacks (Halchenko et al., 2021). It registers each source file by URL and checksum without storing the file in the repository. And it records each computation that produces a published number (`datalad run`), so that `datalad rerun` reproduces it. Together these aim at the FAIR principles: findable, accessible, interoperable and reusable data (Wilkinson et al., 2016).

**Copyright and private sources.** The public repository holds no copyrighted text beyond short quotes, each with its page or table. Sources the repository may not redistribute, such as most papers and IHME data, are tracked by URL and checksum only, so each user fetches them from the publisher. Files no URL can serve, such as PDFs the maintainer supplied, are kept in the maintainer’s own encrypted storage. One consequence is that someone could add a private source, such as an internal evaluation report, and share only the claims taken from it. Others would then see each value, where it came from and a short quote, without access to the full text. They could not run the quote check themselves unless they obtained the file.

**Comparison with machine extraction in metascience.** Automated extraction is established in research on research practices. Serghiou et al. (2021) used rule-based text mining to code five transparency indicators, such as data sharing and preregistration, across 2.75 million open-access articles. ODDPub detects open data statements in the same way (Riedel et al., 2020). These tools code a fixed set of indicators across a very large corpus, and they are validated against manual coding of the kind done by Hardwicke et al. (2022). Large language models now extract data for evidence synthesis with high accuracy, though they still miss items (Gartlehner et al., 2024). This repository sits at the opposite end. It has few sources, its quantities are open-ended (a share of risk, a growth rate), and one agent searches, extracts and models. Its mechanical safeguard is the verbatim quote check. That check catches an invented quote, but not a misread one (Section 2.9).

**How it was built.** The maintainer directed Claude Code, an agentic coding tool (Anthropic, 2025), running Claude Opus 5.5. The agent wrote the code and tests, ran the literature searches, extracted claims, wrote the models and drafted the prose. The maintainer made the decisions, supplied paywalled papers and reviewed each pull request. Phase 1 took about 25–27 hours of session time over six days. Three kinds of files steer the agent:

- an agent guide (`CLAUDE.md`, also `AGENTS.md`) with the hard rules, such as “never invent a number”;
- self-contained task briefs (`docs/tasks/`), one per kind of session, such as building one card;
- the decision log and roadmap, which start each session where the last one stopped.

Files for human readers (the vision, card prose, the README) are kept short and plain. Files for agents and auditors (the decision log, the search log, the task briefs) are kept complete, with every decision’s date and reason. An agent reads a long file cheaply, while missing context leads to repeated or contradictory work.

**How readers and contributors use it.** There are three ways in, for three kinds of reader.

- **The website** is for a first look: an overview chart against the baselines, one page per card, and sliders to change the inputs. It is static, and its sliders run the same Python models in the browser.
- **The command-line tool** (`aiwelfare`) is for interrogation. It answers the questions the cards raise: what moves an estimate (`cruxes`), what changes if an input changes (`whatif`), what each number rests on (`claims`), whether a verdict survives its speculation (`stress`), and which entries of the MIT AI Risk Repository a card covers (`index`). Every command has a `--json` option, and the website shows nothing the command line cannot reproduce.
- **The reader’s own AI agent** can answer questions in plain language by running those commands and citing what it ran. The repository has no chatbot of its own, because a chatbot’s answers could not be checked or versioned.

The README tells contributors how to fork the repository, add sources and claims, and open a pull request. The documentation follows the Diátaxis split between how-to guides, reference and explanation (Procida, 2017; Lee, 2018). The cards follow model cards, a format ML engineers already know (Mitchell et al., 2019).

**Design choices and the limitations they bring.** Each choice above has a cost. Table 1 traces the main limitations in Section 4 back to the choice that causes them.

**Table 1.** Design choices, why they were made, and the limitation each brings.

| Choice | Why | Limitation it brings |
|----|----|----|
| One AI agent searches, extracts and models | Speed and consistency across cards | Shared blind spots and anchoring on the first source found; checks need someone independent |
| Every value is a claim with a short verbatim quote | Mechanical checking; respects copyright | A quote can be exact but misread; long arguments are compressed |
| Values no source gives are recorded as speculation, with a rationale | Nothing is hidden, and every model can run | The ranges are the agent’s judgement, and they decide most verdicts (Section 3.3) |
| Forward Monte Carlo, no Bayesian updating | Simple, fast enough for the browser, easy to change | The models do not learn from data; inputs are only as good as the judgements behind them |
| Triage depth: a few parameters per card | The whole picture quickly | Missing components; confidence always low |
| Website, command line and the reader’s own agent; no chatbot | Answers can be checked and versioned | Interrogation needs technical readers |
| Sources tracked by URL and checksum only | No redistribution of copyrighted files | Others must fetch files themselves; paywalls block their quote checks |
| DALYs, five years, global | Comparable with established burdens | Non-health and long-term harms are left out |

### 2.2 Question and scope

The repository asks one question: over the next five years, how much will AI change human health, risk by risk and benefit by benefit, and how sure can we be of each answer? Answering it required six choices about scope, each of which leaves something out.

- **Size only.** Priority-setting frameworks often weigh a problem’s scale against how tractable and how neglected it is (MacAskill, 2015). The repository estimates scale only. A large risk is not necessarily the best one to work on, so the cards are not a ranking of where to work.
- **Health, measured in DALYs.** Disability-adjusted life years add years of life lost to years lived with illness or disability (Murray, 1994). They are the common unit of global health, which is what makes AI’s effects comparable with known burdens such as air pollution. They have known blind spots (Anand & Hanson, 1997). In particular, they miss harms that cause no ill health, such as loss of autonomy, violations of rights, concentration of power and damage to shared knowledge. Wellbeing measures such as WELLBYs would capture more of these (Frijters et al., 2020). Each card lists such harms under “What this number leaves out”.
- **Five years.** All estimates cover the calendar years 2027–2031. This keeps the models tied to systems that exist and to trends that can be observed. It also means that risks whose harm falls mostly later, including most loss-of-control scenarios, look small here even if they dominate over longer horizons (Ord, 2020).
- **Harms and benefits together.** Benefits are estimated in the same way as harms, so that no risk looks large or small for lack of a counterweight.
- **The whole world.** Every estimate is global. Evidence from a single country, often the United States, is used as an input to a global estimate and never reported on its own.
- **Triage first.** This phase gives each card an estimate to within an order of magnitude, from a handful of parameters. As in a rapid review, depth is traded for coverage, and the shortcuts are reported (Garritty et al., 2021). Fuller estimates are left for a second phase, for the cards readers say they need.

### 2.3 Cards, and a check of their coverage

The cards were defined from the top down, to avoid one card per pathway that the literature happens to measure. We started from the three groups of the International AI Safety Report (Bengio et al., 2026): malicious use, malfunctions, and systemic risks. We added a group for benefits and aimed for 8–12 cards. The narrower pathways inside a card are parts of its model, not cards of their own. Harms and benefits of the same technology share a card and are reported as one net effect. This gave 9 cards (Table 3 in Section 3.4). Three pathways were left out on purpose, and every listing of the cards names them:

- loss of control by misaligned autonomous AI, which within five years is almost entirely a tail risk;
- health misinformation;
- disruption of financial institutions.

**The MIT AI Risk Repository as an index.** Because the cards started from a list of pathways, some pathways could be missing. To check, every entry of the MIT AI Risk Repository (Slattery et al., 2024; version 4, December 2025) was mapped. Its 1,835 entries are risks as 74 published frameworks state them, each coded to one of 24 subdomains. Each subdomain was given a default destination with a reason. Subdomains whose entries split across destinations were read entry by entry, and 446 entries carry their own destination and reason. An entry goes to one or more of:

- a card (Table 3 gives, for each card, how many frameworks name its pathways);
- a deliberate scope cut: loss of control (178 entries), health misinformation (59), financial disruption (9);
- a real harm not counted in DALYs within the window, such as discrimination or privacy (621);
- “not mapped” (439): entries that name a cause or mechanism (racing between developers, weak governance, hallucination in general) or a type of harm (“loss of life”) rather than a pathway, since the project maps risks, not their causes;
- entries the repository’s own authors exclude (218), each of which was read;
- a **gap**: a health pathway with no card and no scope cut.

The mapping found 5 gaps (41 entries map only to a gap): chemical and radiological weapons (26 entries), help with violence and crime (24), child sexual abuse (10), physical harm from embodied AI such as robots and drones (7), and non-consensual sexual images (4). None needs a new card. The maintainer assigned each to an existing card or a scope cut: chemical weapons to biological misuse; terrorism, including attacks with drones, to conflict; sexual image abuse to the chatbots card, widened to generative AI and mental health; robot accidents to autonomous vehicles, widened to robots; interpersonal crime and child sexual abuse become scope cuts, because no source links AI to their rates. The new components are not yet modelled. A disagreement found while mapping was also settled: general disinformation is not counted on the conflict card; only entries about politics, elections or repression are. Figure 1 shows the whole flow, from the ideas the cards came from to where each entry went.

![Figure 1. Where the cards’ pathways came from, and where each entry of the MIT AI Risk Repository went. An entry can go to more than one destination, so the counts on the right add up to more than the total. The dashed arrow: each gap was assigned to an existing card or a scope cut (2026-12-10). One entry with its text in the source framework: `aiwelfare index entry/<key>`.](figures/mapping-flow.svg)

These counts measure how often frameworks mention a pathway, not how large it is. The frameworks are mostly about general-purpose AI, so sector uses such as medicine and driving are rare in them while they are among the better-measured pathways here, and the benefit cards have no entries at all. The mapping is one agent’s reading; a spot-check by the maintainer is planned (Section 4).

### 2.4 Finding sources

Sources were found in two stages, summarised in Figure 2 in the style of a PRISMA flow diagram (Page et al., 2021).

![Figure 2. How sources and claims were found, in the style of a PRISMA flow diagram. Counts of queries and screened results are from `related_work/search_log.md`; the others are computed from the repository’s files. Registered sources include some no card cites, such as the *Lancet* Commission, whose 21 claims form a reference set.](figures/search-flow.svg)

**Stage 1: a search for prior work (2026-11-25 and 27).** The aim was to find any work that had already estimated AI’s health effects, and the main evidence for each pathway. The agent followed a written brief that listed the pathways to cover, the kinds of source to admit and a stopping rule: stop after two consecutive rounds with no new item of the two most relevant kinds. It ran four rounds of web searches (57 queries, about 620 results screened). Rounds 1–3 covered the pathways in the brief, and round 4 followed forward citations from the closest items. It used Europe PMC for abstracts when publishers blocked automated access. The maintainer’s review found that the brief had not named two pathways, AI-enabled autocratisation and AI in armed conflict, so a fifth, targeted round of eight queries followed. Each item opened and read was catalogued in one of five tiers, from multi-risk syntheses (A) to methods (D) and adjacent evidence (E). Every query is logged with what it found, including queries that found nothing.

**Stage 2: searches for each card (2026-12-03 to 08).** Each card session ran its own short search for the quantities its model needed, logged in the same file. Sources used by a card were registered in the repository, and their values extracted as claims (Section 2.5).

**Grey literature was admitted on purpose.** In AI, much of the relevant evidence is in preprints, technical reports, evaluations by AI developers and forecasting platforms, and peer review lags it by months or years. Systematic reviews in health have long included grey literature to reduce publication bias (Hopewell et al., 2007; Paez, 2017). Software engineering, a field that also moves fast, has formalised reviews that mix academic and grey sources (Garousi et al., 2019). In exchange for admitting these sources, every source is tagged with its type, the date of its evidence, its authors’ interests (e.g. a developer reporting on its own model) and its evidence basis: *measured*, *modelled*, *expert judgement* or *speculation*.

**Known limits of the search.** It was run in English, on a US-indexed search engine. One agent screened every result, whereas double screening is the standard (Waffenschmidt et al., 2019). Forward citations were followed with web search rather than a citation index. The stopping rule was applied to new pathways rather than new items, because the clinical AI literature alone would never have stopped it. And 13 items that looked relevant could not be read because of paywalls or blocked access. Comparing two independent searches would give a rough estimate of what both missed, as in capture–recapture studies of search completeness (Spoor et al., 1996; Kastner et al., 2009). This is proposed for the next phase (Section 4).

### 2.5 Claims

A source enters a model only through claims. A claim is a small YAML file that holds one value or range, its units, the conditions it applies under, a pointer to the page or table, and a verbatim quote of under 25 words. Claims record what a source says. How claims are weighed and combined is decided in the models, never in the claims. A command (`aiwelfare check-quotes`) checks that every quote appears in the text of its source file.

When a model needs a value that no source gives, the agent writes a claim of type *assumption*. Its value is the agent’s 90% range, and a written rationale says what evidence the range draws on and why it is set where it is. The cards and this report call these inputs **speculation**. The 9 cards rest on 195 claims from 48 sources. Of these claims, 54 are speculation.

Using an LLM agent to read and extract from sources is a recent practice, and its accuracy has been measured only for simpler tasks. In evidence synthesis, LLM extraction of predefined data items from trial reports reaches high accuracy, with missed items as the commonest error (Gartlehner et al., 2024). Agents that answer questions from the scientific literature with citations can now match experts on some tasks (Skarlinski et al., 2024). FutureSearch’s benchmark of web research agents, which controls for a changing web by freezing a snapshot of it, shows that the best agents still fall well short of correct answers on multi-step research tasks (Bosse et al., 2025). The same group’s benchmark of forecasting agents on questions whose answers are already known suggests that agents can produce useful probability judgements (Wildman et al., 2025), as do comparisons of LLM and human forecasters (Halawi et al., 2024; Karger et al., 2025). None of this work tests the task done here: reading a source, choosing which of its numbers measures a model’s parameter, and judging how far it transfers to a global, five-year question. That task is checked by a person (Section 2.9).

### 2.6 Models and simulation

**The formula.** Each card is a short Python model (`models/<card>.py`) that multiplies a few factors and sums them over the years 2027–2031. The general shape follows comparative risk assessment, the method GBD uses to attribute burden to risk factors (Murray et al., 2003): how many people are exposed, how much the exposure changes their health, and how much of that change is due to AI. For rare catastrophic events the same shape becomes probability × consequence, the classic definition of risk (Kaplan & Garrick, 1981):

$$
\text{DALYs} = \sum_{t \in \text{window}} \text{exposure}(t) \times \text{health effect per unit of exposure} \times \text{share due to AI}(t)
$$

The specific factors differ from card to card. For autonomous vehicles, for example, they are driverless miles, road deaths per mile, the reduction in injury crashes per mile, and DALYs per road death. The agent wrote each card’s formula, starting from the main source’s own model where one existed (e.g. Righetti, 2025, for biological misuse) and otherwise from the chain of causes the sources describe. Each formula is stated in its model’s docstring and printed on its card, and the maintainer reviewed it. No one independent has yet derived the formulas afresh; this check is proposed in Section 4.

**Parameters.** Each factor is a parameter whose value is uncertain, so it is represented as a probability distribution fitted to its claims. For example, a lognormal distribution is fitted through a claim’s 5th and 95th percentiles. When several sources estimate the same quantity, the model keeps one version per source rather than averaging them. By default each type of evidence gets equal weight, and so does each source within a type.

**Simulation.** Each model is run 100,000 times. Each run is one possible future: every parameter takes one value from its distribution, and for a parameter with several source versions, the run first picks one version. Disagreement between sources therefore shows up as spread, instead of being averaged away. The runs give 100,000 values of the card’s DALYs, which we summarise by their median and their 5th–95th percentile range (the 90% interval). The random seed is fixed (20261125), and every published run goes through `datalad run`, so `datalad rerun` reproduces each number exactly.

**What AI is compared against.** To say AI causes some number of DALYs, the real world must be compared with an imagined one. The cards are run against two:

- **AI frozen at 2026 levels**, which gives the health effect of the next five years of AI progress. This is the default, used throughout this report.
- **No modern AI**, which gives the total effect of AI, including systems already deployed.

**Why forward propagation, not Bayesian inference.** The models push uncertainty forward from inputs to outputs. They do not update on data. This is the approach of probabilistic sensitivity analysis in health economics (Briggs et al., 2006), of GiveWell’s cost-effectiveness models (GiveWell, 2024), of tools such as Guesstimate (Gooen, 2016) and Squiggle (QURI, 2022), and of Rethink Priorities’ Cross-Cause Cost-Effectiveness Model (Shiller, 2023). The alternative we considered was Bayesian evidence synthesis, a causal model in which each source is a noisy observation of an underlying quantity, with biases by type of evidence, updated as new observations arrive (Ades & Sutton, 2006). We did not adopt it for this phase, because for most of these risks there is nothing to update on. An AI-assisted pandemic or a loss-of-control event has not happened, so the posteriors would be the priors, which are the same expert judgements the models already use directly. A Bayesian model may become worthwhile for pathways where incidents start to be recorded systematically.

### 2.7 Baselines and the verdict rule

**Why compare AI with things that are not AI.** The repository is a thinking tool for people who work on AI, not an assessment for governments or health agencies. A number of DALYs means little to most of these readers on its own. So each card is set beside burdens that global health has measured for decades, as a sense of scale: is this risk closer to tobacco, or a thousand times smaller? The comparison is a framing device. It does not imply that AI work competes with work on these burdens.

**Why six GBD risk factors.** The baselines are risk factors, not diseases, because an AI pathway is an exposure that causes illness through many diseases, as a risk factor does. GBD groups its risk factors into three broad families: environmental and occupational, behavioural, and metabolic. We took two from each, all from the same level of GBD’s hierarchy (level 2) so that they are comparable with one another (decision D16):

- environmental and occupational: air pollution; unsafe water, sanitation and handwashing;
- behavioural: tobacco; child and maternal malnutrition;
- metabolic: high systolic blood pressure; high fasting plasma glucose.

**Which GBD.** The values come from the GBD 2023 round, the latest available (GBD 2023 Disease and Injury and Risk Factor Collaborators, 2025). GBD rounds are named after the last year they estimate, not the year they are published: the GBD 2023 results were published in *The Lancet* in October 2025. We used global deaths and DALYs attributable to each risk factor in 2023, all ages and both sexes, downloaded from the GBD Results tool on 2026-11-27. Each value was held constant over the five years, pending IHME’s forecasts. The smallest baseline, unsafe water, sanitation and handwashing, comes to 307.5 million DALYs over 2027–2031. Baselines and cards are never added up: GBD attributes the same death to several risk factors at once, and the cards overlap in the same way.

**The verdict rule.** Each card gets one of three verdicts, under a rule fixed with the maintainer before most cards were built (decision D18):

1.  **Unknown**, for a net card, if the net effect is harmful in 10–90% of simulated futures, because then even its sign is unsettled.
2.  Otherwise **small**, if even the upper end of the 90% interval is below 1/1,000 of the smallest baseline, that is, below 307,503 DALYs.
3.  Otherwise **unknown**, if the 90% interval spans three or more orders of magnitude.
4.  Otherwise **plausibly large**.

A result is flagged as **tail-dominated** if the top 5% of simulated futures contribute more than half its expected value. Every triage card’s confidence is set to “low”.

### 2.8 Sensitivity analysis and stress test

**Cruxes.** For each parameter, `aiwelfare cruxes` moves that parameter alone from the 5th to the 95th percentile of its range, with every other parameter still drawn from its distribution, and records how far the expected value moves (20,000 runs). This is a one-at-a-time sensitivity analysis. It is simple to read, but it misses interactions between parameters (Saltelli et al., 2008). The parameter with the largest swing is reported as the one that **decides** the card. For each card we also report the share of the total swing that comes from parameters whose claims are all speculation or expert judgement.

**Stress test.** Being the parameter with the largest swing does not mean a parameter changes the verdict. A second command, `aiwelfare stress`, therefore applies the verdict rule again under two tests, with 100,000 runs, the same seed and the frozen-2026 comparison:

- **Deciding input fixed.** The card’s deciding parameter is fixed at the 5th, then the 95th percentile of its range, using the same values as `cruxes`.
- **All speculation fixed.** *Every* speculative parameter is fixed at once: first each at the end of its range that lowers the expected value, then each at the end that raises it. All other parameters keep their distributions.

The second test is a stress test, not a scenario. If the parameters are independent, a future in which all of them sit at their 5th or 95th percentiles at once is very unlikely. It asks a narrower question: does the verdict survive the uncertainty that the card itself states about the values no source gives? `aiwelfare stress all` reproduces Table 2; its code and tests are in the repository.

### 2.9 Checks

Machines check three things: that every quote appears in its source, that every number on a card traces to a claim, and that every card rebuilds identically. Nothing mechanical checks that the reasoning is right: that a claim was read correctly, that a formula is complete, or that a key source was not missed. A written procedure for a human check exists (`docs/human-check.md`). It has three parts: a full audit of one card, a sample of claims weighted by how much each moves its card, and a review of each card’s deciding input. The check had not yet been run at the time of writing.

## 3. Results

The main result is the repository itself: a synthesis in which every number on a card can be traced, in a few steps, to a quoted passage or to a flagged speculation. This section describes what it contains (3.1), shows the trace on one card (3.2), and reports what the tool reveals about the evidence behind its own estimates (3.3). The estimates themselves come last (3.4). They are provisional, have not yet been checked by a person, and are shown to illustrate the tool, not as findings.

### 3.1 What the repository contains

At the time of writing, the repository holds 9 triage cards and their models, resting on 48 sources and 195 claims. Only 16 of the 48 sources are peer-reviewed. The others are preprints (10), disclosures by AI developers (8), datasets (6), technical evaluations (3), expert surveys (2), and government, intergovernmental and commentary reports (3). The models have 124 parameters in all. By evidence basis, 36 are measured, 26 are modelled, 11 rest on expert judgement and 51 (41%) are speculation. Every parameter cites at least one claim, and every speculative claim has a written rationale. The website shows each card with its formula, its parameters and their claims, its sources with their quotes, and the MIT AI Risk Repository entries it covers. The command-line tool has about twenty commands, each with a `--json` option.

### 3.2 Tracing a number to its source

The biological misuse card shows the trace a reader can follow, on the website or with one command per step.

1.  **The verdict.** The card is *plausibly large*: a median of about 190k DALYs lost over 2027–2031, with a 90% interval of 6.9k to 4.8M (`aiwelfare show risk/bio-misuse`). It is tail-dominated: the top 5% of futures give 62% of the expected value.
2.  **The formula.** The card starts from Righetti’s (2025) estimate of expected deaths a year if AI coached would-be attackers through laboratory work and attack planning. It counts only the share of that added risk realised by each year, and converts deaths to DALYs.
3.  **What decides it.** The input that moves the estimate most is the share of the remaining added risk realised by 2031 (`aiwelfare cruxes risk/bio-misuse`). Moving it from the low to the high end of its range multiplies the expected value by about 16.
4.  **What that input rests on.** It is speculation (claim 112). Its rationale weighs the rapid rise in models’ biological capabilities, and open-weight models trailing closed ones by about a year, against the difficulty of teaching laboratory skills remotely and against DNA-synthesis screening (`aiwelfare claims risk/bio-misuse`).
5.  **What the sourced inputs rest on.** The expected deaths come from Righetti’s report, page 4, which says: “This corresponds to going from 2,000 expected deaths/yr \[146– 35,000\] to 14,000 \[1,200 – 305,000\].” (claim 106). The quote is checked against the report’s text by `aiwelfare check-quotes`.
6.  **What a reader can change.** A reader who thinks almost none of the uplift will be realised can say so: `aiwelfare whatif risk/bio-misuse --set progress_2031=0.05`. The median falls to about 48k DALYs and the upper end to about 920k. The verdict is then *plausibly large* (unchanged).

Each step is a public file: the card’s prose, its model, its claims and the source record. A reader who disagrees with a step can change that file and open a pull request.

### 3.3 Where the evidence is thin

Because every input is labelled with its evidence basis, the tool can show where its own estimates rest on speculation. It shows that speculation decides most of them.

- **Speculation is the deciding input in 8 of 9 cards.** The exception is environmental footprint, which is decided by a modelled input.
- **It carries most of the swing.** In those 8 cards, 70%–100% of the sensitivity swing comes from inputs based on speculation or expert judgement. In environmental footprint the figure is 12%.
- **It sets the spread.** When labour displacement’s speculative inputs are all fixed at their low ends, its 5th, 50th and 95th percentiles become 3.5k, 3.5k and 3.5k. In cyberattacks, the 90% interval shrinks from 340–25k DALYs to 65–70 when its speculative inputs are fixed low. In such cards, the interval on the card describes the agent’s uncertainty, not the evidence.

The stress test asks whether the verdicts survive the agent’s own ranges (Table 2).

**Table 2.** Verdicts when speculative inputs are fixed at the ends of their own 90% ranges. “Low” and “high” are the 5th and 95th percentiles of the deciding input. “All down” and “all up” fix every speculative input at once, at the end that lowers or raises the expected value. Verdicts that differ from the published one are in bold.

| Card | Speculative inputs | Published verdict | Deciding input low | Deciding input high | All speculation down | All speculation up |
|----|----|----|----|----|----|----|
| Conflict and power concentration | 6 | Plausibly large | Plausibly large | Plausibly large | **Small** | Plausibly large |
| Biological misuse | 3 | Plausibly large | Plausibly large | Plausibly large | Plausibly large | Plausibly large |
| Environmental footprint: air pollution from AI’s electricity | 1 | Plausibly large | **Small** | Plausibly large | **Small** | Plausibly large |
| Chatbots and mental health (net) | 6 | Unknown | Unknown | **Plausibly large (harm)** | **Plausibly large (benefit)** | **Plausibly large (harm)** |
| Clinical AI (net) | 16 | Unknown | Unknown | **Plausibly large (benefit)** | **Plausibly large (benefit)** | **Plausibly large (harm)** |
| Labour displacement | 5 | Small | Small | **Plausibly large** | Small | **Plausibly large** |
| Faster biomedical research | 5 | Small | Small | Small | Small | **Plausibly large** |
| Autonomous vehicles | 3 | Small | Small | Small | Small | Small |
| Cyberattacks on health and critical infrastructure | 5 | Small | Small | Small | Small | Small |

Three results stand out.

1.  **One speculative input alone changes 3 verdicts.** Moving the deciding input to either end of its own range changes the verdict for chatbots and mental health, clinical AI and labour displacement. It also changes the verdict for environmental footprint, but there the deciding input is not speculative.
2.  **All speculative inputs together change 6 of 9 verdicts.** Only biological misuse, autonomous vehicles and cyberattacks keep their verdict at both ends. Their verdicts are robust to speculation as the agent bounded it. Whether those bounds are wide enough is a separate question this test cannot answer.
3.  **For both net cards, speculation decides the sign.** With every speculative input at one end, clinical AI’s median is 16M averted DALYs; at the other end it is 22M lost. Chatbots and mental health goes from 610k averted to 43M lost. Fixing inputs removes spread, so part of the move from “unknown” to a definite verdict is mechanical. The reversal of sign is not.

Figure 3 shows the same test for the cards with a fixed sign, plotting the quantity the verdict rule reads: the upper end of the 90% interval.

![Figure 3. Output of `aiwelfare stress all`: frozen-2026 comparison, the repository’s seed and draws. The two net cards are omitted because their sign changes. Dashed line: 1/1,000 of the smallest baseline.](report_files/figure-commonmark/stress-figure-output-1.svg)

For biological misuse, the upper end stays above the line even with all speculation low (460k). For autonomous vehicles and cyberattacks, it stays below the line even with all speculation high (46k and 130k). For the other 4 cards, the agent’s own range for its speculation straddles the line.

### 3.4 The provisional estimates

Table 3 shows what the cards say today. Given Section 3.3, the verdicts should be read as what follows from the current sources and the agent’s speculation, not as measurements. Their value is in what they make arguable: a reader who disagrees with a verdict can see which input to dispute.

**Table 3.** Triage estimates, 2027–2031, against AI frozen at 2026 levels, not yet checked by a person. DALYs are lost unless marked averted. “Swing” is the share of the sensitivity swing that comes from inputs based on speculation or expert judgement. The last column counts the frameworks in the MIT AI Risk Repository that name the card’s pathways, and their entries (`aiwelfare index risk/<id>`).

| Card | Group | Verdict | Median (DALYs) | 90% interval (DALYs) | Deciding input (evidence basis) | Swing from speculation or expert judgement | MIT frameworks naming it (entries) |
|----|----|----|----|----|----|----|----|
| Conflict and power concentration | Malicious use | Plausibly large | 1.1M | 200k – 9.4M | Deaths given a nuclear catastrophe (speculation) | 100% | 46 (125) |
| Biological misuse | Malicious use | Plausibly large; tail-dominated | 190k | 6.9k – 4.8M | Share of the remaining added risk realised by 2031 (speculation) | 70% | 35 (62) |
| Environmental footprint: air pollution from AI’s electricity | Systemic risks | Plausibly large | 73k | 9.2k – 330k | Where global data-centre electricity falls in the range of the IEA’s cases (modelled) | 12% | 27 (48) |
| Chatbots and mental health (net) | Malfunctions | Unknown: net harmful in 68% of futures | 520k lost | 2.7M averted – 11M lost | Share of the depression association that chatbot use causes (speculation) | 80% | 23 (51) |
| Clinical AI (net) | Malfunctions | Unknown: net harmful in 15% of futures | 370k averted | 3.5M averted – 320k lost | Share of global sepsis deaths under AI early warning, 2026 (speculation) | 83% | 13 (13) |
| Labour displacement | Systemic risks | Small | 69k | 16k – 300k | Excess mortality after job loss worldwide ÷ Finland’s (speculation) | 100% | 26 (43) |
| Faster biomedical research | Benefits | Small | 5.3k averted | 380 – 73k averted | Burden of the diseases AI drugs treat, relative to the average disease (speculation) | 88% | 0 (0) |
| Autonomous vehicles | Malfunctions | Small | 3.9k averted | 580 – 19k averted | Global driverless miles in 2031 ÷ 2026 (speculation) | 80% | 3 (3) |
| Cyberattacks on health and critical infrastructure | Malicious use | Small | 2.9k | 340 – 25k | Extra attacks in 2031 from AI progress after 2026, as a share of 2026’s (speculation) | 99% | 37 (70) |

3 of the 9 cards are plausibly large, 4 are small and 2 are of unknown sign. The upper end of environmental footprint is 6% above the line of 307,503 DALYs. The upper end of labour displacement is 4% below the line of 307,503 DALYs. The cards differ in what drives them. In the conflict card, nuclear escalation dominates, while AI targeting and autocratisation add little within five years, because the measured health effects of autocratisation build up over about ten. The two benefit cards are small because of timing, not because the benefits are small: AI-discovered drugs are only now reaching late-stage trials, and robotaxis drive a tiny share of the world’s miles. The cyberattack card models only ransomware on hospitals, because no source gives a death estimate for attacks on power grids or other infrastructure.

**The comparison world matters for 2 verdicts.** Compared with a world with no modern AI, labour displacement (median 120k, upper end 480k) and faster biomedical research (median 68k, upper end 650k) become plausibly large. The other verdicts are the same under both comparisons. Medians against no modern AI are 1.4 to 13 times those against AI frozen at 2026 (cards with a fixed sign).

## 4. Discussion (bullets for the author)

### What the tool does well

- **One scale across very different risks.** Biological misuse, data-centre pollution and robotaxis are set side by side and against GBD risk factors. As far as we know, no other work does this over a short horizon, for both harms and benefits.
- **Traceability.** A reader can go from a verdict to the formula, then to a claim, then to a quoted passage. Every number that has no source is labelled speculation, with its rationale.
- **Coverage is checked, not assumed.** Every entry of the MIT AI Risk Repository has a destination, and each card shows the entries it covers.
- **Disagreement and uncertainty are the output.** Variants are mixed rather than averaged. Tail-dominated results are flagged. Net cards report the share of futures in which the effect is harmful.
- **Disagreement can be acted on.** To disagree with an input, a reader can change it (`whatif`, or the sliders on the site), rerun the model and open a pull request. Sections 3.2 and 3.3 are examples of what this allows.
- **Agent-ready, no chatbot.** The CLI has `--json` everywhere, and there is an agent guide. A reader’s own agent answers questions by running the repo’s own commands and citing what it ran.
- **Speed.** Nine cards took about 25–27 hours of session time with an AI agent. Possible point: this kind of triage is now cheap enough to redo whenever a major paper comes out.
- **A report that follows the cards.** This report is rendered from the repository, so a change to a claim or a model changes its tables at the next render.

### Limitations

- **Speculation decides most verdicts (the limitation that is not yet obvious; Section 3.3).** In 8 of 9 cards the deciding input has no source, and 70%–100% of the swing comes from speculation or expert judgement. Within the agent’s own ranges, 6 of 9 verdicts change when all speculation is moved together, and both net cards change sign. The ranges themselves are the agent’s judgement, so the test cannot show whether they are wide enough. Implications to draw out:
  - Readers should read the cards as *“what you would have to believe”*, not as measurements. The cruxes are the most useful output.
  - The planned claim sample checks the sourced inputs, which move the estimates least. A check of extraction alone would give false comfort.
  - The interval on a card is mostly a statement about the agent’s uncertainty, not about the evidence.
- **One agent built every card, and mapped the MIT repository.** That means anchoring on the first credible source and shared blind spots across cards. Nothing mechanical checks the reasoning, and the human check and the spot-check of the mapping have not yet run.
- **Coverage.** The search started from a list of pathways. The MIT mapping checks it against 74 frameworks and found 5 gaps, now assigned to cards or scope cuts but not yet modelled. The frameworks list harms, not benefits, so missing benefits would not show up. The search was in English only, with one screener.
- **DALYs and the five-year window** leave out non-health harms, loss of control and most long-run risk. Risks that are mostly non-health (power concentration, epistemic harm) look small by construction.
- **Triage depth.** Only a few components per card; known missing components are listed on each card (e.g. AI diagnostics in clinical AI, infrastructure attacks beyond hospitals in cyberattacks, virus discovery in biological misuse, climate and water in environmental footprint), and the components the MIT gaps call for are not built yet.
- **Forward propagation only.** Nothing is learned from data. Inputs are only as good as the judgements behind them, and no correction is made for forecasters’ known tendency to underestimate AI progress.
- **Equal weighting of evidence types** by default is itself a judgement.
- **No total.** Cards overlap and interact, so there is no single “AI’s effect on health” figure yet.

### Ways forward

- **Put effort where verdicts are decided** (the proposals in `docs/checking.md`):
  - *Expert elicitation on the deciding inputs.* Ask domain experts for their own 90% range for each card’s deciding input, and ask them “which paper would you be embarrassed to see missing?” This is the only check that brings in knowledge the project lacks.
  - *A flip-point command.* For the deciding input, compute the value at which the verdict changes. A checker can then judge whether the true value is likely to lie beyond it, which is a sharper question than “is this range right?”. Table 2 shows that this matters for at least 4 cards.
  - *Independent searches for each deciding quantity,* by a person or a fresh agent session that has not seen the card. The overlap between two such searches gives a rough sense of how much is still missing.
  - *Blind re-derivation of each formula* by someone who has seen only the card’s title, scope and counterfactual: a direct test of anchoring.
- **Triangulate.** Compare each card with Saeri et al.’s expert severity distributions for its MIT subdomains, and with the *Lancet* Commission where they overlap.
- **Finish the coverage check:** a spot-check of the MIT mapping by the maintainer, then the components that the gaps call for.
- **Phase 2: full cards** where readers say they need them. Full cards would include the breakdown by access mode (open-weight, local and API models), which answers the question most relevant to ML engineers.
- **Report results as conditional where speculation dominates.** For example: “if more than X% of the coaching uplift is realised by 2031, the card is plausibly large”.
- **Later:** tractability and neglectedness as separate layers; a second unit such as WELLBYs; Bayesian updating once incident data accumulate; a joint model that allows a total.
- **The request to readers:** which cards would you need in more depth, which speculative inputs would you sign, and which sources are missing?

## Code and data availability

Code, claims, models and results are available at [github.com/alecristia/aiwelfare](https://github.com/alecristia/aiwelfare/). The website, a draft until the human check is done, is at [acristia.org/aiwelfare](https://acristia.org/aiwelfare/). All numbers in this report come from commit 7aac022, with seed 20261125 and 100,000 draws; the report’s source is `docs/outreach/report.qmd`.

## References

Ades, A. E. and Sutton, A. J. Multiparameter evidence synthesis in epidemiology and medical decision-making: current approaches. *Journal of the Royal Statistical Society: Series A*, 169(1):5–35, 2006.

Anand, S. and Hanson, K. Disability-adjusted life years: a critical review. *Journal of Health Economics*, 16(6):685–702, 1997.

Anthropic. Claude Code. Software documentation, 2025. <https://docs.claude.com/en/docs/claude-code>.

Bengio, Y., Clare, S., Prunkl, C., et al. *International AI Safety Report 2026*. 2026. <https://internationalaisafetyreport.org/publication/international-ai-safety-report-2026>.

Bergmann, C., Tsuji, S., Piccinini, P. E., Lewis, M. L., Braginsky, M., Frank, M. C., and Cristia, A. Promoting replicability in developmental research through meta-analyses: insights from language acquisition research. *Child Development*, 89(6):1996–2009, 2018.

Bosse, N. I., Evans, J., Gambee, R. G., Hnyk, D., Mühlbacher, P., Phillips, L., Schwarz, D., and Wildman, J. (FutureSearch). Deep Research Bench: evaluating AI web research agents. arXiv:2506.06287, 2025.

Briggs, A., Claxton, K., and Sculpher, M. *Decision Modelling for Health Economic Evaluation*. Oxford University Press, 2006.

Elliott, J. H., Turner, T., Clavisi, O., et al. Living systematic reviews: an emerging opportunity to narrow the evidence-practice gap. *PLoS Medicine*, 11(2):e1001603, 2014.

Frijters, P., Clark, A. E., Krekel, C., and Layard, R. A happy choice: wellbeing as the goal of government. *Behavioural Public Policy*, 4(2):126–165, 2020.

Garousi, V., Felderer, M., and Mäntylä, M. V. Guidelines for including grey literature and conducting multivocal literature reviews in software engineering. *Information and Software Technology*, 106:101–121, 2019.

Garritty, C., Gartlehner, G., Nussbaumer-Streit, B., et al. Cochrane Rapid Reviews Methods Group offers evidence-informed guidance to conduct rapid reviews. *Journal of Clinical Epidemiology*, 130:13–22, 2021.

Gartlehner, G., Kahwati, L., Hilscher, R., et al. Data extraction for evidence synthesis using a large language model: a proof-of-concept study. *Research Synthesis Methods*, 15(4):576–589, 2024.

GBD 2023 Disease and Injury and Risk Factor Collaborators. Burden of 375 diseases and injuries, risk-attributable burden of 88 risk factors, and healthy life expectancy in 204 countries and territories, 1990–2023: a systematic analysis for the Global Burden of Disease Study 2023. *The Lancet*, 406:1873–1922, 2025.

GiveWell. Cost-effectiveness analyses. 2024. <https://www.givewell.org/how-we-work/our-criteria/cost-effectiveness>.

Gooen, O. Guesstimate. Software, 2016. <https://www.getguesstimate.com>.

Halawi, D., Zhang, F., Yueh-Han, C., and Steinhardt, J. Approaching human-level forecasting with language models. In *Advances in Neural Information Processing Systems* 37, 2024.

Halchenko, Y. O., Meyer, K., Poldrack, B., et al. DataLad: distributed system for joint management of code, data, and their relationship. *Journal of Open Source Software*, 6(63):3262, 2021.

Hardwicke, T. E., Thibault, R. T., Kosie, J. E., Wallach, J. D., Kidwell, M. C., and Ioannidis, J. P. A. Estimating the prevalence of transparency and reproducibility-related research practices in psychology (2014–2017). *Perspectives on Psychological Science*, 17(1):239–251, 2022.

Hopewell, S., McDonald, S., Clarke, M., and Egger, M. Grey literature in meta-analyses of randomized trials of health care interventions. *Cochrane Database of Systematic Reviews*, (2):MR000010, 2007.

Kaplan, S. and Garrick, B. J. On the quantitative definition of risk. *Risk Analysis*, 1(1):11–27, 1981.

Karger, E., Bastani, H., Yueh-Han, C., Jacobs, Z., Halawi, D., Zhang, F., and Tetlock, P. E. ForecastBench: a dynamic benchmark of AI forecasting capabilities. In *International Conference on Learning Representations*, 2025.

Kastner, M., Straus, S. E., McKibbon, K. A., and Goldsmith, C. H. The capture–mark–recapture technique can be used as a stopping rule when searching in systematic reviews. *Journal of Clinical Epidemiology*, 62(2):149–157, 2009.

Lee, B. D. Ten simple rules for documenting scientific software. *PLoS Computational Biology*, 14(12):e1006561, 2018.

MacAskill, W. *Doing Good Better*. Gotham Books, 2015.

Marwick, B., Boettiger, C., and Mullen, L. Packaging data analytical work reproducibly using R (and friends). *The American Statistician*, 72(1):80–88, 2018.

Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., and Gebru, T. Model cards for model reporting. In *Proceedings of the Conference on Fairness, Accountability, and Transparency (FAT\*)*, pages 220–229, 2019.

Murray, C. J. L. Quantifying the burden of disease: the technical basis for disability-adjusted life years. *Bulletin of the World Health Organization*, 72(3):429–445, 1994.

Murray, C. J. L., Ezzati, M., Lopez, A. D., Rodgers, A., and Vander Hoorn, S. Comparative quantification of health risks: conceptual framework and methodological issues. *Population Health Metrics*, 1(1):1, 2003.

Murray, C. J. L., Kanem, N., et al. The Lancet Commission on 21st century global threats to health. *The Lancet*, 408:1603–1661, 2026.

Noble, W. S. A quick guide to organizing computational biology projects. *PLoS Computational Biology*, 5(7):e1000424, 2009.

Ord, T. *The Precipice: Existential Risk and the Future of Humanity*. Hachette, 2020.

Paez, A. Gray literature: an important resource in systematic reviews. *Journal of Evidence-Based Medicine*, 10(3):233–240, 2017.

Page, M. J., McKenzie, J. E., Bossuyt, P. M., et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. *BMJ*, 372:n71, 2021.

Procida, D. Diátaxis: a systematic approach to technical documentation authoring. 2017–. <https://diataxis.fr>.

Quantified Uncertainty Research Institute (QURI). Squiggle. Software, 2022. <https://www.squiggle-language.com>.

Riedel, N., Kip, M., and Bobrov, E. ODDPub – a text-mining algorithm to detect data sharing in biomedical publications. *Data Science Journal*, 19(1):42, 2020.

Righetti, L. Dual-use AI capabilities and the risk of bioterrorism: converting capability evaluations to risk assessments. Centre for the Governance of AI (GovAI), 2025.

Saeri, A. K., Graham, J., Noetel, M., Slattery, P., et al. Prioritization of risks from artificial intelligence: a Delphi study of 272 international experts. arXiv:2606.04490, 2026.

Saltelli, A., Ratto, M., Andres, T., et al. *Global Sensitivity Analysis: The Primer*. Wiley, 2008.

Serghiou, S., Contopoulos-Ioannidis, D. G., Boyack, K. W., Riedel, N., Wallach, J. D., and Ioannidis, J. P. A. Assessment of transparency indicators across the biomedical literature: how open is open? *PLoS Biology*, 19(3):e3001107, 2021.

Shiller, D. Rethink Priorities’ Cross-Cause Cost-Effectiveness Model: introduction and overview. Rethink Priorities, 2023. <https://rethinkpriorities.org/publications/rethink-priorities-cross-cause-cost-effectiveness-model-introduction-and-overview>.

Skarlinski, M. D., Cox, S., Laurent, J. M., Braza, J. D., Hinks, M., Hammerling, M. J., Ponnapati, M., Rodriques, S. G., and White, A. D. Language agents achieve superhuman synthesis of scientific knowledge. arXiv:2409.13740, 2024.

Slattery, P., Saeri, A. K., Grundy, E. A. C., et al. The AI Risk Repository: a comprehensive meta-review, database, and taxonomy of risks from artificial intelligence. arXiv:2408.12622, 2024.

Spoor, P., Airey, M., Bennett, C., Greensill, J., and Williams, R. Use of the capture–recapture technique to evaluate the completeness of systematic literature searches. *BMJ*, 313(7053):342–343, 1996.

Tsuji, S., Bergmann, C., and Cristia, A. Community-augmented meta-analyses: toward cumulative data assessment. *Perspectives on Psychological Science*, 9(6):661–665, 2014.

Waffenschmidt, S., Knelangen, M., Sieben, W., Bühn, S., and Pieper, D. Single screening versus conventional double screening for study selection in systematic reviews: a methodological systematic review. *BMC Medical Research Methodology*, 19:132, 2019.

Wildman, J., et al. (FutureSearch). Bench to the Future: a pastcasting benchmark for forecasting agents. arXiv:2506.21558, 2025.

Wilkinson, M. D., Dumontier, M., Aalbersberg, I. J., et al. The FAIR Guiding Principles for scientific data management and stewardship. *Scientific Data*, 3:160018, 2016.

Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., and Teal, T. K. Good enough practices in scientific computing. *PLoS Computational Biology*, 13(6):e1005510, 2017.

## Notes for the author (delete before posting)

- **“Speculation decides most verdicts” needs careful wording.** In the repository, “decides” means “is the top crux”. Moving that one input across its own range changes the verdict in only 3 of the 8 cards it decides. The stronger finding is that, together, the speculative inputs change 6 of 9 verdicts and both net signs. The draft says both.
- **Small inconsistencies to settle:**
  - `VISION.md` gives the window as 2026–2031, but the cards compute 2027–2031.
  - The roadmap calls labour displacement “borderline”; its card says “small”.- **References to confirm.** Checked online by the earlier session: GBD 2023, FutureSearch (both papers), Gartlehner et al., Serghiou et al., Skarlinski et al., Kastner et al. and Spoor et al. Others are from memory or the repository’s own source records. Worth a glance: the GiveWell page and year, the Claude Code documentation URL, the Diátaxis date, and page ranges generally. The MIT repository’s database is version 4 (December 2025); the Slattery et al. reference is the 2024 preprint that describes it.
- **GBD version.** The repository uses the GBD 2023 round, the latest. Its publication year is 2025 (*The Lancet*, October 2025). The source record lists “IHME, 2024”, the citation the GBD Results tool gives for its download.
- **Open-weight counterfactual.** Removed from the write-up, as asked. The repository’s `VISION.md` and CLI still mention it.
- **Formats.** `quarto render docs/outreach/report.qmd --to docx` (or `pdf`) gives a file to share; only the Markdown render is committed.
- **Possible acknowledgement:** say that an AI agent (Claude) built the repository and drafted this report’s Methods and Results.
