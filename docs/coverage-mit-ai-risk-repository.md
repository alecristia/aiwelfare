# Coverage check: the MIT AI Risk Repository mapped to the cards (D3)

**Status: draft, 2026-12-08, for the maintainer's review.** Every entry is mapped; the judgements are an agent's and have not been spot-checked. Five gaps and two decisions are waiting for the maintainer (end of this page).

## What was done

The cards were chosen from a list of pathways named in the search brief (`docs/related-work.md`, "Limitations of this search"). D3 asks for a systematic check: map every entry of the MIT AI Risk Repository to a card or to the "not captured in DALYs" register, and log the entries that map to neither as coverage gaps.

- **Source:** the repository's database, version 4 (3 December 2025, CC BY 4.0), registered as `slattery-2025-mit-ai-risk-repository-v4` and annexed (the xlsx file the mapping was made from, pinned by checksum). It holds **1,835 risk entries** (570 categories and 1,265 subcategories) from 74 frameworks, each coded by the repository's authors to one of 24 subdomains, to a domain only, or to "Excluded".
- **Layer 1, the subdomains** (`related_work/mit-ai-risk-repository/subdomains.yaml`): each subdomain has a default destination and a one-line reason.
- **Layer 2, the entries** (`related_work/mit-ai-risk-repository/entries.yaml`): 446 entries (419 before the 4.1 entries were re-read, 2026-12-10) whose destination differs from their subdomain's default, each with its reason. Subdomains whose entries split across destinations were read entry by entry (weapons and cyberattacks, dangerous capabilities, robustness, false information, overreliance, disinformation and surveillance, power, employment, devaluation of effort, environment, the domain-only codes and every "Excluded" entry). The others were searched for health terms; their remaining entries take the default.
- **Result** (`build_mapping.py` writes `mapping.csv`, one row per entry, and `summary.json`): every one of the 1,835 entries has a destination; the script checks that every card, scope cut and entry ID it names exists. Since 2026-12-10 it also writes `entry_texts.json` (each entry's description, its page and the additional evidence, as the database gives them: often a verbatim extract in quotation marks, sometimes a short paraphrase, sometimes blank) and `frameworks.json` (each framework's full reference). Both are the database's text under CC BY 4.0, redistributed with attribution. They are read by `aiwelfare index entry/<key>` and `aiwelfare index risk/<id> --text`, and are not shown on the cards or the website (maintainer, 2026-12-10). Frameworks are now counted by the database's paper ID: 74, as in its list of included documents (a count by framework code gave 75, because one paper, ID 47, carries two codes: G'sell2024 and G'sell2025).

```
uv run python related_work/mit-ai-risk-repository/build_mapping.py
```

## Destinations

An entry can have more than one destination (e.g. "CBRN weapons" goes to bio misuse, to conflict for nuclear, and to the chemical-weapons gap), so the counts add up to more than 1,835.

| Destination | Entries | What it means |
|---|---|---|
| Not counted in DALYs (`not-dalys`) | 621 | Real harms that are not to health within 2026–2031: discrimination, privacy, fraud, copyright, loss of autonomy, inequality, harm to animals, AI welfare |
| Not mapped (`not-mapped`) | 439 | Causes and mechanisms rather than pathways: racing, weak governance, opacity, hallucination in general, jailbreaks, multi-agent failures, and harm *types* such as "loss of life". The project maps risks, not their causes (D3, amended 2026-12-10) |
| Excluded by the repository's authors | 218 | Headings and non-risks the repository itself excludes; each was read, and 18 that name a health pathway or harm were remapped |
| Scope cut: loss of control | 178 | Misalignment and dangerous capabilities of autonomous AI |
| Conflict and power concentration | 125 | Political disinformation, surveillance, autocratisation, autonomous weapons, military AI, nuclear (148 before the 4.1 entries were re-read; see below) |
| Cyberattacks on health and critical infrastructure | 70 | AI-assisted cyber offence; AI failures in critical infrastructure (on the card, not modelled) |
| Bio misuse | 62 | Bioweapons, dual-use life science, CBRN in general |
| Scope cut: health misinformation | 59 | Disinformation, deepfakes and persuasion in general, spreading through society |
| Chatbots and mental health | 51 | Emotional dependence, isolation, self-harm and suicide content (suicide and self-harm are not modelled on the card) |
| Environmental footprint | 48 | Energy, emissions, water, e-waste, resource extraction (only air pollution is modelled) |
| Labour displacement | 43 | Job loss to automation |
| **Gaps (5)** | 71 mentions, 41 entries map *only* to a gap | See below |
| Clinical AI | 13 | Medical advice errors, hallucinated medical content, overreliance in healthcare |
| Scope cut: financial disruption | 9 | Flash crashes, AI trading, model homogeneity in finance |
| Autonomous vehicles | 3 | Driving failures, operational design domains |
| Faster biomedical research | 0 | The repository catalogues harms only |

