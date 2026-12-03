# Roadmap

What we are working on **now**, and what we will **circle back to**. Update this file when a strand starts, finishes or changes status. Decisions themselves stay in `docs/decisions.md`; this file only tracks work.

Last updated: 2026-12-03 (plan changed: a *Lancet* reference page and an order-of-magnitude triage of every card come first; full cards wait for feedback from readers).

---

## The cards

Nine cards, defined from the top down (D2, amended 2026-11-27). The pathways listed under each card are **components of its model**, not separate cards. Harms and benefits of the same technology share a card and are shown as a net effect.

| Group (D7) | Card | Components | Status |
|---|---|---|---|
| Malicious use | **Biological misuse** | AI-assisted design or synthesis of pathogens | Mock card built; triage next (see Now, 2) |
| | **Cyberattacks on health and critical infrastructure** | AI-enabled cyberattacks, ransomware on hospitals; AI malfunctions in critical infrastructure | Not started |
| | **Conflict and power concentration** | Autonomous weapons and AI targeting; AI-driven escalation, incl. nuclear; AI-enabled autocratisation and repression; mass political deepfakes | Not started. The card must say that the measured health effects of autocratisation build up over about ten years (Wigley et al. 2020), so most of them fall after 2031 |
| Malfunctions and everyday use | **Clinical AI (net)** | Benefit: diagnostics and monitoring. Harm: errors in clinical care, hallucinations entering clinical guidelines, consumer chatbot medical-advice errors, biased clinical algorithms | Parked at about 75% (see Now) |
| | **Chatbots and mental health (net)** | Harm: worse mental health from heavy use. Benefit: therapy chatbots | Not started |
| | **Autonomous vehicles (net)** | Road injuries averted and caused | Not started |
| Systemic | **Environmental footprint** | Air pollution from data-centre electricity (more components possible, e.g. water) | US-only version built; needs a global estimate before it can be shown |
| | **Labour displacement** | Job loss → mortality | Not started; triage next (see Now, 2) |
| Benefits | **Faster biomedical research** | AI-accelerated drug discovery and research | Not started; evidence within 2026–2031 is thin (prior-work review) |

### Not covered: scope cuts

The repo does not estimate these for now. Every output that lists the cards should list them too, so readers see what is and is not covered.

| Not covered | Why |
|---|---|
| **Loss of control** (misaligned autonomous AI) | Within 2026–2031 it is almost entirely a tail risk. The *Lancet* Commission treats it as one of three AI pathways, so it is the most important cut for readers deciding whether to work in AI safety |
| **Health misinformation** (e.g. vaccine misinformation at scale) | Cut to keep the number of cards manageable; evidence not yet searched |
| **Disruption of financial institutions** | Reaches health only indirectly, through recessions |

Harms that fall inside a card but outside DALYs (e.g. loss of rights under autocracy) are listed on each card under "What this number leaves out".

---

## Task briefs (launch each in its own session)

| Brief | Use |
|---|---|
| `docs/tasks/build-a-card.md` | Build one card end to end. Launch once per card: "Read `docs/tasks/build-a-card.md` and build the card **<name>**." |
| `docs/tasks/website-and-explorer.md` | Build the static site and parameter explorer |
| `docs/tasks/prior-work-search.md` | The literature search (done; kept for reference and for follow-up rounds) |

---

## Done

