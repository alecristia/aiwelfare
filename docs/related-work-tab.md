# Related work

Three bodies of work look at the same risks from other angles, and every card points to them under "Complementary perspectives in previous literature". None of them can check a card's number. The *Lancet* Commission estimates the health at stake from 17 threats, AI among them, in the same unit, DALYs, but over 2025–2100 and as the gap between a best and a worst future; the MIT AI Risk Repository collects every risk named in published frameworks, which this project uses to check that its cards miss no pathway; and Saeri et al. asked experts how severe each kind of risk is likely to be. A fourth, Rethink Priorities' cost-effectiveness model, shares this project's method rather than its question; its inputs for nuclear war differ sharply from ours.

<a id="related-lancet"></a>

## The *Lancet* Commission on 21st-century threats to health

The *Lancet* Commission (October 2026) estimated the health at stake from 17 threats, from air pollution to malicious use of AI, in "amenable" DALYs: the gap between a plausible worst and a plausible best future, summed over 2025–2100. Its question is different from this project's. It measures the whole of each threat and how much policy could change it over 75 years; a card here measures only what AI adds or removes over five years, against a world where AI stays at its 2026 level.

So the table below does not compare or check: it sets the Commission's numbers beside this project's, threat by threat, and says how each differs in scope. It starts from the Commission's threats and keeps only those with a counterpart here: a card, one pathway of a card, or a baseline (GBD's burden attributable to a risk factor in 2023, held for five years).

{{lancet_table}}

**Checking our baselines.** The Commission also publishes, for its most likely future, the burden attributable to each GBD risk factor over 2025–2100 (its Figure 9): the same quantity as our baselines, from another source. Where the two agree, the yardstick the cards are measured against is confirmed; where they differ, the Commission's forecast trend says why.

{{lancet_baselines_table}}

Every number is a claim with a page and a quote, or comes from a card; how the five-year figures for AI and nuclear conflict were computed, and why each threat sits beside what it does: [the reference page](REPO/blob/main/docs/reference/lancet-commission-ai.md) and [the mapping](REPO/blob/main/related_work/lancet-commission/threats.yaml).

<a id="related-mit"></a>

## The MIT AI Risk Repository: does the project miss a risk?

The [MIT AI Risk Repository](https://airisk.mit.edu/) (Slattery et al., version 4, December 2025) collects every risk named in published AI-risk frameworks into one database and sorts each into a domain and subdomain. Every one of its entries has been assigned here to one of this project's cards, to a pathway it deliberately leaves out (a scope cut), or to a reason it has no place (decision D3). An entry that fits none of these is a gap: a health pathway the project misses.

{{mit_table}}

**What the mapping found.** Five gaps, each now assigned to an existing card or a scope cut: chemical and radiological weapons (to the bio-misuse card), help with violence and crime (terrorism to the conflict card; interpersonal crime left out), child sexual abuse (left out: no evidence on whether AI changes how much abuse happens), robots and drones (attacks to the conflict card, accidents to the autonomous-vehicles card) and non-consensual sexual images (to the chatbots and mental health card). These components are not built yet.

**What the mapping cannot say.** How often frameworks name a risk is not how large it is. And this project maps *risks*: a quarter of the repository describes causes and mechanisms instead (racing between developers, weak governance, opacity, unreliable systems), which are left unmapped. The project does not model the causes behind its risks, the dependencies between them, or the solutions that would act on several at once.

The full method, every entry's assignment and the reason for it: [the coverage page](REPO/blob/main/docs/coverage-mit-ai-risk-repository.md) and [the mapping files](REPO/tree/main/related_work/mit-ai-risk-repository).

<a id="related-saeri"></a>

## Saeri et al.: experts' judgements of severity

In a Delphi study, Saeri et al. (2026) asked 272 experts, for each of the MIT repository's 24 subdomains, how likely the harm is to reach each of five severity levels (negligible, minor, substantial, severe, catastrophic) between late 2025 and late 2030: under "business as usual", with no new AI-specific mitigations, and under "pragmatic mitigations". The table gives the panel's mean probability for each level under business as usual; subdomains that a card points to are linked to it.

**What the ratings cannot say.** Each level is defined across ten areas of harm at once, and any one of them is enough: "catastrophic" means more than a million deaths, *or* more than USD 100 billion in losses, *or* civilisation-scale intangible harm such as authoritarian lock-in. The authors note that experts may have focused on one kind of harm only. So the ratings are not death tolls and cannot be compared with a card's DALYs. They also barely separate the subdomains (see the range under the table). What they do show is how a large panel judged the severity of each kind of risk, which is why each card shows them for its own subdomains.

{{saeri_table}}

Every number above is a claim (`claims/saeri-delphi/`), read from the study's data on OSF by [a script](REPO/blob/main/related_work/saeri-delphi/extract_claims.R) and listed with its 95% interval by `aiwelfare claims risk/saeri-delphi`.

<a id="related-ccm"></a>

## Rethink Priorities' Cross-Cause Cost-Effectiveness Model

Rethink Priorities' [Cross-Cause Cost-Effectiveness Model](https://rethinkpriorities.org/publications/rethink-priorities-cross-cause-cost-effectiveness-model-introduction-and-overview) (CCM; Shiller, 2023) is the closest precedent for this project's method: a Monte Carlo model whose parameters readers can change, with the same kind of declared inputs and 90% ranges. Its question is different: it compares the cost-effectiveness of work in global health, animal welfare and the reduction of existential risks, over centuries, in DALYs averted per dollar, rather than the size of AI's health effects over five years. We read its [code](https://github.com/rethinkpriorities/cross-cause-cost-effectiveness-model-public) and its documentation of the existential-risk part, for all of its risk types (AI misalignment, AI misuse, nuclear, biological, nanotechnology, natural and unknown), to see whether its inputs can check ours.

**What it can and cannot check.** Its near-term catastrophes are derived from a table of yearly extinction risk by type, multiplied by a fixed number of non-extinction catastrophes per extinction, each killing a set share of the world's population. Neither the code nor the documentation gives a source for the table, the multipliers or the shares, so they cannot become claims here. Two comparisons are still instructive:

- **Nuclear war.** The CCM's chance of a nuclear catastrophe over the next few years is close to that of the nuclear experts the conflict card uses. But in its defaults a nuclear catastrophe kills 36–96% of the world's population (90% range), against 12–500 million deaths on the card ([`conflict-power-015`](cards/conflict-power.html#claim-conflict-power-015), an assumption) and 10% of the world in the *Lancet* Commission's method. How bad a nuclear catastrophe would be is the input on which these three sources differ most, by far more than on how likely it is.
- **AI misuse.** The CCM sets misuse at 10% of AI's extinction risk, "in the absence of specific estimates", with 50 non-extinction catastrophes per extinction. Taken together, these defaults imply that an AI-misuse catastrophe killing a large share of humanity is likely within decades, orders of magnitude more than the bio-misuse and conflict cards or the *Lancet* Commission imply. We read this as defaults not meant as a forecast, so we do not use it to check the cards.

**How it was built.** Sources sit in comments in the code and in documents outside it, some of them private; many values are marked as defaults. This project keeps, instead, a quote and a page for every input (see "Check it yourself" in the Overview tab). The CCM's code has no licence, so none of it is reused here. Our reading, with every file and line, and the arithmetic: [the working note](REPO/blob/main/docs/reference/rp-ccm-triangulation.md) and [the script](REPO/blob/main/related_work/rethink-priorities-ccm/ccm_check.py).
