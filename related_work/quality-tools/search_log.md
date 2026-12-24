# Search log: quality tools for "literature review + estimation"

All searches on 2026-12-24, by Claude (Opus 5.6), for `docs/reference/quality-tools-review.md`, through the public interfaces of Europe PMC, OpenAlex and Crossref.

**How to read the tables**
- *Matches*: what the database reported. OpenAlex and Crossref rank loosely, so millions of matches mean little.
- *Screened*: records retrieved for screening by title, top-ranked first; at most 15 per query (10 for Crossref). In several rounds only the first 9 or 10 of each list were displayed and looked at, so this column is an upper limit.
- *In catalogue*: how many of those records are in `catalog.yaml`. One article can count under several queries. Some catalogue articles came from citation-following or direct look-up by DOI instead.

Relevant titles were then opened (full text where free, else abstract). Articles opened but not catalogued repeated a point already covered, applied a listed tool to one topic, or were off topic.

## Round 1

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Europe PMC | `TITLE:(GATHER AND "health estimates" AND reporting)` | 7 | 7 | 2 |
| Europe PMC | `TITLE:"modelled evidence" OR TITLE:"evidence from models" OR TITLE:"certainty in models"` | 1 | 1 | 0 |
| Europe PMC | `GRADE AND "modelled evidence" AND TITLE:(certainty OR models OR modelling)` | 5 | 5 | 1 |
| Europe PMC | `TITLE:(quality AND assessment AND ("decision models" OR "mathematical models" OR "modelling studies" OR "modeling studies"))` | 0 | 0 | 0 |
| Europe PMC | `TITLE:(CHEERS AND 2022)` | 23 | 15 | 1 |
| Europe PMC | `TITLE:("systematic reviews" AND "modelling studies")` | 2 | 2 | 0 |
| OpenAlex | `quality assessment of burden of disease studies checklist` | 161590 | 15 | 2 |
| OpenAlex | `sensitivity auditing mathematical models policy` | 29564 | 15 | 2 |
| OpenAlex | `NUSAP pedigree matrix uncertainty assessment assumptions` | 78 | 15 | 2 |
| OpenAlex | `reporting guideline expert elicitation health` | 44376 | 15 | 1 |
| OpenAlex | `quality criteria global health estimates critique transparency` | 16196 | 15 | 1 |
| OpenAlex | `mass production of redundant misleading conflicted systematic reviews meta-analyses` | 1388 | 15 | 1 |
| OpenAlex | `meta-analysis observational studies critique limits` | 47955 | 15 | 0 |
| OpenAlex | `forecasting failed COVID-19 epidemic` | 16261 | 15 | 1 |
| OpenAlex | `evidence synthesis heterogeneous evidence risk of bias modelling estimate weight of evidence framework` | 43785 | 15 | 0 |
| OpenAlex | `publication bias in modelling studies funnel plot model estimates` | 107240 | 15 | 0 |

