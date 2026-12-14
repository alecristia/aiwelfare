# Design decisions

This file records decisions made while designing the repo, so that implementation (including by coding agents such as Claude Code) follows them. `VISION.md` says *what* the repo is for; this file says *how* specific parts must work.

Each decision has a status:
- **Decided:** implement as written.
- **Deferred:** revisit once real estimates exist.
- **Phase 2:** decided, but applies to full cards, which a later phase builds (`VISION.md`, scope decision 6). Phase 1 keeps the code that implements it, tested, and builds triage estimates (D18).

To change a decision, edit it here in the same pull request as the code change, and say why.

---

## D1. Data provenance: DataLad

**Status:** Decided

- The repo is a DataLad dataset. Large external datasets (GBD extracts, IHME forecasts, WHO estimates) are DataLad subdatasets.
- Sources are added with `datalad download-url`, which records the origin URL and checksum. A source whose content changes at the same URL is detected by checksum mismatch.
- Every model run that produces published numbers goes through `datalad run`, so each result is linked to the exact command, inputs and outputs. `datalad rerun` must reproduce it.
- **Licensing:** sources the repo may not redistribute (most papers; IHME data under its terms of use) are tracked by URL and checksum only. Users fetch them from the publisher with `datalad get`. Openly licensed sources are also mirrored to guard against broken links.
- Contributors should not need to learn git-annex: common operations are wrapped in documented commands (see D10).

**Amended 2026-12-08 (maintainer): private copies.** Files that no URL can provide (PDFs the maintainer supplied, and the GBD subdataset) are also kept in the maintainer's own Dropbox. They go there through a git-annex directory special remote, encrypted with the maintainer's GPG key (`encryption=hybrid`). The key and passphrase are kept in the maintainer's password manager. These are the maintainer's own copies, not redistribution. Encryption is needed because the GitHub repository is public: `encryption=shared` would publish the decryption key in the `git-annex` branch. Rejected: OSF (no new private projects), GIN and Dataverse (their terms require rights to the uploaded data, which publisher PDFs and IHME files may not meet). Procedure: `docs/sources.md`, section 6.

## D2. What gets a risk card

**Status:** Decided

**Amended 2026-11-27:** cards were drifting towards a fine-grained list (one per pathway the literature happened to measure), the problem the repo exists to avoid (VISION.md, "Readable at every zoom level").

**Cards are defined from the top down.** Start from the International AI Safety Report's groups (D7) plus a benefits group, and aim for **8–12 cards** in total. The finer pathways a card covers are **components of its model**: the card shows them, but the overview chart shows one row per card.

A candidate gets its own card only if **all three** hold:
1. **It has a distinct causal pathway to DALYs**, with its own probability × severity model.
2. **It needs its own evidence.** If two candidates would be modelled from the same sources, they share one card.
3. **It would be large enough to matter on the overview chart, and it matters for the reader's decision.** Different kinds of work alone no longer justify a split: if one half would be small, or the two halves are the harm and benefit of the same technology, they are components of one card.

**Harms and benefits of the same technology share a card** and are shown as a net effect, with both components visible on the card (VISION.md, "Net effects").

Candidates that fail these tests are components of a broader card, entries in the "not captured in DALYs" register, or noted in the roadmap for later.

## D3. External taxonomies are indexes, not cards

**Status:** Decided

- Every entry in the MIT AI Risk Repository (1,600+ risks from 65 frameworks as of v4, December 2025) is mapped to **either** a card **or** the "not captured in DALYs" register.
- An entry that maps to neither is a coverage gap and must be logged as an issue.
- **Amended 2026-12-10 (maintainer):** two more destinations. A scope cut (`docs/roadmap.md`) counts as mapped. An entry that describes a cause or mechanism (racing between developers, weak governance, opacity, hallucination in general, jailbreaks) or a harm type ("loss of life") rather than a pathway is **not mapped**, and is not a gap: the project maps risks, not their causes, dependencies or solutions. Reports on the mapping state this as a limitation. The mapping and its gaps: `docs/coverage-mit-ai-risk-repository.md`.
- The International AI Safety Report's categories (malicious use, malfunctions, systemic risks) are used to group cards (see D7).

