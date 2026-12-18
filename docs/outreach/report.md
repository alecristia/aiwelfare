# aiwelfare: A transparent and traceable estimate of AI’s short-term effects on human health
Alejandrina Cristia

<!-- *Draft for the author. Rendered from commit b801aae of the repository; every number and table below is computed when the report is rendered, so it follows the cards.* -->

## Abstract

The AI-risk literature is flourishing, going from a niche concern two decades ago to gaining central attention over the last two years. This richness makes it hard to manage for full-time, specialized researchers, and virtually indigestible for anyone else. To address the flurry of individual reports, meta-scientists have created a number of approaches, starting with systematic reviews, the more recent proposal of Community-Augmented Meta-Analyses (CAMAs), and the creation of systems or artifacts that synthesize previous literature in a traceable and transparent way. Such solutions meet two complementary goals: They provide literature consumers with an overarching view of the literature; and specialists with a detailed view of sources they can interrogate further. In so doing, these approaches often highlight the gaps and limitations that future work should address. The present paper presents one such artifact that was created for a specific use case: That of AI/ML researchers/engineers who are choosing what to work on within their field, and are concerned by short-term risks and benefits for human global health. Today, such a person is easily overwhelmed by the plethora of potential risks for AI: At the time of writing, the most exhaustive resource for AI risks catalogued over 1600 entries. The present paper’s contribution is through the creation of an open-sourced repository and website (aiwelfare) that estimates AI’s short-term effect on global health, grouped into 9 topical cards, through a metric often used to measure the Global Burden of Disease (GBD), namely Disability-Adjusted Life Years (DALYs) over 2027–2031. The use of GBD additionally allows us to contextualize effects by placing them side by side with well-studied global health risks, such as tobacco and child malnutrition. The estimation of AI’s positive and negative effects on human health is produced through a formula, where each parameter of said formula is traced to a quoted source passage or flagged as speculation. Based on a quick triage (rather than deep research), we find that AI effects are plausibly large in 3 out of the 9 cards, small for 4, and 2 of unknown sign. However, previous literature does not provide clear, citable estimates for many parameters: speculation is the deciding input in 8 of the 9 cards and drives 70%–100% of their sensitivity. When every speculative input is set to one end of its own range, the verdict changes in 6 of 9 cards. Further inspection of the card with the largest estimated negative effects was undertaken to trace sources, break down effects into pathways, and understand how such evidence could guide individuals in the choice of what to work on. This paper closes with a reflection of strengths and weaknesses of the present approach, including the similarities and differences between the present enterprise and traditional meta-scientific efforts.

<!-- assessing the potential reduction of uncertainty through deep research;  -->

<!-- integrating experts' views particularly when parameters arise from speculation;  -->

<!-- whether this tool truly is helpful in discussions with AI/ML researchers/engineers;  -->

<!-- its potential use in educational settings; and  -->

## 1. Introduction

The AI risk and safety literature is flourishing, going from a niche concern to center stage in the last few months. For example, a conference tracker reports safety’s share of the thousands of papers accepted at major machine learning conferences (ICLR, ICML and NeurIPS) rising from 0.3% in 2019 to 8.3% in 2026, with 999 papers found in the first half of 2026 alone (<span class="nocase">emanuelr & Soma Sekhar</span>, 2026). At the time of writing, the most exhaustive resource for AI risks catalogued over 1600 entries (<span class="nocase">Slattery et al.</span>, 2024). This richness makes it hard for full-time, specialized researchers to keep up with the literature, and virtually indigestible for anyone else. And yet, writing as someone who has contributed to AI applications, I believe a better understanding of AI-related risks and potential safety approaches would be helpful to many of us. But how can we approach this massive and quickly evolving literature?

## 1.1. Meta-science to the rescue

Fortunately, a century of quantitative science yields varied approaches to synthesize large bodies of literature into summaries that are informative for practice and decision-making. In evidence-based medicine, literature reports are traditionally categorized into a pyramid of evidence (<a href="#fig-pyramid" class="quarto-xref">Figure 1</a>). At the bottom of the pyramid, the most frequent but lowest quality evidence is background information and expert opinion. The next set of tiers include individual studies that report on observations, ranging from lower (e.g., case reports) to higher quality (e.g., randomized control trials). At the top of the pyramid lie efforts that seek to both filter and organize information, with systematic reviews and meta-analysis representing the peak.

<div id="fig-pyramid">

![](figures/MEDRS_Pyramid_of_evidence_2.png)

Figure 1: The pyramid of evidence in evidence-based medicine: from background information and expert opinion at the base, through individual studies of increasing quality, to systematic reviews and meta-analyses at the top. Image: Daphne Morrow, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/), via [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:MEDRS_Pyramid_of_evidence_2.png).

</div>

Meta-analysis is a technique consisting of a systematic review of the literature, which includes evaluating risk of bias for each study and the domain as a whole, as well as the extraction of information that can be quantitatively integrated. Among the crown jewels of meta-analytic research is the link between aspirin and heart stroke risk, an association that is so weak that many, even large, studies failed to detect an effect (Antithrombotic Trialists’ Collaboration, 2002). That technique is so well-developed that there are even tools that help us diagnose domain-wide failures in a body of literature: For instance, using a quantitative tool called funnel plot, cognitive psychologists were able to demonstrate that an effect popularized under the name of romantic priming was likely an artefact of publication bias (Shanks et al., 2015). The recipe for creating meta-analyses has now been rather standardized, allowing for instance the emergence of Community-Augmented Meta-Analyses (CAMAs), where responsibility for data input and analyses can be distributed across a scientific community (Tsuji et al., 2014).

Meta-analyses are most appropriate when we are trying to answer a simple question, like “do the odds of dying increase or decrease for patients taking medication X versus placebo”. For more complex and less well-defined questions, other approaches are needed in order to synthesize previous literature in a traceable and transparent way. For instance, Sean Roberts proposed an open-source database and web tool called CHIELD (Causal Hypotheses in Evolutionary Linguistics Database), allowing users to map, compare, and test causal claims about how language originated, diversified, and changed (<span class="nocase">Roberts et al.</span>, 2020).

Naturally, a topic like how humans came to have language is not one that can be resolved with the same level of precision as the association between aspirin and heart stroke, but these approaches have several aspects in common. Centrally, such solutions meet two complementary goals of literature surveys: They provide literature consumers with an overarching view of the literature; and specialists with a detailed view of sources they can interrogate further. In so doing, these approaches often highlight the gaps and limitations that future work should address. In terms of their method, their creators need to be systematic, clear on their inclusion and exclusion criteria, transparent regarding their process, and maximally open to enable others to draw insights, for instance by being able to more easily discover the papers on which a certain conclusion rests. These are the principles that guided my work below.

