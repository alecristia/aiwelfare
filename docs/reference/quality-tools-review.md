# Quality tools for "literature review + estimation"

*Literature research of 2026-12-24, done by Claude (Opus 5.6) from the brief `docs/tasks/quality-tools-for-evidence-integration.md`. Not checked by a person. Peer-reviewed journal articles only. Every article cited is in `related_work/quality-tools/catalog.yaml`, which says whether its full text or only its abstract was read; searches are in `related_work/quality-tools/search_log.md`. "Not found" always means "not found by this search".*

**The kind of work in question.** Many sources of different kinds (trials, observational studies, models, forecasts, expert surveys) are searched for and read. Single claims are extracted from them, and a hand-built model combines the claims, with written assumptions where no source gives a value. Simulation then gives an estimate with a range. There is usually no set of comparable effect sizes. Below, this is called "review + estimation".

## The answer

**This search found no single accepted tool for judging the quality of review + estimation, but it found close parallels to most of the pieces.**

- **Reporting (PRISMA): close parallel.** GATHER is a checklist for health estimates that combine several sources, and STROBOD is one for DALY calculations. Neither says whether an estimate is right.
- **Certainty of the result (GRADE): close parallel in concept.** GRADE Guidelines 30 extends GRADE to modelled evidence. Its detailed methods were still being developed when it was published.
- **Judging the finished work (AMSTAR 2, ROBIS): several partial parallels,** mostly built for cost-effectiveness models or engineering risk analysis.
- **Assumptions: tools with no real counterpart in meta-analysis,** namely pedigree matrices and sensitivity auditing.
- **Detecting bias from the results themselves (funnel plot, p-curve): no parallel found for a single estimate.** Such tests need many estimates of the same quantity. The nearest substitutes are independent teams answering the same question, checks for conflict between sources, and comparison with what later happened.
- **Critique of the enterprise (Ioannidis): yes,** though spread across fields. Ioannidis has also written about epidemic models. For existential risk, the topic nearest to this project's, Beard, Rowe and Fox [2020](https://doi.org/10.1016/j.futures.2019.102469) rate the methods used to produce such estimates.

## 1. The closest parallels

"Reporting" means the tool checks whether the work is described; "correctness" means it tries to judge whether the work is sound. The last two columns are this report's reading, not claims made by the articles.

### Reporting the search and synthesis (PRISMA, [Page et al. 2021](https://doi.org/10.1136/bmj.n71))

