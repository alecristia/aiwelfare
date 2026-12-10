# AI and health, 2026–2031, card by card

How much health could AI cost or save over the next five years? This repository estimates it in DALYs (disability-adjusted life-years), one **card** per risk or benefit, and traces every number to its sources. It is written for ML engineers deciding whether, and where, to work on AI safety.

The question, scope and method are in [`VISION.md`](VISION.md); the binding decisions in [`docs/decisions.md`](docs/decisions.md); where the work stands in [`docs/roadmap.md`](docs/roadmap.md).

## Status: work in progress

The project is in its first phase, a minimum viable product: every card gets a **triage estimate**, an order of magnitude from a handful of parameters. A later phase builds full cards, starting with the ones readers say they need ([`VISION.md`](VISION.md), scope decision 6). No estimate has yet been checked by a person against its sources (the quotes are checked by machine). Please do not cite the numbers yet. Corrections and comments are welcome as issues.

Estimates are never added up across cards (`VISION.md`, Modelling decisions 7).

## Get the code

### What you need

| Tool | Needed for | Install (macOS, [Homebrew](https://brew.sh)) |
|---|---|---|
| [`uv`](https://docs.astral.sh/uv/) | Everything: it installs Python ≥ 3.11 and the package's dependencies | `brew install uv` (other systems: `curl -LsSf https://astral.sh/uv/install.sh \| sh`) |
| [DataLad](https://www.datalad.org/) ≥ 1.0 and git-annex | Fetching source documents; rebuilding cards (`aiwelfare rerun` runs through `datalad run`) | `brew install datalad` (also installs git-annex) |
| `pdftotext` (poppler) | `aiwelfare check-quotes` on PDF sources | `brew install poppler` |

On Debian or Ubuntu, use `apt install git-annex poppler-utils`, and install DataLad with `uv tool install datalad`.

All in one go on macOS:

```
brew install uv datalad poppler
```

Check that an old DataLad doesn't come first on your `PATH`: `datalad --version` should print 1.x or later. If it doesn't, `which -a datalad` lists every copy.

### Clone and install

```
git clone https://github.com/alecristia/aiwelfare.git
cd aiwelfare
uv sync                  # creates .venv with Python ≥ 3.11, the package and the dev tools (pytest, ruff)
datalad get sources      # fetches the source documents that can be downloaded; see below for the rest
```

Then check that everything works (see "Check the work" below):

```
uv run pytest && uv run aiwelfare validate && uv run aiwelfare check-quotes
```

Prefix every command with `uv run` (e.g. `uv run aiwelfare --help`), or run `source .venv/bin/activate` once per shell and drop the prefix.

### What a plain clone has, and what it lacks

The models, claims and generated cards are all in git, so everything else in this README works from a plain clone. The source documents (mostly papers) are not in git. The repository may not redistribute them, so DataLad and git-annex record each one by URL and checksum. Those records live in the `git-annex` branch, which is pushed to GitHub. The files themselves never are: `origin` is set to `annex-ignore`. There are two ways to get a file:

- **From its URL:** `datalad get sources/<id>`. This works for open-access sources whose publisher allows scripted downloads. Paywalled sources, and some publishers that block scripts (e.g. IOP, The Lancet), fail. For those, download the file in a browser, then check it against the recorded checksum and add it: `git annex reinject --known <downloaded-file>`. A file whose checksum doesn't match is refused, so you can't add the wrong version by mistake.
- **From another of your own clones that has it** (a private copy between your own machines, not redistribution):

  ```
  git remote add laptop <user>@<host>:<path-to-its-clone>   # needs SSH access to that machine
  datalad get -s laptop sources
  ```

`check-quotes` lists the quotes whose file is missing as unchecked, so it still runs on a partial set.

`baselines/gbd` is a placeholder for a GBD subdataset that does not exist yet. It stays empty, and nothing needs it.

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

The published draft is at <https://acristia.org/aiwelfare/>. It is rebuilt from `main` on every merge (`.github/workflows/pages.yml`).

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
uv run aiwelfare stress all                    # does each verdict survive its own speculation?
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

## Contribute

Corrections and comments are welcome as [issues](https://github.com/alecristia/aiwelfare/issues). To propose a change yourself (a new source, a corrected claim, a different assumption), use a fork and a pull request:

1. Fork the repository on GitHub, then clone **your fork** instead of the URL in "Get the code":

   ```
   git clone https://github.com/<your-username>/aiwelfare.git
   cd aiwelfare
   git config remote.origin.annex-ignore true   # GitHub stores git only, never annexed files
   uv sync
   ```

2. Work on a branch: `git switch -c <short-topic>`.
3. The repository uses [DataLad](https://www.datalad.org/) (see "Get the code"). Add sources with `datalad download-url`, following [`docs/sources.md`](docs/sources.md), which also gives the rules for claims. Save your work with `datalad save -m "<why the estimate changed>"`, so files that go to the annex are handled correctly.
4. Run the three checks under "Check the work" before every commit.
5. Push to your fork with

   ```
   datalad push --to origin
   ```

   and never with `git push` alone. DataLad sends your branch **and** the `git-annex` branch, which records the URL and checksum of every source you added. Plain `git push` leaves that branch behind, and the maintainer then cannot fetch your sources. No source file is uploaded either way.
6. Open a pull request from your branch to `alecristia/aiwelfare`, `main`. Say why the estimate should change.

## Licence

- **Code** (`src/`, `models/`, `tests/`) is under the [Apache License 2.0](LICENSE).
- **Research and data** (claims, source records, baselines, card prose, generated cards and site, `VISION.md`, `docs/`, `related_work/`) are under [Creative Commons Attribution 4.0](LICENSE-CC-BY-4.0.txt) (CC BY 4.0).

Neither licence covers the works cited. Source documents stay under their publishers' terms; the repository tracks them by URL and does not redistribute them. Each claim quotes fewer than 25 words from its source, as a citation. Figures taken from the Global Burden of Disease remain subject to IHME's terms of use.