## Round 2

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| OpenAlex | `GRADE concept approach assess certainty of modeled evidence` | 40502 | 15 | 1 |
| OpenAlex | `questionnaire to assess relevance and credibility of modeling studies ISPOR` | 687 | 15 | 3 |
| OpenAlex | `good practice guidelines decision-analytic modelling health technology assessment review quality assessment` | 165879 | 15 | 3 |
| OpenAlex | `model transparency and validation ISPOR-SMDM modeling good research practices` | 995 | 15 | 2 |
| OpenAlex | `pedigree uncertainty science for policy NUSAP van der Sluijs combining quantitative qualitative measures` | 117 | 15 | 0 |
| OpenAlex | `five ways to ensure that models serve society manifesto` | 16601 | 15 | 1 |
| OpenAlex | `comparing global health estimates IHME WHO divergent estimates critique` | 31 | 15 | 1 |
| OpenAlex | `structured expert judgement validation calibration classical model Cooke` | 261 | 15 | 2 |
| OpenAlex | `reporting quality of expert elicitation studies systematic review` | 191872 | 15 | 2 |
| OpenAlex | `expert elicitation cost-effectiveness models review reporting transparency` | 21724 | 15 | 1 |
| OpenAlex | `many analysts one data set analytic choices variation results` | 59396 | 15 | 2 |
| OpenAlex | `many modellers same question model comparison variability structural uncertainty health` | 67938 | 15 | 0 |
| OpenAlex | `garden of forking paths researcher degrees of freedom simulation modelling` | 285 | 15 | 0 |
| OpenAlex | `multiverse analysis mathematical model specification curve modelling` | 449 | 15 | 0 |
| OpenAlex | `preregistration of modelling studies computational models` | 6859 | 15 | 0 |
| OpenAlex | `systematic reviews of mathematical modelling studies quality appraisal guidance` | 21914 | 15 | 0 |
| OpenAlex | `triangulation in aetiological epidemiology` | 1859 | 15 | 1 |
| OpenAlex | `integrating multiple lines of evidence weight of evidence review of frameworks` | 240722 | 15 | 1 |
| OpenAlex | `accuracy of long-range forecasts evaluation calibration forecasting past predictions` | 45226 | 15 | 0 |
| OpenAlex | `overprecision historical estimates physical constants uncertainty underestimated` | 11 | 11 | 0 |
| OpenAlex | `SWiM synthesis without meta-analysis reporting guideline` | 7592 | 15 | 1 |
| OpenAlex | `retrospective evaluation accuracy cost-effectiveness model predictions compared with outcomes` | 61879 | 15 | 1 |
| OpenAlex | `quantitative risk assessment quality peer review critique of probabilistic risk assessment validity` | 2457 | 15 | 2 |
| OpenAlex | `back-of-the-envelope Fermi estimation accuracy decomposition judgment` | 7 | 7 | 0 |
| OpenAlex | `sponsorship bias cost-effectiveness analyses publication bias ratios threshold` | 1843 | 15 | 2 |
| OpenAlex | `social cost of carbon publication selection bias estimates` | 40552 | 15 | 1 |
| OpenAlex | `value of statistical life publication bias meta-analysis` | 526945 | 15 | 0 |
| OpenAlex | `meta-research modelling studies reproducibility of simulation models` | 145471 | 15 | 0 |
| OpenAlex | `critical appraisal global burden of disease estimates secondary analyses paper mill low quality` | 1361 | 15 | 0 |
| OpenAlex | `comparative risk assessment burden of disease causal criteria evidence star rating burden of proof risk function` | 163 | 15 | 1 |

## Round 3

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| OpenAlex | `quality of AI-assisted systematic reviews large language models screening data extraction errors` | 32054 | 15 | 0 |
| OpenAlex | `large language models fabricated references systematic review literature search accuracy` | 10391 | 15 | 1 |
| OpenAlex | `responsible AI use in evidence synthesis RAISE guidance position statement` | 18333 | 15 | 1 |
| OpenAlex | `LLM data extraction accuracy systematic review hallucination evaluation` | 11594 | 15 | 1 |
| OpenAlex | `deep research agents literature review quality evaluation scientific` | 299225 | 15 | 0 |
| OpenAlex | `correlated errors across large language models monoculture` | 3485 | 15 | 0 |
| OpenAlex | `parameter evidence search for decision models systematic searching information retrieval model parameters` | 17780 | 15 | 0 |
| OpenAlex | `identifying and reviewing evidence to inform conceptualisation and population of cost-effectiveness models` | 30797 | 15 | 1 |
| OpenAlex | `hierarchy of evidence sources economic decision models quality of model inputs` | 142873 | 15 | 1 |
| OpenAlex | `assumptions reporting models systematic review unjustified assumptions health modelling` | 8300 | 15 | 0 |
| OpenAlex | `transparency reporting assumptions COVID-19 modelling studies quality assessment` | 59327 | 15 | 0 |
| OpenAlex | `why GRADE is difficult for modelling studies certainty mathematical models WHO guidelines` | 2895 | 15 | 1 |
| OpenAlex | `limits of global health estimates politics of numbers modelled estimates low data` | 83222 | 15 | 1 |
| OpenAlex | `pseudo-precision quantification policy critique uncertainty false precision models` | 321 | 15 | 0 |
| OpenAlex | `risk of bias assessment prevalence studies burden estimates population health metrics` | 77670 | 15 | 1 |
| OpenAlex | `uncertainty intervals global burden of disease coverage validation out-of-sample` | 16418 | 15 | 0 |
| OpenAlex | `existential risk quantification methods critique probability estimates` | 639 | 15 | 1 |
| OpenAlex | `expert forecasts existential risk accuracy evaluation long-run` | 780 | 15 | 0 |
| OpenAlex | `methodological quality impact evaluation cost-benefit analysis checklist quality scoring` | 74073 | 15 | 1 |
| OpenAlex | `regulatory impact analysis scorecard quality ex ante ex post estimates comparison` | 351 | 15 | 0 |
| OpenAlex | `quality of evidence synthesis complex interventions mixed evidence CERQual mixed methods appraisal` | 1152 | 15 | 0 |
| OpenAlex | `umbrella review quality evidence integration tool causal evidence environment health navigation guide` | 943 | 15 | 0 |
| OpenAlex | `integrated assessment models evaluation critique validity` | 86452 | 15 | 0 |
| OpenAlex | `credibility assessment computational models in silico credibility standards` | 3098 | 15 | 0 |

