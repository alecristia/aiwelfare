# Related work

Three outside efforts that this project checks itself against. Each is used differently: the first to check that the cards miss no pathway, the second as an estimate of the same quantity over a much longer horizon, the third as expert judgement on how severe each kind of risk is.

## The MIT AI Risk Repository: does the project miss a risk?

The [MIT AI Risk Repository](https://airisk.mit.edu/) (Slattery et al., version 4, December 2025) collects every risk named in published AI-risk frameworks into one database and sorts each into a domain and subdomain. Every one of its entries has been assigned here to one of this project's cards, to a pathway it deliberately leaves out (a scope cut), or to a reason it has no place (decision D3). An entry that fits none of these is a gap: a health pathway the project misses.

{{mit_table}}

**What the mapping found.** Five gaps, each now assigned to an existing card or a scope cut: chemical and radiological weapons (to the bio-misuse card), help with violence and crime (terrorism to the conflict card; interpersonal crime left out), child sexual abuse (left out: no evidence on whether AI changes how much abuse happens), robots and drones (attacks to the conflict card, accidents to the autonomous-vehicles card) and non-consensual sexual images (to the chatbots and mental health card). These components are not built yet.

**What the mapping cannot say.** How often frameworks name a risk is not how large it is. And this project maps *risks*: a quarter of the repository describes causes and mechanisms instead (racing between developers, weak governance, opacity, unreliable systems), which are left unmapped. The project does not model the causes behind its risks, the dependencies between them, or the solutions that would act on several at once.

The full method, every entry's assignment and the reason for it: [the coverage page](REPO/blob/main/docs/coverage-mit-ai-risk-repository.md) and [the mapping files](REPO/tree/main/related_work/mit-ai-risk-repository).

## The *Lancet* Commission on 21st-century threats to health

The *Lancet* Commission (October 2026) estimated the health at stake from 17 threats to 2100. For "malicious use of AI" it gives 10.4 billion "amenable" DALYs for 2025–2100, the gap between a pessimistic scenario and one with no AI harm. It is not comparable with the cards here:

- **Window:** 75 years, not 5. Its risk is spread evenly over the years, so 2026–2031 would carry about 8% of it, by assumption rather than from evidence.
- **Events:** only catastrophes that kill at least 10% of humanity, and extinction. Everything on this project's cards falls below that line.
- **Scope:** it includes loss of control, which this project does not estimate, and no benefits.
- **Basis:** the probabilities of a pessimistic forecaster in a forecasting tournament, not the median one.

**What its appendix publishes.** The method in full (appendix section 3.11), the total split by world region and by kind of death (Table S2, Figures S19–S20), and a list of published estimates of AI extinction risk (Table S4). It gives no figure by year and no split between pathways (bioweapons, systems failures, loss of control), so no card can be checked against it directly. What it does show is the range of opinion this project's cards sit inside.

Every number above is a claim with a page and a quote: [the reference page](REPO/blob/main/docs/reference/lancet-commission-ai.md).

## Saeri et al.: experts' judgements of severity

Saeri et al. (2026) asked experts, in a Delphi study, how severe the harm from each subdomain of the MIT repository is likely to be, with and without stronger policy. Their data are registered here. The comparison with this project's cards is not done yet; it will appear in this section. One caution already applies: their top severity level counts a loss of $100 billion as catastrophic as a million deaths, so it cannot be read as a death toll.
