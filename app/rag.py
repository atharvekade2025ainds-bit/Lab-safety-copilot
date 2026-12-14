"""
rag.py — Markdown knowledge base loader and retrieval.

Loads data/lab_sops.md, splits it into sections by ## headings,
and retrieves the top-N most relevant sections for a given query
using simple TF-IDF-style term overlap (no external ML libraries needed).
"""

import os
import re
import math
import logging
from functools import lru_cache
from typing import NamedTuple

logger = logging.getLogger(__name__)

SOP_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "lab_sops.md")


class Section(NamedTuple):
    heading: str
    body: str


# ---------------------------------------------------------------------------
# Loading & splitting
# ---------------------------------------------------------------------------

@lru_cache(maxsize=1)
def load_sections() -> list[Section]:
    """
    Parse lab_sops.md into sections split on '## ' headings.
    Any content before the first '## ' heading is treated as preamble and skipped.
    Result is cached after the first call.
    """
    try:
        with open(SOP_PATH, encoding="utf-8") as fh:
            content = fh.read()
    except FileNotFoundError:
        logger.error("SOP file not found at %s", SOP_PATH)
        return []

    # Discard everything before the first ## heading so title/blockquote preambles
    # do not appear as sidebar cards.
    first_section = re.search(r"(?m)^## ", content)
    if first_section:
        content = content[first_section.start():]

    sections: list[Section] = []
    # Split on lines that start a ## heading
    parts = re.split(r"\n(?=## )", content)
    for part in parts:
        lines = part.strip().splitlines()
        if not lines:
            continue
        heading = lines[0].lstrip("#").strip()
        body = "\n".join(lines[1:]).strip()
        if body:
            sections.append(Section(heading=heading, body=body))

    logger.info("Loaded %d SOP sections from %s", len(sections), SOP_PATH)
    return sections


def reload_sections() -> list[Section]:
    """Clear the LRU cache and reload sections from disk."""
    load_sections.cache_clear()
    return load_sections()


def get_all_sops() -> list[dict]:
    """Return all sections as a list of {heading, body} dicts."""
    return [{"heading": s.heading, "body": s.body} for s in load_sections()]


def append_sop(heading: str, body: str) -> None:
    """
    Append a new ## section to lab_sops.md and immediately reload the in-memory cache.
    heading — the text after '## ' (e.g. 'Function Generator — Pre-Use Checklist')
    body    — Markdown content for the section
    """
    block = f"\n\n## {heading}\n\n{body.strip()}\n"
    with open(SOP_PATH, "a", encoding="utf-8") as fh:
        fh.write(block)
    reload_sections()
    logger.info("Appended new SOP section: %r", heading)


def _read_raw() -> str:
    """Read the raw Markdown file content."""
    with open(SOP_PATH, encoding="utf-8") as fh:
        return fh.read()


def _write_atomic(content: str) -> None:
    """Write content to lab_sops.md atomically via a temp file + rename."""
    import tempfile, shutil
    dir_ = os.path.dirname(os.path.abspath(SOP_PATH))
    fd, tmp_path = tempfile.mkstemp(dir=dir_, suffix=".tmp", prefix="lab_sops_")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(content)
        shutil.move(tmp_path, SOP_PATH)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def _split_raw(content: str) -> list[tuple[str, str]]:
    """
    Return a list of (raw_heading_line, raw_block) tuples for every ## section.
    raw_block includes the leading '## <heading>' line.
    """
    # Split keeping delimiters (the ## lines become the first line of each block)
    blocks: list[tuple[str, str]] = []
    parts = re.split(r"(?m)(?=^## )", content)
    for part in parts:
        part = part.rstrip("\n")
        if not part.strip():
            continue
        lines = part.splitlines()
        raw_heading = lines[0].lstrip("#").strip()
        blocks.append((raw_heading, part))
    return blocks


