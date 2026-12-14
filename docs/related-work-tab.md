# Related work

Three bodies of work look at the same risks from other angles, and every card points to them under "Complementary perspectives in previous literature". None of them can check a card's number. The *Lancet* Commission estimates AI's toll in the same unit, DALYs, but to 2100 and for global catastrophes only; the MIT AI Risk Repository collects every risk named in published frameworks, which this project uses to check that its cards miss no pathway; and Saeri et al. asked experts how severe each kind of risk is likely to be.

<a id="related-lancet"></a>

## The *Lancet* Commission on 21st-century threats to health

The *Lancet* Commission (October 2026) estimated the health at stake from 17 threats to 2100. For "malicious use of AI" it gives 10.4 billion "amenable" DALYs for 2025–2100, the gap between a pessimistic scenario and one with no AI harm. It is not comparable with the cards here:

- **Window:** 75 years, not 5. Its risk is spread evenly over the years, so 2026–2031 would carry about 8% of it, by assumption rather than from evidence.
- **Events:** only catastrophes that kill at least 10% of humanity, and extinction. Everything on this project's cards falls below that line.
- **Scope:** it includes loss of control, which this project does not estimate, and no benefits.
- **Basis:** the probabilities of a pessimistic forecaster in a forecasting tournament, not the median one.

**What its appendix publishes.** The method in full (appendix section 3.11), the total split by world region and by kind of death (Table S2, Figures S19–S20), and a list of published estimates of AI extinction risk (Table S4). It gives no figure by year and no split between pathways (bioweapons, systems failures, loss of control), so no card can be checked against it directly. What it does show is the range of opinion this project's cards sit inside.

**Which cards its pathways touch: not yet assessed.** The Commission names three pathways: AI-designed pathogens; systems failures and exploitation, with examples such as clinical hallucinations, deepfakes, ransomware and autonomous weapons; and loss of control. Matching them to this project's cards needs a close reading of its main text and appendix, which has not been done yet, so the cards say so. Why, and how it will be done: [the matching method](REPO/blob/main/docs/reference/lancet-commission-ai.md#matching-its-pathways-to-the-cards-not-done-yet).

Every number above is a claim with a page and a quote: [the reference page](REPO/blob/main/docs/reference/lancet-commission-ai.md).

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