## 1.2. The present use case: Informing career or work choice by AI creators

Among the many people potentially interested in gaining an overview of the AI risk and safety literature are people like me, who have actively been working in the broad AI/ML field, and wonder whether (and how) to consider AI risks in their choice of what to work on. I will call these people “consumers” in the sense that we are consuming literature produced by others. Risks are often classified by producers of this literature into taxonomies (the International AI Safety Report’s groups (<span class="nocase">Bengio et al.</span>, 2026), the MIT AI Risk Repository’s 1,835 risks from 74 frameworks (<span class="nocase">Slattery et al.</span>, 2024)), which helps getting a better idea of the different causal paths through which AI could cause harm (or benefit), but does not help us prioritize.

It is helpful to conceptualize prioritization as a process that takes into account three conceptually distinct dimensions (MacAskill, 2015): Importance of a problem (e.g. how many people it affects, and how much does it affect them); its tractability (i.e., do we have ways of making progress on solving it); and its neglectedness (how much resources are already being devoted to it). My intuition was that the first step in this process was estimating the importance of AI risks in different domains. We could then prioritize the domains with highest importance to assess their relative neglectedness, for instance by interrogating datasets such as <span class="nocase">emanuelr & Soma Sekhar</span> (2026)’s to see how much research was being published on the topic. The last step would be to get information about tractability, since this is most variable depending on the position the consumer is in.

Based on a couple of discussions and my own interests, I focused the scope of importance in several ways that are important to acknowledge at the outset. First, I chose to focus on the next 5 years rather than a longer term. In part this is because I am not sure of how accurate the resulting estimates will be and choosing a shorter term made it feasible that I would be able to check estimates against observations. Second, I did not explicitly integrate loss of control over advanced AI, which is in part also related to the short term window. Third, I focused immediately only on one metric of importance, DALYs. A DALY (disability-adjusted life-year) is one year of healthy life lost, to early death or to illness and disability. It is the standard unit of global health, so a harm from AI can be set beside any disease or risk, and through which we can connect with many other parts of the literature, including saliently public health reports on various risks to human health. DALYs don’t capture everything that matters to humanity; and it completely leaves out non-humans. Depending on the reader, this will be a salient limitation they may want to overcome.

My vision was that consumers would be most interested in *interrogating* specific sections of the literature, since we would not be able to read all of it. I conceived of this project as a multi-layer answer. At the top layer are the overall conclusions, namely the estimates of AI effects, represented through an intuitive graph. The second layer are cards representing the logic behind each of those global estimates. Through this view, the consumer can then dig deeper by looking at the formula used to generate those estimates as well as reading the context of the parameters entered into that formula, and understanding limitations and cuts in scope. Cruxes, including parameters that are contested, are highlighted too.

The implementation is currently 100% AI. An AI agent (Claude Opus 5.5) researched, modelled and wrote every card under my direction, in about 25–27 hours of session time over six days, to yield a triage-level estimate based on superficial (i.e. not deep) research. A main instruction given to the agent is to keep extraction of parameters apart from judgement, and to take note where there is disagreement in the literature (e.g., two types of experts yielding very different parameters). The scale of this work makes me think that other consumers may also use agents to work with this tool, and I included instructions to this end.

Importantly, I claim no expertise in AI risk and safety, and as I describe below, I was unable to verify even one section of one of the formulas of one of the cards. Thus, I do not think the *estimates* provided are the most useful aspect of this project, and should not be taken at face value. At present, this is at best a conversation and thinking tool, and I showcase a couple of ways in which I used it.

Before moving on to describing how this tool was built and laying out initial results, I wanted to draw readers’ attention to several previous reports that are particularly relevant. The *Lancet* Commission on 21st Century Global Threats to Health (<span class="nocase">Murray et al.</span>, 2026), led by the Institute for Health Metrics and Evaluation (IHME), which produces the Global Burden of Disease study, set out to estimate how much health is at stake from 17 threats, from air pollution and obesity to nuclear conflict and AI, over the rest of the century. Its unit is the “amenable” DALY: the gap between a plausible worst and a plausible best future, summed over 2025–2100, which measures how much policy could change. Its largest figures are for obesity (23.1 billion DALYs), low education attainment (16.1 billion) and income inequality (13.8 billion); malicious use of AI comes fourth. It reports 10.4 billion “amenable” DALYs for malicious use of AI over 2025–2100. It is particularly interesting because its lengthy appendix details how these estimations were made. Some of their design and scope choices are different from the ones used in the present report. Therefore, in one section of the website, we juxtapose the two estimates.

The MIT AI Risk Repository (<span class="nocase">Slattery et al.</span>, 2024), maintained by the MIT AI Risk Initiative at MIT FutureTech, set out to give a common frame of reference to a field whose risk frameworks each use their own categories. It collects every risk named in published AI-risk frameworks into one database (1,835 entries from 74 frameworks in version 4) and sorts each entry by its cause (human or AI, intended or not, before or after deployment) and into 7 domains and 24 subdomains. It does not estimate how large any risk is; its contribution is coverage. I used it as an index, to check that the cards miss no health pathway (Section 2.3), and the website’s Related work tab shows, for each card, how many frameworks name its pathways.

The same group then asked how severe each of these kinds of risk is likely to be. In a Delphi study, <span class="nocase">Saeri et al.</span> (2026) asked 272 experts, for each of the repository’s 24 subdomains, how likely the harm is to reach each of five severity levels, from negligible to catastrophic, between late 2025 and late 2030, with and without new mitigations. Under business as usual, the panel gave every subdomain between 8% and 22% chance of a catastrophic outcome (more than a million deaths, or another harm of similar scale). Their severity levels do not translate into DALYs (Section 3.5), but they are the closest set of expert judgements to the present window, so the website’s Related work tab shows them for all subdomains, and each card for its own.