## Round 4

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| OpenAlex | `Developing WHO guidelines formally include evidence from mathematical modelling studies` | 101972 | 15 | 2 |
| OpenAlex | `guidelines for multi-model comparisons infectious disease interventions` | 80502 | 15 | 1 |
| OpenAlex | `assessing uncertainty in physical constants Henrion Fischhoff` | 89 | 15 | 0 |
| OpenAlex | `publication bias social cost of carbon selective reporting` | 14779 | 15 | 2 |
| OpenAlex | `global health estimates stronger collaboration needed with low- and middle-income countries` | 95725 | 15 | 1 |
| OpenAlex | `Global Burden of Disease critique black box transparency replicability` | 621 | 15 | 1 |
| OpenAlex | `epidemiological modelling lack of transparency code sharing reproducibility infectious disease models` | 1929 | 15 | 3 |
| OpenAlex | `EPIFORGE epidemic forecasting reporting guidelines` | 70 | 15 | 2 |
| OpenAlex | `modelling studies quality rating tool transmission models systematic review appraisal criteria` | 8287 | 15 | 1 |
| OpenAlex | `AMSTAR 2 critical appraisal tool systematic reviews` | 11414 | 15 | 1 |
| OpenAlex | `ROBIS tool assess risk of bias in systematic reviews` | 3222 | 15 | 1 |
| OpenAlex | `p-curve key to the file drawer` | 2287 | 15 | 1 |
| OpenAlex | `quality of evidence behind parameters in burden of disease or economic model traffic light rating confidence inputs` | 191 | 15 | 0 |
| OpenAlex | `methodological choices burden of disease studies impact on DALY estimates variation comparability` | 6886 | 15 | 0 |
| OpenAlex | `independent replication of cost-effectiveness models same brief different results modelling teams` | 39208 | 15 | 0 |
| OpenAlex | `COVID-19 model comparison reasons for differences between modelled estimates` | 258143 | 15 | 0 |
| OpenAlex | `accuracy COVID-19 modelling scenarios projections retrospective evaluation` | 4742 | 15 | 1 |
| OpenAlex | `excess mortality estimates differ WHO IHME Economist methodological comparison critique` | 7 | 7 | 0 |
| OpenAlex | `combining expert judgement and data bias adjustment meta-analysis elicitation of bias Turner` | 741 | 15 | 0 |
| OpenAlex | `evidence synthesis for decision modelling multi-parameter evidence synthesis consistency conflict detection` | 29395 | 15 | 1 |
| OpenAlex | `conflict between evidence sources Bayesian evidence synthesis node-splitting` | 2537 | 15 | 1 |
| OpenAlex | `numbers without evidence zombie estimates unverified global statistics` | 20 | 15 | 0 |
| OpenAlex | `quality of quantitative estimates war deaths Iraq criticism systematic appraisal` | 108 | 15 | 0 |
| OpenAlex | `estimating human effects of AI risk quantification methodology critique` | 8340 | 15 | 0 |
| OpenAlex | `extrapolated evidence effective altruism cost-effectiveness estimates critique uncertainty optimizer's curse` | 6 | 6 | 0 |
| OpenAlex | `optimizer's curse decision analysis skepticism postdecision surprise` | 91 | 15 | 0 |
| OpenAlex | `adversarial collaboration expert disagreement forecasts` | 1320 | 15 | 0 |
| OpenAlex | `pre-specified analysis plan decision models modelling plan protocol HTA bias` | 2381 | 15 | 0 |
| OpenAlex | `bias in decision analytic modelling BIAS checklist model-specific bias` | 95381 | 15 | 1 |
| OpenAlex | `quality appraisal rapid evidence synthesis risk assessment climate multiple lines uncertainty confidence IPCC language critique` | 35 | 15 | 0 |

