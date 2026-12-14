# The *Lancet* Commission's AI figure: what it measures

*A reference page, not a risk card. Every number and statement attributed to the Commission below is a claim in `claims/lancet-commission-ai/`, with its page and a verbatim quote, cited as [001] … [021].*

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

So the two cannot be compared or added:

- **The window.** Because the Commission spreads risk evenly over 75 years, the six years 2026–2031 carry roughly 6/75, about 8%, of each forecaster's probability. That share comes from the Commission's modelling choice, not from anything the forecasters said about timing.
- **The overlap.** Which of this repo's cards the Commission's pathways touch is not yet assessed (next section). Whatever the answer, its figure counts only the catastrophic tail of any card it touches, and it bundles in loss of control, which this repo does not estimate.
- **No adding up.** This repo's estimates are never summed (VISION.md, Modelling decisions 7), and the Commission's figure would not fit into such a sum anyway.

What the Commission's figure does tell a reader choosing where to work: a leading global-health body ranks AI among the two threats with extinction potential, on the strength of forecasters who disagree by an order of magnitude, and it says its own method may overstate what policy can avert.

## Dig deeper

```
aiwelfare claims risk/lancet-commission-ai        # every claim on this page, with quotes and pages
aiwelfare sources                                 # the main text and appendix, with pinned versions
aiwelfare check-quotes risk/lancet-commission-ai  # confirm each quote against the PDFs
```

*Sources: main text, section 5.11, pp. 1635–37 (`lancet-2026-commission-21-health`); appendix, section 3.11, pp. 109–14 (`lancet-2026-commission-21-health-appendix`). Both are paywalled and tracked by URL and checksum only. Written 2026-12-04.*