Finally, the methodological precedent for the present work is Rethink Priorities’ Cross-Cause Cost-Effectiveness Model (Shiller, 2023). Rethink Priorities, a research non-profit, built it to compare the cost-effectiveness of work in global health, animal welfare and existential-risk reduction, including AI safety, on a common scale. It does so by Monte Carlo simulation over parameters that users can change, so that a reader who disagrees with an input can see what follows from their own view. Its question differs from mine (the value of interventions over centuries, not the size of AI’s health effects over five years), but I recommend that readers [try it](https://rethinkpriorities.org/publications/rethink-priorities-cross-cause-cost-effectiveness-model-introduction-and-overview).

## 2. Methods

### 2.1 Design: a traceable evidence synthesis

The repository applies the logic of meta-analysis to a literature that is mostly not made of effect sizes. Like a meta-analysis, it gathers estimates from many sources into one structured dataset, combines them with explicit models, and reports the result with its uncertainty. It borrows three ideas from community-augmented meta-analysis (CAMA): the dataset is open, anyone can extend it, and readers reach it through an interface rather than a static paper (Tsuji et al., 2014). MetaLab applies these ideas to language development (Bergmann et al., 2018). Like a living systematic review, the repository is meant to be updated as evidence arrives, rather than published once (<span class="nocase">Elliott et al.</span>, 2014). It differs from these models in two ways. Most of its inputs are forecasts, model outputs and speculation rather than measured effects. And an AI agent did most of the searching, extraction and modelling.

**Layers.** The repository separates what a source says from how it is used, in five layers. A reader can start at any layer and move up or down.

| Layer | Folder | Holds | Written for |
|----|----|----|----|
| Sources | `sources/` | One record per source: URL, checksum, type, date of evidence, authors’ interests, evidence basis | Auditors and agents |
| Claims | `claims/` | One YAML file per extracted value: the value or range, units, conditions, locator, and a verbatim quote under 25 words | Auditors and agents |
| Models | `models/` | One short Python model per card; its docstring states the formula | Readers who code, and agents |
| Cards | `cards/`, `results/` | Hand-written prose, and the generated card (Markdown, JSON, figure) | All readers |
| Decisions | `docs/` | The vision, a numbered log of design decisions (D1–D18) with dates and reasons, the roadmap, and the checking rationale | Maintainers, contributors and agents |

Generated files are never edited by hand: a change to a number has to go through a claim or a model and a rebuild. This is the research-compendium pattern: data, code and text kept together in a conventional layout that others can rerun (Marwick et al., 2018; Noble, 2009; Wilson et al., 2017). This report follows the same rule: it is a Quarto document whose numbers and tables are computed from the generated cards when it is rendered, so it cannot drift from them.

**Why GitHub and DataLad.** Version control turns the reasoning into a history. Each commit message says why an estimate moved, and each card’s changelog is generated from those messages. Pull requests give a place for review, and GitHub also hosts the website. DataLad, which builds on git-annex, adds two things git lacks (<span class="nocase">Halchenko et al.</span>, 2021). It registers each source file by URL and checksum without storing the file in the repository. And it records each computation that produces a published number (`datalad run`), so that `datalad rerun` reproduces it. Together these aim at the FAIR principles: findable, accessible, interoperable and reusable data (<span class="nocase">Wilkinson et al.</span>, 2016).

**Copyright and private sources.** The public repository holds no copyrighted text beyond short quotes, each with its page or table. Sources the repository may not redistribute, such as most papers and IHME data, are tracked by URL and checksum only, so each user fetches them from the publisher. Files no URL can serve, such as PDFs the maintainer supplied, are kept in the maintainer’s own encrypted storage. One consequence is that someone could add a private source, such as an internal evaluation report, and share only the claims taken from it. Others would then see each value, where it came from and a short quote, without access to the full text. They could not run the quote check themselves unless they obtained the file.

**Comparison with machine extraction in metascience.** Automated extraction is established in research on research practices. Serghiou et al. (2021) used rule-based text mining to code five transparency indicators, such as data sharing and preregistration, across 2.75 million open-access articles. ODDPub detects open data statements in the same way (Riedel et al., 2020). These tools code a fixed set of indicators across a very large corpus, and they are validated against manual coding of the kind done by Hardwicke et al. (2022). Large language models now extract data for evidence synthesis with high accuracy, though they still miss items (<span class="nocase">Gartlehner et al.</span>, 2024). This repository sits at the opposite end. It has few sources, its quantities are open-ended (a share of risk, a growth rate), and one agent searches, extracts and models. Its mechanical safeguard is the verbatim quote check. That check catches an invented quote, but not a misread one (Section 2.9).

**How it was built.** The maintainer directed Claude Code, an agentic coding tool (Anthropic, 2025), running Claude Opus 5.5. The agent wrote the code and tests, ran the literature searches, extracted claims, wrote the models and drafted the prose. The maintainer made the decisions, supplied paywalled papers and reviewed each pull request. Phase 1 took about 25–27 hours of session time over six days. Three kinds of files steer the agent:

- an agent guide (`CLAUDE.md`, also `AGENTS.md`) with the hard rules, such as “never invent a number”;
- self-contained task briefs (`docs/tasks/`), one per kind of session, such as building one card;
- the decision log and roadmap, which start each session where the last one stopped.

Files for human readers (the vision, card prose, the README) are kept short and plain. Files for agents and auditors (the decision log, the search log, the task briefs) are kept complete, with every decision’s date and reason. An agent reads a long file cheaply, while missing context leads to repeated or contradictory work.

**How readers and contributors use it.** There are three ways in, for three kinds of reader.

- **The website** is for a first look: an overview chart against the baselines, one page per card, and sliders to change the inputs. It is static, and its sliders run the same Python models in the browser.
- **The command-line tool** (`aiwelfare`) is for interrogation. It answers the questions the cards raise: what moves an estimate (`cruxes`), what changes if an input changes (`whatif`), what each number rests on (`claims`), whether a verdict survives its speculation (`stress`), and which entries of the MIT AI Risk Repository a card covers (`index`). Every command has a `--json` option, and the website shows nothing the command line cannot reproduce.
- **The reader’s own AI agent** can answer questions in plain language by running those commands and citing what it ran. The repository has no chatbot of its own, because a chatbot’s answers could not be checked or versioned.

The README tells contributors how to fork the repository, add sources and claims, and open a pull request. The documentation follows the Diátaxis split between how-to guides, reference and explanation (Lee, 2018; Procida, 2017). The cards follow model cards, a format ML engineers already know (Mitchell et al., 2019).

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
- **Triage first.** This phase gives each card an estimate to within an order of magnitude, from a handful of parameters. As in a rapid review, depth is traded for coverage, and the shortcuts are reported (<span class="nocase">Garritty et al.</span>, 2021). Fuller estimates are left for a second phase, for the cards readers say they need.

### 2.3 Cards, and a check of their coverage

The cards were defined from the top down, to avoid one card per pathway that the literature happens to measure. We started from the three groups of the International AI Safety Report (<span class="nocase">Bengio et al.</span>, 2026): malicious use, malfunctions, and systemic risks. We added a group for benefits and aimed for 8–12 cards. The narrower pathways inside a card are parts of its model, not cards of their own. Harms and benefits of the same technology share a card and are reported as one net effect. This gave 9 cards (Table 3 in Section 3.4). Three pathways were left out on purpose, and every listing of the cards names them:

- loss of control by misaligned autonomous AI, which within five years is almost entirely a tail risk;
- health misinformation;
- disruption of financial institutions.

**The MIT AI Risk Repository as an index.** Because the cards started from a list of pathways, some pathways could be missing. To check, every entry of the MIT AI Risk Repository (<span class="nocase">Slattery et al.</span>, 2024, version 4, December 2025) was mapped. Its 1,835 entries are risks as 74 published frameworks state them, each coded to one of 24 subdomains. Each subdomain was given a default destination with a reason. Subdomains whose entries split across destinations were read entry by entry, and 446 entries carry their own destination and reason. An entry goes to one or more of:

- a card (Table 3 gives, for each card, how many frameworks name its pathways);
- a deliberate scope cut: loss of control (178 entries), health misinformation (59), financial disruption (9);
- a real harm not counted in DALYs within the window, such as discrimination or privacy (621);
- “not mapped” (439): entries that name a cause or mechanism (racing between developers, weak governance, hallucination in general) or a type of harm (“loss of life”) rather than a pathway, since the project maps risks, not their causes;
- entries the repository’s own authors exclude (218), each of which was read;
- a **gap**: a health pathway with no card and no scope cut.

The mapping found 5 gaps (41 entries map only to a gap): chemical and radiological weapons (26 entries), help with violence and crime (24), child sexual abuse (10), physical harm from embodied AI such as robots and drones (7), and non-consensual sexual images (4). None needs a new card. The maintainer assigned each to an existing card or a scope cut: chemical weapons to biological misuse; terrorism, including attacks with drones, to conflict; sexual image abuse to the chatbots card, widened to generative AI and mental health; robot accidents to autonomous vehicles, widened to robots; interpersonal crime and child sexual abuse become scope cuts, because no source links AI to their rates. The new components are not yet modelled. A disagreement found while mapping was also settled: general disinformation is not counted on the conflict card; only entries about politics, elections or repression are. <a href="#fig-mapping" class="quarto-xref">Figure 2</a> shows the whole flow, from the ideas the cards came from to where each entry went.

<div id="fig-mapping">

![](figures/mapping-flow.svg)

Figure 2: Where the cards’ pathways came from, and where each entry of the MIT AI Risk Repository went. An entry can go to more than one destination, so the counts on the right add up to more than the total. The dashed arrow: each gap was assigned to an existing card or a scope cut (2026-12-10). One entry with its text in the source framework: `aiwelfare index entry/<key>`.

</div>

These counts measure how often frameworks mention a pathway, not how large it is. The frameworks are mostly about general-purpose AI, so sector uses such as medicine and driving are rare in them while they are among the better-measured pathways here, and the benefit cards have no entries at all. The mapping is one agent’s reading; a spot-check by the maintainer is planned (Section 4).

### 2.4 Finding sources

Sources were found in two stages, summarised in <a href="#fig-search" class="quarto-xref">Figure 3</a> in the style of a PRISMA flow diagram (<span class="nocase">Page et al.</span>, 2021).

<div id="fig-search">

![](figures/search-flow.svg)

Figure 3: How sources and claims were found, in the style of a PRISMA flow diagram. Counts of queries and screened results are from `related_work/search_log.md`; the others are computed from the repository’s files. Registered sources include some no card cites, such as the *Lancet* Commission, whose 419 claims form a reference set.

</div>

**Stage 1: a search for prior work (2026-11-25 and 27).** The aim was to find any work that had already estimated AI’s health effects, and the main evidence for each pathway. The agent followed a written brief that listed the pathways to cover, the kinds of source to admit and a stopping rule: stop after two consecutive rounds with no new item of the two most relevant kinds. It ran four rounds of web searches (57 queries, about 620 results screened). Rounds 1–3 covered the pathways in the brief, and round 4 followed forward citations from the closest items. It used Europe PMC for abstracts when publishers blocked automated access. The maintainer’s review found that the brief had not named two pathways, AI-enabled autocratisation and AI in armed conflict, so a fifth, targeted round of eight queries followed. Each item opened and read was catalogued in one of five tiers, from multi-risk syntheses (A) to methods (D) and adjacent evidence (E). Every query is logged with what it found, including queries that found nothing.

**Stage 2: searches for each card (2026-12-03 to 08).** Each card session ran its own short search for the quantities its model needed, logged in the same file. Sources used by a card were registered in the repository, and their values extracted as claims (Section 2.5).

**Grey literature was admitted on purpose.** In AI, much of the relevant evidence is in preprints, technical reports, evaluations by AI developers and forecasting platforms, and peer review lags it by months or years. Systematic reviews in health have long included grey literature to reduce publication bias (Hopewell et al., 2007; Paez, 2017). Software engineering, a field that also moves fast, has formalised reviews that mix academic and grey sources (Garousi et al., 2019). In exchange for admitting these sources, every source is tagged with its type, the date of its evidence, its authors’ interests (e.g. a developer reporting on its own model) and its evidence basis: *measured*, *modelled*, *expert judgement* or *speculation*.

**Known limits of the search.** It was run in English, on a US-indexed search engine. One agent screened every result, whereas double screening is the standard (Waffenschmidt et al., 2019). Forward citations were followed with web search rather than a citation index. The stopping rule was applied to new pathways rather than new items, because the clinical AI literature alone would never have stopped it. And 13 items that looked relevant could not be read because of paywalls or blocked access. Comparing two independent searches would give a rough estimate of what both missed, as in capture–recapture studies of search completeness (Kastner et al., 2009; Spoor et al., 1996). This is proposed for the next phase (Section 4).

### 2.5 Claims

A source enters a model only through claims. A claim is a small YAML file that holds one value or range, its units, the conditions it applies under, a pointer to the page or table, and a verbatim quote of under 25 words. Claims record what a source says. How claims are weighed and combined is decided in the models, never in the claims. A command (`aiwelfare check-quotes`) checks that every quote appears in the text of its source file.

When a model needs a value that no source gives, the agent writes a claim of type *assumption*. Its value is the agent’s 90% range, and a written rationale says what evidence the range draws on and why it is set where it is. The cards and this report call these inputs **speculation**. The 9 cards rest on 195 claims from 48 sources. Of these claims, 54 are speculation.

Using an LLM agent to read and extract from sources is a recent practice, and its accuracy has been measured only for simpler tasks. In evidence synthesis, LLM extraction of predefined data items from trial reports reaches high accuracy, with missed items as the commonest error (<span class="nocase">Gartlehner et al.</span>, 2024). Agents that answer questions from the scientific literature with citations can now match experts on some tasks (Skarlinski et al., 2024). FutureSearch’s benchmark of web research agents, which controls for a changing web by freezing a snapshot of it, shows that the best agents still fall well short of correct answers on multi-step research tasks (Bosse et al., 2025). The same group’s benchmark of forecasting agents on questions whose answers are already known suggests that agents can produce useful probability judgements (<span class="nocase">Wildman et al.</span>, 2025), as do comparisons of LLM and human forecasters (Halawi et al., 2024; Karger et al., 2025). None of this work tests the task done here: reading a source, choosing which of its numbers measures a model’s parameter, and judging how far it transfers to a global, five-year question. That task is checked by a person (Section 2.9).

### 2.6 Models and simulation

**The formula.** Each card is a short Python model (`models/<card>.py`) that multiplies a few factors and sums them over the years 2027–2031. The general shape follows comparative risk assessment, the method GBD uses to attribute burden to risk factors (Murray et al., 2003): how many people are exposed, how much the exposure changes their health, and how much of that change is due to AI. For rare catastrophic events the same shape becomes probability × consequence, the classic definition of risk (Kaplan & Garrick, 1981):

$$
\text{DALYs} = \sum_{t \in \text{window}} \text{exposure}(t) \times \text{health effect per unit of exposure} \times \text{share due to AI}(t)
$$

The specific factors differ from card to card. For autonomous vehicles, for example, they are driverless miles, road deaths per mile, the reduction in injury crashes per mile, and DALYs per road death. The agent wrote each card’s formula, starting from the main source’s own model where one existed (e.g. Righetti, 2025, for biological misuse) and otherwise from the chain of causes the sources describe. Each formula is stated in its model’s docstring and printed on its card, and the maintainer reviewed it. No one independent has yet derived the formulas afresh; this check is proposed in Section 4.

**Parameters.** Each factor is a parameter whose value is uncertain, so it is represented as a probability distribution fitted to its claims. For example, a lognormal distribution is fitted through a claim’s 5th and 95th percentiles. When several sources estimate the same quantity, the model keeps one version per source rather than averaging them. By default each type of evidence gets equal weight, and so does each source within a type.

**Simulation.** Each model is run 100,000 times. Each run is one possible future: every parameter takes one value from its distribution, and for a parameter with several source versions, the run first picks one version. Disagreement between sources therefore shows up as spread, instead of being averaged away. The runs give 100,000 values of the card’s DALYs, which we summarise by their median and their 5th–95th percentile range (the 90% interval). The random seed is fixed (20261125), and every published run goes through `datalad run`, so `datalad rerun` reproduces each number exactly.

**What AI is compared against.** To say AI causes some number of DALYs, the real world must be compared with an imagined one. The cards are run against two:

- **AI frozen at 2026 levels**, which gives the health effect of the next five years of AI progress. This is the default, used throughout this report.
- **No modern AI**, which gives the total effect of AI, including systems already deployed.

**Why forward propagation, not Bayesian inference.** The models push uncertainty forward from inputs to outputs. They do not update on data. This is the approach of probabilistic sensitivity analysis in health economics (Briggs et al., 2006), of GiveWell’s cost-effectiveness models (GiveWell, 2024), of tools such as Guesstimate (Gooen, 2016) and Squiggle (Quantified Uncertainty Research Institute (QURI), 2022), and of Rethink Priorities’ Cross-Cause Cost-Effectiveness Model (Shiller, 2023). The alternative we considered was Bayesian evidence synthesis, a causal model in which each source is a noisy observation of an underlying quantity, with biases by type of evidence, updated as new observations arrive (Ades & Sutton, 2006). We did not adopt it for this phase, because for most of these risks there is nothing to update on. An AI-assisted pandemic or a loss-of-control event has not happened, so the posteriors would be the priors, which are the same expert judgements the models already use directly. A Bayesian model may become worthwhile for pathways where incidents start to be recorded systematically.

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

**Cruxes.** For each parameter, `aiwelfare cruxes` moves that parameter alone from the 5th to the 95th percentile of its range, with every other parameter still drawn from its distribution, and records how far the expected value moves (20,000 runs). This is a one-at-a-time sensitivity analysis. It is simple to read, but it misses interactions between parameters (<span class="nocase">Saltelli et al.</span>, 2008). The parameter with the largest swing is reported as the one that **decides** the card. For each card we also report the share of the total swing that comes from parameters whose claims are all speculation or expert judgement.

**Stress test.** Being the parameter with the largest swing does not mean a parameter changes the verdict. A second command, `aiwelfare stress`, therefore applies the verdict rule again under two tests, with 100,000 runs, the same seed and the frozen-2026 comparison:

- **Deciding input fixed.** The card’s deciding parameter is fixed at the 5th, then the 95th percentile of its range, using the same values as `cruxes`.
- **All speculation fixed.** *Every* speculative parameter is fixed at once: first each at the end of its range that lowers the expected value, then each at the end that raises it. All other parameters keep their distributions.

The second test is a stress test, not a scenario. If the parameters are independent, a future in which all of them sit at their 5th or 95th percentiles at once is very unlikely. It asks a narrower question: does the verdict survive the uncertainty that the card itself states about the values no source gives? `aiwelfare stress all` reproduces Table 2; its code and tests are in the repository.

### 2.9 Checks

Machines check three things: that every quote appears in its source, that every number on a card traces to a claim, and that every card rebuilds identically. Nothing mechanical checks that the reasoning is right: that a claim was read correctly, that a formula is complete, or that a key source was not missed. A written procedure for a human check exists (`docs/human-check.md`; its rationale is in `docs/checking.md`). As decided before the first attempt, it has four parts. The first is a full audit of one card (conflict and power concentration): the checker first writes down, without seeing the model, how they would compute the card’s number and what evidence they would expect to exist; then checks each parameter against its source, the formula against the code, units, limiting cases and the card’s prose. The second is a sample of ten claims across all cards, weighted by how much each moves its card. The third reviews each card’s deciding input, and the fourth works through a log of open questions. A first attempt was made; Section 3.5 reports what happened.

We also planned to triangulate: to set each card against independent estimates of the same quantity, starting with Saeri et al.’s (2026) expert severity ratings for the MIT subdomains each card covers.

## 3. Results

The main result is the repository itself: a synthesis in which every number on a card can be traced, in a few steps, to a quoted passage or to a flagged speculation. This section describes what it contains (3.1), shows the trace on one card (3.2), and reports what the tool reveals about the evidence behind its own estimates (3.3). The estimates themselves follow (3.4). They are provisional, have not yet been checked by a person, and are shown to illustrate the tool, not as findings. Section 3.5 reports our attempts to check and triangulate them.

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

<a href="#fig-stress" class="quarto-xref">Figure 4</a> shows the same test for the cards with a fixed sign, plotting the quantity the verdict rule reads: the upper end of the 90% interval.

<div id="fig-stress">

![](report_files/figure-commonmark/fig-stress-output-1.svg)

Figure 4: Output of `aiwelfare stress all`: frozen-2026 comparison, the repository’s seed and draws. The two net cards are omitted because their sign changes. Dashed line: 1/1,000 of the smallest baseline.

</div>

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

### 3.5 Attempts to check and triangulate the estimates

**A first human check, paused.** The maintainer, a scientist with no background in the topics of the audited card, started the human check on the conflict card. Steps written before seeing the model went as planned. Checking the parameters did not. Values stated in a source’s abstract could be checked quickly, but the links that decide the card could not be followed by a non-expert in the time the procedure assumed. One parameter (`survey_group`) does not appear in the formula as written: it picks whose forecasts, experts’ or superforecasters’, the other parameters use. Another, AI’s share of nuclear risk, is one minus the relative risk that surveyed experts gave for a policy keeping risky AI out of nuclear command and control. Reading a policy’s effect as AI’s share of the risk is the model’s choice, not the survey’s, and only an expert can judge it. The check was stopped after about an hour, during its second parameter (`docs/checks/2026-12-14.md`). It still found two problems: a quantity labelled “per year” that is in fact per event (the arithmetic was right), and a quote that is only a table’s caption and does not support the value taken from the table.

The attempt says more about the tool than about the conflict card. Its intended readers are in the checker’s position: little time and no domain expertise. If the maintainer could not follow the deciding number back to its sources within an hour, those readers cannot either. Traceability exists in the files, but not yet in a form a non-expert can follow. We therefore paused the check, to resume after two changes: making each step from source to value visible on the card (how each parameter enters the formula, and each conversion, in words), and checking extraction by double extraction, in which a fresh agent session, not shown the claims, re-extracts each sampled value from its source. The person checking then keeps the judgement calls.

**Saeri et al. cannot check magnitudes.** <span class="nocase">Saeri et al.</span> (2026) asked 272 experts, in a Delphi study, for a probability distribution over five severity levels for each of the MIT repository’s 24 subdomains, from late 2025 to late 2030. Reading the paper and the data showed that the ratings cannot confirm or contradict a card’s order of magnitude. Each level is defined across ten areas of harm at once: “catastrophic” means more than a million deaths, *or* more than USD 100 billion in losses, *or* civilisation-scale intangible harm such as “authoritarian lock-in”, and the authors note that experts may have focused on any one of these. The ratings also barely separate the subdomains: under business as usual, the panel gave each of the 24 subdomains between 8% and 22% chance of a catastrophic outcome. Environmental harm, for instance, received about the same probability as inequality and unemployment, and 21% of its probability went to the two lowest levels, fewer than one casualty, whereas the corresponding card is almost certain of thousands of deaths from air pollution. The ratings remain a useful perspective on each risk, so each card shows them for its own subdomains, with this caveat, alongside the *Lancet* Commission and the MIT repository entries, under “Complementary perspectives in previous literature”.

**Few independent estimates exist.** Independent estimates in deaths, from sources the cards do not already use, exist for about three cards: an expert survey on biorisk from language models (<span class="nocase">Williams et al.</span>, 2025, for biological misuse; only partly independent, since it shares an author with the model that card uses), a forecasting panel’s probabilities of an AI catastrophe by 2030 (for the tails of biological misuse and conflict), and the *Lancet* Commission’s figure for malicious use of AI (<span class="nocase">Murray et al.</span>, 2026), which runs to 2100 and has no breakdown by pathway. For the other cards our search found none: they are, as far as we know, the only estimates of their quantity.

## 4. Discussion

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
- **One agent built every card, and mapped the MIT repository.** That means anchoring on the first credible source and shared blind spots across cards. Nothing mechanical checks the reasoning. The human check started and was paused (Section 3.5), and the spot-check of the mapping has not yet run.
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
  - *Blind re-derivation of each formula* by someone who has seen only the card’s title, scope and counterfactual: a direct test of anchoring. The first attempt at the human check included it for one card.
- **Make traceability work for non-experts** (Section 3.5): on each card, how every parameter enters the formula, and each conversion from source to value, in words; the passage behind each value, not only a table’s caption.
- **Check extraction by double extraction,** then resume the human check, with the person keeping the judgement calls.
- **Triangulate where an independent estimate exists** (about three cards; Section 3.5).
- **Finish the coverage check:** a spot-check of the MIT mapping by the maintainer, then the components that the gaps call for.
- **Phase 2: full cards** where readers say they need them. Full cards would include the breakdown by access mode (open-weight, local and API models), which answers the question most relevant to ML engineers.
- **Report results as conditional where speculation dominates.** For example: “if more than X% of the coaching uplift is realised by 2031, the card is plausibly large”.
- **Later:** tractability and neglectedness as separate layers; a second unit such as WELLBYs; Bayesian updating once incident data accumulate; a joint model that allows a total.
- **The request to readers:** which cards would you need in more depth, which speculative inputs would you sign, and which sources are missing?

## Code and data availability

Code, claims, models and results are available at [github.com/alecristia/aiwelfare](https://github.com/alecristia/aiwelfare/). The website, a draft until the human check is done, is at [acristia.org/aiwelfare](https://acristia.org/aiwelfare/). All numbers in this report come from commit b801aae, with seed 20261125 and 100,000 draws; the report’s source is `docs/outreach/report.qmd`.

## Use of AI statement

An AI agent (Claude) built the repository and drafted this report’s Methods and Results.

## References

<div id="refs" class="references csl-bib-body hanging-indent" data-entry-spacing="0" data-line-spacing="2">

<div id="ref-ades2006" class="csl-entry">

Ades, A. E., & Sutton, A. J. (2006). Multiparameter evidence synthesis in epidemiology and medical decision-making: Current approaches. *Journal of the Royal Statistical Society: Series A*, *169*(1), 5–35.

</div>

<div id="ref-anand1997" class="csl-entry">

Anand, S., & Hanson, K. (1997). Disability-adjusted life years: A critical review. *Journal of Health Economics*, *16*(6), 685–702.

</div>

<div id="ref-anthropic2025" class="csl-entry">

Anthropic. (2025). *Claude code*. Software documentation. <https://docs.claude.com/en/docs/claude-code>

</div>

<div id="ref-att2002" class="csl-entry">

Antithrombotic Trialists’ Collaboration. (2002). Collaborative meta-analysis of randomised trials of antiplatelet therapy for prevention of death, myocardial infarction, and stroke in high risk patients. *BMJ*, *324*(7329), 71–86.

</div>

<div id="ref-bengio2026" class="csl-entry">

<span class="nocase">Bengio, Y., Clare, S., Prunkl, C., et al.</span> (2026). *International AI safety report 2026* \[Report\]. <https://internationalaisafetyreport.org/publication/international-ai-safety-report-2026>

</div>

<div id="ref-bergmann2018" class="csl-entry">

Bergmann, C., Tsuji, S., Piccinini, P. E., Lewis, M. L., Braginsky, M., Frank, M. C., & Cristia, A. (2018). Promoting replicability in developmental research through meta-analyses: Insights from language acquisition research. *Child Development*, *89*(6), 1996–2009.

</div>

<div id="ref-bosse2025" class="csl-entry">

Bosse, N. I., Evans, J., Gambee, R. G., Hnyk, D., Mühlbacher, P., Phillips, L., Schwarz, D., & Wildman, J. (2025). *Deep research bench: Evaluating AI web research agents*. FutureSearch. <https://arxiv.org/abs/2506.06287>

</div>

<div id="ref-briggs2006" class="csl-entry">

Briggs, A., Claxton, K., & Sculpher, M. (2006). *Decision modelling for health economic evaluation*. Oxford University Press.

</div>

<div id="ref-elliott2014" class="csl-entry">

<span class="nocase">Elliott, J. H., Turner, T., Clavisi, O., et al.</span> (2014). Living systematic reviews: An emerging opportunity to narrow the evidence-practice gap. *PLoS Medicine*, *11*(2), e1001603.

</div>

<div id="ref-emanuelr2026mlsafety" class="csl-entry">

<span class="nocase">emanuelr, & Soma Sekhar, N.</span> (2026). *How much of ML research is about AI safety? What is it about?* LessWrong. <https://www.lesswrong.com/posts/hcq4ZDoijSjy3Wrba/how-much-of-ml-research-is-about-ai-safety-what-is-it-about>

</div>

<div id="ref-frijters2020" class="csl-entry">

Frijters, P., Clark, A. E., Krekel, C., & Layard, R. (2020). A happy choice: Wellbeing as the goal of government. *Behavioural Public Policy*, *4*(2), 126–165.

</div>

<div id="ref-garousi2019" class="csl-entry">

Garousi, V., Felderer, M., & Mäntylä, M. V. (2019). Guidelines for including grey literature and conducting multivocal literature reviews in software engineering. *Information and Software Technology*, *106*, 101–121.

</div>

<div id="ref-garritty2021" class="csl-entry">

<span class="nocase">Garritty, C., Gartlehner, G., Nussbaumer-Streit, B., et al.</span> (2021). Cochrane rapid reviews methods group offers evidence-informed guidance to conduct rapid reviews. *Journal of Clinical Epidemiology*, *130*, 13–22.

</div>

<div id="ref-gartlehner2024" class="csl-entry">

<span class="nocase">Gartlehner, G., Kahwati, L., Hilscher, R., et al.</span> (2024). Data extraction for evidence synthesis using a large language model: A proof-of-concept study. *Research Synthesis Methods*, *15*(4), 576–589.

</div>

<div id="ref-gbd2025" class="csl-entry">

GBD 2023 Disease and Injury and Risk Factor Collaborators. (2025). Burden of 375 diseases and injuries, risk-attributable burden of 88 risk factors, and healthy life expectancy in 204 countries and territories, 1990–2023: A systematic analysis for the <span class="nocase">Global Burden of Disease Study</span> 2023. *The Lancet*, *406*, 1873–1922.

</div>

<div id="ref-givewell2024" class="csl-entry">

GiveWell. (2024). *Cost-effectiveness analyses*. <https://www.givewell.org/how-we-work/our-criteria/cost-effectiveness>

</div>

<div id="ref-gooen2016" class="csl-entry">

Gooen, O. (2016). *Guesstimate*. Software. <https://www.getguesstimate.com>

</div>

<div id="ref-halawi2024" class="csl-entry">

Halawi, D., Zhang, F., Yueh-Han, C., & Steinhardt, J. (2024). Approaching human-level forecasting with language models. *Advances in Neural Information Processing Systems 37*.

</div>

<div id="ref-halchenko2021" class="csl-entry">

<span class="nocase">Halchenko, Y. O., Meyer, K., Poldrack, B., et al.</span> (2021). DataLad: Distributed system for joint management of code, data, and their relationship. *Journal of Open Source Software*, *6*(63), 3262.

</div>

<div id="ref-hardwicke2022" class="csl-entry">

Hardwicke, T. E., Thibault, R. T., Kosie, J. E., Wallach, J. D., Kidwell, M. C., & Ioannidis, J. P. A. (2022). Estimating the prevalence of transparency and reproducibility-related research practices in psychology (2014–2017). *Perspectives on Psychological Science*, *17*(1), 239–251.

</div>

<div id="ref-hopewell2007" class="csl-entry">

Hopewell, S., McDonald, S., Clarke, M., & Egger, M. (2007). Grey literature in meta-analyses of randomized trials of health care interventions. *Cochrane Database of Systematic Reviews*, (2), MR000010.

</div>

<div id="ref-kaplan1981" class="csl-entry">

Kaplan, S., & Garrick, B. J. (1981). On the quantitative definition of risk. *Risk Analysis*, *1*(1), 11–27.

</div>

<div id="ref-karger2025" class="csl-entry">

Karger, E., Bastani, H., Yueh-Han, C., Jacobs, Z., Halawi, D., Zhang, F., & Tetlock, P. E. (2025). ForecastBench: A dynamic benchmark of AI forecasting capabilities. *International Conference on Learning Representations*.

</div>

<div id="ref-kastner2009" class="csl-entry">

Kastner, M., Straus, S. E., McKibbon, K. A., & Goldsmith, C. H. (2009). The capture–mark–recapture technique can be used as a stopping rule when searching in systematic reviews. *Journal of Clinical Epidemiology*, *62*(2), 149–157.

</div>

<div id="ref-lee2018" class="csl-entry">

Lee, B. D. (2018). Ten simple rules for documenting scientific software. *PLoS Computational Biology*, *14*(12), e1006561.

</div>

<div id="ref-macaskill2015" class="csl-entry">

MacAskill, W. (2015). *Doing good better*. Gotham Books.

</div>

<div id="ref-marwick2018" class="csl-entry">

Marwick, B., Boettiger, C., & Mullen, L. (2018). Packaging data analytical work reproducibly using R (and friends). *The American Statistician*, *72*(1), 80–88.

</div>

<div id="ref-mitchell2019" class="csl-entry">

Mitchell, M., Wu, S., Zaldivar, A., Barnes, P., Vasserman, L., Hutchinson, B., Spitzer, E., Raji, I. D., & Gebru, T. (2019). Model cards for model reporting. *Proceedings of the Conference on Fairness, Accountability, and Transparency (FAT\*)*, 220–229.

</div>

<div id="ref-murray1994" class="csl-entry">

Murray, C. J. L. (1994). Quantifying the burden of disease: The technical basis for disability-adjusted life years. *Bulletin of the World Health Organization*, *72*(3), 429–445.

</div>

<div id="ref-murray2003" class="csl-entry">

Murray, C. J. L., Ezzati, M., Lopez, A. D., Rodgers, A., & Vander Hoorn, S. (2003). Comparative quantification of health risks: Conceptual framework and methodological issues. *Population Health Metrics*, *1*(1), 1.

</div>

<div id="ref-murray2026" class="csl-entry">

<span class="nocase">Murray, C. J. L., Kanem, N., et al.</span> (2026). The Lancet Commission on 21st century global threats to health. *The Lancet*, *408*, 1603–1661.

</div>

<div id="ref-noble2009" class="csl-entry">

Noble, W. S. (2009). A quick guide to organizing computational biology projects. *PLoS Computational Biology*, *5*(7), e1000424.

</div>

<div id="ref-ord2020" class="csl-entry">

Ord, T. (2020). *The precipice: Existential risk and the future of humanity*. Hachette.

</div>

<div id="ref-paez2017" class="csl-entry">

Paez, A. (2017). Gray literature: An important resource in systematic reviews. *Journal of Evidence-Based Medicine*, *10*(3), 233–240.

</div>

<div id="ref-page2021" class="csl-entry">

<span class="nocase">Page, M. J., McKenzie, J. E., Bossuyt, P. M., et al.</span> (2021). The PRISMA 2020 statement: An updated guideline for reporting systematic reviews. *BMJ*, *372*, n71.

</div>

<div id="ref-procida2017" class="csl-entry">

Procida, D. (2017). *Diátaxis: A systematic approach to technical documentation authoring*. <https://diataxis.fr>

</div>

<div id="ref-quri2022" class="csl-entry">

Quantified Uncertainty Research Institute (QURI). (2022). *Squiggle*. Software. <https://www.squiggle-language.com>

</div>

<div id="ref-riedel2020" class="csl-entry">

Riedel, N., Kip, M., & Bobrov, E. (2020). ODDPub – a text-mining algorithm to detect data sharing in biomedical publications. *Data Science Journal*, *19*(1), 42.

</div>

<div id="ref-righetti2025" class="csl-entry">

Righetti, L. (2025). *Dual-use AI capabilities and the risk of bioterrorism: Converting capability evaluations to risk assessments* \[Report\]. Centre for the Governance of AI (GovAI).

</div>

<div id="ref-roberts2020" class="csl-entry">

<span class="nocase">Roberts, S. G., Killin, A., Deb, A., Sheard, C., Greenhill, S. J., et al.</span> (2020). CHIELD: The causal hypotheses in evolutionary linguistics database. *Journal of Language Evolution*, *5*(2), 101–120.

</div>

<div id="ref-saeri2026" class="csl-entry">

<span class="nocase">Saeri, A. K., Graham, J., Noetel, M., Slattery, P., et al.</span> (2026). *Prioritization of risks from artificial intelligence: A Delphi study of 272 international experts*. <https://arxiv.org/abs/2606.04490>

</div>

<div id="ref-saltelli2008" class="csl-entry">

<span class="nocase">Saltelli, A., Ratto, M., Andres, T., et al.</span> (2008). *Global sensitivity analysis: The primer*. Wiley.

</div>

<div id="ref-serghiou2021" class="csl-entry">

Serghiou, S., Contopoulos-Ioannidis, D. G., Boyack, K. W., Riedel, N., Wallach, J. D., & Ioannidis, J. P. A. (2021). Assessment of transparency indicators across the biomedical literature: How open is open? *PLoS Biology*, *19*(3), e3001107.

</div>

<div id="ref-shanks2015" class="csl-entry">

Shanks, D. R., Vadillo, M. A., Riedel, B., Clymo, A., Govind, S., Hickin, N., Tamman, A. J. F., & Puhlmann, L. M. C. (2015). Romance, risk, and replication: Can consumer choices and risk-taking be primed by mating motives? *Journal of Experimental Psychology: General*, *144*(6), e142–e158.

</div>

<div id="ref-shiller2023" class="csl-entry">

Shiller, D. (2023). *Rethink priorities’ cross-cause cost-effectiveness model: Introduction and overview* \[Report\]. Rethink Priorities. <https://rethinkpriorities.org/publications/rethink-priorities-cross-cause-cost-effectiveness-model-introduction-and-overview>

</div>

<div id="ref-skarlinski2024" class="csl-entry">

Skarlinski, M. D., Cox, S., Laurent, J. M., Braza, J. D., Hinks, M., Hammerling, M. J., Ponnapati, M., Rodriques, S. G., & White, A. D. (2024). *Language agents achieve superhuman synthesis of scientific knowledge*. <https://arxiv.org/abs/2409.13740>

</div>

<div id="ref-slattery2024" class="csl-entry">

<span class="nocase">Slattery, P., Saeri, A. K., Grundy, E. A. C., et al.</span> (2024). *The AI risk repository: A comprehensive meta-review, database, and taxonomy of risks from artificial intelligence*. <https://arxiv.org/abs/2408.12622>

</div>

<div id="ref-spoor1996" class="csl-entry">

Spoor, P., Airey, M., Bennett, C., Greensill, J., & Williams, R. (1996). Use of the capture–recapture technique to evaluate the completeness of systematic literature searches. *BMJ*, *313*(7053), 342–343.

</div>

<div id="ref-tsuji2014" class="csl-entry">

Tsuji, S., Bergmann, C., & Cristia, A. (2014). Community-augmented meta-analyses: Toward cumulative data assessment. *Perspectives on Psychological Science*, *9*(6), 661–665.

</div>

<div id="ref-waffenschmidt2019" class="csl-entry">

Waffenschmidt, S., Knelangen, M., Sieben, W., Bühn, S., & Pieper, D. (2019). Single screening versus conventional double screening for study selection in systematic reviews: A methodological systematic review. *BMC Medical Research Methodology*, *19*, 132.

</div>

<div id="ref-wildman2025" class="csl-entry">

<span class="nocase">Wildman, J. et al.</span> (2025). *Bench to the future: A pastcasting benchmark for forecasting agents*. FutureSearch. <https://arxiv.org/abs/2506.21558>

</div>

<div id="ref-wilkinson2016" class="csl-entry">

<span class="nocase">Wilkinson, M. D., Dumontier, M., Aalbersberg, I. J., et al.</span> (2016). The FAIR guiding principles for scientific data management and stewardship. *Scientific Data*, *3*, 160018.

</div>

<div id="ref-williams2025" class="csl-entry">

<span class="nocase">Williams, B., Righetti, L., Rosenberg, J., et al.</span> (2025). *Forecasting LLM-enabled biorisk and the efficacy of safeguards* \[Report\]. Forecasting Research Institute; Centre for the Governance of AI.

</div>

<div id="ref-wilson2017" class="csl-entry">

Wilson, G., Bryan, J., Cranston, K., Kitzes, J., Nederbragt, L., & Teal, T. K. (2017). Good enough practices in scientific computing. *PLoS Computational Biology*, *13*(6), e1005510.

</div>

</div>
