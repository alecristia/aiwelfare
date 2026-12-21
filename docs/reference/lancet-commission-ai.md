# The *Lancet* Commission's AI figure: what it measures

*A reference page, not a risk card. Every number and statement attributed to the Commission below is a claim in `claims/lancet-commission-ai/`, with its page and a verbatim quote, cited as [001] … [048].*

In October 2026 the *Lancet* Commission on 21st century global threats to health estimated the health at stake to 2100 from 17 threats. It stresses that these figures are "not the priority a threat should receive" [021]. For **"malicious use of AI"** it gives:

> **10.4 billion amenable DALYs, 2025–2100** (95% uncertainty interval 0 to 15.6 billion) [001]

and it puts AI in its top category, "extinction potential", with nuclear war [019]. If the figure were built into its forecast, global life expectancy in 2100 would be about **3.75 years lower** [008, 012].

This page explains what that number is, what it leaves out, and why it cannot be set beside this repo's cards.

## What the number measures

**"Amenable" means worst minus best, not what is expected.** For every threat the Commission builds a plausible best and a plausible worst scenario, and reports the difference. For AI, the best scenario has no AI deaths at all: it is the Commission's reference forecast, which leaves AI out [016]. So the figure is the health lost in the worst scenario, read as what policy could in principle avert.

**The worst scenario is a pessimistic forecaster, not the average one.** The probabilities come from the Forecasting Research Institute's persuasion tournament: 117 answers, from 88 superforecasters and 29 AI domain experts [010, 011]. For each answer the Commission computed the expected burden to 2100. It then took the **median plus three median absolute deviations** of those burdens, roughly the 95th percentile were they normally distributed [018]. That corresponds to about a **1.8% chance of extinction and a 13% chance of at least one catastrophe by 2100** [013, 014]. For comparison:

| Probability by 2100 | Extinction | Catastrophe (≥10% of humans die within 5 years) |
|---|---|---|
| Superforecasters, median | 0.4% [003] | 2.1% [002] |
| AI domain experts, median | 3.0% [005] | 12.0% [004] |
| All 117 answers, median | 0.5% [010] | 3% [011] |
| **Behind the 10.4 billion** | **1.8%** [013] | **13%** [014] |

The answers are very skewed: the mean extinction probability (4.8%) is almost ten times the median (0.5%) [010]. The Commission used medians and deviations rather than means for that reason.

**The lower bound of zero is assumed, not estimated.** The interval runs from zero because "in theory" AI catastrophe "should be entirely preventable" [017].

**Every year carries the same risk.** Each answer's probability by 2100 is spread evenly over 75 years as a constant annual probability [015]. Each catastrophe kills exactly 10% of the population, spread evenly across ages, sexes and countries [015]. Extinction costs everyone's remaining life expectancy. *As we read equation 125 (appendix p. 113), the years after an extinction then count zero DALYs against a reference that still has people falling ill, so they reduce the amenable total; the paper does not discuss this.*

## What "malicious use" covers

The name is narrower than the figure. The forecasting questions ask whether **artificial intelligence** will cause extinction or catastrophe, not whether people will misuse it [009]. Their own examples include AI "operating without direct human intervention". The Commission's text names three pathways, and **the third is loss of control** through "agentic, unaligned artificial general intelligence" [007]. The Commission adds that its assumption that loss of control can be averted by policy "is not well substantiated", so the figure "might be exaggerated" [006].

## What it leaves out

- **Benefits.** The Commission calls AI's potential for health "enormous" but does not quantify it [020].
- **Everything below a global catastrophe.** Only events in which at least 10% of humanity dies count. Harms like those on this repo's cards (chatbots and depression, road injuries, job loss, clinical errors, air pollution from data centres, a bioweapon attack that kills millions rather than hundreds of millions) fall below that line.
- **The split by pathway.** The three pathways are described, but the probabilities cover AI as a whole, so the figure cannot be divided between bioweapons, systems failures and loss of control.
- **Where and when.** Deaths are spread evenly across the world, and risk evenly across the years.

## Its figure over this repo's window, 2027–2031 (added 2026-12-18)

