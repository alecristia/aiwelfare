# Draft: EA Forum post introducing the repo

Status: draft for the maintainer, not yet posted. Body is under 800 words (titles and this note excluded).

## Candidate titles

1. Could a five-year health ledger of AI risks steer ML engineers wrong?
2. Is near-term DALYs the wrong yardstick for choosing AI safety work?
3. What would make a sourced, card-by-card estimate of AI's health impact useful (or harmful)?

---

## Where this came from

I built this after talking with ML engineers at frontier labs who are not longtermists but want to prioritise: they are weighing whether to work on AI safety, and on what. They kept asking for something I couldn't give them: a number, however rough, for how much health AI could cost or save in the next five years.

The safety literature has plenty of taxonomies and few magnitudes. A taxonomy tells you that biological misuse and labour displacement are both risks. It doesn't tell you which is bigger by 2031, or how either compares with air pollution.

## What it is

An open-source repo that estimates AI's health impact over 2026–2031 in DALYs, one **card** per risk or benefit. There are nine cards: biological misuse; cyberattacks on health and critical infrastructure; conflict and power concentration; clinical AI; chatbots and mental health; autonomous vehicles; environmental footprint; labour displacement; and faster biomedical research. Three things are explicitly cut for now: loss of control, health misinformation and disruption of financial institutions.

Every number traces to an atomic claim (a value, a source, an exact locator and a short quote that is checked against the source by machine) or to an assumption that is flagged as one. Each card is a small Monte Carlo model whose parameters you can change from a CLI or with sliders on a static site, and every result is labelled with its counterfactual (no modern AI, AI frozen at 2026 levels, or only open models advance). Each card is compared against global GBD risk-factor burdens, and estimates are never added up across cards, because they overlap.

**An example, in brief: chatbots and mental health.** The harm side starts from a cross-sectional study where daily AI users report more depression. The benefit side starts from one small trial of a therapy chatbot. The card's verdict is **unknown**: even the sign of the net effect is unsettled. It names the one parameter that decides it, the share of the depression association that chatbot use actually *causes*, and marks it as speculation, since no source gives it. It lists what a full card would add: causal evidence, suicide and psychosis, and loneliness and dependence (which DALYs don't capture). You can rerun it with your own value for that parameter.

## Honest scope

From the README: this is a work in progress. The project is in its first phase, a minimum viable product: every card gets a **triage estimate**, an order of magnitude from a handful of parameters. No estimate has yet been checked by a person against its sources (the quotes are checked by machine). Please do not cite the numbers yet.

This is transparent and traceable, not deep research. Each triage card rests on a few sources, and its confidence is always low. The repo also addresses only scale. It makes no tractability or neglectedness judgements, so the largest card is not a recommendation of where to work.

## What I'd like from you

I'm posting here because people on the Forum have thought harder than most about these trade-offs. These are the questions I can't answer alone.

**1. Could this tool be harmful?** The repo treats short-term health DALYs as the quantity to compare. Where does that lead an engineer to the wrong conclusion? Some failure modes I can already see:

- Loss of control isn't estimated at all, and catastrophic risks count only through deaths within the window, times their probability.
- Risks whose harm is mostly non-health (power concentration, epistemic harm, loss of autonomy) will look small in every number, even though each card lists them as "not captured in DALYs".
- A sourced, reproducible number can look more authoritative than an order-of-magnitude triage deserves.

Which of these worry you most, and what am I missing?

**2. Would a longer horizon fix that, or is the card format itself the problem?** Five years keeps the models anchored to systems that exist and to observable trends. But maybe the issue is deeper: putting risks side by side on one scale may invite a ranking the evidence can't support, whatever the horizon. If you think the format is the problem, what would you put in its place for someone who wants magnitudes?

**3. What would make it more useful?** Phase 2 builds full cards, in the order readers ask for. Which cards should come first? Which risks or benefits are missing? Are there sources I should be using and am not?

## Links

The repo is at <https://github.com/alecristia/aiwelfare>, and a draft site is at <https://acristia.org/aiwelfare/>. Comments here and issues on GitHub are both welcome, especially ones that tell me the project is pointed in the wrong direction.
