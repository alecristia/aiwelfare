# AI and health, 2026–2031, card by card

How much health could AI cost or save over the next five years? This repository estimates it in DALYs (disability-adjusted life-years), one **card** per risk or benefit, and traces every number to its sources. It is written for ML engineers deciding whether, and where, to work on AI safety.

The question, scope and method are in [`VISION.md`](VISION.md); the binding decisions in [`docs/decisions.md`](docs/decisions.md); where the work stands in [`docs/roadmap.md`](docs/roadmap.md).

## Look at the website

The site is generated from the repository and is not committed, so build it first. You need [`uv`](https://docs.astral.sh/uv/).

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

Questions that need a person, or a domain expert, to settle are listed in `docs/roadmap.md`, under "Open questions for human or expert review".