## D4. Risk card structure

**Status:** Phase 2 (amended 2026-12-04). This is the structure of a full card. Phase 1 builds triage estimates only (D18), so no published card uses it yet. The renderer (`src/aiwelfare/card.py`) is kept and tested against a test fixture, so phase 2 starts from working code. Reference implementation: `docs/examples/risk-card-bio-misuse.md`

Cards are organised around the reader's decision, not the model's internals. They are modelled on formats the audience already knows: Hugging Face model cards (summary first, limitations prominent), security advisories (severity, affected versions and change history in the header), and 80,000 Hours problem profiles (what would change my mind; what next).

**Order of sections (fixed):**

1. **Header box:**
   - one-line description
   - expected harm with range
   - magnitude relative to baselines: the order of magnitude and the ratio to each baseline (e.g. "~3×10⁵ DALYs · 0.004× malaria"). Size bands are deferred until real estimates exist.
   - confidence (computed, D12), with a tail-dominated flag where it applies (D11)
   - share by access mode (open-weight / API / locally-run frontier)
   - selected counterfactual
2. **Is this big?** In plain language, with a quantile dotplot (D5).
3. **Why it might be much bigger or smaller:** cruxes as "if you believe… the estimate moves…", plus what it would take for the ranking against a named neighbour to flip.
4. **Which AI does it come from?** The breakdown by access mode.
5. **What kinds of work target this risk?** Descriptive only, with no tractability judgement (out of scope per `VISION.md`). Includes a "close to ML engineering?" column and where the work is done.
6. **What this number leaves out:** harms not captured in DALYs, and harms after 2031.
7. **For checking** (collapsed by default):
   - all three counterfactuals
   - model components
   - evidence shown separately by type
   - known limitations
   - index entries (D3)
   - provenance (D1)
   - changelog

**Rules:**
- **Every section ends with "dig deeper" CLI commands** that return the underlying data and references for that section (D10). In particular, the kinds-of-work section has a command listing the sources that link each kind of work to the risk.
- **Cards are generated from the data and models, never hand-edited.** Hand-written prose (one-line description, plain-language explanations) lives in the card's source file and is merged in at build time.
- **Mock-ups and examples carry a visible "invented numbers" banner** at the top and bottom.

## D5. Distributions on cards: quantile dotplots

**Status:** Decided

- Risk cards show each distribution as a **quantile dotplot** (e.g. 20 dots, each 5% of simulated futures). Evidence from visualisation research (Kay, Hullman et al.) suggests non-specialists read these more accurately than densities or intervals.
- Outcomes of "nothing happens" (zero DALYs) are shown in **a separate column left of the log axis**, so the point mass at zero stays visible.
- **No violin or density plots.** On a log scale they cannot show the zero mass, and would misrepresent exactly the tail-dominated risks that matter most.
- Dotplots appear on cards only. The overview chart stays simpler (D6).
- **Net cards (D17, amended 2026-11-27):** each component keeps its own log-axis dotplot as above. The net, which can be negative, is shown on a **mirrored log axis**: net benefit on the left (log of |value| growing leftwards), a central column for zero, net harm on the right. Both sides share the same decades.

## D6. Overview chart and parameter explorer: one interface

**Status:** Decided

- **They are merged.** The overview chart is the parameter explorer at default settings. Changing a parameter visibly moves a risk within the overall ranking.
- **The chart is a forest plot**, one row per risk or benefit:
  - global DALYs, 2026–2031, on a **log scale**
  - a dot for the median, a bar for the 90% interval, a hollow diamond for the expected value
  - **dashed interval bars** for tail-dominated rows
  - risks and benefits in two colours, on the same axis
  - rows sorted by expected value, and re-sorted when parameters change
  - clicking a row opens its risk card
