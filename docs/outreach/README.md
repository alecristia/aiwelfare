# Outreach

- `report.qmd`: the write-up for people the maintainer shares the project with (roadmap, item 9). A [Quarto](https://quarto.org) document: prose, with Python chunks and inline expressions that compute every number and table from the generated cards, the claims, the MIT mapping and fresh model runs (`src/aiwelfare/report.py`). Edit this file, never `report.md`.
- `report.md` and `report_files/`: the rendered report, generated. Committed so it can be read on GitHub.
- `ea-forum-post.md`: a draft post introducing the repository (not yet posted).

## Rendering

Needs the Quarto app (`brew install --cask quarto`) and the `report` dependency group (`uv sync --group report`). Render through `datalad run`, so the render is recorded and `datalad rerun` reproduces it:

```
datalad run -m "Render the outreach report" \
  --input docs/outreach/report.qmd --input results --input claims --input sources \
  --input related_work/mit-ai-risk-repository --input src/aiwelfare --input models \
  --output docs/outreach/report.md --output docs/outreach/report_files \
  "uv run --group report quarto render docs/outreach/report.qmd"
```

Rebuild the cards first (`aiwelfare rerun`) if their inputs changed: the report reads `results/`. For a file to share, render to another format without committing it: `uv run --group report quarto render docs/outreach/report.qmd --to docx` (or `pdf`).