## Round 5

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Europe PMC | `TITLE:("burden of disease" AND (quality OR checklist OR reporting OR appraisal) AND (tool OR guideline OR checklist OR statement))` | 4 | 4 | 1 |
| Europe PMC | `TITLE:("modelling studies" OR "modeling studies" OR "simulation models") AND TITLE:(quality OR appraisal OR checklist OR credibility OR "risk of bias")` | 18 | 15 | 1 |
| Europe PMC | `TITLE:(assumptions) AND TITLE:(models OR modelling) AND TITLE:(quality OR reporting OR transparency OR hidden)` | 3 | 3 | 0 |
| Europe PMC | `TITLE:("expert elicitation" OR "expert judgement" OR "expert judgment") AND TITLE:(reporting OR guideline OR quality OR validation)` | 12 | 12 | 0 |
| Europe PMC | `TITLE:(triangulation) AND TITLE:(framework OR tool OR quantitative OR guidance)` | 36 | 15 | 0 |
| Europe PMC | `TITLE:("large language models" OR "generative AI") AND TITLE:("evidence synthesis" OR "systematic reviews") AND TITLE:(errors OR reproducibility OR reliability OR bias)` | 4 | 4 | 0 |
| Europe PMC | `JOURNAL:"Res Synth Methods" AND ("decision model" OR "modelling studies" OR "expert elicitation")` | 12 | 12 | 0 |
| Europe PMC | `JOURNAL:"Risk Anal" AND TITLE:(quality OR credibility OR validation) AND TITLE:("risk assessment" OR "risk analysis" OR "risk assessments")` | 9 | 9 | 1 |
| Europe PMC | `JOURNAL:"Med Decis Making" AND TITLE:(credibility OR validation OR quality OR bias) AND TITLE:(model OR models OR modeling)` | 31 | 15 | 0 |
| Europe PMC | `(JOURNAL:"PLoS Biol" OR JOURNAL:"R Soc Open Sci" OR JOURNAL:"Res Integr Peer Rev") AND TITLE:(modelling OR models OR forecasts) AND TITLE:(reproducibility OR transparency OR credibility OR quality)` | 2 | 2 | 0 |
| Europe PMC | `JOURNAL:"J Clin Epidemiol" AND TITLE:(modelling OR modeling OR modelled OR modeled)` | 75 | 15 | 1 |
| Europe PMC | `TITLE:("systematic reviews of" AND ("cost-effectiveness models" OR "economic models" OR "decision models"))` | 2 | 2 | 0 |