The Commission's figure covers 75 years and a pessimistic forecaster; the cards cover five years and report expected values. Scaling the 10.4 billion down by 5/75 would mix the two up. Instead, this repo runs **the Commission's own equations** (appendix pp. 111–14, equations 117–126) over the cards' window, for two forecasters, and changes nothing else. `aiwelfare lancet` computes it from the claims (module `src/aiwelfare/lancet.py`).

### Reasoning

1. **Keep their inputs.** The probabilities by 2100 are the Commission's: the pessimistic forecaster behind its headline figure (13% catastrophe, 1.8% extinction [013, 014]) and the median of the 117 pooled answers (3%, 0.5% [010, 011]). Pooling the two groups is what the Commission did, so the table does too (maintainer, 2026-12-18).
2. **Keep their spreading rule.** Each probability by 2100 becomes a constant yearly probability over 75 years [015, 022]. The years 2027–2031 then carry their share of it. This is the Commission's assumption, not something the forecasters said about timing.
3. **Keep their event sizes.** A catastrophe kills exactly 10% of the population [023]; an extinction kills everyone. Deaths fall evenly across ages [024].
4. **Keep their unit.** Each death costs the remaining life expectancy of the reference life table at that age [025]. The table is GBD 2023's theoretical minimum risk life table (24 ages, claims `demography-101`…`124`).
5. **Add only what their method needs and our window lacks.** Their population forecast is IHME's; the world population by five-year age group, 2027–2031, comes from the UN's World Population Prospects 2024, medium variant (claims `demography-201`…`305`).

### The maths

With $P_{cat}$ and $P_{ext}$ the probabilities by 2100 and $n = 75$:

$$p_{ext} = 1 - (1 - P_{ext})^{1/n}, \qquad p_{cat} = 1 - (1 - P_{cat})^{1/n}, \qquad p_{nc} = p_{cat} - p_{ext}$$

are the yearly probabilities of an extinction, of a catastrophe, and of a catastrophe that is not an extinction (their eq. 117–118). The process starts in 2026. For each year $y$ of the window, $k = y - 2026$ years in:

| Quantity | Formula | Their equation |
|---|---|---|
| Not extinct before $y$ | $a_k = (1 - p_{ext})^k$ | 120 |
| Expected population, after past catastrophes | $N_y = N^{UN}_y \, (1 - 0.1\,p_{nc})^k$ | p. 112 |
| Expected deaths from AI in year $y$ | $D_y = a_k \,[\,p_{ext} + (1 - p_{ext})\, p_{nc} \cdot 0.1\,]\, N_y$ | 119, 121, 123–124 |
| Mean remaining reference life expectancy | $\bar L_y = \sum_g N^{UN}_{y,g}\, \bar L_g \,/\, \sum_g N^{UN}_{y,g}$ | 125–126 |
| DALYs | $\text{DALY}_y = D_y \, \bar L_y$ | 125–126 |

$\bar L_g$ is the mean of the life table over the ages of group $g$ (0–4, 5–9, …), interpolating linearly between the table's exact ages; the open group 100+ is read as 100–110, where the table ends. The window's totals are the sums over 2027–2031; the probabilities over the window are $1 - (1 - p)^5$.

### What is left out, and one difference

- **Left out: two small terms.** The Commission also subtracts the ordinary illness and death that the reference scenario counts for people already killed by an earlier catastrophe or extinction. Within five years, each person killed would have had at most four more years of ordinary burden in the window, against about 56 years counted as lost for their death, so these terms are small. Leaving them out makes the figure slightly high (maintainer, 2026-12-18).
- **The pessimistic row differs from the Commission's in one respect.** The Commission computed the burden for each forecaster and took the median plus three median absolute deviations of those burdens [018]. That needs the individual answers. This repo applies the formula once, to the probabilities the Commission says its figure corresponds to [013, 014]. The two are close but not identical (maintainer, 2026-12-18).

### The result (`aiwelfare lancet`, 2026-12-18)