- **The baselines (malaria, TB, road injuries…) are labelled vertical reference lines**, not rows, so every risk is read directly against them.
- **A counterfactual switch** offers the three options from `VISION.md`, with the selected one always labelled.
- **Sliders** are generated automatically from each model's declared parameters, starting with the top cruxes.
- **A "not captured in DALYs" list sits directly below the chart**, so non-health harms are not silently missing from the overview.
- **Guarding against misquotation:**
  - A canonical static default chart is always available for citing.
  - A visible banner appears whenever settings differ from the defaults (e.g. "Your assumptions: bio uplift 3×").
  - All parameters are encoded in the URL, so any screenshot can be traced to its settings.

**Amended 2026-12-08 (maintainer, after reader feedback):** the overview page has four tabs. **Overview:** what this is, and the limitations. **Results:** the list of cards, then the results chart with the counterfactual switch. **What is left out:** the scope cuts and the "not captured in DALYs" list, which no longer sits directly below the chart. **Change the assumptions** (last): why each input is a range, then the chart again and the sliders, one block per card. The chart and the explorer are still one interface, since a slider moves the chart drawn above it. The page address's `#fragment` picks the tab; each card page links to its own sliders (`index.html#assume-<risk>`). Without JavaScript all four tabs show, one after the other.

## D7. Handling many rows

**Status:** Decided (principles); deferred (visual details)

- **Grouping:** rows are grouped by International AI Safety Report category (malicious use, malfunctions, systemic risks) plus a benefits group. Each group has a summary row and can be expanded.
- **Default view:** the top 10 by expected value under the current settings, with "show all".
- **Filters that match the reader's decision:**
  - close to ML engineering (from the D4 kinds-of-work data)
  - tail-dominated only
  - by access mode
- **Deferred until real estimates exist:** exact row counts, whether a compact dotplot fits in the overview, colours, and layout details.

**Amended 2026-12-08 (maintainer):** the filters are removed. With nine rows they hid little and added controls to read. The "tail-dominated" and "close to ML engineering" filters were the only ones built. Tail-dominated rows still carry dashed bars (D6, D11). Addresses that still carry a `filter=` setting open the canonical chart and say the filter was ignored. Revisit if the number of rows grows.

## D8. Hosting: static, no server

**Status:** Decided

- The website (cards, chart, explorer) is a static site, e.g. on GitHub Pages. It must not depend on a running server.
- The interactive explorer uses an in-browser runtime: **Shinylive** (Python Shiny compiled to run in the browser) or **Observable Framework**. Classic Shiny and Streamlit are rejected because they need a server.
- If a model is too heavy to run in the browser, its results are **precomputed over a grid of parameter values** and interpolated in the browser.

**Amended 2026-11-27 (runtime chosen):** the explorer runs on **Pyodide directly**, the Python-in-the-browser runtime Shinylive is built on, without the Shiny layer. Observable Framework was rejected because it would need the models reimplemented in JavaScript (two implementations that can drift) or a precomputed grid. Shinylive was rejected because its app runs in an iframe, which makes encoding every setting in the page address (D6) awkward, and it would split the static default chart and the explorer into two views. Pyodide makes them one page (D6): the canonical chart, drawn from the CLI's results, shows at once, and the controls come alive when Python has loaded.
- The browser runs the **same files** as the CLI: `engine.py`, `explorer.py` and `models/<risk>.py`, copied into the site by `aiwelfare build site`, with the CLI's seed and draw count (100,000). Every number the explorer shows is what `aiwelfare whatif` prints, and the page lists those commands (D10). Tests check this, and the page also checks its own default numbers against the CLI's when it loads.
- Consequence for models: they may import only NumPy and `aiwelfare.engine`, and read only claim values, evidence basis and evidence type (what `site/data/claims.json` carries).
- Pyodide is pinned (314.0.8, NumPy 2.4.6) and loaded from the jsDelivr CDN with a subresource-integrity hash, about 10 MB on first visit. NumPy's random streams were checked to match between 2.4.6 and the CLI's version; the page's self-check catches any later drift.

**Amended 2026-12-06 (host chosen, maintainer):** GitHub Pages at <https://acristia.org/aiwelfare/>, built and deployed from `main` by `.github/workflows/pages.yml`, which runs the site tests first. The site is still never committed. Every page carries a draft banner (`DRAFT_BANNER` in `src/aiwelfare/site.py`) until the maintainer's human check (`docs/human-check.md`) is done. The overview opens with a "What this is" section for readers who arrive without `VISION.md`.