## Round 6

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Crossref | `Risk Analysis Quality Test Society for Risk Analysis` | 11329532 | 10 | 2 |
| Crossref | `strength of knowledge assessment risk analysis assumptions quality` | 9036685 | 10 | 0 |
| Crossref | `validity of quantitative risk assessment is it possible to validate` | 3067713 | 10 | 0 |
| Crossref | `quality assurance model-based policy analysis checklist knowledge quality` | failed (rate limit) | 0 | 0 |
| Crossref | `credibility of quantified existential risk estimates evaluation methodological` | 3142545 | 10 | 0 |
| Crossref | `forecast aggregation base rates tournament long-term forecasting evaluation credibility problems` | 518256 | 10 | 0 |
| Crossref | `reporting guideline for expert elicitation studies in health` | 6623700 | 10 | 0 |
| Crossref | `audit of cost-effectiveness models errors found replication` | 1706852 | 10 | 0 |
| Crossref | `replicating published health economic models success rate` | failed (rate limit) | 0 | 0 |
| Crossref | `quality appraisal modelling studies infectious disease systematic review novel tool` | 1238840 | 10 | 0 |
| Crossref | `meta-analysis of model-based estimates publication bias modelling` | 11444649 | 10 | 0 |
| Crossref | `garbage in garbage out burden of disease estimates criticism input data` | 3946277 | 10 | 0 |
| Crossref | `estimates versus data global health critique modelled estimates replace measurement` | 302184 | 10 | 0 |
| Crossref | `evidence synthesis non-comparable estimates harmonization structured review of estimates PRISMA extension` | 285272 | 10 | 0 |
| Crossref | `health impact assessment quality review package quantitative health impact assessment` | failed (rate limit) | 0 | 0 |
| Crossref | `quantitative health impact assessment guidance modelling uncertainty critical appraisal` | 7225465 | 10 | 0 |
| Europe PMC | `TITLE:("health impact assessment") AND TITLE:(quality OR guidance OR transparency OR critical) AND TITLE:(quantitative OR modelling OR estimation)` | 0 | 0 | 0 |
| Europe PMC | `TITLE:("replication" OR "replicating" OR "reproducibility") AND TITLE:("economic models" OR "decision models" OR "cost-effectiveness" OR "economic evaluation")` | 11 | 11 | 2 |
| Europe PMC | `TITLE:("estimates" AND ("critique" OR "criticism" OR "caution" OR "scepticism" OR "skepticism")) AND ("global burden" OR modelled)` | 1 | 1 | 0 |
| Europe PMC | `TITLE:("model comparison" OR "cross-validation" OR "cross-model") AND TITLE:(health OR epidemic OR vaccine OR economic) AND TITLE:(challenge OR differences OR variation)` | 0 | 0 | 0 |

## Round 7

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Europe PMC | `(ABSTRACT:"existential risk" OR ABSTRACT:"global catastrophic risk") AND ABSTRACT:(estimates OR probability OR quantification) AND ABSTRACT:(critique OR limitations OR methodological OR credibility OR quality)` | 0 | 0 | 0 |
| Europe PMC | `TITLE:("model-based estimates" OR "modelled estimates" OR "modeled estimates") AND TITLE:(quality OR certainty OR reliability OR validity OR comparison)` | 11 | 11 | 1 |
| Europe PMC | `ABSTRACT:"sensitivity auditing"` | 2 | 2 | 0 |
| Europe PMC | `ABSTRACT:NUSAP` | 32 | 15 | 0 |
| Europe PMC | `ABSTRACT:"evidence synthesis" AND ABSTRACT:"mathematical modelling" AND ABSTRACT:(appraisal OR credibility OR "quality assessment") AND TITLE:(framework OR tool OR checklist OR guidance)` | 0 | 0 | 0 |
| Europe PMC | `ABSTRACT:"multi-parameter evidence synthesis" AND ABSTRACT:(conflict OR bias OR inconsistency)` | 2 | 2 | 1 |
| Europe PMC | `TITLE:("many-analyst" OR "many analysts" OR "many modelers" OR "many modellers" OR "multi-model")  AND TITLE:(comparison OR variability OR reproducibility)` | 34 | 15 | 0 |
| Europe PMC | `ABSTRACT:"burden of disease" AND ABSTRACT:(prediction OR projections OR forecasts) AND TITLE:(accuracy OR validation OR evaluating) AND TITLE:(forecasts OR projections)` | 0 | 0 | 0 |
| Europe PMC | `TITLE:(Fermi OR "back-of-the-envelope" OR guesstimate) AND TITLE:(estimation OR estimates OR problem OR health)` | 37 | 15 | 0 |
| Europe PMC | `ABSTRACT:("language model" OR "language models") AND ABSTRACT:("correlated errors" OR "homogeneity" OR "same errors") AND ABSTRACT:(review OR synthesis OR research)` | 6 | 6 | 0 |
| Europe PMC | `TITLE:("deep research") AND ABSTRACT:(review OR synthesis OR citations OR accuracy)` | 5 | 5 | 0 |
| Europe PMC | `ABSTRACT:("AI agents" OR "autonomous agents" OR agentic) AND TITLE:("systematic review" OR "evidence synthesis" OR "meta-analysis")` | 44 | 15 | 0 |
| Europe PMC | `TITLE:("evidence synthesis" AND (assumptions OR estimates OR quantification) AND (transparency OR quality OR framework))` | 2 | 2 | 0 |
| Europe PMC | `TITLE:("speculative" OR "speculation" OR "uncertain evidence") AND TITLE:(estimates OR modelling OR quantification OR risk)` | 4 | 4 | 0 |

