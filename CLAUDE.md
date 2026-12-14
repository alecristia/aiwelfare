# CLAUDE.md

Guidance for coding agents (Claude Code and others) working in this repository.

## What this project is

This repo estimates the health impact of AI over the next five years (2026–2031), in DALYs, risk by risk and benefit by benefit, with every number traceable to its sources. Its readers are ML engineers deciding whether, and where, to work on AI safety.

## Read before working

1. **`VISION.md`.** The question, scope, sources, modelling approach, and the limitations of each choice. Read it before any change that touches scope, sources or method.
2. **`docs/decisions.md`.** Binding implementation decisions (D1, D2, …). Follow them. If a task conflicts with a decision, **stop and say so**: propose an edit to `docs/decisions.md` instead of working around it.
3. **`docs/roadmap.md`.** The nine cards and the scope cuts, what is being worked on now, and what is parked.
4. **`docs/examples/risk-card-bio-misuse.md`.** The reference format for risk cards and the proposed `aiwelfare` CLI commands.

Do not copy content from these files into this one; point to them.

## Current status

**Two phases (2026-12-04; VISION.md, scope decision 6): phase 1, now, ends at a triage estimate (D18) for every card; full cards (D4) are phase 2, later.** **Milestone 1 done (2026-11-27); all nine triage cards built (2026-12-04).** The package, schemas and CLI exist and are tested. No full card is published; the D4 renderer is tested on the environmental-footprint card's prose (fixture `as_full_card`). All nine cards have triage estimates (D18) in `results/`: bio misuse, chatbots and mental health, autonomous vehicles, labour displacement, cyberattacks (2026-12-04, hospital ransomware only), conflict and power concentration (2026-12-04), faster biomedical research (2026-12-04, AI-discovered drugs only), clinical AI (2026-12-04, finished as triage; diagnostics not modelled), environmental footprint (2026-12-04, global, air pollution only; it replaced the US-only air-pollution card). The invented mock data was removed on 2026-12-03 (D13, retired). The plan is nine cards defined top-down (D2) with global GBD risk-factor baselines (D16); see `docs/roadmap.md`, section "Pick up here". The website is integrated: `uv run aiwelfare build site`, then open `site/index.html`. A draft is published on GitHub Pages from `main` (2026-12-06, D8), with a draft banner until the human check. The human check is written (`docs/human-check.md`; records in `docs/checks/`; its rationale and the maintainer's decisions (2026-12-14) in `docs/checking.md`). The MIT AI Risk Repository mapping (D3) is done. The check started on 2026-12-14 and was paused (`docs/checks/2026-12-14.md`): first Saeri et al. as triangulation, a traceability pass on the CLI and site, and a redesigned claim check with double extraction; then the check resumes, before the outreach report circulates (`docs/roadmap.md`, "Pick up here"). Run `uv run aiwelfare --help`; run `uv run pytest`, `uv run aiwelfare validate` and `uv run aiwelfare check-quotes` before committing.

Self-contained task briefs for separate sessions live in `docs/tasks/`.

## Layout

```
sources/<id>/       source.yaml + the file, tracked by DataLad (D1, D15; procedure: docs/sources.md)
claims/<risk-id>/   Atomic claims as YAML, one file per claim
baselines/          Health baselines as <id>.yaml: global GBD risk factors (D16), GBD as a DataLad subdataset (none yet)
models/<risk_id>.py One model per card (snake_case module, kebab-case risk ID), declared parameters
cards/<risk-id>.md  Hand-written prose for each card (frontmatter + plain-language sections)
results/<risk-id>/  Generated card.md, dotplot.svg, card.json. Only via `aiwelfare rerun` (datalad run)
src/aiwelfare/      Python package and CLI (schema/, data.py, engine.py, card.py, dotplot.py, cli.py)
site/               Generated static website: `aiwelfare build site` (not committed; open site/index.html). Never hand-edited
docs/               VISION-level docs, decisions, roadmap, examples, related work; docs/tasks/ for task briefs
related_work/       Prior-work catalogue and search log
tests/
```

## Hard rules

### Numbers and evidence
- **Never invent a number.** Every numeric input traces to one or more claim IDs.
- If a model needs a value that no source gives, record it as a claim of type `assumption` with a written rationale. It shows up flagged on the card.
- **No invented data in the repo** (D13, retired 2026-12-03): the schemas reject the old `mock` field. Illustrative documents (e.g. `docs/examples/`) and test fixtures that use made-up numbers must say so visibly.
- **Every quote is checked mechanically** against its source with `aiwelfare check-quotes` (needs `pdftotext` for PDFs).
- **Claims are atomic.** Each claim records:
  - source ID and an exact locator (page, section, table)
  - a short supporting quote **under 25 words**; paraphrase anything longer
  - value or distribution, units, conditions, time window
  - evidence type, evidence basis (measured / modelled / expert judgement / speculation) and author interests (see VISION.md, Sources)
- **Extraction separate from judgement.** Claims record what a source *says*. How claims are combined lives in models, never in claim files.

### Provenance and reproducibility (D1)
- **Add sources with `datalad download-url`**, which records the URL and checksum.
- **Push with `datalad push --to origin`, never `git push` alone** (this includes before `gh pr create`). It sends the branch and the `git-annex` branch, which holds every source's URL and checksum. `origin` is `annex-ignore`, so no file is uploaded. Without it, other clones cannot fetch any source added since the last such push (this happened from 2026-11-27 to 2026-12-06; `docs/sources.md`, section 5).
- **Do not commit content the repo may not redistribute** (most papers, IHME data). Track it by URL and checksum only.
- **Anything that produces published numbers runs through `datalad run`.** Use fixed random seeds.
- **Never hand-edit generated files** (cards, site, results). Change the inputs and regenerate.

### Modelling (VISION.md, Modelling decisions)
- Models use Monte Carlo uncertainty propagation in NumPy: probability × severity, with distributions fitted to claims. **No Bayesian inference** in v1.
- Every model declares its parameters: name, distribution, claim IDs, description. Sliders and the `cruxes` command are generated from these declarations.
- Every result is labelled with its counterfactual (no modern AI / frozen at 2026 / only open models advance).
- **Scope:** DALYs only, 2026–2031, global, and scale only. Card and baseline estimates are never summed (VISION.md, Modelling decisions 7). **No tractability or neglectedness judgements**, including in the "kinds of work" sections, which describe work and never rate it.

### Interfaces
- Risk cards follow D4 exactly. Every section ends with "dig deeper" CLI commands.
- Every CLI command supports `--json`. The website must not compute anything the CLI cannot reproduce (D10).
- The site is static, with no server (D8). There is no built-in chatbot (D9).

## Ask the maintainer before

- adding, merging or splitting a risk card (check the D2 criteria first)
- changing counterfactual definitions, the time window, or the unit
- changing any decision in `docs/decisions.md`
- adding a heavy dependency or a new external service
- modifying a source file or claim that has already been published

## Conventions

- Python ≥ 3.11, managed with `uv`. Lint and format with `ruff`. Test with `pytest`.
- Claim, source and baseline files are YAML, validated against the schemas in `src/aiwelfare/schema/`.
- Commit messages say *why* an estimate changed, not just what. Cards' changelogs and `aiwelfare log` are generated from them.
