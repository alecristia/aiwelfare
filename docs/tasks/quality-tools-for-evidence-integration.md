# Task brief: quality tools for "literature review + estimation"

**Status: done 2026-12-24**, awaiting the maintainer's review; result in `docs/reference/quality-tools-review.md`. (Written 2026-12-24.) Literature research, for a separate session on its own branch (e.g. `git switch -c quality-tools-review`). Do not touch code, models, claims, cards or the site.

## How this was prompted

The maintainer's request, 2026-12-24, verbatim:

> I'd like you to add a task to your list, which is a bit of research so please write a task to this end so we keep a clear trace of how this was prompted. To this end, please make sure you draw only from white literature (scientific). The conceptual goal is to see whether there exists in the literature some equivalent to 'quality' measures that can be used in meta-analyses: for instance, there are prisma and consort that can be used to check for quality in the process of literature discovery and integration, there are statistical tools to check for bias like funnel plot and p-curves, and ioannidis has written critiques about the limits of meta-analyses (including that they are only a measure of the extent of the bias in the field, and how many meta-analyses are crap). I want you to investigate whether there is a parallel to these tools (prisma, funnel, etc) to check for quality in the kind of lit review+estimation we have done in this project. I'd like you to try to find the closest parallels and/or anyone who has written (in a recognized scientific journal) about why this is desirable and/or why it is difficult. Eventually, the resulting report will be read by me and it may be used as input to another agent who will take the meta-analysis tools examples + any literature for the kind of meta-integration we have done here and propose a similar framework for evaluation.

Claude (Opus 5.6) asked three questions before writing this brief. The answers:

| Question | Maintainer's answer |
|---|---|
| Only peer-reviewed journal articles, with preprints, handbooks and agency reports left out but named when an article relies on them? | "Yes" |
| Include neighbouring fields that build estimates from mixed evidence, or stay within health? | "Agreed, please cast a wider net, also looking through meta-scientific journals." |
| Cover reviews done by AI, as a short separate section? | "I feel this belongs in a wholly separate effort but perhaps you are right that if we don't think about that, most of the biases we'll be looking at are the ones that affect humans." |

The third answer is read here as: a short section that names the issue, not a review of it (see "Reviews done by AI").

## What "the kind of work we have done" means

Read `VISION.md` and one or two cards in `results/` first. In short: many sources of different kinds (trials, observational studies, models, forecasts, expert surveys) are searched for and read; atomic claims are extracted; hand-built models combine them, with written assumptions where no source gives a value; Monte Carlo simulation gives an estimate with a range. There is usually no set of comparable effect sizes, so a funnel plot or a p-curve cannot be applied directly. `docs/checking.md` lists what could make the estimates wrong, layer by layer.

## Questions

1. **Parallels.** For each kind of meta-analysis tool below, what is the closest equivalent for work that integrates mixed evidence into a modelled estimate?
2. **Desirability.** Who has argued, in a scientific journal, that such tools are needed, and why?
3. **Difficulty.** Who has argued that they are hard or impossible to build, or that existing ones fail, and why?
4. **Gaps.** Which functions have no equivalent that this search could find?

| Function | Meta-analysis example |
|---|---|
| Reporting the search and synthesis | PRISMA |
| Reporting the primary studies | CONSORT |
| Judging the quality of a finished review | AMSTAR 2, ROBIS |
| Judging bias in each input, and certainty in the whole | risk-of-bias tools, GRADE |
| Detecting bias statistically from the results themselves | funnel plot, p-curve |
| Critique of the whole enterprise | Ioannidis on the limits and mass production of meta-analyses |

CONSORT covers reporting of trials rather than of reviews; keep that distinction in the report. Reporting quality is also not the same as being right: say which of the two each tool addresses.

## Sources: what counts

