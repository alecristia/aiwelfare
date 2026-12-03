# Roadmap

What we are working on **now**, and what we will **circle back to**. Update this file when a strand starts, finishes or changes status. Decisions themselves stay in `docs/decisions.md`; this file only tracks work.

Last updated: 2026-12-03, end of session (four triage cards built; mock data removed; see "Pick up here").

---

## The cards

Nine cards, defined from the top down (D2, amended 2026-11-27). The pathways listed under each card are **components of its model**, not separate cards. Harms and benefits of the same technology share a card and are shown as a net effect.

| Group (D7) | Card | Components | Status |
|---|---|---|---|
| Malicious use | **Biological misuse** | AI-assisted design or synthesis of pathogens | Triage built: **plausibly large**, tail-dominated |
| | **Cyberattacks on health and critical infrastructure** | AI-enabled cyberattacks, ransomware on hospitals; AI malfunctions in critical infrastructure | Not started |
| | **Conflict and power concentration** | Autonomous weapons and AI targeting; AI-driven escalation, incl. nuclear; AI-enabled autocratisation and repression; mass political deepfakes | Not started. The card must say that the measured health effects of autocratisation build up over about ten years (Wigley et al. 2020), so most of them fall after 2031 |
| Malfunctions and everyday use | **Clinical AI (net)** | Benefit: diagnostics and monitoring. Harm: errors in clinical care, hallucinations entering clinical guidelines, consumer chatbot medical-advice errors, biased clinical algorithms | Parked at about 75% (see Now) |
| | **Chatbots and mental health (net)** | Harm: worse mental health from heavy use. Benefit: therapy chatbots | Triage built: **unknown**, sign unsettled |
| | **Autonomous vehicles (net)** | Road injuries averted and caused | Triage built: **small** |
| Systemic | **Environmental footprint** | Air pollution from data-centre electricity (more components possible, e.g. water) | US-only version built; needs a global estimate before it can be shown |
| | **Labour displacement** | Job loss → mortality | Triage built: **borderline** (small vs frozen-2026, plausibly large vs no AI) |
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

## Pick up here (end of session, 2026-12-03)

**Where things are.** All work is on branch **`triage`** (pushed; no pull request yet). `main` has the plan (D18 and this roadmap) but not the cards. Tests (72), lint, `validate` and `check-quotes` all pass; each built card reproduces under `datalad rerun`.

| Card | Triage verdict (vs AI frozen at 2026) | Decided by |
|---|---|---|
| Autonomous vehicles | small: median ~10³ DALYs averted | growth in driverless miles |
| Labour displacement | borderline: upper end 300k (line: 307k); plausibly large vs no AI | transfer of the Finnish job-loss effect |
| Chatbots and mental health (net) | unknown: net harmful in 66% of futures | causal share of the depression link |
| Bio misuse | plausibly large, tail-dominated: up to 4.8M | uplift realised past safeguards by 2031 |