- **Milestone 1 (2026-11-27):** schemas, `aiwelfare` package and CLI (every command, all with `--json`), Monte Carlo engine, card builder with quantile dotplots, tests. Two demonstration cards: data-centre air pollution (real data, US only, built through `datalad run`) and bio misuse (invented data, `mock/`).
- **Prior-work search, rounds 1–5** (PRs #1, #2): catalogue, search log and summary in `related_work/` and `docs/related-work.md`. The *Lancet* Commission main text and appendix are registered as sources.
- **Card list:** nine cards defined top-down, and three scope cuts (D2, amended 2026-11-27).
- **Baselines (D16):** six global GBD 2023 risk factors in `baselines/`, all at level 2 of the GBD risk hierarchy (checked against GBD's published naming: their level-3 children, e.g. particulate matter pollution and smoking, carry different names; the two metabolic risks are the same at levels 2 and 3), from the GBD subdataset `baselines/gbd/` (every file annexed, never pushed). Cards show their size against each one ("about 1/35,000 of air pollution"). Global deaths and DALYs from ambient particulate matter are recorded as claims for the environmental-footprint card.
- **VISION.md:** global scope (scope decision 5) and "estimates do not add up" (modelling decision 7).

---

## Now

**Change of plan, 2026-12-03.** Before spending 20+ more hours on full cards, the maintainer will check with contacts in the target audience whether the cards help them decide. Until then the work is the cheapest way to show the whole picture: a reference page on the *Lancet* Commission's AI figure, and a quick order-of-magnitude triage of every card. Full cards resume only where triage and the feedback say they matter. A long-horizon section on the overview (the *Lancet* figure, loss of control) was considered and **not** adopted: the scope stays 2026–2031.

### 1. Reference page: the *Lancet* Commission's AI figure
Read the appendix's AI method (section 3.11, from PDF page 110; source `lancet-2026-commission-21-health-appendix`, already downloaded) and write a short page for readers: what "10.4 billion amenable DALYs for malicious use of AI, 2025–2100" measures, what it leaves out (benefits, malfunctions, systemic risks, the split by pathway), how "amenable" DALYs differ from an expected burden, and how it relates to this repo's cards. Claims extracted as usual. About 1–2 hours.
- **Blocked on:** a PDF text tool on the maintainer's machine (`brew install poppler`); agents cannot read the PDF without one.

### 2. Triage: an order of magnitude for every card
For each card without a real estimate, a quick estimate from 3–5 parameters, each traced to a claim or a flagged assumption as usual, reusing existing published numbers where they exist (Righetti for bio misuse, IIHS and Waymo for autonomous vehicles, the air-pollution studies for the environmental footprint). Output: for each card, plausibly large, small or unknown, and which single assumption decides it. Labour displacement is triaged with the others rather than built first. About one working day for all eight.
- **Format:** D18 (agreed 2026-12-03): same pipeline, a one-screen output with a verdict and the deciding assumption, a triage banner everywhere, shown on the website with a distinct tag. The output template is a one-off build of about an hour, included in the day.

### 2b. Remove the mock data (agreed 2026-12-03)
Real cards now replace the invented bio-misuse card, so the mock tree goes. **Do it after the real bio-misuse triage card is built**, so tests that need a tail-dominated risk can use it. One focused change: retire or amend D13 and the CLAUDE.md mock-labelling rule; delete `mock/` and the mock code paths (`--include-mock`, banners, validator rules); move tests onto real cards; replace `docs/examples/risk-card-bio-misuse.md` with a real example or a note. The parked `website-explorer` branch uses mock data (`site.py`, `explorer.py`, `tests/test_site.py`) and is adapted when it resumes. Everything stays in git history.

### 3. Feedback from readers
The maintainer shows the triage results, the reference page and the clinical-AI card to contacts in the target audience. What they find useful decides which cards get the full treatment, and in what order.

### Parked: Clinical AI (net)
About 75% done (D17 machinery, 9 sources, 41 claims, model, prose); the ungenerated card already gives its order of magnitude (a net of about 10⁵ DALYs averted). Paused until the feedback above. What is left, and one known model problem (2031 coverage drawn independently of 2026, which gives zero benefit in about 16% of futures), are in `docs/tasks/build-a-card.md`, section "In progress: Clinical AI".

### Parked: Website and explorer (D6, D8): built, not merged
Built on branch `website-explorer` (worktree `../aiwelfare-website`, commits `60e5033`, `ca2a4d4`), including the mirrored log axis for net cards (D17). No pull request yet. Before merging: merge `main` into the branch and check the overview, card pages, sliders and counterfactual switch against a real net card. Static site generated from `results/` (D8); nothing computed that the CLI cannot reproduce (D10). Brief: `docs/tasks/website-and-explorer.md`.

### Questions for after the feedback
- **Biological misuse and faster biomedical research: one net card or two?** D2 says harms and benefits of the same technology share a card. Against merging: the two are modelled from mostly different evidence (uplift studies and Righetti's model vs drug-pipeline timelines; D2, criterion 2), and they sit in different D7 groups (malicious use vs benefits). Merging is a card change, so it needs the maintainer's decision and an update to the card table above. Either way, building them back to back lets them share the searches on AI biological capability.
- Which full cards to build, and in what order. The order before 2026-12-03, for reference: bio misuse (replacing the mock card, starting from Righetti's model, GovAI 2025), then chatbots and mental health, cyberattacks, autonomous vehicles, labour displacement, conflict and power concentration, environmental footprint (global), faster biomedical research. That order mixed how much evidence was ready with having harms and benefits early; it was not a judgement of importance.
- Whether the papers for the maintainer to fetch (below) have arrived, which may justify a clinical-AI update.

### Time estimates (made 2026-12-03)
Rough figures, from one data point: the clinical-AI session got the card about 75% of the way in about 70 minutes, while the website was built in a parallel session in about 85 minutes. So far the project has had two working days (2026-11-25 and 2026-11-27), about 5 hours each, with two sessions running in parallel.

| Work | Session time |
|---|---|
| *Lancet* reference page | 1–2 h |
| Triage of eight cards | ~1 working day |
| Finish clinical AI, if resumed | ~1 h |
| Merge the website, if resumed | 1–2 h |
| Full cards, if all eight were built | ~17–22 h (autonomous vehicles and environmental footprint 1.5–2 h each; chatbots 2 h; labour, bio misuse, biomedical research and cyberattacks 2–3 h each; conflict 3–4 h) |

The limiting factor is likely to be maintainer time (decisions on each card, fetching paywalled papers, and now reader feedback), not session time.

---

## Circle back to

### Items for the maintainer to fetch (bot checks, paywalls)
Agents cannot pass bot checks or paywalls, so these wait for the maintainer to download them; save each into its `sources/<id>/` with `datalad save` and record its URL with `git annex registerurl` (pattern: the *Lancet* sources).
- **Rossetti et al. 2025, *Nature Medicine* 31:1895, CONCERN cluster-randomised trial** (doi:10.1038/s41591-025-03609-7; PMC12818231; medRxiv 10.1101/2024.06.04.24308436). PMC and medRxiv both blocked. The only randomised trial for the clinical-AI monitoring benefit; would add a fourth effect variant and replace part of the `early_warning_effect_transfer` assumption.
- **Bean et al. 2026, *Nature Medicine*, "Reliability of LLMs as medical assistants for the general public"**: the published version of arXiv:2504.18919v1, which the clinical-AI card cites for now.
- **Escobar et al. 2020, *NEJM*, Kaiser Permanente automated early warning (19 hospitals)**: a large independent estimate; today it enters only through the Yuan meta-analysis.
- **Wong et al. 2021, *JAMA Internal Medicine*, external validation of the Epic Sepsis Model**: evidence for how much of the effect transfers beyond developer sites.
- **WEF *Future of Jobs Report*:** the maintainer supplied the 2027 edition (`sources/wef-2027-future-of-jobs/`, created 2026-12-01) in place of the 2025 one; its download URL still needs recording. The labour-displacement triage needs its displacement attributed to AI and information processing technologies (the 2025 edition gave about 9 million by 2030, per secondary sources).
- **Heinz et al. 2025, *NEJM AI*, Therabot randomised trial** (doi:10.1056/AIoa2400802): the only randomised trial of a generative-AI therapy chatbot, for the benefit side of the chatbots-and-mental-health triage. No open full text; the abstract gives MDD symptom changes of −6.13 vs −2.63 at 4 weeks.
- **Salomon et al. 2015, *Lancet Global Health* 3:e712, GBD disability weights** (doi:10.1016/S2214-109X(15)00069-8): disability weights for mild, moderate and severe depressive episodes, needed to turn symptom changes into DALYs. Not in PMC.
- Not tried yet, likely paywalled: **Nong et al. 2025, *Health Affairs***, on US hospitals' use of predictive models (an uptake anchor for the coverage assumptions).

### Clinical AI: components not modelled in v1
Agreed with the maintainer on 2026-11-27: diagnostics and screening (AI mammography, TB chest X-ray CAD), hallucinations entering clinical guidelines, and biased clinical algorithms are listed on the card as not modelled. Diagnostics is the one to add next: it needs global screening volumes and a detection-to-death chain.

### Literature review (prior-work search)
Rounds 1–5 are done and merged (PRs #1, #2). Open items:
- Read the *Lancet* Commission appendix, section 3.11 (AI method). Registered on 2026-11-27 as `lancet-2026-commission-21-health-appendix`; not yet read in full.
- Extract Saeri et al.'s subdomain figures (power centralisation, weapons).
- Retry the items under "Not accessed" in `docs/related-work.md`.
- Targeted searches each card will need: therapy chatbots, global data-centre electricity and health.
- Known blind spots: non-English literature.

### D3: map the MIT AI Risk Repository to the cards
Every entry goes to a card, a card's "leaves out" list, or the scope cuts above. Unmapped entries are coverage gaps.

### Environmental footprint: from US to global
The built card covers the contiguous US only, and is not shown until a global estimate exists. Its other known gaps (the `open-only` counterfactual, the access-mode breakdown, a source for energy-efficient ML) are listed on the card. GBD 2023 deaths and DALYs attributable to ambient particulate matter (global) are now claims 036–037: about 25 DALYs per death globally, against the US model's assumed 8–15. The global card should use the GBD ratio; the US model keeps its assumption, since a global ratio does not fit a US population.

### Overview chart details (D7)
Row counts, colours and layout: deferred by D7 until real estimates exist.