- **Included:** peer-reviewed articles in recognised scientific journals, including commentaries and guideline statements published there. Record the article type: a commentary is an argument, not evidence.
- **Excluded as evidence:** preprints, handbooks, agency and think-tank reports, blogs, forum posts. When an included article relies on one, name it in a separate list, "Named but not used".
- **Open and read each article before including it.** If only the abstract was available, say so in its entry. Never include an item from memory or a search snippet. Relevant but inaccessible items go in "Not accessed", for the maintainer to fetch.
- Every entry has a DOI that was checked. Quotes under 25 words with an exact locator; paraphrase the rest.
- Check each article for retraction or a later version of the tool.

## Where to look

**Fields:** global burden of disease and comparative risk assessment; health-economic and decision modelling; evidence synthesis and guideline development; expert elicitation; environmental and climate risk assessment; uncertainty and sensitivity analysis; forecasting; meta-science.

**Meta-scientific and methods journals, to search by name:** *Research Synthesis Methods*, *Journal of Clinical Epidemiology*, *Systematic Reviews*, *BMC Medical Research Methodology*, *Research Integrity and Peer Review*, *Advances in Methods and Practices in Psychological Science*, *PLoS Biology* (meta-research), *Royal Society Open Science*, *Risk Analysis*, *Medical Decision Making*, *Value in Health*, *International Journal of Forecasting*.

**Leads, from Claude's memory and not verified.** Use them to start the search; none may be cited until found and read. The search must also go beyond them.
- Reporting: GATHER (global health estimates), CHEERS (economic evaluations), SWiM (synthesis without meta-analysis).
- Quality of models: ISPOR–SMDM modelling good practices; GRADE guidance on modelled evidence; TRACE (ecological models).
- Quality of inputs and assumptions: NUSAP and pedigree matrices; sensitivity auditing (Saltelli and colleagues).
- Expert judgement: Cooke's classical model; the IDEA protocol; calibration scoring.
- Possible analogues of statistical bias checks: multiverse and specification-curve analysis; many-analysts and model-comparison studies; comparing past forecasts with outcomes.
- Critiques: Ioannidis on meta-analyses, and on epidemic forecasting; Greenland on meta-analysis of observational studies.

For each useful article, follow its references and the articles that cite it.

## Reviews done by AI

At most one page, separate from the main findings. Agents did most of this project's searching, reading and modelling, so tools designed around human bias may miss some failures. Using the same inclusion rules:
- list failure modes documented in journals (e.g. missed studies, misread or invented content, errors that repeat across agents built on the same model);
- say, for each parallel found, whether it assumes a human reviewer;
- list open questions for a separate effort. Do not review that literature in full.

## Stopping rule

Stop when two consecutive rounds of searching and citation-following find no new tool and no new argument for questions 2 or 3. Report the number of rounds. "Not found" means "not found by this search"; state it that way.

## Outputs (only these files)

1. **`docs/reference/quality-tools-review.md`**, for the maintainer and for a later agent:
   - the answer in one paragraph, including a plain "no close parallel found" where that is the case;
   - a table with one row per tool: function (from the table above), field, what it checks, reporting or correctness, form (checklist, score, statistic, procedure), evidence that it works, what would carry over to this project, what would not;
   - arguments for (question 2) and difficulties (question 3), each tied to its article;
   - gaps (question 4), and "Reviews done by AI";
   - limitations of the search, "Not accessed", "Named but not used".
2. **`related_work/quality-tools/catalog.yaml`**: one entry per article: `id`, `title`, `authors`, `year`, `journal`, `doi`, `article_type`, `field`, `function`, `question` (1–3), `summary`, `read` (`full` or `abstract`), `short_quote` and `locator` (optional).
3. **`related_work/quality-tools/search_log.md`**: every query, with source, date, number screened, number included; the citation-following rounds; when the stopping rule was met.

**Do not propose an evaluation framework, and do not score this project.** That is the later agent's task; this report is its input, so it must be usable without this conversation.

## Done when

- the three files exist and agree with each other, and every article cited in the report is in the catalogue;
- every included article was opened, and its DOI resolves to it;
- all six functions and all four questions are answered, if only with "not found";
- the roadmap entry is updated, and the work is on its own branch as a pull request (push with `datalad push --to origin`, never `git push` alone). Do not merge it; the maintainer reviews it.