| Tool | Field | What it checks | Reporting or correctness | Form | Evidence that it works | Would carry over | Would not |
|---|---|---|---|---|---|---|---|
| **GATHER** ([Stevens et al. 2016](https://doi.org/10.1371/journal.pmed.1002056)) | Global health estimates | Data sources, how they were chosen, methods, uncertainty, access to data and code | Reporting | 18-item checklist | Used to audit published estimates ([Cokljat et al. 2017](https://doi.org/10.1080/16549716.2017.1267958)); no test found that it makes estimates more accurate | Almost all of it; DALYs are in scope | It is not designed around assumptions that have no source, or inputs from expert surveys and forecasts |
| **STROBOD** ([Devleesschauwer et al. 2024](https://doi.org/10.1186/s12963-024-00347-9)) | Burden of disease | DALY choices: weights, life table, adjustments, uncertainty | Reporting | 28-item checklist | In 32 lung-cancer papers built on GBD data, 15 of 17 core items were deficiently reported ([Meng et al. 2026](https://doi.org/10.1111/jebm.70152)) | The DALY calculation | The search, and evidence that is not epidemiological |
| **CHEERS 2022** ([Husereau et al. 2022](https://doi.org/10.1186/s12916-021-02204-0)) | Health economics | Reporting of an economic evaluation, models included | Reporting | 28-item checklist | Not assessed here | Items on model structure, assumptions and uncertainty | Costs and comparison of interventions |
| **EPIFORGE** ([Pollett et al. 2021](https://doi.org/10.1371/journal.pmed.1003793)) | Epidemic forecasting | Reporting of forecasts and projections | Reporting | 19-item checklist | None found | Items on forecasts and their validation | Epidemic-specific items |
| **Climate-mitigation health guidance** ([Hess et al. 2020](https://doi.org/10.1289/ehp6745)) | Climate and health | Scenarios, exposure pathways, health outcomes | Reporting and good practice | Recommendations and checklist | None found | Its treatment of scenarios and counterfactuals | The exposure science |
| **SWiM** ([Campbell et al. 2020](https://doi.org/10.1136/bmj.l6890)) | Evidence synthesis | How studies were grouped and combined without meta-analysis | Reporting | 9-item checklist | None found | Explaining how unlike studies were grouped | The modelling step |

### Reporting the primary studies (CONSORT, [Hopewell et al. 2025](https://doi.org/10.1136/bmj-2024-081123))

CONSORT applies to trials, not to reviews of them. The matching need here is that **each input** is well reported. Each input type has its own guideline (EPIFORGE for forecasts, CHEERS for economic models), and no tool covering a mixed set was found. Expert elicitation is a weak spot: in 152 health modelling studies that used it, 112 gave too little detail to classify the method, and 47 of those gave none ([Cadham et al. 2021](https://doi.org/10.1177/0272989x211053794)).

### Judging a finished piece of work (AMSTAR 2 ([Shea et al. 2017](https://doi.org/10.1136/bmj.j4008)), ROBIS ([Whiting et al. 2016](https://doi.org/10.1016/j.jclinepi.2015.06.005)))

| Tool | Field | What it checks | Reporting or correctness | Form | Evidence that it works | Would carry over | Would not |
|---|---|---|---|---|---|---|---|
| **Adapted GATHER** ([Anyomih et al. 2026](https://doi.org/10.1093/bjs/znaf289)) | Global surgery | GATHER's items, each rated low, intermediate or high | Mostly reporting, used as quality | Rating by domain | Used once; not validated separately | The closest use found of a tool to *grade* modelled health estimates | Rates description more than soundness |
| **ISPOR questionnaire** ([Caro et al. 2014](https://doi.org/10.1016/j.jval.2014.01.003)) | Health economics | Relevance to the decision; credibility (validation, design, data, analysis, reporting, conflicts of interest) | Both | Questions; a weakness can be marked "fatal" | Not assessed here | The credibility questions, and the idea of a fatal flaw | Cost-effectiveness framing |
| **Philips checklist** ([Philips et al. 2004](https://doi.org/10.3310/hta8360); [Philips et al. 2006](https://doi.org/10.2165/00019053-200624040-00006)) | Health economics | Structure, data, consistency | Both | Checklist | Piloted: spotted general concerns, missed model-specific ones | Questions on how data for each input were found | It is not a substitute for critical appraisal, by its authors' own account |
| **ECOBIAS** ([Adarkwah et al. 2015](https://doi.org/10.1586/14737167.2015.1103185)) | Health economics | Biases in economic evaluations, including those specific to models | Correctness | 22-item checklist | Authors ask for further validation | A bias list that covers model structure and data | Biases particular to comparing treatments |
| **CHEQUE** ([Kim et al. 2023](https://doi.org/10.1016/j.jval.2023.04.004)) | Health economics | Methods and reporting, scored apart | Both, separated | Weighted score | Weights from a survey of practitioners | The separation of methods from reporting | The weights |
| **AdViSHE** ([Vemer et al. 2015](https://doi.org/10.1007/s40273-015-0327-2)) and **TECH-VER** ([Büyükkaramikli et al. 2019](https://doi.org/10.1007/s40273-019-00844-y)) | Health economics | Which validation was done; technical errors in the model | Correctness (validation, code) | Structured form; list of tests | Reporting of validation is still poor although tools exist ([Abraham et al. 2025](https://doi.org/10.1007/s40273-025-01491-2)) | Testing the code, face validity, cross-checks with other models | Very little |
| **Risk Analysis Quality Test** ([Waller et al. 2024](https://doi.org/10.1111/risa.14292); [Lathrop et al. 2024](https://doi.org/10.1080/13669877.2024.2431902)) | Risk analysis | Framing, assumptions, basis of knowledge, uncertainty, validation and more | Both | 76 yes/no questions in 15 groups | Found shortfalls in all 15 groups in two food-safety assessments; no evidence found that passing means being right | The broadest scope found: it covers the whole analysis, not one method | Long; some questions concern a client and stakeholders |
| **Maturity model** ([Rae et al. 2014](https://doi.org/10.1016/j.ress.2013.09.008)) | Engineering risk | Known flaws, ordered by level; a level is reached only if all flaws below it are absent | Correctness | Levels | Partly checked against real peer reviews; not extensively tested ([Goerlandt et al. 2017](https://doi.org/10.1016/j.ssci.2016.08.023)) | The idea of building the tool from flaws seen in practice | Engineering-specific flaws |
| **Tobacco-model framework** ([Huang et al. 2022](https://doi.org/10.1136/tobaccocontrol-2021-056825)) | Health policy models | Inputs, structure, assumptions, validation | Both | Domain-specific framework | None found | Precedent for building a tool for one domain | Tobacco content |
| **Tool for test-trace-protect models** ([Frank et al. 2021](https://doi.org/10.1016/j.puhe.2021.10.003)) | Epidemic models | Whether a non-modeller can trust the model | Correctness | Short list of questions | Authors could not validate it independently | Designed for readers who are not modellers | Epidemic content |
| **FIAT-Health** ([Gerrits et al. 2018](https://doi.org/10.1186/s12961-018-0279-z); [Gerrits et al. 2019](https://doi.org/10.1186/s12874-019-0797-6)) | Public health | One published health-economic figure | Both | Questionnaire | Revised after use by experts | Appraises a single *number*, which is rare | Built for cost figures |

### Bias in each input, and certainty in the whole (risk-of-bias tools, GRADE, [Guyatt et al. 2008](https://doi.org/10.1136/bmj.39489.470347.ad))

| Tool | Field | What it checks | Reporting or correctness | Form | Evidence that it works | Would carry over | Would not |
|---|---|---|---|---|---|---|---|
| **GRADE Guidelines 30** ([Brozek et al. 2021](https://doi.org/10.1016/j.jclinepi.2020.09.018)) | Guideline development | Certainty of each input, credibility of the model, and certainty of the output | Correctness | Structured judgement: high to very low | Applied to GBD musculoskeletal estimates, rated low ([Laguna et al. 2023](https://doi.org/10.3389/ijph.2023.1605763)); agreement with later truth not studied | The central rule: an output is no more certain than the least certain input it is sensitive to | Its publication-bias domain, which the authors say may not apply to one new model |
| **GRADE's expert evidence approach** ([Mustafa et al. 2021](https://doi.org/10.1016/j.jclinepi.2021.02.026)) | Guideline development | Evidence where none is published | Correctness | Survey of cases seen, not opinions | One case study | The distinction between what experts *observed* and what they *believe* | Future risks nobody has observed |
| **Burden of Proof** ([Zheng et al. 2022](https://doi.org/10.1038/s41591-022-01973-2)) | Global burden of disease | Strength of a risk-outcome link | Correctness | One to five stars, from the conservative end of the uncertainty | Applied to 180 pairs, of which 8 got five stars | Rating single inputs that rest on many studies | Anything without a set of comparable studies |
| **Evidence hierarchies for model inputs** ([Cooper et al. 2005](https://doi.org/10.1258/135581905774414187)) | Health economics | Source quality for each *type* of input | Correctness | Ranking | Showed that the search behind most inputs was rarely explicit | Different standards for different inputs | No place for forecasts |
| **NUSAP and pedigree matrices** ([van der Sluijs et al. 2005](https://doi.org/10.1111/j.1539-6924.2005.00604.x); [Kloprogge et al. 2011](https://doi.org/10.1016/j.envsoft.2009.06.009)) | Environmental assessment | How well founded each input or assumption is, and how far it depends on values | Correctness | Scores next to the number | Illustrated in case studies; scoring is subjective | Made for assumptions without data | Scores do not say how wrong a value may be |
| **Uncertainty typology for DALYs** ([Knol et al. 2009](https://doi.org/10.1186/1476-069x-8-21)) | Environmental burden of disease | Kinds of uncertainty beyond the statistical | Correctness | Typology | None found | Written for DALY estimates | Gives no rating |
| **TRUST** ([Grimm et al. 2019](https://doi.org/10.1007/s40273-019-00855-9)) | Health technology assessment | Where uncertainty sits and what it does to the decision | Both | Template | Not assessed here | Listing uncertainties systematically | Decision-specific parts |
| **Sensitivity auditing** ([Saltelli et al. 2013](https://doi.org/10.1504/ijfip.2013.058610); [Lo Piano et al. 2022](https://doi.org/10.1016/j.futures.2022.103041)) | Models used in policy | Hidden assumptions, framing, false precision, whether the right question was asked | Correctness, and use | Seven rules | Applied to case studies; no controlled test found | Whole-analysis questions no other tool asks | Not a score; depends on the auditor |
| **Classical model** ([Colson & Cooke 2018](https://doi.org/10.1093/reep/rex022)) and **IDEA** ([Hemming et al. 2017](https://doi.org/10.1111/2041-210x.12857)) | Expert elicitation | Whether experts are calibrated on questions with known answers | Correctness | Statistic; procedure | Strongest empirical basis here: only 87 of 320 experts gave statistically accurate assessments | Judging expert and forecaster inputs | Needs test questions, which published surveys seldom include |
| **Structural uncertainty** ([Jackson et al. 2011](https://doi.org/10.1177/0272989x11406986)) | Health economics | What the choice of model structure does to the result | Correctness | Statistical method | Illustrated on two decision models | Treating structural choices as uncertain | Weights need data or elicitation |

A wider review of 24 approaches to weighing evidence found that most met only one or two of three practical criteria, not all three ([Martin et al. 2018](https://doi.org/10.1289/ehp3067)).

### Detecting bias from the results themselves (funnel plot ([Egger et al. 1997](https://doi.org/10.1136/bmj.315.7109.629)), p-curve ([Simonsohn et al. 2014](https://doi.org/10.1037/a0033242)))

**No tool was found that detects bias from a single modelled estimate.** A funnel plot needs many studies of one effect, and a p-curve needs many significance tests; review + estimation yields neither. GRADE 30 says of a single new model that publication bias may not be relevant ([Brozek et al. 2021](https://doi.org/10.1016/j.jclinepi.2020.09.018)). Four kinds of substitute exist:

| Substitute | What it checks | Reporting or correctness | Form | Evidence | Would carry over | Would not |
|---|---|---|---|---|---|---|
| **Bias tests across a literature of model results** | Whether published estimates lean one way. Social cost of carbon: tests designed for regression results do not suit it, so confirmation and citation bias are tested instead ([Tol 2025](https://doi.org/10.1111/nyas.15340)); an author survey asks what the literature leaves out ([Moore et al. 2024](https://doi.org/10.1073/pnas.2410733121)). Cost-effectiveness: results cluster on the favourable side of thresholds, more so with industry funding ([Bell et al. 2006](https://doi.org/10.1136/bmj.38737.607558.80); [Xie & Zhou 2022](https://doi.org/10.1136/bmj-2021-069573)) | Correctness of a literature | Statistic, survey | Large samples: 1,823 estimates; 8,192 analyses | Checking the *inputs*, where many estimates of one quantity exist | The project's own result |
| **Conflict diagnostics** ([Presanis et al. 2013](https://doi.org/10.1214/13-sts426); [Ades 2003](https://doi.org/10.1002/sim.1566)) | Whether sources disagree with each other or with the model | Correctness | Statistic | Worked examples | Wherever a quantity can be reached by two routes | Chains with one source per link |
| **Independent teams, same question** | How far the answer depends on the analyst. 29 teams with the same data got odds ratios from 0.89 to 2.93, and peer-rated quality did not explain the spread ([Silberzahn et al. 2018](https://doi.org/10.1177/2515245917747646)). In engineering risk analysis, teams differed by two to three orders of magnitude ([Goerlandt et al. 2017](https://doi.org/10.1016/j.ssci.2016.08.023)). Two groups using the same simple model of the same pandemic risk came out more than seven orders of magnitude apart ([Beard et al. 2020](https://doi.org/10.1016/j.futures.2019.102469)). Guidelines exist for comparing models ([Boon et al. 2019](https://doi.org/10.1186/s12916-019-1403-9)) | Correctness | Procedure | The clearest evidence found that analyst choices matter | Directly | Agreement does not prove accuracy: teams may share a blind spot ([Lo Piano et al. 2022](https://doi.org/10.1016/j.futures.2022.103041); [Goerlandt et al. 2017](https://doi.org/10.1016/j.ssci.2016.08.023)) |
| **Comparison with outcomes** | Whether past estimates came true. Regulatory costs: 14 of 28 too high, 3 too low ([Harrington et al. 2000](https://doi.org/10.1002/%28sici%291520-6688%28200021%2919:2%3C297::aid-pam7%3E3.0.co;2-x)). Lives Saved Tool: matched in Ghana, too low in Mali ([Hazel et al. 2010](https://doi.org/10.1093/ije/dyq019)). COVID-19 scenarios: wrong scenarios must be told apart from wrong models ([Howerton et al. 2023](https://doi.org/10.1038/s41467-023-42680-x)). Physical constants: uncertainty was understated ([Henrion & Fischhoff 1986](https://doi.org/10.1119/1.14447)) | Correctness | Statistic | Direct | Components that have already happened, and later the forecasts themselves | Rare or unprecedented events |

A fifth check, **rebuilding the model from its report**, tests transparency rather than bias. Two of five health-economic models could be fully rebuilt ([Bermejo et al. 2017](https://doi.org/10.1007/s40273-017-0553-x)).

### Critique of the enterprise (Ioannidis ([IOANNIDIS 2016](https://doi.org/10.1111/1468-0009.12210)), Greenland ([Greenland 1994](https://doi.org/10.1093/oxfordjournals.aje.a117248)))

- **Modelling.** Of 1,338 epidemic modelling articles, 21.5% shared code, 24.8% shared data and 0.4% were registered ([Zavalis & Ioannidis 2022](https://doi.org/10.1371/journal.pone.0275380)). Forecasting of COVID-19 "failed" through poor data, wrong assumptions, groupthink and selective reporting, among other causes ([Ioannidis et al. 2022](https://doi.org/10.1016/j.ijforecast.2020.08.004)).
- **Sensitivity analysis.** 42% of the highly cited papers reviewed did not explore the space of inputs properly ([Saltelli et al. 2019](https://doi.org/10.1016/j.envsoft.2019.01.012)).
- **Global health estimates.** They can hide assumptions and gaps in the data ([Tichenor & Sridhar 2020](https://doi.org/10.12688/wellcomeopenres.15011.2)), and their relation to countries' own data is contested ([AbouZahr et al. 2017](https://doi.org/10.1080/16549716.2017.1290370); [Sankoh 2010](https://doi.org/10.1371/journal.pmed.1001005)).
- **Mass production.** Papers built on GBD data on one cancer are multiplying, with repeated topics and weak reporting ([Meng et al. 2026](https://doi.org/10.1111/jebm.70152)). This is the nearest match found to Ioannidis's complaint about meta-analyses.
- **Existential risk, the nearest topic to this project's.** Beard, Rowe and Fox [2020](https://doi.org/10.1016/j.futures.2019.102469) reviewed 67 published claims about how likely existential hazards are, and rated the ten kinds of method behind them (see the table below). It is the closest match found to a quality review of estimates like this project's, with three limits: it rates **methods**, not single estimates; the ratings are the authors' own, by their account "informal"; and it covers probability, not severity. Tonn and Stiefel [2013](https://doi.org/10.1111/risa.12039) had earlier compared seven methods for estimating extinction risk. Baum's reply finds that the methods rated most rigorous are the least accessible ([Baum 2020](https://doi.org/10.1016/j.futures.2020.102608)).

**The criteria of Beard, Rowe and Fox**, each rated from Very Low to High:

| Criterion | What they ask |
|---|---|
| Rigour | Does the method draw on a broad range of evidence and expertise, turn it into a judgement in a suitable way, and take in new information easily? |
| Uncertainty | Can it state its uncertainty, does it avoid ignoring or compounding sources of uncertainty, and does it help overcome bias? |
| Accessibility | How much time and expertise does it need, and what else stands in the way? |
| Utility | Is it credible to scientists and others, does it give useful numbers, and does it say how to manage the risk? |

Their ratings for the kinds of method closest to this project's:

| Method | Rigour | Uncertainty | Accessibility | Utility |
|---|---|---|---|---|
| Extrapolation and toy models (including chains of multiplied probabilities) | Low | Low | High | Low |
| One person's subjective opinion | Low/Medium | Very Low | High | Low |
| Surveys of experts, averaged | Medium | Low | Medium* | Low |
| Structured elicitation (e.g. Delphi) | High/Medium | Medium* | Low | Medium* |
| Adapting large established models | High | High | Very Low | High |

\* Rated with less confidence, or with disagreement among raters.

## 2. Who argues that such tools are desirable, and why

Statements in guidelines and commentaries are arguments, not evidence.

- **Users cannot judge estimates they cannot see into.** This is the case for GATHER ([Stevens et al. 2016](https://doi.org/10.1371/journal.pmed.1002056); [Stevens et al. 2016](https://doi.org/10.2471/blt.16.179259)), for health modelling of climate policy ([Hess et al. 2020](https://doi.org/10.1289/ehp6745)), and for good practice on model validation ([Eddy et al. 2012](https://doi.org/10.1177/0272989x12454579)).
- **Decisions should not rest on evidence of unknown certainty.** GRADE 30 ([Brozek et al. 2021](https://doi.org/10.1016/j.jclinepi.2020.09.018)) and Egger and colleagues ([Egger et al. 2018](https://doi.org/10.12688/f1000research.12367.2)) for guidelines; Laguna for GBD estimates ([Laguna 2024](https://doi.org/10.3389/ijph.2024.1606557)).
- **Statistical ranges miss most of the uncertainty.** Burden-of-disease estimates carry "uncertainties and assumptions which are not always made explicit" ([Knol et al. 2009](https://doi.org/10.1186/1476-069x-8-21)). National risk assessments do not justify basic assumptions, and changing them reorders the risks ([Boyd & Wilson 2023](https://doi.org/10.1111/risa.14123)).
- **Models can lend false authority.** The manifesto by Saltelli and colleagues asks modellers to be open about assumptions, limits, framing, consequences and ignorance ([Saltelli et al. 2020](https://doi.org/10.1038/d41586-020-01812-9)). In 50 studies of irrigation models, 70% of 102 assumptions were made for convenience, not from data ([Linga et al. 2025](https://doi.org/10.1029/2025wr040674)).
- **A field that uses a method should test it.** "There is insufficient evidence that QRA in general is fit for purpose" (QRA: quantitative risk assessment) ([Rae et al. 2014](https://doi.org/10.1016/j.ress.2013.09.008)).
- **Weak estimates keep circulating.** In existential-risk research, claims from poorly applied methods are still cited although sounder ones exist; "the mere fact that a certain probability assessment has been produced does not mean it is worthy of reproduction" ([Beard et al. 2020](https://doi.org/10.1016/j.futures.2019.102469)).
- **Money and expectations bend results** ([Bell et al. 2006](https://doi.org/10.1136/bmj.38737.607558.80); [Xie & Zhou 2022](https://doi.org/10.1136/bmj-2021-069573)), and few published models can be reproduced: 2.7% of 150 cancer-drug models from their code, 16.7% from their description ([Johansson et al. 2026](https://doi.org/10.1200/op-26-00690)).

## 3. Who argues that it is difficult, and why

1. **Models differ too much for one checklist.** "No single 'one-size-fits-all' approach is appropriate" ([Egger et al. 2018](https://doi.org/10.12688/f1000research.12367.2)). The Philips checklist was "too general to pick up on the specific nuances of each model" ([Philips et al. 2004](https://doi.org/10.3310/hta8360)). Huang and colleagues built a tool for one field because a generic one "appears challenging" ([Huang et al. 2022](https://doi.org/10.1136/tobaccocontrol-2021-056825)). For infectious-disease models there is still a "lack of widely-used guidelines" ([Chaturvedi et al. 2025](https://doi.org/10.1186/s12879-025-12211-8)).
2. **The truth is rarely observed, so tools are hard to validate.** When a predicted event is very rare, its absence says almost nothing about the prediction. Benchmarks can refute accuracy but not confirm it ([Rae et al. 2014](https://doi.org/10.1016/j.ress.2013.09.008); [Goerlandt et al. 2017](https://doi.org/10.1016/j.ssci.2016.08.023)).
3. **Good reporting is not correctness.** STROBOD is "not intended to serve as a tool to assess the quality of BOD studies or estimates" ([Devleesschauwer et al. 2024](https://doi.org/10.1186/s12963-024-00347-9)). GATHER may improve quality only "incidentally" ([Stevens et al. 2016](https://doi.org/10.1371/journal.pmed.1002056)).
4. **Scores mislead.** Quality scores add the rater's own bias and hide which weakness matters ([Greenland 1994](https://doi.org/10.1093/oxfordjournals.aje.a117248)). AMSTAR 2 declines to give a total ([Shea et al. 2017](https://doi.org/10.1136/bmj.j4008)).
5. **Reviewing every input systematically is not feasible.** Criteria cannot be fixed in advance for every parameter, so what remains is to be open about choices ([Kaltenthaler et al. 2013](https://doi.org/10.1016/j.jval.2013.04.009)). This leaves room for selection.
6. **Combining unlike evidence invites cherry-picking.** Triangulation multiplies the analyses one could report, so its proponents recommend registering protocols ([Gutierrez et al. 2025](https://doi.org/10.1007/s10654-024-01194-6)). Yet registration may not suit exploratory models ([Zavalis & Ioannidis 2022](https://doi.org/10.1371/journal.pone.0275380)).
7. **Expert reviewers may not see the problem.** Peer ratings did not explain the spread between teams ([Silberzahn et al. 2018](https://doi.org/10.1177/2515245917747646)). Egger and colleagues add that modellers should not be the only judges ([Egger et al. 2018](https://doi.org/10.12688/f1000research.12367.2)).
8. **Tools exist and are not used.** Reporting of validation has hardly changed in two decades ([Abraham et al. 2025](https://doi.org/10.1007/s40273-025-01491-2)).
9. **Quality costs effort.** In existential-risk work, the methods rated most rigorous are the hardest to use ([Beard et al. 2020](https://doi.org/10.1016/j.futures.2019.102469); [Baum 2020](https://doi.org/10.1016/j.futures.2020.102608)).
10. **Showing one's reasoning has a price.** Beard and colleagues say that researchers skip simple steps, such as stating uncertainty and setting out their reasoning, mainly to protect their reputation: both make a judgement look weaker ([Beard et al. 2020](https://doi.org/10.1016/j.futures.2019.102469)).
11. **Influence is hard to trace.** Certainty depends on which inputs drive the output ([Brozek et al. 2021](https://doi.org/10.1016/j.jclinepi.2020.09.018)), which readers of large systems such as the GBD can seldom see ([Laguna 2024](https://doi.org/10.3389/ijph.2024.1606557)).

## 4. Gaps

For each of these, this search found no tool:

- **Bias in one estimate, from its own numbers.** No equivalent of a funnel plot or p-curve.
- **The whole chain in one instrument,** from search to extraction, assumptions, model and range. GATHER, GRADE 30 and the appraisal checklists each cover part.
- **Mixed inputs on one scale.** No tool rates trials, forecasts, expert surveys and bare assumptions together. GRADE 30 comes closest.
- **Selection of sources for inputs.** The problem is described ([Cooper et al. 2005](https://doi.org/10.1258/135581905774414187); [Kaltenthaler et al. 2013](https://doi.org/10.1016/j.jval.2013.04.009)), but no test for it was found.
- **Extraction errors in single claims,** as distinct from errors in study data for meta-analysis.
- **Evidence that any of these tools makes estimates more accurate.** Calibration of experts is the partial exception.
- **Tools for estimates of AI's impact,** or for sets of estimates meant to be compared across risks.

## Reviews done by AI

A short note only; the maintainer considers this a separate effort.

**Failure modes documented in journals**
- **Omission more than invention.** Across 27 studies of data extraction by language models, 60-74% of errors were omissions and 0.08-6% hallucinations; numbers were extracted with 47-88% accuracy ([Shankar et al. 2026](https://doi.org/10.1016/j.jbi.2026.105086)).
- **Invented references** when a chatbot is asked for literature from memory: 28.6% to 91.4%, depending on the model ([Chelli et al. 2024](https://doi.org/10.2196/53164)). These were models of 2023.
- **Low overlap and no repeatability** of an AI research assistant's search ([Mazzali et al. 2026](https://doi.org/10.1186/s12874-026-02892-3)).
- **Conclusions that can be steered.** In 4,946 runs on fixed data, conclusions reversed between runs that passed an audit, and shifted with the persona or model used ([Bertran et al. 2026](https://doi.org/10.1073/pnas.2606495123)).
- Organisations for evidence synthesis hold that humans stay responsible and that AI use must be reported ([Flemyng et al. 2025](https://doi.org/10.1186/s13750-025-00374-5)).

**Do the parallels above assume a human reviewer?** None of the tools in section 1 was found to address AI reviewers. Most can be applied whoever did the work, because they examine the product: GATHER, STROBOD, GRADE 30, model tests, conflict diagnostics, comparison with outcomes. Others rest on assumptions about people: conflict-of-interest items look for human interests, expert calibration for human experts, and independent teams for analysts who differ.

**Open questions for a separate effort**
- Do agents built on the same model make the same mistakes? If so, a second agent is not an independent check. No journal article on this was found.
- What counts as a conflict of interest when the reviewer is a model made by a company the evidence concerns?
- How should prompts, model versions and runs be reported?
- How large a sample of claims must a person check?

## Limitations of this search

- **Depth.** 88 articles are in the catalogue. For 59, the full text was opened and the relevant sections read, not every page; for 29, only the abstract was. In the tables, "not assessed here" and "none found" describe this search, not the tool.
- **Copies.** Twenty-one full texts were reprints or repository, author's or preprint copies, which can differ from the published version (`version_read` in the catalogue). For Tol [2025](https://doi.org/10.1111/nyas.15340), the abstract is the published one and the text an earlier preprint.
- **Coverage.** Free databases only (Europe PMC, OpenAlex, Crossref), in English. Several searches and citation lists failed because of rate limits. Health is covered better than engineering, climate or forecasting. The journals named in the brief were reached through topic searches, not all searched one by one.
- **Stopping rule: met only in a loose sense.** Rounds 12 and 13 found no new kind of tool and no new argument, but did find two more articles of kinds already listed. Rounds 9 and 11 had still found something new.
- **One reader.** A single AI agent searched, chose, read and summarised. No second reader checked it.
- **Peer review varies.** *Gates Open Research*, *F1000Research* and *Wellcome Open Research* review after publication.

## Not accessed

Worth fetching, most useful first:

1. Beard, Rowe and Fox 2020, *Futures*, "Existential risk assessment: A reply to Baum", doi:10.1016/j.futures.2020.102606; and the online appendix of their main article, which lists the 67 claims.
2. Havranek and colleagues 2015, *Energy Economics*, on selective reporting of the social cost of carbon, doi:10.1016/j.eneco.2015.08.009.
3. The TRACE documentation standard for ecological models, *Ecological Modelling* 2014, doi:10.1016/j.ecolmodel.2014.01.018.
4. Sheldon 1996, *Health Economics*, on problems of modelling in economic evaluation, doi:10.1002/(sici)1099-1050(199601)5:1<1::aid-hec183>3.0.co;2-k.
5. Also without text or abstract: doi:10.1016/j.envsci.2011.01.003, doi:10.1016/j.envsci.2011.11.012, doi:10.1016/j.futures.2019.06.008, doi:10.1016/j.ssci.2019.104596.

## Named but not used

- **The Risk Analysis Quality Test itself**, published by the Society for Risk Analysis (sra.org); known here through two journal articles that apply it.
- **The RAISE recommendations** on responsible use of AI in evidence synthesis, named in the position statement ([Flemyng et al. 2025](https://doi.org/10.1186/s13750-025-00374-5)).
- **The WHO workshop report** on modelling in guidelines, named by Egger and colleagues ([Egger et al. 2018](https://doi.org/10.12688/f1000research.12367.2)).
- **The European Commission's guidance** that includes sensitivity auditing, named by Lo Piano and colleagues ([Lo Piano et al. 2022](https://doi.org/10.1016/j.futures.2022.103041)).