## Round 8

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Europe PMC | `TITLE:("systematic review" AND (GATHER OR "GRADE guidelines 30" OR "modelled estimates")) AND ABSTRACT:(quality OR certainty)` | 1 | 1 | 1 |
| Europe PMC | `ABSTRACT:("credibility of models" OR "model credibility" OR "credibility of the model") AND TITLE:(review OR guidance OR framework OR tool)` | 21 | 15 | 0 |
| Europe PMC | `TITLE:(assumptions) AND ABSTRACT:("assumption hunting" OR "pragmatic assumptions" OR "pedigree")` | 5 | 5 | 0 |
| Europe PMC | `ABSTRACT:("publication bias") AND ABSTRACT:("cost-effectiveness ratios" OR "modelling studies" OR "model estimates") AND TITLE:(bias)` | 1 | 1 | 0 |
| Europe PMC | `ABSTRACT:("benchmark exercise" OR "independent teams" OR "independent modelling groups") AND ABSTRACT:(estimates) AND ABSTRACT:("orders of magnitude" OR differed OR variation) AND ABSTRACT:(risk OR model)` | 0 | 0 | 0 |
| Europe PMC | `TITLE:("vibration of effects" OR "multiverse") AND TITLE:(model OR models OR burden OR modelling)` | 12 | 12 | 0 |
| Europe PMC | `TITLE:("structured expert judgment" OR "structured expert judgement" OR "structured expert elicitation") AND TITLE:(burden OR guidance OR best OR reporting)` | 2 | 2 | 0 |
| Europe PMC | `TITLE:("uncertainty") AND TITLE:("burden of disease") AND TITLE:(assessment OR methods OR framework OR analysis)` | 2 | 2 | 0 |
| Crossref | `reporting quality checklist risk assessment studies systematic review transparency` | 12416079 | 10 | 0 |
| Crossref | `meta-research quality of modelling studies risk of bias tool development simulation decision` | 1357605 | 10 | 0 |

## Round 9

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Crossref | `Beard Rowe Fox analysis and evaluation of methods currently used to quantify the likelihood of existential hazards` | 274176 | 10 | 1 |
| Crossref | `Baum Quantifying the probability of existential catastrophe: a reply to Beard et al.` | 3303376 | 10 | 1 |
| Crossref | `Existential risk assessment: a reply to Baum` | 2743705 | 10 | 1 |
| Crossref | `probing the improbable methodological challenges for risks with low probabilities and high stakes` | failed (rate limit) | 0 | 0 |
| Crossref | `quantifying AI catastrophic risk estimation methodology review probabilities` | 8146585 | 10 | 0 |
| Crossref | `uncertain human consequences global catastrophic risk evidence quality review nuclear winter asteroid` | 582280 | 10 | 0 |
| Crossref | `Uncertainty analysis and the use of expert elicitation existential risk forecasting` | 7854109 | 10 | 1 |
| Crossref | `accumulating evidence using crowdsourcing and machine learning living bibliography existential risk` | 565039 | 10 | 0 |