## D9. No built-in chatbot

**Status:** Decided (see `VISION.md`, layer 4)

The repo ships no AI question-answering interface. It is made agent-ready instead:
- structured data
- a documented CLI with `--json` output (D10)
- an agent guide (`CLAUDE.md`)

Readers bring their own agents.

## D10. CLI: `aiwelfare`

**Status:** Decided (principles); command names provisional

- One CLI is the shared backbone for readers, agents and the website build. The website and cards must not compute anything the CLI cannot reproduce.
- **Every risk-card section maps to at least one command** (see the example card for the proposed set: `show`, `dist`, `compare`, `cruxes`, `whatif`, `flip`, `claims`, `breakdown`, `work`, `refs`, `not-captured`, `model`, `sources`, `rerun`, `log`).
- **Every command supports `--json`** for agents and scripts. Human-readable output is the default.
- Every output that contains a number states the counterfactual and the parameter settings used.
- DataLad operations that contributors need are exposed as subcommands, so they don't have to learn git-annex.

## D11. Tail-dominated flag

**Status:** Decided

- A result is **tail-dominated** if the top 5% of simulated outcomes contribute more than 50% of the expected value, under the selected counterfactual.
- The flag is computed, never set by hand. Cards and the overview chart show it (D4, D6), together with the share of the expected value coming from the top 5%.

## D12. Confidence rating

**Status:** Decided (first approach; revisit once several cards exist). Under triage (D18), confidence is always "Low (triage)"; the computed rating applies to full cards (phase 2).

Confidence is computed from the model, never set by hand:
- **Low** if the result is tail-dominated (D11), **or** if more than 50% of the crux swing comes from parameters whose claims are all expert judgement or speculation.
- **High** if the result is not tail-dominated **and** more than 50% of the crux swing comes from parameters backed by at least one measured claim.
- **Medium** otherwise.

Definitions:
- **Crux swing** of a parameter: the factor by which the expected value changes when that parameter alone moves from its 5th to its 95th percentile, others held at their full distributions. Shares are computed on the log of the swing.
- `assumption` claims count as speculation unless their evidence basis says otherwise.
- The card prints the inputs behind the rating (tail share, swing shares by evidence basis), not just the label.

## D13. Mock data

**Status:** Retired 2026-12-03 (agreed with the maintainer). Real cards replaced the invented bio-misuse card, so the `mock/` tree was deleted; it stays in git history. **The repo holds no invented data.** The mock code paths (`--include-mock`, the banners, the `mock` field) were removed on 2026-12-04. The schemas reject unknown keys, so a `mock:` field in any source, claim or baseline fails validation. Illustrative documents outside the data, such as `docs/examples/`, still carry the "invented numbers" banner (D4).

As decided originally (kept for the record):

- Invented data lives only under `mock/`, which mirrors the real layout (`mock/sources`, `mock/claims`, `mock/models`, `mock/cards`). Every mock file also carries `mock: true`; the validator rejects `mock: true` outside `mock/` and `mock: false` inside it.
- The CLI reads the real tree by default. `--include-mock` overlays `mock/` on top of it. Any output that touches a mock file carries the "invented numbers" banner (D4), whatever the template says.
- Mock runs do **not** go through `datalad run` (they produce no published numbers). Their outputs are committed and pushed under `mock/build/`, so the git history keeps a log of them.

## D14. Combining evidence

**Status:** Decided for v1 (see the limitation in `VISION.md`, Modelling decisions, point 5)

- Where several sources estimate the same quantity, the model keeps one variant per source. Variants are **mixed** (each simulated future draws from one variant), not averaged, so disagreement stays visible as spread.
- The card shows the result separately for each evidence type and, within a type, for each source when there are few of them.
- The default combined figure gives **equal weight to each evidence type**, and equal weight to each source within a type. Readers can change the weights (`whatif --weights`); any combined figure states the weights it used.

## D15. How sources enter the repo

**Status:** Decided. Procedure: `docs/sources.md`