**Reading these counts.** They count how often frameworks mention a risk, not how large it is. The repository's frameworks are mostly about general-purpose AI, so sector uses (medicine: 13 entries; driving: 3) are rare there while they are among the better-measured pathways here. The benefit cards have no entries at all.

## Gaps: health pathways with no card or scope cut

D3 asks for each gap to be logged as an issue. They are listed here first; opening the GitHub issues is outward-facing, so it waits for the maintainer.

| Gap | Entries | What it is | Why no card has it |
|---|---|---|---|
| **Chemical and radiological weapons** | 26 | AI uplift for designing or making chemical weapons (incl. repurposed drug-discovery models designing toxins) and radiological weapons; automated labs handling hazardous substances | The bio-misuse card covers epidemics only and lists non-epidemic agents as not modelled; the conflict card covers nuclear war, not chemical or radiological attacks |
| **Help with violence and crime** | 24 | Chatbots giving information that helps individuals commit violent crime or terrorism (incl. explosives), acquire illegal drugs or dangerous items, or radicalise | No card covers interpersonal violence or terrorism outside war |
| **Child sexual abuse** | 10 | AI-generated child sexual abuse material, grooming, sexualisation of children | No card; whether AI changes the amount of contact abuse is the unknown |
| **Embodied AI: physical harm** | 7 | Robots and drones that injure people by accident (manufacturing, healthcare, labs) or by malicious use outside war | Autonomous vehicles and military AI have cards; other physical AI does not |
| **Sexual image abuse** | 4 | Non-consensual intimate deepfakes of adults; the mental health of the people depicted | No card |

Each gap is either a new card, a component of an existing card, or a new scope cut with a written reason. That is a D2 decision for the maintainer (decision 2 below).

**Proposal: fold each gap into an existing card (2026-12-10, not yet decided).** No new card is needed; three cards widen slightly, and one gap is better as a scope cut.

