# Outreach

- `report.qmd`: the write-up for people the maintainer shares the project with (roadmap, item 9). A [Quarto](https://quarto.org) document: prose, with Python chunks and inline expressions that compute every number, table and figure from the generated cards, the claims, the MIT mapping and fresh model runs (`src/aiwelfare/report.py`, `src/aiwelfare/flowcharts.py`). Edit this file, never `report.md`.
- `report.md`, `report_files/` and `figures/`: the rendered report and its figures, generated. Committed so it can be read on GitHub. Figures are SVG: binary files would be annexed, and GitHub does not hold annexed content. Figure 1's panels b and c are generated too (`flowcharts.py`; the funnel plot's points are invented, and say so). The one exception, `figures/MEDRS_Pyramid_of_evidence_2.png` (Figure 1a, CC BY-SA 4.0, not generated), is kept in git, not the annex, by `figures/.gitattributes`.
- `ea-forum-post.md`: a draft post introducing the repository (not yet posted).

## Cross-references

Sections, tables and figures are numbered by Quarto. Refer to them as `@sec-checks`, `@tbl-estimates` or `@fig-search`, never by a typed number, and give a new section an ID (`{#sec-...}`). `number-headings.lua` writes the section numbers into the Markdown output, which Quarto leaves out.

## Rendering

Needs the Quarto app (`brew install --cask quarto`) and the `report` dependency group (`uv sync --group report`). Render through `datalad run`, so the render is recorded and `datalad rerun` reproduces it:

```
datalad run -m "Render the outreach report" \
  --input docs/outreach/report.qmd --input results --input claims --input sources \
  --input related_work --input src/aiwelfare --input models \
  --output docs/outreach/report.md --output docs/outreach/report_files \
  --output docs/outreach/figures --output docs/outreach/report.pdf \
  "uv run --group report quarto render docs/outreach/report.qmd && uv run --group report quarto render docs/outreach/report.qmd --to pdf"
```

Rebuild the cards first (`aiwelfare rerun`) if their inputs changed: the report reads `results/`. Figure 3 (search flow) takes a few counts from `related_work/search_log.md` by hand (`SEARCH_LOG` in `src/aiwelfare/flowcharts.py`): update them when the log changes. `report.pdf` is rendered in the same `datalad run` (see the command above) and committed, in git rather than the annex (`.gitattributes` here), because the site banner links to it. For a file to share in another format, render it without committing it: `uv run --group report quarto render docs/outreach/report.qmd --to docx`. The PDF needs `rsvg-convert` (`brew install librsvg`; Debian or Ubuntu: `apt install librsvg2-bin`), because Figures 2 and 3 are SVG files that Quarto must convert.