- A source enters through one path: `sources/<source-id>/source.yaml` plus the file, added with `datalad download-url` (D1), then atomic claims in `claims/<risk-id>/`, then model parameters that cite claim IDs.
- **The primary source is cited, not its press coverage.** News articles may be used to find a source, never as one.
- **Versions are pinned:** for preprints, the arXiv (or equivalent) version that was read; for living documents, the access date.
- Values a model derives from claims (unit conversions, ratios, extrapolations) are computed in the model, not stored as claims. A value another source derives from a third source is recorded as a claim of the citing source, with the original source noted.

## D16. Baselines: GBD risk factors, global

**Status:** Decided 2026-11-27 (the six risk factors are proposed in `docs/roadmap.md`, pending confirmation)

- **Baselines are GBD risk factors, not causes.** A card describes an exposure (an AI pathway) that causes DALYs across many diseases, like a GBD risk factor does, so risk factors are the like-for-like comparison. Causes (malaria, road injuries) are more familiar but describe outcomes, not exposures.
- **Six baselines, two per GBD level-1 risk group** (environmental and occupational, behavioural, metabolic), all at the **same level of the GBD risk hierarchy**, so the lines are comparable with each other.
- **Global only.** The current readers are outside the United States.
- **Attributable DALYs, all ages, both sexes, latest GBD year**, held constant over the 2026–2031 window and flagged as such on cards, until IHME forecasts replace them.
- **Overlap is expected.** GBD attributes a death to several risk factors at once, so baselines are not additive. Each is read one line at a time, as a sense of scale.
- **Provenance:** GBD is a DataLad subdataset; downloaded files are tracked by checksum only. IHME's user agreement forbids redistributing its data; outputs carry "Source: Institute for Health Metrics and Evaluation" (D1).

## D17. Net cards: harm and benefit components

**Status:** Decided 2026-11-27 (agreed with the maintainer before the clinical-AI card was built)

D2 puts harms and benefits of one technology on one card, shown as a net effect. The engine and card format previously handled one non-negative quantity.

- **Model contract:** a net model declares `COMPONENTS` (name → `harm` or `benefit`, plus a label). `simulate()` returns one array per component, each a **magnitude** (DALYs, ≥ 0). Models without `COMPONENTS` are unchanged.
- **Sign convention:** net = harms − benefits, in DALYs lost. Positive is net harm, negative is net benefit (DALYs averted), consistent with harm cards. Cards say it in words ("~X DALYs averted") and give the chance that the net is harmful.
- **Card:** the header shows the net. "Is this big?" shows the net on a mirrored log axis (D5, as amended), then each component with its own log-axis dotplot and summary. Baseline ratios use |net|.
- **Tail flag (D11)** is computed per component; the net is flagged tail-dominated if any component is.
- **Cruxes and confidence (D12):** for the net, a parameter's swing is the absolute change in expected value (DALYs), because a ratio breaks when the net crosses zero. D12 shares use these absolute swings instead of logs. For a single component, swings stay ratios.
- **CLI:** `show`, `dist`, `whatif`, `cruxes` and `compare` work on the net by default; `--component <name>` gives one component. `--json` includes every component's summary.
- **Overview chart (D6):** the row is the net, so the forest plot needs a signed axis (symmetric log, as on cards). Left to the website task.
  - **Amended 2026-12-06 (maintainer):** on the overview chart each side of the signed axis runs only as far as its own values, at the same width per decade, so the benefit side no longer mirrors the harm side out to the baselines' size. The GBD baselines are drawn on the harm side only; mirroring a burden has no meaning. Each row also shows its expected value as a fraction of one familiar baseline (tobacco), next to the baseline band.
- **Not yet:** access-mode breakdown per component (`breakdown` returns none for net models).

## D18. Triage estimates

**Status:** Decided 2026-12-03 (agreed with the maintainer). Amended 2026-12-04: triage is the end state of phase 1, not a step on the way to full cards in the same phase (`VISION.md`, scope decision 6).

Every card gets a quick order-of-magnitude estimate, so the whole picture exists early. Phase 1 of the project ends with a triage estimate for every card; feedback from readers then decides which cards a later phase builds in full (D4).