## Round 10

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Europe PMC | `TITLE:("existential risk" OR "existential risks" OR "catastrophic risk" OR "catastrophic risks") AND ABSTRACT:(quantif* OR probability OR estimates OR methods)` | 14 | 14 | 2 |
| Europe PMC | `JOURNAL:"Risk Anal" AND ABSTRACT:("existential" OR "global catastrophic")` | 13 | 13 | 2 |
| Europe PMC | `TITLE:("low probability" OR "low-probability") AND ABSTRACT:(argument OR model) AND ABSTRACT:(flawed OR methodological)` | 0 | 0 | 0 |

## Round 11

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Europe PMC | `TITLE:(appraisal OR quality OR credibility) AND TITLE:("quantitative risk" OR "risk estimates" OR "health estimates" OR "impact estimates")` | 16 | 15 | 0 |
| Europe PMC | `ABSTRACT:("evidence integration" OR "evidence synthesis") AND ABSTRACT:("Monte Carlo") AND ABSTRACT:(assumptions) AND TITLE:(quality OR framework OR guidance OR transparency)` | 0 | 0 | 0 |
| Europe PMC | `ABSTRACT:"GRADE" AND ABSTRACT:("expert opinion" OR "expert evidence") AND TITLE:(expert AND evidence)` | 7 | 7 | 1 |
| Europe PMC | `TITLE:("health economic" OR "economic evaluations") AND TITLE:("publication bias" OR "p-hacking" OR "selective reporting" OR threshold)` | 8 | 8 | 0 |
| Europe PMC | `TITLE:("research waste" OR "mass production" OR redundant) AND TITLE:(modelling OR models OR "burden of disease" OR "Global Burden")` | 20 | 15 | 0 |
| Europe PMC | `TITLE:("preregistration" OR "pre-registration" OR protocol OR registered) AND TITLE:("modelling studies" OR "decision model" OR "economic model" OR "health economic")` | 73 | 15 | 0 |

## Round 12

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Europe PMC | `TITLE:("no evidence" OR "very low certainty" OR "insufficient evidence" OR "sparse evidence") AND TITLE:(GRADE OR approach OR framework OR method) AND ABSTRACT:(expert OR model)` | 1257 | 15 | 0 |
| Europe PMC | `TITLE:("structural uncertainty") AND TITLE:(framework OR review OR methods OR decision)` | 6 | 6 | 1 |
| Europe PMC | `TITLE:("risk assessment") AND TITLE:("systematic review methods" OR "evidence integration" OR transparency OR reproducibility)` | 13 | 13 | 0 |
| Europe PMC | `TITLE:("evidence synthesis") AND TITLE:("decision" OR "policy") AND TITLE:(principles OR quality OR credibility)` | 4 | 4 | 0 |
| Europe PMC | `TITLE:(estimates) AND TITLE:("how reliable" OR "how accurate" OR "how credible" OR "can we trust")` | 25 | 15 | 0 |
| Europe PMC | `TITLE:("knowledge synthesis" OR "research synthesis") AND TITLE:(quantitative) AND TITLE:(critique OR limits OR quality OR validity)` | 0 | 0 | 0 |

## Round 13

| Source | Query | Matches | Screened | In catalogue |
|---|---|---|---|---|
| Europe PMC | `TITLE:("critical appraisal" OR "quality assessment") AND TITLE:("simulation" OR "projections" OR "forecasting") AND TITLE:(tool OR framework OR checklist OR criteria)` | 1 | 1 | 0 |
| Europe PMC | `TITLE:("uncertainty assessment" OR "uncertainty analysis") AND TITLE:(guidance OR checklist OR framework) AND ABSTRACT:(assumptions)` | 0 | 0 | 0 |
| Europe PMC | `TITLE:("expert judgement" OR "expert judgment" OR "expert opinion") AND TITLE:(model OR models OR modelling) AND TITLE:(quality OR transparency OR bias OR review)` | 2 | 2 | 0 |
| Europe PMC | `TITLE:("attributable burden" OR "attributable deaths" OR "attributable mortality") AND TITLE:(critique OR assumptions OR pitfalls OR validity OR misuse OR interpretation)` | 1 | 1 | 0 |
| Europe PMC | `TITLE:("ensemble" OR "model comparison") AND TITLE:("modelling" OR "modeling") AND TITLE:(guidelines OR lessons OR principles)` | 1 | 1 | 0 |
| Europe PMC | `TITLE:("lives saved" OR "deaths averted") AND TITLE:(critique OR validity OR evaluation OR uncertainty OR quality)` | 5 | 5 | 1 |

