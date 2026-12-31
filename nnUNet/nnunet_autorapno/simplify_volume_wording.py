#!/usr/bin/env python3
"""Simplify TC/WT labels and drop volume disclaimer notes from reports."""

from __future__ import annotations

import re

TC_FORMULA = "ET + NET + CC"
WT_FORMULA = "ET + NET + CC + ED"
TC_LABEL = f"TC ({TC_FORMULA})"
WT_LABEL = f"WT ({WT_FORMULA})"

SECTION_HEADING = re.compile(
    r"^##\s+(?:7|9)\.\s+Tumor segmentation and quantitative measurements\s*$",
    re.M,
)
NEXT_HEADING = re.compile(r"^##\s+\d+\.", re.M)
SIZE_LINE = re.compile(
    r"(Whole tumor \(WT\) size:.*?anterior-posterior\.)"
    r"(?:\s*Values are model-derived[^.]*\.)?",
    re.I,
)
DISCLAIMER_SENTENCE = re.compile(
    r"(?:"
    r"volumes? are model-derived|"
    r"model-derived|"
    r"derived from automated|"
    r"automated model(?:-derived)?|"
    r"automated computational models|"
    r"automated deep-learning|"
    r"composite totals?|"
    r"composite (?:union |mathematical |model )?|"
    r"not additive|"
    r"must not be (?:added|summed)|"
    r"are not added to|"
    r"do not add them"
    r")",
    re.I,
)
INTRO_LINE = re.compile(
    r"^(?:\*+)?(?:Note:?\s*)?(?:"
    r"All (?:numerical )?values|"
    r"All quantitative|"
    r"All measurements|"
    r"Component volumes|"
    r"Quantitative values|"
    r"Quantities are|"
    r"Volumetric data|"
    r"These quantitative values|"
    r"The following volumetric measurements|"
    r"The measurements below|"
    r"The values in the table below|"
    r"Measurements are automated"
    r").*(?:model|automated|derived).*$",
    re.I,
)
FORMULA_CELL = re.compile(
    r"composite|union|labels?\s*1|TC\s*\+\s*ED|ET\s*\+\s*NET|"
    r"Tumor Core|Whole Tumor",
    re.I,
)


def _split_row(line: str) -> list[str]:
    stripped = line.strip()
    if not stripped.startswith("|"):
        return []
    return [part.strip() for part in stripped.strip("|").split("|")]


def _join_row(cells: list[str]) -> str:
    return "| " + " | ".join(cells) + " |"


def _row_kind(cells: list[str]) -> str | None:
    first = cells[0] if cells else ""
    if re.search(r"\bWT\b|Whole Tumor", first, re.I):
        return "WT"
    if re.search(r"\bTC\b|Tumor Core", first, re.I):
        return "TC"
    return None


def _clean_status_cell(cell: str) -> str:
    cell = re.sub(r"^Model-derived\s+", "", cell, flags=re.I).strip()
    if cell:
        cell = cell[0].upper() + cell[1:]
    return cell


def _relabel_other_cell(cell: str, kind: str) -> str:
    formula = TC_FORMULA if kind == "TC" else WT_FORMULA
    if DISCLAIMER_SENTENCE.search(cell) or FORMULA_CELL.search(cell):
        return formula
    return _clean_status_cell(cell)


def _clean_note_text(text: str) -> str:
    original = text.strip()
    bullet = original.startswith("- ")
    body = original[2:] if bullet else original
    body = re.sub(r"^\*+|\*+$", "", body).strip()
    body = re.sub(r"^(?:Note|Component Notes):?\s*\*?\s*", "", body, flags=re.I)
    body = body.strip("* ").strip()
    sentences = re.split(r"(?<=[.!?])\s+", body)
    kept = []
    for sentence in sentences:
        sentence = sentence.strip().strip("*").strip()
        if not sentence:
            continue
        if DISCLAIMER_SENTENCE.search(sentence):
            continue
        kept.append(sentence)
    if not kept:
        return ""
    cleaned = " ".join(kept)
    if bullet:
        return f"- {cleaned}"
    return f"*Note: {cleaned}*"


def simplify_quantitative_section(section: str) -> str:
    lines = []
    in_component_notes = False
    kept_component_notes = False
    for line in section.splitlines():
        stripped = line.strip()
        if not stripped:
            if lines and lines[-1] != "":
                lines.append("")
            continue
        if re.match(r"^\*?Component Notes:\*?$", stripped, re.I):
            in_component_notes = True
            kept_component_notes = False
            continue
        if stripped.startswith("*Note") or stripped.startswith("Note:") or (
            in_component_notes and stripped.startswith("- ")
        ):
            cleaned = _clean_note_text(stripped)
            if cleaned:
                if in_component_notes and not kept_component_notes:
                    lines.append("*Component Notes:*")
                    kept_component_notes = True
                lines.append(cleaned)
            continue
        in_component_notes = False
        if INTRO_LINE.match(stripped):
            continue
        cells = _split_row(line)
        if cells and not re.match(r"^:?-+:?$", cells[0].replace(" ", "")):
            if cells[0].lower() in {"subregion / composite", "subregion/composite"}:
                cells[0] = "Subregion"
            kind = _row_kind(cells)
            if kind:
                label = TC_LABEL if kind == "TC" else WT_LABEL
                cells[0] = f"**{label}**"
                cells[1:] = [_relabel_other_cell(cell, kind) for cell in cells[1:]]
            else:
                cells[-1] = _clean_status_cell(cells[-1])
            lines.append(_join_row(cells))
            continue
        line = SIZE_LINE.sub(r"\1", line)
        lines.append(line)
    text = "\n".join(lines).strip() + "\n"
    text = re.sub(r"\n{3,}", "\n\n", text)
    return "\n" + text


def simplify_report_wording(text: str) -> str:
    if not text:
        return text
    matches = list(SECTION_HEADING.finditer(text))
    if not matches:
        return SIZE_LINE.sub(r"\1", text)
    pieces = []
    cursor = 0
    for match in matches:
        pieces.append(text[cursor:match.end()])
        rest = text[match.end():]
        next_heading = NEXT_HEADING.search(rest)
        end = match.end() + (next_heading.start() if next_heading else len(rest))
        section = text[match.end():end]
        pieces.append("\n\n" + simplify_quantitative_section(section).rstrip() + "\n\n")
        cursor = end
    pieces.append(text[cursor:])
    return "".join(pieces)