| Forecaster (117 answers pooled) | By 2100 (the Commission's figures) | Probability, 2027–2031 | Expected deaths, 2027–2031 | DALYs, 2027–2031 |
|---|---|---|---|---|
| Pessimistic: median + 3 MAD, behind the headline | catastrophe 13%, extinction 1.8%; **10.4 billion amenable DALYs, 2025–2100** [001] | 0.92%, 0.12% | 17 million | 960 million |
| Median | catastrophe 3%, extinction 0.5% | 0.20%, 0.033% | 4.3 million | 240 million |

Population 8.37–8.63 billion; mean remaining reference life expectancy 56.2–55.4 years.

**How to read it.** Even the median forecaster's 240 million DALYs is about fifty times the largest upper end among the cards (bio misuse, 4.8 million). That is not a disagreement about the same harm. Every DALY here comes from one kind of event, AI killing at least a tenth of humanity, and whether any card's model includes an event that large is yet to be checked card by card; the probabilities include loss of control, which no card covers; and the five-year share is set by the Commission's even spreading, not by anything the forecasters said about the next five years. The comparison card by card, with these differences spelled out, is the next step (below).

### Does even spreading fit the forecasters? (added 2026-12-21)

The Commission's five-year share comes from its even spreading, not from the forecasters. But the tournament its probabilities come from (FRI 2023, source `fri-2023-xpt-existential-risk`) also asked each group for 2030 and 2050 (Tables 13 and 15; claims 060–083). Reading each group's 2030 and 2050 answers as a constant yearly risk within 2023–2030 and 2031–2050 gives the window's probability as the forecasters themselves saw it (`aiwelfare lancet --threat <id>`, section "Timing check"):

| 2027–2031 | Superforecasters: own timing ÷ even spreading | Domain experts: own timing ÷ even spreading |
|---|---|---|
| AI catastrophe | 0.29 | 0.49 |
| AI extinction | 0.06 | 0.32 |
| Nuclear catastrophe | 1.17 | 1.12 |
| Nuclear extinction | 0.19 | 0.41 |

- **AI: even spreading overstates the near term about 2–7×.** Both groups put most of AI's risk after 2030, extinction even more so. Applying the two groups' ratios to the Commission's five-year figures gives **33–89M DALYs for the median forecaster (instead of 240M) and 140–370M for the pessimistic one (instead of 960M)**. A range, not an estimate: the Commission pools the groups, and the report gives no pooled 2030 and 2050 answers.
- **Nuclear: even spreading fits.** The forecasters' near-term catastrophe risk is as high as even spreading implies; only extinction is back-loaded. The five-year nuclear figure barely moves (median 175M → 178–180M).
- **Caveats.** The tournament ran in 2022, before current AI systems; within 2023–2030 the yearly risk is taken as constant, although forecasters may expect it to rise towards 2030, which would raise the window's share; the window's last year, 2031, takes the 2031–2050 rate.

## Its 17 threats beside this repo's cards (added 2026-12-18)

The site's Related work tab sets the Commission's threats beside the cards and baselines (`aiwelfare lancet`). It starts from the Commission's 17 threats, not from the cards, so that each of its numbers stays in its own frame, and keeps only the ten that have a counterpart here: a card, one pathway of a card, or a baseline (maintainer, 2026-12-18). Each row gives the Commission's figure for 2025–2100 (Table 2 of the main text, claims 026–042), its figure for 2027–2031 where its method allows, what sits beside it here, and how the two differ in scope. The pairings and their reasons are in `related_work/lancet-commission/threats.yaml`.

- **The five-year column.** Nuclear conflict is modelled like malicious use of AI (appendix section 3.12): forecasters' probabilities by 2100, spread as a constant yearly risk. The same calculation as above therefore gives its 2027–2031 figure, from the probabilities behind its headline (1.4% extinction, 12% catastrophe [045, 046]; the Commission's point estimate is the 95th percentile of the forecasters' burdens [047]) and from the median forecaster (0.08%, 4.7% [043, 044]). The other threats come from plausible best and worst futures that drift apart over time, so their 2025–2100 totals cannot be divided by years. IHME holds the Commission's results for "other year groupings in between", on request; they were requested in December 2026.
- **Left out.** Seven threats have no counterpart here: antimicrobial resistance, collapse of development assistance for health, high alcohol use, income inequality (only a loose link to the labour-displacement card), low educational attainment, obesity and unhealthy ageing. Among them are the Commission's three largest: obesity, low educational attainment and income inequality.
- **Pandemics** are projected from past outbreaks of any origin [048], beside the bio-misuse card, which counts only AI-assisted bioterrorism.
- **The conflict card** is split into its pathways for this table (war deaths beside conventional conflict, nuclear beside nuclear conflict), with the model's own function on the card's draws; the card itself is unchanged.

## Matching its pathways to the cards (not done yet)

Every card shows the Commission's figure under "Complementary perspectives in previous literature", and says that which of its pathways touch the card **has not yet been assessed**.

**Why not yet.** A first matching, made by the agent on 2026-12-14, rested only on the one-line paraphrase of the pathways in claim [007] ("systems failures and exploitation (including clinical hallucinations, deepfakes, ransomware, autonomous weapons, financial disruption)"), not on how the Commission describes each one. Neither the main text nor the appendix was reread, because neither file was on the computer used that day. Several calls depended on what a single word means: does "deepfakes" cover the sexual image abuse now on the chatbots card, or only deception at a catastrophic scale? Does "financial disruption" cover the economic shock behind the labour-displacement card? The matching was withdrawn before publication (maintainer, 2026-12-14).

**How it will be done**, with the same transparency as the MIT mapping (`docs/coverage-mit-ai-risk-repository.md`):

1. Read the main text, section 5.11 (pp. 1635–37), and the appendix, section 3.11 (pp. 109–14), including the forecasting questions [009].
2. Extract, as claims with quotes, how the Commission describes each pathway and each named example.
3. For each of the nine cards, record one of: *covered* (a named pathway or example is this card's harm), *partly* (it overlaps part of the card, or a word could be read either way), or *not covered*, each with a one-line reason citing those claims. The file is `related_work/lancet-commission/cards.yaml`.
4. Show the result on each card and as a table on the site's Related work tab, linked here.

Even a *covered* card is not comparable with the figure: the Commission counts only catastrophes that kill at least 10% of humanity, and gives no split by pathway.

## How it relates to this repo

| | *Lancet* Commission | This repo |
|---|---|---|
| Window | 2025–2100 (the appendix computes 2026–2100) | 2026–2031 (5 years) |
| Measure | Amenable DALYs: a pessimistic scenario minus a no-AI scenario | Expected DALYs, with the full distribution, against a stated counterfactual |
| Events counted | Only global catastrophes and extinction | Everyday harms and benefits upwards, card by card |
| Loss of control | Included | Not covered (a scope cut, `docs/roadmap.md`) |
| Benefits | Not counted | Shown on net cards |
| Basis | Forecasters' probabilities by 2100 | Claims from studies, data and stated assumptions |

So the two cannot be compared directly, or added:

- **The window.** Because the Commission spreads risk evenly over 75 years, the five years 2027–2031 carry roughly 5/75, about 7%, of each forecaster's probability. That share comes from the Commission's modelling choice, not from anything the forecasters said about timing. The section "Its figure over this repo's window" applies their method to these five years.
- **The overlap.** Which of this repo's cards the Commission's pathways touch is not yet assessed (next section). Whatever the answer, its figure counts only the catastrophic tail of any card it touches, and it bundles in loss of control, which this repo does not estimate.
- **No adding up.** This repo's estimates are never summed (VISION.md, Modelling decisions 7), and the Commission's figure would not fit into such a sum anyway.

What the Commission's figure does tell a reader choosing where to work: a leading global-health body ranks AI among the two threats with extinction potential, on the strength of forecasters who disagree by an order of magnitude, and it says its own method may overstate what policy can avert.

## Dig deeper

```
aiwelfare claims risk/lancet-commission-ai        # every claim on this page, with quotes and pages
aiwelfare sources                                 # the main text and appendix, with pinned versions
aiwelfare check-quotes risk/lancet-commission-ai  # confirm each quote against the PDFs
aiwelfare lancet                                  # the Commission's figure over 2027-2031, with its inputs
aiwelfare claims risk/demography                  # the life table and population behind it
```

*Sources: main text, section 5.11, pp. 1635–37 (`lancet-2026-commission-21-health`); appendix, section 3.11, pp. 109–14 (`lancet-2026-commission-21-health-appendix`). Both are paywalled and tracked by URL and checksum only. Written 2026-12-04.*