**Next, in order:**
1. **Finish removing mock code** (roadmap 2b, second half): `--include-mock` and `_risk_mock` in `cli.py`, `MOCK_TOP`/`MOCK_BOTTOM` and the `mock` key in `card.py`, the `mock` argument in `dotplot.py`, `include_mock` in `data.py` and `engine.py`, the `mock/sources` path in `quotes.py`; then the `mock` field in the schemas and in every source and claim YAML (about 120 files). Drop `mock/models` from the allowlisted lint command in `.claude/settings.local.json` (the maintainer's local file). About an hour.
2. **Open the pull request** for `triage` (do not merge): D18 template, `check-quotes`, four triage cards, mock removal.
3. ***Lancet* reference page** (Now, 1): unblocked, the appendix is readable with `pdftotext`.
4. **Remaining triage cards** (Now, 2): cyberattacks, conflict and power concentration, faster biomedical research, environmental footprint (**ask the maintainer first**: rename the US air-pollution files or start a new global risk ID).
5. **Then stop for reader feedback** (Now, 3).

**Waiting on the maintainer:** the Therabot full text (fetch list below); the environmental-footprint naming decision; contacts' feedback.

**Supplied, not yet used:** Salomon et al. 2015, GBD disability weights (`sources/salomon-2015-gbd-disability-weights/`, annexed with its DOI, from the Utrecht University repository). Its depressive-episode weights should replace the chatbot card's assumption `chatbots-mental-health-015` (write the source record and claims, then rebuild the card).

**Small known issues:** the clinical-AI coverage artefact and minor CLI quirks (`docs/tasks/build-a-card.md`, "In progress: Clinical AI"); 2 GBD claims that `check-quotes` cannot read (data files, not text).

---

## Now

**Change of plan, 2026-12-03.** Before spending 20+ more hours on full cards, the maintainer will check with contacts in the target audience whether the cards help them decide. Until then the work is the cheapest way to show the whole picture: a reference page on the *Lancet* Commission's AI figure, and a quick order-of-magnitude triage of every card. Full cards resume only where triage and the feedback say they matter. A long-horizon section on the overview (the *Lancet* figure, loss of control) was considered and **not** adopted: the scope stays 2026–2031.

### 1. Reference page: the *Lancet* Commission's AI figure
Read the appendix's AI method (section 3.11, from PDF page 110; source `lancet-2026-commission-21-health-appendix`, already downloaded) and write a short page for readers: what "10.4 billion amenable DALYs for malicious use of AI, 2025–2100" measures, what it leaves out (benefits, malfunctions, systemic risks, the split by pathway), how "amenable" DALYs differ from an expected burden, and how it relates to this repo's cards. Claims extracted as usual. About 1–2 hours.
- **Unblocked** (2026-12-03): poppler is installed, so `pdftotext` reads the appendix.

### 2. Triage: an order of magnitude for every card
For each card without a real estimate, a quick estimate from 3–5 parameters, each traced to a claim or a flagged assumption as usual, reusing existing published numbers where they exist (Righetti for bio misuse, IIHS and Waymo for autonomous vehicles, the air-pollution studies for the environmental footprint). Output: for each card, plausibly large, small or unknown, and which single assumption decides it. Labour displacement is triaged with the others rather than built first. About one working day for all eight.
- **Format:** D18 (agreed 2026-12-03): same pipeline, a one-screen output with a verdict and the deciding assumption, a triage banner everywhere, shown on the website with a distinct tag. Template built.
- **Done 2026-12-03:** autonomous vehicles, labour displacement, chatbots and mental health, bio misuse (see "Pick up here"). **Left:** cyberattacks, conflict and power concentration, faster biomedical research, environmental footprint (global).

### 2b. Remove the mock data (agreed 2026-12-03): data removed, code next
**Done 2026-12-03:** `mock/` deleted; tests moved onto real cards; D13 retired; CLAUDE.md and task briefs updated. **Left:** the inert code paths and the `mock` field (see "Pick up here", item 1).

Original plan: real cards now replace the invented bio-misuse card, so the mock tree goes, after the real bio-misuse triage card is built, so tests that need a tail-dominated risk can use it. One focused change: retire or amend D13 and the CLAUDE.md mock-labelling rule; delete `mock/` and the mock code paths (`--include-mock`, banners, validator rules); move tests onto real cards; replace `docs/examples/risk-card-bio-misuse.md` with a real example or a note. The parked `website-explorer` branch uses mock data (`site.py`, `explorer.py`, `tests/test_site.py`) and is adapted when it resumes. Everything stays in git history.

### 3. Feedback from readers
The maintainer shows the triage results, the reference page and the clinical-AI card to contacts in the target audience. What they find useful decides which cards get the full treatment, and in what order.

### Parked: Clinical AI (net)
About 75% done (D17 machinery, 9 sources, 41 claims, model, prose); the ungenerated card already gives its order of magnitude (a net of about 10⁵ DALYs averted). Paused until the feedback above. What is left, and one known model problem (2031 coverage drawn independently of 2026, which gives zero benefit in about 16% of futures), are in `docs/tasks/build-a-card.md`, section "In progress: Clinical AI". The maintainer supplied the papers from the fetch list on 2026-12-03; they are annexed but not yet read: Rossetti et al. 2025, the CONCERN randomised trial (`rossetti-2025-concern-trial`: a fourth effect variant, and part of the effect-transfer assumption); Bean et al. 2026, the published version of the arXiv preprint the card cites (`bean-2026-llm-medical-assistants-nature-medicine`); Escobar et al. 2020, Kaiser early warning (`escobar-2020-kaiser-early-warning`); Wong et al. 2021, external validation of the Epic Sepsis Model, with its erratum (`wong-2021-epic-sepsis-model-validation`: effect transfer); and Nong et al. 2025, US hospitals' use of predictive models (`nong-2025-us-hospital-predictive-models`: an uptake anchor for coverage).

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
Agents cannot pass bot checks or paywalls, so these wait for the maintainer to download them. The maintainer drops them in `sources/new-pdfs-to-integrate/`; the agent files each into its own `sources/<id>/`, annexes it, records its URL or DOI with `git annex registerurl`, and **deletes its line here**.
- **Heinz et al. 2025, *NEJM AI*, Therabot randomised trial** (doi:10.1056/AIoa2400802): the only randomised trial of a generative-AI therapy chatbot, for the benefit side of the chatbots-and-mental-health triage. No open full text; the abstract gives MDD symptom changes of −6.13 vs −2.63 at 4 weeks.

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
