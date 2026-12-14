# Task brief: "Complementary perspectives in previous literature" on every card

**Done 2026-12-14** (branch `card-literature-sections`). Kept for reference. The maintainer chose to store all five levels for all 24 subdomains.

Self-contained brief for a separate session. Decided by the maintainer on 2026-12-14 (`docs/decisions.md`, D18, amendment of 2026-12-14). Work on a fresh branch from `main`; one pull request.

## Why

The site is meant as an entry point to the wider literature, not only to this project's numbers. Each card should send readers to the three bodies of work closest to it, and to their fuller description on the site's "Related work" tab.

## What to change

### 1. Section order on every card (triage now; the same order for D4 full cards later)

After "Why it might be much bigger, or much smaller":
1. **Sources** (moved up from the end).
2. **What a full card would add.**
3. **Complementary perspectives in previous literature** (new parent section, replacing "In the MIT AI Risk Repository"), with three subsections in this order:
   1. **The *Lancet* Commission on 21st-century threats to health.** Same DALY focus, horizon to 2100. Say whether the Commission's "malicious use of AI" figure covers this card's pathway (it lumps AI-designed pathogens, AI in critical infrastructure and related pathways; see `docs/reference/lancet-commission-ai.md` and claims `lancet-commission-ai-*`), and that it gives no breakdown by year or pathway. For cards it does not cover, say so in one sentence. *(Changed 2026-12-14: the matching was withdrawn before merging because it rested on a paraphrase; the cards say it is not yet assessed. Method: `docs/reference/lancet-commission-ai.md`.)*
   2. **Relevant entries in the MIT AI Risk Repository.** The existing section's content (`src/aiwelfare/mit_index.py`, `aiwelfare index risk/<id>`), unchanged apart from its place and heading.
   3. **Related estimates within Saeri et al.** For each of the card's main MIT subdomains, the panel's mean probability over the five severity levels, under "business as usual" and "pragmatic mitigations". State the caveat on the card itself, in plain words: each level mixes deaths, money and intangible harm ("catastrophic" is more than 1 million deaths *or* more than USD 100B *or* civilisation-scale harm), so these ratings cannot be compared with the card's DALYs. Benefit cards (biomedical research) have no Saeri subdomain: say so.

   Each subsection ends with a link to that work's part of the "Related work" tab, and with dig-deeper CLI commands (D4).

### 2. Navigation

Card pages get the same tabs or links as the other views (overview, related work, and the other tabs in `src/aiwelfare/site.py`), so a reader reaches "Related work" without the browser's back button.

### 3. Saeri et al. as claims

Before the card section can show Saeri's numbers, they must be claims (CLAUDE.md, "Never invent a number").
- Sources are registered and fetchable: `sources/saeri-2026-delphi-ai-risks` (paper) and `sources/saeri-2026-delphi-ai-risks-data` (OSF zip). The data are `severity_aggregate` in `safe_for_osf/delphi_snapshot.rds`: per `risk_number`, `scenario` (`bau`, `pm`) and `level`, the panel's mean `pct` with a bootstrap 95% CI. `meta$risks` maps `risk_number` to the MIT `taxonomy_id`. Read it with `Rscript --vanilla` from outside the unzipped folder (do not run its `.Rprofile` or scripts), through `datalad run` so the extraction is reproducible.
- Store them as a reference set like the *Lancet* one: `claims/saeri-delphi/` (risk ID `saeri-delphi`, not a card). One claim per subdomain × scenario × level would be 240; keep only the subdomains that cards point to (about 4.1, 4.2, 5.1, 6.1, 6.2, 6.6, 3.1, 7.3, 1.2), and decide with the maintainer whether to store all five levels or only "severe" and "catastrophic". Each claim: value as `interval` with `mid` and `kind: ci95`; locator naming the R object, row and column; quote = the column name (a data file has no prose, as in `environmental-footprint-035`).
- Which subdomains a card shows: the card's top subdomains from the MIT mapping (`index_entries.top_subdomains` in `results/<id>/card.json`). Subdomain 4.0 (domain-level entries) is not in Saeri's survey.

### 4. "Related work" tab

Fill the Saeri et al. placeholder in `docs/related-work-tab.md` (and the site section it feeds): what the study asked, the scale and its caveat, and that the comparison with the cards is qualitative only. Background for the wording: `docs/outreach/notes-validation.md`, section 2. Make sure each of the three works has an anchor the cards can link to.

## Done when

- every card's generated `card.md` and site page show the new order and the three subsections with working links;
- tests cover the order, the links, and a card with no Saeri subdomain;
- `uv run pytest`, `uv run aiwelfare validate`, `uv run aiwelfare check-quotes` pass; cards rebuilt with `aiwelfare rerun` (D1); site rebuilt and checked by eye;
- `docs/roadmap.md` updated and the D18 amendment's "not yet implemented" removed.
