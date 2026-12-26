#!/usr/bin/env python3
"""Render each named report as a publication-style PNG with 8-point type."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
NNUNET_ROOT = SCRIPT_DIR.parent
GEMINI_ROOT = NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "gemini"
OUTPUT_ROOT = NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "report_figures"

SUBJECTS = [
    "BraTSPED_00002",
    "BraTSPED_00003",
    "BraTSPED_00005",
    "BraTSPED_00010",
    "BraTSPED_00017",
    "BraTSPED_00028",
    "BraTSPED_00029",
    "BraTSPED_00032",
    "BraTSPED_00039",
]

DPI = 300
FONT_PT = 8
PAGE_WIDTH_IN = 7.2
MARGIN_IN = 0.28
PAD_IN = 0.22
LINE_GAP = 1.28
BORDER = 2

FONT_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
FONT_ITAL = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"


def pt_to_px(pt: float) -> int:
    return max(1, int(round(pt * DPI / 72.0)))


def clean_inline(text: str) -> str:
    text = text.replace("**", "")
    text = text.replace("__", "")
    text = text.replace("`", "")
    text = re.sub(r"\$\\+text\{([^}]+)\}\$", r"\1", text)
    text = re.sub(r"\\+text\{([^}]+)\}", r"\1", text)
    text = re.sub(r"\$([^$]+)\$", r"\1", text)
    text = text.replace("\\(", "").replace("\\)", "")
    text = text.replace("$", "")
    text = text.replace("---", "")
    text = text.replace("*", "")
    return text.strip()


EXAM_LINE = (
    "T1-weighted native (T1n), post-contrast T1-weighted (T1c), "
    "T2-weighted (T2w), and T2-FLAIR (T2f)."
)
VOLUME_ROWS = [
    ("ET", "Enhancing tumor"),
    ("NET", "Non-enhancing tumor"),
    ("CC", "Cystic / necrotic component"),
    ("ED", "Perilesional edema"),
    ("TC", "Tumor core"),
    ("WT", "Whole tumor"),
]
COMPACT_FINDINGS = {
    "BraTSPED_00002": "Left thalamic well-circumscribed T2/FLAIR-hyperintense mass with subtle focal enhancement and negligible surrounding edema.",
    "BraTSPED_00003": "Well-circumscribed intensely enhancing frontoparietal mass with minimal surrounding edema; laterality requires radiologist confirmation.",
    "BraTSPED_00005": "Midline third-ventricular and hypothalamic intensely enhancing mass with obstructive hydrocephalus.",
    "BraTSPED_00010": "Left-predominant bithalamic T2/FLAIR-hyperintense mass with minimal enhancement and ventricular mass effect.",
    "BraTSPED_00017": "Right temporal rim-enhancing mass with a non-enhancing core and surrounding white-matter edema.",
    "BraTSPED_00028": "Left deep white-matter rim-enhancing mass with a necrotic core and extensive surrounding edema.",
    "BraTSPED_00029": "Left thalamic solid-cystic mass with thick peripheral enhancement and minimal surrounding edema.",
    "BraTSPED_00032": "Right parieto-occipital rim-enhancing mass with necrotic core and surrounding edema.",
    "BraTSPED_00039": "Brainstem-centered infiltrative mass with central cavitation, minimal enhancement, and obstructive hydrocephalus.",
}


def load_volumes(subject: str) -> dict[str, float]:
    path = GEMINI_ROOT / subject / "prepared" / "case_summary.json"
    data = json.loads(path.read_text())
    summary = data.get("tumor_component_summary") or {}
    volumes = {}
    for key, _ in VOLUME_ROWS:
        volumes[key] = float(summary[key]["volume_ml"])
    return volumes


def prepare_report_text(subject: str, text: str) -> str:
    lines = text.splitlines()
    output = []
    section = None
    skip_section_body = False
    for line in lines:
        if line.startswith("# "):
            output.append("# Brain MRI Report")
            continue
        if line.lower().startswith("**status:**") or line.lower().startswith("status:"):
            continue
        if line.startswith("## "):
            section = line[3:].strip()
            skip_section_body = section.startswith("7.")
            output.append(line)
            if skip_section_body:
                volumes = load_volumes(subject)
                output.append("")
                output.append("| Component | Volume (mL) |")
                output.append("| :--- | ---: |")
                for key, label in VOLUME_ROWS:
                    output.append(f"| {key}: {label} | {volumes[key]:.3f} |")
                output.append("")
                output.append(
                    "*Volumes are model-derived. TC and WT are composite totals and are not added to component volumes.*"
                )
                output.append("")
                output.append("---")
            continue
        if skip_section_body:
            continue
        if section and section.startswith("1."):
            if not line.strip() or line.strip() == "---":
                output.append(line)
            elif line.startswith("- ") or line.startswith("* ") or "sequence" in line.lower() or "supplied" in line.lower() or "T1" in line or "T2" in line:
                if not any(item == EXAM_LINE for item in output[-3:]):
                    output.append(EXAM_LINE)
            else:
                output.append(line)
            continue
        if section and section.startswith("10.") and re.search(
            r"reference[- ]report comparison", line, re.I
        ):
            continue
        output.append(line)
    return "\n".join(output).strip() + "\n"


def split_sections(text: str) -> dict[str, str]:
    sections = {}
    current = None
    lines = []
    for raw in text.splitlines():
        if raw.startswith("## "):
            if current is not None:
                sections[current] = "\n".join(lines).strip()
            current = raw[3:].strip()
            lines = []
            continue
        if current is not None:
            lines.append(raw)
    if current is not None:
        sections[current] = "\n".join(lines).strip()
    return sections


def section_by_prefix(sections: dict[str, str], prefix: str) -> str:
    for heading, body in sections.items():
        if heading.startswith(prefix):
            return body
    return ""


def first_sentence(text: str) -> str:
    cleaned = clean_inline(re.sub(r"\s+", " ", text.replace("\n", " ")))
    cleaned = cleaned.strip(" \"'")
    match = re.search(r"(.+?[.!?])(?:\s|$)", cleaned)
    return match.group(1).strip() if match else cleaned


def compact_grade(text: str) -> str:
    cleaned = clean_inline(re.sub(r"\s+", " ", text.replace("\n", " "))).strip(" \"'")
    sentences = re.findall(r"[^.!?]+[.!?]", cleaned) or [cleaned]
    preferred = None
    for sentence in sentences:
        lowered = sentence.lower()
        if any(
            key in lowered
            for key in (
                "who",
                "cannot be estimated",
                "cannot be reliably estimated",
                "higher-grade",
                "lower-grade",
            )
        ):
            preferred = sentence.strip()
            break
    grade = preferred or (sentences[0].strip() if sentences else cleaned)
    if "who grade withheld" not in grade.lower():
        grade = f"{grade} WHO grade withheld."
    return grade


def impression_lines(text: str) -> list[str]:
    items = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if re.match(r"^\d+\.\s+", stripped):
            items.append(clean_inline(stripped))
        if len(items) == 3:
            break
    if items:
        return items
    sentence = first_sentence(text)
    return [sentence] if sentence else []


def compact_findings(subject: str, findings_text: str) -> str:
    if subject in COMPACT_FINDINGS:
        return COMPACT_FINDINGS[subject]
    for raw in findings_text.splitlines():
        stripped = raw.strip().lstrip("-* ").strip()
        if stripped:
            return first_sentence(stripped)
    return first_sentence(findings_text)


def volumes_from_prepared_report(text: str, subject: str) -> dict[str, float]:
    volumes = {}
    sections = split_sections(text)
    for raw in section_by_prefix(sections, "7.").splitlines():
        if not raw.startswith("|"):
            continue
        cells = [clean_inline(cell) for cell in raw.strip("|").split("|")]
        if len(cells) < 2 or cells[0].lower().startswith("component"):
            continue
        key = cells[0].split(":", 1)[0].strip()
        if key in {row[0] for row in VOLUME_ROWS}:
            volumes[key] = float(cells[1])
    if len(volumes) == len(VOLUME_ROWS):
        return volumes
    return load_volumes(subject)


def prepare_compact_report_text(subject: str, prepared_text: str) -> str:
    sections = split_sections(prepared_text)
    volumes = volumes_from_prepared_report(prepared_text, subject)
    type_text = clean_inline(re.sub(r"\s+", " ", section_by_prefix(sections, "4.").replace("\n", " ")))
    grade_text = compact_grade(section_by_prefix(sections, "6.")).replace(" WHO grade withheld.", "").strip()
    summary = first_sentence(section_by_prefix(sections, "9."))
    lines = [
        "# Brain MRI Report",
        f"Subject/Case ID: {subject}",
        "",
        "## 2. Findings",
        compact_findings(subject, section_by_prefix(sections, "2.")),
        "",
        "## 3. Impression",
    ]
    lines.extend(impression_lines(section_by_prefix(sections, "3.")))
    lines.extend(
        [
            "",
            "## 4. Type / 6. Grade",
            type_text,
            "Radiologic impression; WHO grade withheld.",
            grade_text,
            "",
            "## 7. Tumor segmentation and quantitative measurements",
            "",
            "| Component | Volume (mL) |",
            "| :--- | ---: |",
        ]
    )
    for key, label in VOLUME_ROWS:
        lines.append(f"| {key}: {label} | {volumes[key]:.3f} |")
    lines.extend(["", "## 9. Summary", summary, ""])
    return "\n".join(lines)


def parse_report(text: str) -> list[dict]:
    blocks = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line or line.strip() == "---":
            blocks.append({"kind": "spacer", "text": ""})
            continue
        if line.startswith("# "):
            blocks.append({"kind": "title", "text": clean_inline(line[2:])})
            continue
        if line.startswith("## "):
            blocks.append({"kind": "heading", "text": clean_inline(line[3:])})
            continue
        if line.startswith("### "):
            blocks.append({"kind": "subheading", "text": clean_inline(line[4:])})
            continue
        if line.startswith("|"):
            if re.match(r"^\|\s*:?-{3,}", line.replace(" ", "")) or set(line) <= {"|", "-", ":", " "}:
                continue
            cells = [clean_inline(cell) for cell in line.strip("|").split("|")]
            blocks.append({"kind": "table", "cells": cells, "text": "   ".join(cells)})
            continue
        stripped = line.lstrip()
        indent = 1 if line.startswith("  ") or line.startswith("\t") else 0
        if stripped.startswith("- "):
            blocks.append({"kind": "bullet", "text": clean_inline(stripped[2:]), "indent": indent})
            continue
        if re.match(r"^\d+\.\s+", stripped):
            blocks.append({"kind": "number", "text": clean_inline(stripped), "indent": indent})
            continue
        if stripped.startswith("*") and stripped.endswith("*") and not stripped.startswith("**"):
            blocks.append({"kind": "note", "text": clean_inline(stripped.strip("*"))})
            continue
        blocks.append({"kind": "body", "text": clean_inline(line)})
    return blocks


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    if not text:
        return [""]
    words = text.split()
    lines = []
    current = ""
    for word in words:
        trial = word if not current else f"{current} {word}"
        if font.getlength(trial) <= max_width:
            current = trial
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines or [""]


def render_report(subject: str, report_text: str, output_path: Path) -> Path:
    font_px = pt_to_px(FONT_PT)
    font = ImageFont.truetype(FONT_REG, font_px)
    bold = ImageFont.truetype(FONT_BOLD, font_px)
    italic = ImageFont.truetype(FONT_ITAL, font_px)
    line_h = int(round(font_px * LINE_GAP))

    page_w = int(round(PAGE_WIDTH_IN * DPI))
    margin = int(round(MARGIN_IN * DPI))
    pad = int(round(PAD_IN * DPI))
    text_w = page_w - 2 * margin - 2 * pad

    blocks = parse_report(report_text)
    draw_items = []
    table_w = text_w
    col1_w = int(text_w * 0.72)
    row_h = int(line_h * 1.2)
    for block in blocks:
        kind = block["kind"]
        if kind == "spacer":
            draw_items.append({"kind": "spacer"})
            continue
        if kind == "table":
            draw_items.append({"kind": "table", "cells": block["cells"]})
            continue
        use_font = bold if kind in {"title", "heading", "subheading"} else italic if kind == "note" else font
        prefix = ""
        indent_px = 0
        if kind == "bullet":
            prefix = "• "
            indent_px = int(0.18 * DPI) + block.get("indent", 0) * int(0.16 * DPI)
        elif kind == "number":
            indent_px = int(0.08 * DPI)
        wrapped = wrap_text(prefix + block["text"], use_font, text_w - indent_px)
        for line in wrapped:
            draw_items.append(
                {"kind": kind, "text": line, "font": use_font, "indent": indent_px}
            )

    content_h = 0
    for item in draw_items:
        if item["kind"] == "spacer":
            content_h += int(line_h * 0.45)
        elif item["kind"] == "table":
            content_h += row_h
        else:
            content_h += line_h
            if item["kind"] in {"title", "heading"}:
                content_h += int(line_h * 0.15)

    page_h = content_h + 2 * margin + 2 * pad + 8
    image = Image.new("RGB", (page_w, page_h), "white")
    draw = ImageDraw.Draw(image)
    box = [margin, margin, page_w - margin, page_h - margin]
    draw.rounded_rectangle(box, radius=18, outline=(90, 90, 90), width=BORDER)

    y = margin + pad
    x0 = margin + pad
    for item in draw_items:
        kind = item["kind"]
        if kind == "spacer":
            y += int(line_h * 0.45)
            continue
        if kind in {"title", "heading"}:
            y += int(line_h * 0.15)
        if kind == "table":
            cells = item["cells"]
            left = cells[0] if cells else ""
            right = cells[1] if len(cells) > 1 else ""
            is_header = left.lower().startswith("component")
            fill = (232, 238, 244) if is_header else (255, 255, 255)
            draw.rectangle([x0, y, x0 + table_w, y + row_h], fill=fill, outline=(120, 120, 120), width=1)
            draw.line([x0 + col1_w, y, x0 + col1_w, y + row_h], fill=(120, 120, 120), width=1)
            text_font = bold if is_header else font
            text_y = y + max(2, (row_h - font_px) // 2)
            draw.text((x0 + 12, text_y), left, font=text_font, fill=(20, 20, 20))
            right_w = text_font.getlength(right)
            draw.text((x0 + table_w - 12 - right_w, text_y), right, font=text_font, fill=(20, 20, 20))
            y += row_h
            continue
        draw.text((x0 + item["indent"], y), item["text"], font=item["font"], fill=(20, 20, 20))
        y += line_h

    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, dpi=(DPI, DPI))
    return output_path


def discover_named_reports() -> list[str]:
    subjects = []
    if not GEMINI_ROOT.is_dir():
        return subjects
    for case_dir in sorted(GEMINI_ROOT.iterdir()):
        report_path = case_dir / "generated" / f"{case_dir.name}.md"
        if report_path.is_file():
            subjects.append(case_dir.name)
    return subjects


def parse_args():
    parser = argparse.ArgumentParser(
        description="Render named reports as publication-style PNG figures."
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--subject", help="Render one subject.")
    group.add_argument("--subjects", nargs="+", help="Render selected subjects.")
    group.add_argument(
        "--all",
        action="store_true",
        help="Render every subject that already has a named report.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if args.subject:
        subjects = [args.subject]
    elif args.subjects:
        subjects = args.subjects
    elif args.all:
        subjects = discover_named_reports()
    else:
        subjects = list(SUBJECTS)

    if not subjects:
        raise SystemExit("No named reports found to render.")

    written = []
    for subject in subjects:
        report_path = GEMINI_ROOT / subject / "generated" / f"{subject}.md"
        if not report_path.is_file():
            raise SystemExit(f"Named report not found: {report_path}")
        source_text = report_path.read_text()
        report_text = prepare_report_text(subject, source_text)
        figure_path = OUTPUT_ROOT / f"{subject}_report.png"
        render_report(subject, report_text, figure_path)
        local_copy = report_path.with_name(f"{subject}_report.png")
        local_copy.write_bytes(figure_path.read_bytes())
        compact_text = prepare_compact_report_text(subject, report_text)
        compact_path = OUTPUT_ROOT / f"{subject}_report_compact.png"
        render_report(subject, compact_text, compact_path)
        compact_copy = report_path.with_name(f"{subject}_report_compact.png")
        compact_copy.write_bytes(compact_path.read_bytes())
        written.append(figure_path)
        written.append(compact_path)
        print(f"{subject}: {figure_path}")
        print(f"{subject}: {compact_path}")
    print(f"Wrote {len(written)} report figures to {OUTPUT_ROOT}")


if __name__ == "__main__":
    main()