## Web searches

Two general web searches, alongside round 8. Snippets were used only as leads.

- `journal article framework assess quality of evidence synthesis combining heterogeneous evidence into quantitative model estimate, equivalent of PRISMA or GRADE for modelled estimates with assumptions`: led again to GRADE Guidelines 30.
- `peer-reviewed article evaluating credibility quality of quantitative existential risk or AI risk probability estimates methodology critique "Risk Analysis" OR "Futures" journal`: led to Beard, Rowe and Fox 2020 and the exchange with Baum (round 9).

## Citation-following

Lists of citing articles, screened by keyword in the title.

| Seed article | Source | Citing articles | Titles kept by keyword |
|---|---|---|---|
| GATHER | Europe PMC | 307 | 29 |
| GRADE Guidelines 30 | Europe PMC | 267 | 43 |
| ISPOR questionnaire | Europe PMC | 140 | 46 |
| STROBOD | Europe PMC | 37 | 2 |
| van der Sluijs 2005 (NUSAP) | Europe PMC | 49 | 19 |
| Saltelli 2020 (manifesto) | Europe PMC | 117 | 24 |
| Triangulation | Europe PMC | 1051 | 162 |
| Burden of Proof | Europe PMC | 106 | 8 |
| Bell 2006 | Europe PMC | 281 | 62 |
| Knol 2009 | Europe PMC | 34 | 7 |
| Porgo 2019 (glossary) | Europe PMC | 43 | 11 |
| Egger 2018 | Europe PMC | 39 | 6 |
| Ioannidis 2022 | Europe PMC | 205 | 13 |
| TRUST | Europe PMC | 33 | 19 |
| GATHER (PLoS Medicine) | OpenAlex | 275 | top results only |
| GATHER (Lancet) | OpenAlex | 603 | top results only |
| GRADE Guidelines 30 | OpenAlex | 226 | top results only |
| Philips 2004 | OpenAlex | 117 | top results only |
| Kloprogge 2011 | OpenAlex | 65 | top results only |
| Saltelli 2013 | OpenAlex | 55 | top results only |

**Failed on OpenAlex (rate limit).** Covered on Europe PMC instead: the manifesto, van der Sluijs, Bell, the ISPOR questionnaire, triangulation, STROBOD, Burden of Proof. Not covered anywhere: Goerlandt 2017, Beard 2020, Havranek 2015.

References were followed only where a passage pointed to a tool or an argument; reference lists were not screened in full.

## After the search

The maintainer supplied Beard, Rowe and Fox 2020 the same day, as a chapter of an open-access book (source `beard-2024-anthology-global-risk`). Following its references added Tonn and Stiefel 2013.

## Stopping rule

The brief asks for two consecutive rounds with no new tool and no new argument.

- Round 7: almost dry (one new use of a tool, one consistency method).
- Round 8: database queries dry; a web search opened the existential-risk exchange.
- Round 9: Baum 2020 read; Beard and colleagues found but not accessible at the time.
- Round 10: dry.
- Round 11: one new tool (GRADE's expert evidence approach).
- Rounds 12 and 13: no new kind of tool or argument, but two more articles of kinds already listed (Jackson 2011, Hazel 2010).

So the rule is met by rounds 12 and 13 if read as "no new kind of tool", and not met if any new article counts. Each of those rounds had only six narrow title queries.
