"""Build the entry-level mapping of the MIT AI Risk Repository v4 to this repo's cards (D3).

Reads the annexed database (sources/slattery-2025-mit-ai-risk-repository-v4), applies each
subdomain's default destination (subdomains.yaml) and the per-entry overrides (entries.yaml),
checks that every override and destination is valid, and writes:

  mapping.csv    one row per risk entry (1,835): key, subdomain, framework, name, destinations,
                 whether the destination is the subdomain default or an override, and why
  summary.json   counts by destination, the entries of each gap, the cards' index entries

Run from the repository root:

  uv run python related_work/mit-ai-risk-repository/build_mapping.py
"""

from __future__ import annotations

import collections
import csv
import json
import sys
from pathlib import Path

import openpyxl
import yaml

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
XLSX = ROOT / "sources/slattery-2025-mit-ai-risk-repository-v4/ai-risk-repository-v4.xlsx"
SCOPE_CUTS = {"loss-of-control", "health-misinformation", "financial-disruption"}
PLAIN = {"not-dalys", "not-mapped", "excluded-by-source"}


def read_entries() -> list[dict]:
    """Risk categories and subcategories, in file order, with keys unique per entry."""
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    rows = list(wb["AI Risk Database v4"].iter_rows(values_only=True))
    header = rows[2]
    seen: collections.Counter = collections.Counter()
    out = []
    for r in rows[3:]:
        d = dict(zip(header, r, strict=True))
        if d["Category level"] not in ("Risk Category", "Risk Sub-Category"):
            continue
        ev = str(d["Ev_ID"])
        seen[ev] += 1
        key = ev if seen[ev] == 1 else f"{ev}#{seen[ev]}"
        sub = " ".join(str(d["Sub-domain"] or "").split())[:3].strip()
        name = " ".join(str(d["Risk category"] or "").split())
        if d["Risk subcategory"]:
            name += " / " + " ".join(str(d["Risk subcategory"]).split())
        out.append({"key": key, "subdomain": sub, "framework": d["QuickRef"], "name": name})
    return out


def check_destination(dest: str, cards: set[str]) -> str | None:
    kind, _, value = dest.partition(":")
    if dest in PLAIN:
        return None
    if kind == "card" and value in cards:
        return None
    if kind == "scope-cut" and value in SCOPE_CUTS:
        return None
    if kind == "gap" and value:
        return None
    return f"unknown destination {dest!r}"


def main() -> int:
    cards = {p.stem for p in (ROOT / "cards").glob("*.md")}
    subdomain_list = yaml.safe_load((HERE / "subdomains.yaml").read_text())["subdomains"]
    subdomains = {s["id"]: s for s in subdomain_list}
    overrides = yaml.safe_load((HERE / "entries.yaml").read_text())["entries"]
    entries = read_entries()

    errors = []
    keys = {e["key"] for e in entries}
    errors += [f"override for unknown entry {k}" for k in overrides if k not in keys]
    for s in subdomains.values():
        for d in s["default"]:
            if m := check_destination(d, cards):
                errors.append(f"subdomain {s['id']}: {m}")
    for k, o in overrides.items():
        for d in o["to"]:
            if m := check_destination(d, cards):
                errors.append(f"entry {k}: {m}")
    missing = sorted({e["subdomain"] for e in entries} - set(subdomains))
    errors += [f"no default for subdomain {m!r}" for m in missing]
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1

    rows = []
    for e in entries:
        if e["key"] in overrides:
            to, basis, why = overrides[e["key"]]["to"], "entry", overrides[e["key"]]["why"]
        else:
            to, basis, why = subdomains[e["subdomain"]]["default"], "subdomain default", ""
        rows.append({**e, "to": " ".join(to), "basis": basis, "why": why})

    with open(HERE / "mapping.csv", "w", newline="") as fh:
        fields = ["key", "subdomain", "framework", "name", "to", "basis", "why"]
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    by_dest: collections.Counter = collections.Counter()
    gaps: dict[str, list[str]] = collections.defaultdict(list)
    index: dict[str, list[str]] = collections.defaultdict(list)
    frameworks: dict[str, set] = collections.defaultdict(set)
    subs: dict[str, collections.Counter] = collections.defaultdict(collections.Counter)
    for r in rows:
        for d in r["to"].split():
            by_dest[d] += 1
            frameworks[d].add(r["framework"].strip())
            subs[d][r["subdomain"].strip() or "none"] += 1
            if d.startswith("gap:"):
                gaps[d[4:]].append(f"{r['key']} {r['framework']}: {r['name']}")
            if d.startswith("card:"):
                index[d[5:]].append(r["key"])
    summary = {
        "source": "slattery-2025-mit-ai-risk-repository-v4",
        "entries": len(rows),
        "entries_by_basis": dict(collections.Counter(r["basis"] for r in rows)),
        "entries_mapping_only_to_gaps": sum(
            all(d.startswith("gap:") for d in r["to"].split()) for r in rows
        ),
        "frameworks": len({r["framework"].strip() for r in rows}),
        "framework_names": sorted({r["framework"].strip() for r in rows}),
        "subdomain_names": {s["id"]: s.get("name", "") for s in subdomain_list},
        "destinations": dict(sorted(by_dest.items(), key=lambda kv: -kv[1])),
        "destination_detail": {
            d: {
                "entries": n,
                "frameworks": len(frameworks[d]),
                "top_subdomains": subs[d].most_common(3),
            }
            for d, n in sorted(by_dest.items(), key=lambda kv: -kv[1])
        },
        "gaps": {g: v for g, v in sorted(gaps.items())},
        "card_index_entries": {c: v for c, v in sorted(index.items())},
    }
    (HERE / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n")
    shown = ("entries", "entries_by_basis", "entries_mapping_only_to_gaps", "destinations")
    print(json.dumps({k: summary[k] for k in shown}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