def update_sop(sop_id: int, new_heading: str, new_body: str) -> None:
    """
    Replace the section at zero-based index sop_id with new_heading / new_body.
    Raises IndexError if sop_id is out of range.
    Writes atomically and reloads the in-memory cache.
    """
    content = _read_raw()
    blocks = _split_raw(content)
    if sop_id < 0 or sop_id >= len(blocks):
        raise IndexError(f"sop_id {sop_id} out of range (0–{len(blocks)-1})")

    # Preserve any preamble before the first ## heading
    first_match = re.search(r"(?m)^## ", content)
    preamble = content[: first_match.start()] if first_match else ""

    new_blocks = []
    for i, (_, block) in enumerate(blocks):
        if i == sop_id:
            new_blocks.append(f"## {new_heading}\n\n{new_body.strip()}")
        else:
            new_blocks.append(block)

    new_content = preamble + "\n\n".join(new_blocks) + "\n"
    _write_atomic(new_content)
    reload_sections()
    logger.info("Updated SOP section %d → %r", sop_id, new_heading)


def delete_sop(sop_id: int) -> str:
    """
    Remove the section at zero-based index sop_id.
    Returns the heading of the deleted section.
    Raises IndexError if sop_id is out of range.
    Writes atomically and reloads the in-memory cache.
    """
    content = _read_raw()
    blocks = _split_raw(content)
    if sop_id < 0 or sop_id >= len(blocks):
        raise IndexError(f"sop_id {sop_id} out of range (0–{len(blocks)-1})")

    deleted_heading, _ = blocks[sop_id]

    first_match = re.search(r"(?m)^## ", content)
    preamble = content[: first_match.start()] if first_match else ""

    new_blocks = [block for i, (_, block) in enumerate(blocks) if i != sop_id]
    new_content = preamble + "\n\n".join(new_blocks) + "\n"
    _write_atomic(new_content)
    reload_sections()
    logger.info("Deleted SOP section %d (%r)", sop_id, deleted_heading)
    return deleted_heading


# ---------------------------------------------------------------------------
# Retrieval — TF-IDF term overlap (no external deps)
# ---------------------------------------------------------------------------

_STOP_WORDS = {
    "a", "an", "the", "is", "it", "in", "on", "of", "to", "and", "or",
    "for", "with", "how", "do", "i", "my", "can", "be", "are", "was",
    "what", "when", "why", "which", "this", "that", "if", "not", "no",
}


def _tokenise(text: str) -> list[str]:
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return [t for t in tokens if t not in _STOP_WORDS]


def _tf(tokens: list[str]) -> dict[str, float]:
    freq: dict[str, int] = {}
    for t in tokens:
        freq[t] = freq.get(t, 0) + 1
    total = max(len(tokens), 1)
    return {t: c / total for t, c in freq.items()}


def _idf(term: str, sections: list[Section]) -> float:
    n = len(sections)
    df = sum(1 for s in sections if term in (s.heading + " " + s.body).lower())
    return math.log((n + 1) / (df + 1)) + 1.0


def _score(query_tokens: list[str], section: Section, sections: list[Section]) -> float:
    combined = section.heading + " " + section.body
    sec_tf = _tf(_tokenise(combined))
    score = 0.0
    for token in set(query_tokens):
        if token in sec_tf:
            score += sec_tf[token] * _idf(token, sections)
    return score


def retrieve(query: str, top_n: int = 3) -> str:
    """
    Return the top_n most relevant SOP sections as a single context string.
    Falls back gracefully if no sections are loaded.
    """
    sections = load_sections()
    if not sections:
        return "No SOP knowledge base available."

    query_tokens = _tokenise(query)
    if not query_tokens:
        # Return first section as default context
        s = sections[0]
        return f"## {s.heading}\n{s.body}"

    scored = sorted(
        sections,
        key=lambda s: _score(query_tokens, s, sections),
        reverse=True,
    )
    top = scored[:top_n]
    return "\n\n---\n\n".join(f"## {s.heading}\n{s.body}" for s in top)
