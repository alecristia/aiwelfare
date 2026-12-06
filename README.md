# AI and health, 2026–2031, card by card

How much health could AI cost or save over the next five years? This repository estimates it in DALYs (disability-adjusted life-years), one **card** per risk or benefit, and traces every number to its sources. It is written for ML engineers deciding whether, and where, to work on AI safety.

The question, scope and method are in [`VISION.md`](VISION.md); the binding decisions in [`docs/decisions.md`](docs/decisions.md); where the work stands in [`docs/roadmap.md`](docs/roadmap.md).

## Status: work in progress

The project is in its first phase, a minimum viable product: every card gets a **triage estimate**, an order of magnitude from a handful of parameters. A later phase builds full cards, starting with the ones readers say they need ([`VISION.md`](VISION.md), scope decision 6). No estimate has yet been checked by a person against its sources (the quotes are checked by machine). Please do not cite the numbers yet. Corrections and comments are welcome as issues.

Estimates are never added up across cards (`VISION.md`, Modelling decisions 7).

## Get the code

```
git clone https://github.com/alecristia/aiwelfare.git
cd aiwelfare
uv sync
```

The models, claims and generated cards are all in git, so everything below works from a plain clone. The source documents (mostly papers) are not: the repository may not redistribute them, so [DataLad](https://www.datalad.org/) and git-annex track each one by URL and checksum. To fetch one, install DataLad and run `datalad get sources/<id>`; some are paywalled and will not download.

## What is where

| Folder | Contents |
|---|---|
| `sources/<id>/` | One record per source (`source.yaml`): citation, URL, checksum, author interests |
| `claims/<card>/` | Atomic claims, one YAML file each: a value, its units and conditions, and a short quote with its exact location in the source |
| `models/` | One small Monte Carlo model per card; every parameter names the claims it comes from |
| `cards/` | The hand-written prose of each card (no numbers: every number is generated) |
| `results/<card>/` | Generated cards (`card.md`, `card.json`, `dotplot.svg`), built through `datalad run` so each can be rerun |
| `baselines/` | Global disease burdens (GBD 2023) to compare each card against |
| `src/aiwelfare/` | The Python package and the `aiwelfare` command-line tool |
| `docs/` | Decisions, roadmap, procedures and reference pages |
| `related_work/` | The catalogue of prior estimates and the search log |

## Look at the website

The published draft is at <https://alecristia.github.io/aiwelfare/>. It is rebuilt from `main` on every merge (`.github/workflows/pages.yml`).

To build it locally: the site is generated from the repository and is not committed, so build it first. You need [`uv`](https://docs.astral.sh/uv/).

```
uv run aiwelfare build site
```

Then, either:

- **Read it:** open `site/index.html` in your browser. The overview chart, the card pages and the scope cuts all work this way.
- **Use the explorer** (sliders and the counterfactual switch): browsers do not let a page opened from disk load its own data files, so serve the folder instead:

  ```
  python -m http.server --directory site
  ```

  and open <http://localhost:8000>. The first visit downloads Python for the browser (Pyodide, about 10 MB), which then reruns the repository's own models as you move the sliders. Every number it shows is what the command-line tool prints for the same settings.

The site shows every card with a **global** estimate in `results/`, so it gains cards as they are built. Cards marked **triage** (hollow dots) are order-of-magnitude estimates, not full cards.

## Interrogate the numbers

Everything on the site can be reproduced and questioned from the command line:

```
uv run aiwelfare --help
uv run aiwelfare show risk/bio-misuse          # a card
uv run aiwelfare cruxes risk/bio-misuse        # what moves the estimate most
uv run aiwelfare claims risk/bio-misuse        # every claim, with its source and quote
uv run aiwelfare whatif risk/bio-misuse --set progress_2031=0.5
```

Every command takes `--json`.

## Check the work

```
uv run pytest
uv run aiwelfare validate        # sources and claims against their schemas
uv run aiwelfare check-quotes    # every quote against its source file
```

`check-quotes` reads the source files (see "Get the code"; it reports quotes whose file is absent as unchecked) and, for PDFs, needs `pdftotext` from poppler.

A person also checks the work against its sources, following [`docs/human-check.md`](docs/human-check.md): a full audit of one card, a sample of claims weighted by how much they matter (`uv run aiwelfare sample-check --seed N`), and the assumption that decides each card. Records of each run go in `docs/checks/`.

Questions that need a person, or a domain expert, to settle are listed in `docs/roadmap.md`, under "Open questions for human or expert review".

## Licence

- **Code** (`src/`, `models/`, `tests/`) is under the [Apache License 2.0](LICENSE).
- **Research and data** (claims, source records, baselines, card prose, generated cards and site, `VISION.md`, `docs/`, `related_work/`) are under [Creative Commons Attribution 4.0](LICENSE-CC-BY-4.0.txt) (CC BY 4.0).

Neither licence covers the works cited. Source documents stay under their publishers' terms; the repository tracks them by URL and does not redistribute them. Each claim quotes fewer than 25 words from its source, as a citation. Figures taken from the Global Burden of Disease remain subject to IHME's terms of use.