| Gap | Proposed home | New component | Why there | Evidence to look for |
|---|---|---|---|---|
| Chemical and radiological weapons | **Bio misuse**, renamed *Biological and chemical misuse* | chemical mass-casualty attacks (harm); radiological attacks listed as not modelled | The uplift evidence is the same: evaluations and safeguards cover chemical and biological weapons together (e.g. the International AI Safety Report's "biological and chemical attacks"; ASL-3 covers CBRN). The kinds of work are the same | Deaths in past chemical terrorist attacks; uplift studies with chemical tasks. Likely small beside the epidemic tail, but it would then be measured, not assumed |
| Help with violence and crime | **Conflict and power concentration**, for terrorism and mass violence | AI-assisted terrorist attacks (harm) | Terrorism sits with organised political violence; the card already handles low-probability, high-casualty events | Terrorism deaths (e.g. the Global Terrorism Database); any evidence of chatbot uplift for attack planning |
| (same gap) interpersonal crime, illegal drugs | **Scope cut** | — | No evidence links AI to rates of interpersonal violence or drug use; a component would be pure speculation | — |
| Child sexual abuse | **Scope cut** | — | The health harm is from contact abuse; no source estimates whether AI-generated material or AI grooming changes how much contact abuse happens. The cut's reason says so | Revisit if such evidence appears |
| Sexual image abuse | **Chatbots and mental health**, widened to *Generative AI and mental health* | depression (and its suicide burden) among people depicted in non-consensual deepfakes (harm) | The outcome is the card's outcome (depression), so it reuses the depression → suicide chain built on 2026-12-10 | Prevalence of deepfake intimate-image victimisation; depression among victims of image-based abuse |
| Embodied AI: malicious use (4 entries: 19.04.03, 41.05.01, 70.01.01, 72.01.03) | **Conflict and power concentration**, with terrorism | drone and robot attacks outside war, inside the AI-assisted terrorism component (harm) | Deliberate attacks with AI-controlled machines are malicious use; they sit with terrorism (maintainer, 2026-12-10) | Drone attacks by non-state actors |
| Embodied AI: accidents (3 entries: 70.01.02, 71.01.03, 71.01.04) | **Autonomous vehicles**, widened to *Autonomous vehicles and robots (net)* | injuries from robots in factories, hospitals and labs (harm) | Same mechanism as driving (AI controlling a machine around people), unintended; not malicious use (maintainer, 2026-12-10) | Industrial and service-robot injury statistics |

**Maintainer, 2026-12-10:** agreed for every line, with embodied AI split: malicious use to conflict and power concentration, accidents to a widened autonomous-vehicles card. The mapping files keep pointing to the gaps until the new components are built.

## Not gaps, but worth a look

- **Suicide and self-harm** appear in 10+ entries. They belong to the chatbots-and-mental-health card. Since 2026-12-10 the card counts the suicide burden carried by depression (GBD 2010, Ferrari et al.); direct effects of chatbots on suicide are still not modelled.
- **AI failures in critical infrastructure** (grids, water, nuclear power control; about 8 entries) belong to the cyberattacks card, which lists them as not modelled.
- **The 4.1 entries were re-read on 2026-12-10** (maintainer's decision), with the database's descriptions. Until then the subdomain's default sent every entry to both the conflict card and the health-misinformation scope cut. Now the default is the scope cut only. The conflict card keeps 48 of the subdomain's entries (71 before), each mapped one by one: those about politics, elections or repression (surveillance, censorship, propaganda, influence operations, election interference, trust in democratic institutions). Those about political disinformation keep the scope cut too. 23 entries about disinformation, deepfakes or persuasion in general left the conflict card. Reasons: `entries.yaml`, section 4.1.
- **The health-misinformation scope cut** collects 59 entries, more than four of the cards. The scope cut said its evidence was not yet searched.
- **The loss-of-control scope cut** collects 178 entries, the largest destination after the two catch-alls.
- **The environmental-footprint card** gets 48 entries, most about energy, carbon and water; only the air-pollution part is modelled.

## Decisions for the maintainer

1. ~~A destination for causes and mechanisms.~~ **Decided 2026-12-10:** the 439 entries that describe causes, mechanisms or harm types are "not mapped", not a gap and not a card; scope cuts count as mapped (D3, amended).
2. **The five gaps** (D2): for each, a new triage card, a component of an existing card, or a scope cut.
3. **What the cards' `index_entries` hold.** **Decided 2026-12-10:** the number of frameworks naming the card's pathways and the main subdomains with counts; the full list of entries behind a CLI command (`aiwelfare index risk/<id>`), shown collapsed on the card page. **Built 2026-12-10** (`src/aiwelfare/mit_index.py`; counts are read from `mapping.csv`, so they change when the mapping does). **The 4.1 entries were re-read 2026-12-10**, so that the conflict card keeps only those about politics, elections or repression (see "Not gaps, but worth a look").
4. **Spot-check** (agreed 2026-12-10): 30 entries from `mapping.csv`, 15 from the entry-level decisions and 15 from the subdomain defaults, drawn with a fixed seed. A disagreement rate above about 1 in 10 would call for a second reading of the searched (not read) subdomains.

## Not done yet

- The repository's 74 source frameworks as a seed list for the literature (roadmap, Now 5): which of them the prior-work search found.
- Saeri et al.'s expert severity distributions: the data are on OSF as an R file; the data and paper are registered (`sources/saeri-2026-delphi-ai-risks*`); extracting the estimates is next (`docs/roadmap.md`, item 6). Note that the study's "catastrophic" level is "more than 1 million deaths *or* more than USD 100B *or* civilisation-scale intangible harm", so it cannot be read as a death count (also noted in `related_work/search_log.md`).

## Limitations

- **One reader.** Every judgement is one agent's reading of a one-line name and a short description, not of the source framework.
- **Searched subdomains.** In 14 subdomains, only entries matching health terms were read individually; an entry that describes a health pathway without those words keeps its subdomain's default.
- **The repository's coding is taken as given** for the default; where an entry plainly belongs elsewhere (e.g. a cyberattack entry coded under disinformation) the entry-level mapping corrects it.
- **Mentions are not magnitudes.** A gap with many entries is not therefore large.
- **Risks only, not causes or solutions.** The project maps pathways from AI to health. It leaves out causes and mechanisms (439 entries, a quarter of the repository: racing, governance failure, opacity, unreliable systems), the dependencies between risks, and the solutions that would act on them. A reader who wants to know where work would reduce several risks at once will not find that here.
