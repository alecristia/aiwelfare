# Using the *Lancet* Commission to check our estimates (working note, 2026-12-21)

*A working note, not a published page. Since 2026-12-21 the Figure 9 values are claims `lancet-commission-ai-049`…`054` (read by script from the figure's vector drawing, `related_work/lancet-commission/extract_figure9.py`), and the scenario-construction and competing-risks statements are claims 055–058; they are shown on the site's Related work tab (`aiwelfare lancet`). The rest of the Commission's numbers below are not yet claims. The arithmetic is in `related_work/lancet-commission/triangulation_check.py` (`python3 -I` it). Turning the inputs into claims is a to-do (roadmap, top of "Pick up here").*

The question: our baselines (GBD 2023 attributable burden × 5) look 10–100 times larger than the Commission's figures for the same threats. Is something wrong with our baselines, our cards, or our reading of the Commission? And can the Commission's numbers check our cards, beyond saying "different measures"?

## 1. How the Commission builds best and worst futures (appendix, section 2 and 3)

- **Risk factors (blood pressure, smoking, malnutrition, and 8 others; appendix p. 61, Table M11).** The reference forecast is rerun with one exposure (an SEV or a prevalence) replaced by a *worst* or a *best* trajectory. The worst trajectory raises exposure "as much as possible each year" within historically observed bounds on **level** (a stochastic frontier against SDI), **velocity** and **acceleration**. Both trajectories start from the reference values of 2024–2025; "the exposure-maximizing scenario begins in 2026" (p. 101). Because of the acceleration bound, the two futures pull apart slowly at first.
- **Air pollution (p. 103, eq. 110–111).** log PM2.5 moves from the reference forecast to the frontier along a logistic weight over 50 years from 2024. In 2027–2031 the weight is **0.04–0.09**: the scenarios have moved only 4–9% of the way to their frontiers.
- **Competing risks.** The Commission runs every scenario through a cohort-component model, which it says reduces amenable burden by about 50% on average compared with methods that ignore competing risks (main text, section 1.7 and p. 1610).
- **AI and nuclear (sections 3.11–3.12).** The best future has *zero* deaths from the threat, so "amenable" there is the threat's whole expected burden in a pessimistic forecaster's world.

So "amenable" for a risk factor is *the gap between two realistic futures that both keep most of the exposure*, and starts near zero in 2026. For AI and nuclear it is *a whole burden* from 2026 onwards.

## 2. Check 1: our baselines against the Commission's own attributable burden — they pass

Figure 9 of the main text (p. 1617) gives cumulative DALYs **attributable** to GBD level-2 risk factors, 2025–2100, in the reference scenario: the same quantity and the same level as our baselines (D16).

| Risk factor | Fig. 9, 2025–2100 (claim) | Per year, 76-year average | Ours: GBD 2023 per year | Ratio |
|---|---|---|---|---|
| High systolic blood pressure | 18.44B (052) | 243M | 234M | 1.04 |
| Air pollution | 14.24B (049) | 187M | 232M | 0.81 |
| Tobacco | 13.00B (053) | 171M | 204M | 0.84 |
| Child and maternal malnutrition | 11.63B (050) | 153M | 276M | 0.55 |
| High fasting plasma glucose | 23.25B (051) | 306M | 162M | 1.89 |
| Unsafe WASH | 2.46B (054) | 32M | 62M | 0.53 |

The ratios are what the Commission's reference trends predict (malnutrition and WASH falling, glucose rising), and near 2027–2031 the reference burden is close to today's. **Our baselines and the "× 5" are sound.** At most they are a few percent high for the falling risks.

## 3. Check 2: what the amenable figures mean against attributable burden

Over 2025–2100, amenable ÷ reference attributable: malnutrition 1.02/11.6 ≈ **9%**, air pollution 1.64/14.2 ≈ **12%**, blood pressure 4.79/18.4 ≈ **26%**, smoking 7.06/13.0 ≈ **54%** (smoking is narrower than GBD tobacco, so slightly understated). That is the share of a risk factor's burden that the Commission thinks plausible policy, at historically observed speeds, could move over 75 years.

Over 2027–2031: for air pollution, the logistic weights put **~0.6% of the 75-year amenable total** in these five years: about **10M DALYs**, against 1,162M attributable (≈1%). This is crude: it treats yearly DALYs as proportional to the weight and ignores population change and competing risks. The frontier-based threats also start from zero gap with bounded acceleration, so their five-year share is probably of the same order (0.5–2%), but that cannot be computed without the bounds. IHME's yearly results (requested) will settle it.

**So the gap in the *Lancet* table is not an error, and it has a definite size:** in 2027–2031, the Commission's amenable figures for risk factors are about 1% of their attributable burden.

## 4. Check 3, the useful one: AI and nuclear, where the two approaches measure the same kind of thing

For AI and nuclear, the Commission's five-year figure *is* an expected burden in a no-threat vs threat comparison, much like a card against "no AI". So this is where its numbers can check ours. Split of its five-year figures (`aiwelfare lancet`, decomposed):

| 2027–2031 | Extinction part | Catastrophe part (≥10% die) | Total | P(catastrophe in window) |
|---|---|---|---|---|
| AI, median forecaster | 158M | 80M | 239M | 0.20% |
| AI, pessimistic (behind the headline) | 574M | 382M | 956M | 0.92% |
| Nuclear, median forecaster | 25M | 150M | 175M | 0.32% |
| Nuclear, pessimistic | 446M | 359M | 805M | 0.85% |

Within the window, by the Commission's own method, the median forecaster's AI burden (239M) is **about 20 times its air-pollution amenable burden (~10M) and about 20% of air pollution's whole attributable burden**. The 75-year ranking (obesity above AI) reverses over five years, because AI's burden starts in 2026 at full strength (even spreading, best = 0), while the risk factors' gaps ramp up.

### 4a. Nuclear: our model agrees on *how likely*, and is much lower on *how bad* (a tentative lead)

*Caveat (2026-12-21, after review): the two probabilities come from different groups, asked different questions in different years, and the Commission's "exactly 10% die" is its own simplifying assumption, not evidence on nuclear death tolls. Similar odds may only mean the Commission's forecasters are more pessimistic. No card change without direct evidence on severity (maintainer: not for now; discussed in the paper).*

The conflict card's nuclear pathway is: P(nuclear catastrophe, ≥10M deaths, by 2045) spread evenly × deaths given a catastrophe × DALYs per death × AI's share. Before AI's share, our inputs imply for all nuclear risk in 2027–2031:

| | P(catastrophe in window) | Deaths per catastrophe | All-nuclear DALYs, 2027–2031 |
|---|---|---|---|
| Ours, experts (claim 001) | 1.19% (≥10M deaths) | mean 147M (claim 015, an assumption: 12M–500M) | 63M |
| Ours, superforecasters (claim 002) | 0.24% | same | 13M |
| Commission, median forecaster | 0.32% (≥10% of humanity) + 0.016% extinction | 850M; extinction ~8.5B | 175M |

The probabilities are similar, but the Commission's event is at least ten times larger. A ≥10%-of-humanity event should be rarer than a ≥10M-deaths event. That forecasters give them similar odds suggests that, *given* a nuclear catastrophe, very large death tolls (including nuclear famine) are a big share of the risk. Our severity assumption (claim `conflict-power-015`, 95th percentile 500M) leaves this out. **If the Commission's forecasters are right, the conflict card's nuclear pathway, and so the card, is too low by roughly 3–13×** (175M ÷ 63M, 175M ÷ 13M). The verdict ("plausibly large") would not change, but the magnitude would. This is the clearest lead from the triangulation. The other inputs, AI's share and the frozen-2026 factor, are untouched by it.

### 4b. AI catastrophe: our cards have almost nothing at the scale the forecasters put most of their weight on

The Commission's catastrophe part for AI (80M DALYs, median forecaster) is about **60 times the bio-misuse card's expected value (1.3M)**. Bio misuse is the only card that sits beside it. The extinction part (158M) has no counterpart at all. Reasons, roughly in order of size:

1. **Loss of control and extinction are scope cuts here.** The forecasters' question covers AI-caused catastrophe by any pathway, and the Commission names loss of control as one of three. How much of the forecasters' probability is loss of control is not published, so this share cannot be removed.
2. **Even spreading (checked 2026-12-21).** The Commission spreads each probability by 2100 evenly over 75 years. The tournament's own 2030 and 2050 answers put far less AI risk in 2027–2031: 0.29–0.49 of the even-spread catastrophe probability and 0.06–0.32 of the extinction probability. The median forecaster's five-year figure falls from 239M to 33–89M DALYs, and its catastrophe part from 80M to about 23–39M, still roughly 20–30 times the bio card's expected value. For nuclear catastrophe, even spreading fits the forecasters' timing (ratios 1.1–1.2). Details: `docs/reference/lancet-commission-ai.md`, "Does even spreading fit the forecasters?"
3. **Our bio card's scope.** It models one scenario and one kind of actor. Its own "What a full card would add" list names omissions that its source says would raise the estimate several-fold.

**Direction:** for the catastrophic pathways (nuclear, bio), the triangulation points to our cards being **low**, not high. For the everyday cards (chatbots, vehicles, clinical AI, labour, cyber, environment, biomedical) the Commission offers no check: it does not quantify those harms or AI's benefits.

## 5. What this changes

- Nothing in the baselines. Their label in the *Lancet* table should say what they are (attributable against ideal exposure), and the table could give the Fig. 9 reference burden as the Commission's own like-for-like figure.
- The conflict card's severity assumption (`conflict-power-015`) should be reconsidered against the Commission's 10%-of-humanity event size and the nuclear-famine literature. That would be a card change, for the maintainer.
- The bio card's gap to the forecasters is mostly scope. It is worth saying on the card in one line: "forecasters' AI-catastrophe probabilities, read with the Commission's method, imply ~10⁸ DALYs in 2027–2031, mostly from pathways and event sizes this card does not model."
