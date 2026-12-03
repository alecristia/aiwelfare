"""Check claim quotes against the source files they cite (CLAUDE.md: quotes are verbatim).

For each claim with a quote, the text of every local file in sources/<source-id>/ (other than
source.yaml) is extracted and searched. Matching ignores differences in whitespace, line-break
hyphenation, typographic quotes and dashes, and letter case; nothing else. A quote is:

    found      it appears in the source text
    missing    the source text was read and the quote is not in it
    unchecked  no readable local file (content not present, or a PDF without `pdftotext`)
"""

from __future__ import annotations

import html
import re
import shutil
import subprocess
from pathlib import Path

TEXT_SUFFIXES = {".txt", ".csv", ".tsv", ".md", ".json", ".yaml", ".yml"}
MARKUP_SUFFIXES = {".html", ".htm", ".xml"}

_TRANSLATE = str.maketrans(
    {
        "‘": "'",
        "’": "'",
        "“": '"',
        "”": '"',
        "–": "-",
        "—": "-",
        "−": "-",
        " ": " ",
        "­": "",  # soft hyphen
        "ﬁ": "fi",
        "ﬂ": "fl",
    }
)


def skeleton(text: str) -> str:
    """Letters and digits only: a looser match that ignores spacing and punctuation."""
    return re.sub(r"[^0-9a-z]", "", text.translate(_TRANSLATE).lower())


def normalise(text: str) -> str:
    text = text.translate(_TRANSLATE)
    text = re.sub(r"(\w)-\s*\n\s*(\w)", r"\1\2", text)  # hyphenation at a line break
    return re.sub(r"\s+", " ", text).strip().lower()


def _markup_to_text(raw: str) -> str:
    raw = re.sub(r"(?is)<(script|style)\b.*?</\1>", " ", raw)
    return html.unescape(re.sub(r"<[^>]+>", " ", raw))


def file_text(path: Path) -> str | None:
    """Plain text of a source file, or None if it cannot be read here."""
    if not path.exists():  # annexed content not present (broken symlink)
        return None
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        exe = shutil.which("pdftotext")
        if not exe:
            return None
        # Reading order and physical layout both, since two-column pages break one or the other.
        texts = []
        for mode in ([], ["-layout"]):
            out = subprocess.run(
                [exe, *mode, str(path), "-"], capture_output=True, text=True, check=False
            )
            if out.returncode == 0:
                texts.append(out.stdout)
        return "\n\f\n".join(texts) if texts else None
    raw = path.read_text(errors="replace")
    if suffix in MARKUP_SUFFIXES:
        return _markup_to_text(raw)
    if suffix in TEXT_SUFFIXES:
        return raw
    return None


def source_files(ds, source_id: str) -> list[Path]:
    """Local files of a source (real tree, then mock/), excluding its source.yaml."""
    out = []
    for base in (ds.root / "sources", ds.root / "mock" / "sources"):
        d = base / source_id
        if d.is_dir():
            out += sorted(p for p in d.iterdir() if p.name != "source.yaml" and not p.is_dir())
    return out


def check(ds, risk: str | None = None) -> list[dict]:
    texts: dict[str, list[str] | None] = {}
    skeletons: dict[str, list[str]] = {}
    rows = []
    for c in sorted(ds.claims.values(), key=lambda c: c["id"]):
        if risk and c["risk"] != risk:
            continue
        if not c.get("quote") or not c.get("source"):
            continue
        sid = c["source"]
        if sid not in texts:
            got = [t for t in (file_text(p) for p in source_files(ds, sid)) if t is not None]
            texts[sid] = [normalise(t) for t in got] or None
            skeletons[sid] = [skeleton(t) for t in got]
        if texts[sid] is None:
            status = "unchecked"
        elif any(normalise(c["quote"]) in t for t in texts[sid]):
            status = "found"
        elif any(skeleton(c["quote"]) in t for t in skeletons[sid]):
            status = "found-loose"  # same letters and digits; spacing or punctuation differ
        else:
            status = "missing"
        rows.append(
            {"claim": c["id"], "source": sid, "status": status, "quote": c["quote"]}
        )
    return rows