- **Same pipeline, less depth.** A triage estimate is a normal model in `models/<risk_id>.py` with claims in `claims/<risk-id>/`, run by the same engine through `datalad run` (D1). Every hard rule still applies: every number traces to a claim, values no source gives are flagged assumptions, quotes stay under 25 words. What is lighter:
  - 3–5 parameters, reusing existing published estimates where they exist;
  - 1–3 sources per parameter, with no exhaustive search; the search log gets a short entry;
  - no net components unless essential (a net card can be triaged as one harm and one benefit, each with few parameters).
- **A short output, not a D4 card.** The prose file `cards/<risk-id>.md` has `stage: triage` in its frontmatter. The generated output fits on one screen:
  - the order of magnitude (median and 90% interval, rounded to the nearest power of ten on a log scale, so the switch comes at about 3.16×10ⁿ; the code rounded down until 2026-12-04);
  - one verdict, by these rules (agreed with the maintainer 2026-12-03, and stated on every triage card):
    - **small** if even the upper end of the 90% interval is below 1/1,000 of the smallest baseline's burden over the same years;
    - otherwise **unknown** if the 90% interval spans three or more orders of magnitude, or, for a net card, if the net is harmful in 10–90% of futures (its direction is unsettled);
    - otherwise **plausibly large**;
  - the one assumption that decides it (the top crux);
  - the claims behind it;
  - what a full card would add.
  - **Amended 2026-12-06 (maintainer):** how the number is made (the simulation in one paragraph, then the model's own formula from its docstring, with a link to the model file) and the sources: every source behind the card's parameters, with author, year, title, publisher and link, and under each one its claims with locator and quote. A reader can now go from the number to the formula to the passage it rests on without the CLI.
  - **Amended 2026-12-06 (maintainer), later the same day:** the D4 section "Why it might be much bigger, or much smaller" (the top three cruxes, each with its high and low end) is also on triage cards, after "What it rests on". The single top crux stays in "Decided by".
  - **Amended 2026-12-08 (maintainer, after reader feedback):**
    - "How the number is made" comes right after the summary, before "What it rests on". It now says why each input is a range rather than one value.
    - Every claim number on the card links to that claim's entry under "Sources". Speculative inputs (claim type `assumption`) are listed there too, each with its rationale.
    - Reader-facing text calls these inputs **speculation**, the evidence basis every one of them has (the four bases in `VISION.md`), and no longer "assumption". The claim type in the schema is unchanged.
  - **Amended 2026-12-14 (maintainer), implemented the same day** (`aiwelfare literature risk/<id>`; brief `docs/tasks/card-literature-sections.md`): the site is meant as an entry point to the wider literature, so each card points to it. After "Why it might be much bigger, or much smaller" the order is: "Sources"; "What a full card would add"; then **"Complementary perspectives in previous literature"**, replacing "In the MIT AI Risk Repository", with three parts in this order: the *Lancet* Commission on 21st-century threats to health (the same DALY focus, a longer horizon; which cards its pathways touch is stated only once assessed from its main text and appendix, `docs/reference/lancet-commission-ai.md`); the MIT AI Risk Repository (a systematic review of the risks named in the literature); Saeri et al.'s expert severity ratings for the card's subdomains, shown with the caveat that their scale mixes deaths, money and intangible harm. Each part links to that work's description on the site's "Related work" tab. Card pages carry the same tabs or links as the other views, so a reader reaches "Related work" without going back.
- **Labelled everywhere.** Every output that touches a triage estimate carries a banner, as mock outputs did (D13, retired): *"Triage estimate: order of magnitude only. Not a full card."* Confidence is always "Low (triage)". The CLI reports the stage (`aiwelfare show`, and `stage` in `--json`).
- **On the website:** the overview shows triage estimates, tagged clearly as triage (a distinct marker, e.g. hollow points, and the word "triage" in the row label and legend), so the whole picture is visible without them being mistaken for full cards.
- **Becoming a full card (phase 2):** a triage card is promoted by building it out under D4, in the same files. The triage version stays in the git history and the card's changelog.
- **Not summed** (VISION.md, Modelling decisions 7), like every other estimate.
