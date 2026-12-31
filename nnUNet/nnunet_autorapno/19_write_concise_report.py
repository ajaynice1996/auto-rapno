#!/usr/bin/env python3
"""Write a concise all-section report and PDF from each named report.

The full named report is left unchanged. This script condenses that report into
a shorter version with the same sections, including a radiology-style Findings
paragraph. It does not call Gemini and does not use the radiologist report.
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
NNUNET_ROOT = SCRIPT_DIR.parent
GEMINI_ROOT = NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "gemini"
OUTPUT_ROOT = NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "report_figures"

DPI = 150
PAGE_WIDTH_IN = 8.5
PAGE_HEIGHT_IN = 11.0
MARGIN_IN = 0.55
FONT_PT = 11
LINE_GAP = 1.08
FONT_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"

SECTIONS = [
    (1, "Examination and available data"),
    (2, "Findings"),
    (3, "Impression"),
    (4, "Type"),
    (5, "Characterization"),
    (6, "Grade"),
    (7, "Tumor segmentation and quantitative measurements"),
    (8, "Anatomical distribution / spatial overlap"),
    (9, "Summary"),
    (10, "Any other"),
    (11, "Review checklist"),
]
VOLUME_KEYS = ("ET", "NET", "CC", "ED", "TC", "WT")


def load_short_module():
    spec = importlib.util.spec_from_file_location(
        "short_findings", SCRIPT_DIR / "18_write_short_findings.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SHORT = load_short_module()


def load_case_summary(subject: str) -> dict:
    path = GEMINI_ROOT / subject / "prepared" / "case_summary.json"
    if not path.is_file():
        return {}
    return json.loads(path.read_text())


def first_sentence(text: str, limit: int = 36) -> str:
    cleaned = SHORT.clean_inline(text.replace("\n", " "))
    if not cleaned:
        return "Not stated in the named report."
    parts = [part.strip() for part in re.split(r"(?<=\.)\s+", cleaned) if part.strip()]
    sentence = parts[0] if parts else cleaned
    return clip_complete(sentence, limit)


def polish_opening(sentence: str) -> str:
    sentence = re.sub(
        r",?\s*as confirmed on original MRI images with burned-in orientation markers and spatial reference coordinates",
        "",
        sentence,
        flags=re.I,
    )
    sentence = re.sub(r"\s+", " ", sentence).strip(" .")
    sentence = re.sub(r",\s*midline$", "", sentence, flags=re.I)
    if re.search(r"\b(leftward|rightward)\b", sentence, re.I):
        sentence = re.sub(r",\s*midline\b", "", sentence, flags=re.I)
    located = re.match(r"^centered (.+?),\s*there is (.+)$", sentence, re.I)
    if located:
        location = located.group(1).strip()
        rest = located.group(2).strip()
        sentence = rest[0].upper() + rest[1:]
        if not re.search(r"\bcentered\b", sentence, re.I):
            sentence = re.sub(
                r"\b(mass|lesion)\b",
                rf"\1 is centered {location},",
                sentence,
                count=1,
                flags=re.I,
            )
            sentence = re.sub(r",\s*,", ",", sentence)
    sentence = re.sub(
        r",?\s*with local mass effect on the (third|fourth) ventricle"
        r" but no surrounding vasogenic edema or hydrocephalus\.?$",
        "",
        sentence,
        flags=re.I,
    )
    sentence = re.sub(
        r",?\s*but no surrounding vasogenic edema or hydrocephalus\.?$",
        "",
        sentence,
        flags=re.I,
    )
    sentence = re.sub(
        r"^(brain MRI|MRI)\s+(demonstrates|shows|reveals)\s+",
        "",
        sentence,
        flags=re.I,
    )
    if re.match(r"^centered\b", sentence, re.I):
        sentence = "A mass is " + sentence[0].lower() + sentence[1:]
    elif re.match(r"^brainstem\b", sentence, re.I):
        sentence = "A mass is centered in the " + sentence[0].lower() + sentence[1:]
    if re.match(r"^(left-sided|right-sided)\b", sentence, re.I):
        sentence = f"A {sentence[0].lower() + sentence[1:]}"
    elif sentence and not re.match(r"^(a|an|the|there)\b", sentence, re.I):
        article = "An" if sentence[0].lower() in "aeiou" else "A"
        sentence = f"{article} {sentence[0].lower() + sentence[1:]}"
    if re.search(r"\b(mass|lesion) centered\b", sentence, re.I):
        sentence = re.sub(
            r"\b(mass|lesion) centered\b",
            r"\1 is centered",
            sentence,
            count=1,
            flags=re.I,
        )
    if sentence and re.search(r"\bmass\b", sentence, re.I) and not re.search(
        r"\b(is|are|was|were|demonstrates|shows|reveals)\b", sentence, re.I
    ):
        sentence = sentence.rstrip(".") + " is present"
    if sentence:
        sentence = sentence[0].upper() + sentence[1:]
    return sentence


def join_clauses(clauses: list[str]) -> str:
    clauses = [clause.strip(" .") for clause in clauses if clause and clause.strip(" .")]
    if not clauses:
        return ""
    if len(clauses) == 1:
        text = clauses[0]
    elif len(clauses) == 2:
        text = f"{clauses[0]} and {clauses[1]}"
    else:
        text = ", ".join(clauses[:-1]) + f", and {clauses[-1]}"
    return text[0].upper() + text[1:] + "."


def enhancement_clause(phrase: str) -> str | None:
    if not phrase or "not stated" in phrase:
        return None
    if phrase == "no contrast enhancement":
        return "there is no contrast enhancement"
    if phrase.endswith("enhancement"):
        return f"there is {phrase}"
    return phrase


def cyst_clause(phrase: str) -> str | None:
    mapping = {
        "cystic or necrotic components present": "cystic or necrotic components are present",
        "no cyst or necrosis": "no cyst or necrosis is identified",
        "solid appearance": "the lesion is predominantly solid",
    }
    return mapping.get(phrase)


def edema_clause(phrase: str) -> str | None:
    mapping = {
        "no significant edema": "there is no significant surrounding edema",
        "minimal edema": "surrounding edema is minimal",
        "surrounding edema present": "surrounding edema is present",
    }
    return mapping.get(phrase)


def mass_clause(phrase: str) -> str | None:
    mapping = {
        "third-ventricle mass effect": "there is mass effect on the third ventricle",
        "fourth-ventricle mass effect": "there is mass effect on the fourth ventricle",
        "ventricular mass effect": "there is ventricular mass effect",
        "mass effect present": "mass effect is present",
        "no mass effect": "there is no mass effect",
    }
    return mapping.get(phrase)


def clip_complete(text: str, limit: int) -> str:
    words = text.split()
    if len(words) <= limit:
        return text
    clipped = " ".join(words[:limit])
    for separator in (". ", "; ", ", "):
        index = clipped.rfind(separator)
        if index >= max(20, len(clipped) // 3):
            clipped = clipped[:index]
            break
    clipped = clipped.rstrip(" ,;:")
    if clipped and not clipped.endswith("."):
        clipped += "."
    return clipped


def named_phrase(findings: str, impression: str, phrase_fn):
    primary = phrase_fn(findings)
    if primary and "not stated" not in str(primary):
        return primary
    return phrase_fn(f"{findings}\n{impression}")


def hydro_clause(phrase: str, source_text: str = "") -> str | None:
    mapping = {
        "hydrocephalus present": "hydrocephalus is present",
        "no hydrocephalus": "there is no hydrocephalus",
    }
    clause = mapping.get(phrase)
    if clause and phrase == "no hydrocephalus" and re.search(
        r"supratentorial hydrocephalus", source_text, re.I
    ):
        return "supratentorial hydrocephalus is absent"
    return clause


def dilatation_clause(findings: str) -> str | None:
    text = SHORT.clean_inline(findings.replace("\n", " "))
    if re.search(
        r"lateral ventricles are non-dilated|temporal horns and lateral ventricles are non-dilated|"
        r"temporal-horn or lateral-ventricle dilatation is absent|"
        r"lateral ventricle / temporal horn dilatation:\s*absent",
        text,
        re.I,
    ):
        return "the lateral ventricles are not dilated"
    return None


def ventricular_clause(findings: str) -> str | None:
    if SHORT.ventricle_compressed(findings, "fourth"):
        return "there is fourth-ventricle compression"
    if SHORT.ventricle_compressed(findings, "third"):
        return "there is third-ventricle compression"
    if SHORT.ventricle_compressed(findings, "lateral"):
        return "there is lateral-ventricle compression"
    text = SHORT.clean_inline(findings.replace("\n", " "))
    if re.search(
        r"(lateral ventricle|temporal horn).{0,40}(dilat|enlarge)",
        text,
        re.I,
    ) and not re.search(
        r"(lateral ventricle|temporal horn).{0,40}(not dilat|non-dilat|no dilat)",
        text,
        re.I,
    ):
        return "lateral-ventricle dilatation is present"
    return None


def hemorrhage_clause(phrase: str) -> str | None:
    mapping = {
        "hemorrhage present": "hemorrhage is present",
        "no hemorrhage": "there is no hemorrhage",
        "no macroscopic hemorrhage": "there is no macroscopic hemorrhage",
    }
    return mapping.get(phrase)


def midline_clause(phrase: str | None) -> str | None:
    mapping = {
        "no midline shift": "there is no midline shift",
        "midline shift present": "midline shift is present",
    }
    return mapping.get(phrase or "")


def join_or(items: list[str]) -> str:
    items = [item for item in items if item]
    if not items:
        return ""
    if len(items) == 1:
        return items[0]
    if len(items) == 2:
        return f"{items[0]} or {items[1]}"
    return ", ".join(items[:-1]) + f", or {items[-1]}"


def compose_effects_text(
    edema: str | None,
    mass: str | None,
    ventricle: str | None,
    dilatation: str | None,
    hydro: str | None,
    hemorrhage: str | None,
    midline: str | None,
) -> str:
    sentences = []
    if edema:
        sentences.append(edema[0].upper() + edema[1:] + ".")

    local = None
    if ventricle:
        if "third-ventricle" in ventricle:
            local = "Local mass effect compresses the third ventricle"
        elif "fourth-ventricle" in ventricle:
            local = "Local mass effect compresses the fourth ventricle"
        elif "lateral-ventricle compression" in ventricle:
            local = "Local mass effect compresses the lateral ventricle"
        elif "dilatation" in ventricle:
            local = ventricle[0].upper() + ventricle[1:]
        else:
            local = ventricle[0].upper() + ventricle[1:]
    elif mass:
        local = mass[0].upper() + mass[1:]

    negatives = []
    positives = []
    if hydro:
        if "present" in hydro:
            positives.append("hydrocephalus is present")
        else:
            negatives.append(
                "supratentorial hydrocephalus"
                if "supratentorial" in hydro
                else "hydrocephalus"
            )
    if hemorrhage:
        if "present" in hemorrhage:
            positives.append(hemorrhage)
        elif "macroscopic" in hemorrhage:
            negatives.append("macroscopic hemorrhage")
        else:
            negatives.append("hemorrhage")
    if midline:
        if "present" in midline:
            positives.append("midline shift is present")
        else:
            negatives.append("midline shift")

    clauses = []
    if local:
        clauses.append(local)
    if dilatation:
        clauses.append(("but " if local else "") + dilatation)
    if negatives:
        clauses.append(("and " if clauses else "") + "there is no " + join_or(negatives))

    if clauses:
        text = clauses[0]
        for clause in clauses[1:]:
            text += ", " + clause
        if not text.endswith("."):
            text += "."
        sentences.append(text[0].upper() + text[1:])
    if positives:
        positive = ", and ".join(positives)
        sentences.append(positive[0].upper() + positive[1:] + ".")
    return " ".join(sentences)


def build_concise_findings(report_text: str, subject: str) -> str:
    findings = SHORT.extract_md_section(report_text, 2)
    impression = SHORT.extract_md_section(report_text, 3)
    clinical = f"{findings}\n{impression}"
    opening = polish_opening(
        SHORT.first_location_sentence(findings, SHORT.case_side(subject))
    ).rstrip(".")
    signal = SHORT.signal_phrase(findings) or SHORT.signal_phrase(clinical)
    sentences = [opening + "."]
    appearance = []
    if signal:
        appearance.append(f"the lesion is {signal}")
    enhancement = enhancement_clause(named_phrase(findings, impression, SHORT.enhancement_phrase))
    if enhancement:
        appearance.append(enhancement)
    cyst = cyst_clause(named_phrase(findings, impression, SHORT.cyst_phrase))
    if cyst:
        appearance.append(cyst)
    if appearance:
        sentences.append(join_clauses(appearance))
    mass = mass_clause(named_phrase(findings, impression, SHORT.mass_effect_phrase))
    ventricle = ventricular_clause(findings)
    if ventricle and mass and "fourth ventricle" in mass and "fourth-ventricle" in ventricle:
        mass = None
    if ventricle and mass and "third ventricle" in mass and "third-ventricle" in ventricle:
        mass = None
    effects = compose_effects_text(
        edema_clause(named_phrase(findings, impression, SHORT.edema_phrase)),
        mass,
        ventricle,
        dilatation_clause(findings),
        hydro_clause(
            named_phrase(findings, impression, SHORT.hydrocephalus_phrase),
            clinical,
        ),
        hemorrhage_clause(named_phrase(findings, impression, SHORT.hemorrhage_phrase)),
        midline_clause(named_phrase(findings, impression, SHORT.midline_phrase)),
    )
    if effects:
        sentences.append(effects)
    return " ".join(sentences)


def compact_examination(text: str) -> str:
    cleaned = SHORT.clean_inline(text.replace("\n", " "))
    not_supplied = ""
    match = re.search(r"sequences not supplied:(.*)$", cleaned, re.I)
    if match:
        not_supplied = match.group(1)
    supplied = []
    checks = (
        (r"T1n|native T1|T1-weighted native|T1-weighted non-contrast", "T1-weighted native (T1n)"),
        (r"T1c|post-contrast T1", "post-contrast T1-weighted (T1c)"),
        (r"\bT2w\b|standard T2-weighted|T2-weighted(?! fluid)", "T2-weighted (T2w)"),
        (r"T2-FLAIR|T2f|(?<!non-)(?<!non )FLAIR", "T2-FLAIR (T2f)"),
    )
    for pattern, label in checks:
        if re.search(pattern, cleaned, re.I) and not re.search(pattern, not_supplied, re.I):
            supplied.append(label)
    if supplied:
        if len(supplied) == 1:
            return supplied[0] + "."
        return ", ".join(supplied[:-1]) + ", and " + supplied[-1] + "."
    return first_sentence(text, 24)


def compact_impression(text: str) -> str:
    items = []
    for raw in text.splitlines():
        stripped = SHORT.clean_inline(raw)
        if re.match(r"^\d+\.\s+", stripped):
            items.append(clip_complete(stripped, 28))
        if len(items) == 2:
            break
    if items:
        return "\n".join(items)
    return first_sentence(text, 36)


def compact_type(text: str) -> str:
    first_line = ""
    preferred = ""
    for raw in text.splitlines():
        line = SHORT.clean_inline(raw.lstrip("-* ").strip())
        if not line:
            continue
        labeled = re.match(
            r"^(Site and Growth Pattern|Visible Imaging Pattern|"
            r"Provisional Radiologic Pattern|Imaging pattern)\s*:\s*(.+)$",
            line,
            re.I,
        )
        if labeled:
            value = labeled.group(2).strip()
            if re.search(r"imaging pattern|radiologic pattern", labeled.group(1), re.I):
                preferred = preferred or value
            elif not first_line:
                first_line = value
            continue
        if not first_line:
            first_line = line
    cleaned = preferred or first_line or SHORT.clean_inline(text.replace("\n", " "))
    cleaned = re.split(r"\s+-\s+Primary site|\s+Primary site and growth pattern:", cleaned, maxsplit=1)[0]
    sentence = clip_complete(cleaned, 40) if cleaned else "Not stated in the named report."
    if "radiologic impression" not in sentence.lower():
        sentence = (
            sentence.rstrip(".")
            + " (radiologic impression, not histopathologic diagnosis)."
        )
    return sentence


def compact_characterization(report_text: str, findings: str) -> str:
    source = SHORT.extract_md_section(report_text, 5)
    bits = []
    for raw in source.splitlines():
        line = SHORT.clean_inline(raw.lstrip("-* ").strip())
        line = re.sub(
            r"^(Location|Circumscription|Solid/Cystic/Necrotic Appearance|"
            r"Signal Characteristics|Edema and Mass Effect)\s*:\s*",
            "",
            line,
            flags=re.I,
        )
        if line:
            bits.append(line.rstrip("."))
        if len(bits) == 2:
            break
    if bits:
        return clip_complete(". ".join(bits) + ".", 40)
    return clip_complete(findings, 40)


def compact_grade(text: str) -> str:
    cleaned = SHORT.clean_inline(text.replace("\n", " ").replace('"', " "))
    parts = [part.strip() for part in re.split(r"(?<=\.)\s+", cleaned) if part.strip()]
    preferred = []
    fallback = []
    for sentence in parts:
        lowered = sentence.lower()
        if "radiological impression is suggestive" in lowered or "cannot be reliably estimated" in lowered or "cannot be estimated" in lowered:
            preferred.append(sentence)
        elif any(key in lowered for key in ("higher-grade", "lower-grade", "high-grade")):
            fallback.append(sentence)
    chosen = (preferred or fallback or parts or [
        "Radiological grade cannot be reliably estimated from the available imaging data."
    ])[0]
    chosen = clip_complete(chosen, 45)
    if "who" not in chosen.lower():
        chosen = chosen.rstrip(".") + ". A numeric WHO CNS grade is not assigned from imaging."
    else:
        chosen = re.sub(
            r"WHO grade withheld\.?",
            "A numeric WHO CNS grade is not assigned from imaging.",
            chosen,
            flags=re.I,
        )
    return chosen


def parse_volumes_from_report(report_text: str) -> dict[str, float]:
    volumes = {}
    section = SHORT.extract_md_section(report_text, 7)
    header = []
    ml_index = None
    for raw in section.splitlines():
        if not raw.strip().startswith("|"):
            continue
        cells = [SHORT.clean_inline(cell) for cell in raw.strip().strip("|").split("|")]
        if not cells:
            continue
        if not header:
            header = cells
            for index, cell in enumerate(cells):
                if re.search(r"volume\s*\(?\s*ml", cell, re.I):
                    ml_index = index
            continue
        if re.match(r"^:?-{3,}", cells[0].replace(" ", "")):
            continue
        key_match = re.search(r"\b(ET|NET|CC|ED|TC|WT)\b", cells[0])
        if not key_match:
            continue
        if ml_index is not None and ml_index < len(cells):
            number = re.search(r"\d+(?:\.\d+)?", cells[ml_index].replace(",", ""))
            if number:
                volumes[key_match.group(1)] = float(number.group(0))
                continue
        numbers = [
            float(match.group(0))
            for cell in cells[1:]
            for match in [re.search(r"\d+(?:\.\d+)?", cell.replace(",", ""))]
            if match
        ]
        if numbers:
            volumes[key_match.group(1)] = numbers[0] if len(numbers) == 1 else numbers[-2] if len(numbers) >= 2 else numbers[0]
    return volumes


def parse_volumes(report_text: str, subject: str) -> dict[str, float]:
    summary = load_case_summary(subject).get("tumor_component_summary") or {}
    volumes = {}
    for key in VOLUME_KEYS:
        if key in summary and summary[key].get("volume_ml") is not None:
            volumes[key] = float(summary[key]["volume_ml"])
    if len(volumes) == len(VOLUME_KEYS):
        return volumes
    return parse_volumes_from_report(report_text)


def compact_volumes(report_text: str, subject: str) -> str:
    volumes = parse_volumes(report_text, subject)
    if len(volumes) != len(VOLUME_KEYS):
        return "Component volumes were not available from the named report."
    labels = {
        "ET": "ET",
        "NET": "NET",
        "CC": "CC",
        "ED": "ED",
        "TC": "TC (ET + NET + CC)",
        "WT": "WT (ET + NET + CC + ED)",
    }
    lines = [
        "| Component | Volume (mL) |",
        "| :--- | ---: |",
    ]
    for key in VOLUME_KEYS:
        lines.append(f"| {labels[key]} | {volumes[key]:.3f} |")
    dimensions = load_case_summary(subject).get("whole_tumor_dimensions") or {}
    report_line = dimensions.get("report_line")
    if report_line:
        lines.append("")
        lines.append(report_line)
    return "\n".join(lines)


def anatomy_from_summary(subject: str) -> list[str]:
    overlaps = (load_case_summary(subject).get("top_anatomical_overlaps_from_csv") or {}).get("WT") or []
    rows = []
    for item in overlaps[:3]:
        name = item.get("anatomy_label_name")
        volume = item.get("overlap_volume_ml")
        percent = item.get("percent_tumor_in_anatomy")
        if not name or volume is None:
            continue
        if percent is None:
            rows.append(f"- {name}: {float(volume):.3f} mL overlap.")
        else:
            rows.append(
                f"- {name}: {float(volume):.3f} mL overlap ({float(percent):.1f}% of WT)."
            )
    return rows


def anatomy_from_report(text: str) -> list[str]:
    rows = []
    in_wt = False
    saw_wt_header = False
    for raw in text.splitlines():
        line = SHORT.clean_inline(raw.lstrip("-*0123456789. ").strip())
        if re.search(r"Whole Tumor|\bWT\b", line, re.I) and not re.search(
            r"\d+(?:\.\d+)?\s*mL", line
        ):
            in_wt = True
            saw_wt_header = True
            continue
        if in_wt and re.search(
            r"Enhancing Tumor|\bET\b|Non-Enhancing|\bNET\b|Peritumoral Edema|\bED\b",
            line,
            re.I,
        ):
            break
        if saw_wt_header and not in_wt:
            continue
        match = re.search(
            r"^([^:]+):\s*(?:Whole tumor \(WT\) overlap is |WT overlap is )?"
            r"([0-9.]+)\s*mL",
            line,
            re.I,
        )
        if not match:
            match = re.search(
                r"^([^:]+):\s*.*?([0-9.]+)\s*mL",
                line,
                re.I,
            )
        if not match:
            continue
        region = re.sub(r"\s*\([^)]*\)\s*", " ", match.group(1)).strip()
        if re.search(r"Whole Tumor|Enhancing Tumor|Non-Enhancing|Tumor Core", region, re.I):
            continue
        volume = match.group(2)
        percent = re.search(
            r"([0-9.]+)% of (?:tumor|WT|total tumor)",
            line,
            re.I,
        )
        if percent:
            rows.append(f"- {region}: {volume} mL overlap ({percent.group(1)}% of WT).")
        else:
            rows.append(f"- {region}: {volume} mL overlap.")
        if len(rows) == 3:
            break
    return rows


def compact_anatomy(text: str, subject: str) -> str:
    rows = anatomy_from_summary(subject) or anatomy_from_report(text)
    if not rows:
        return first_sentence(text, 36)
    rows.append("Overlap is spatial correspondence, not proof of invasion.")
    return "\n".join(rows)


def compact_any_other(text: str) -> str:
    raw_lines = [SHORT.clean_inline(raw.lstrip("-* ").strip()) for raw in text.splitlines()]
    lines = []
    for index, line in enumerate(raw_lines):
        if not line:
            continue
        if not re.search(r"differential|correlation|molecular", line, re.I):
            continue
        if line.endswith(":"):
            follow = next((item for item in raw_lines[index + 1 :] if item), "")
            if follow:
                line = f"{line.rstrip(':')}: {follow}"
        lines.append("- " + clip_complete(line, 32))
        if len(lines) == 2:
            break
    return "\n".join(lines) if lines else first_sentence(text, 28)


def compact_checklist(text: str) -> str:
    items = []
    for raw in text.splitlines():
        stripped = raw.strip()
        if re.match(r"^[-*]\s*\[", stripped):
            body = re.sub(r"^[-*]\s*\[[ xX]\]\s*", "", stripped)
            items.append("- [ ] " + clip_complete(SHORT.clean_inline(body), 22))
        if len(items) == 4:
            break
    return "\n".join(items) if items else "- [ ] Confirm the concise Findings against the full named report."


def hydrocephalus_mentions(text: str) -> tuple[bool, bool]:
    lowered = text.lower()
    present = bool(re.search(r"hydrocephalus is present", lowered))
    absent = bool(
        re.search(
            r"(?:no|without|absence of).{0,48}hydrocephalus|hydrocephalus is absent",
            lowered,
        )
    )
    return present, absent


def enhancement_mentions(text: str) -> tuple[bool, bool]:
    lowered = text.lower()
    present = bool(
        re.search(
            r"contrast enhancement present|"
            r"there is (?:rim|nodular|focal|heterogeneous|minimal) enhancement",
            lowered,
        )
    )
    absent = bool(
        re.search(
            r"there is no contrast enhancement|no contrast enhancement",
            lowered,
        )
    )
    return present, absent


def validate_concise_report(subject: str, named_text: str, concise_text: str) -> None:
    if re.search(r"concise research draft", concise_text, re.I):
        raise RuntimeError(f"{subject} concise report still uses the concise research draft title")
    if re.search(r"^\*\*Status:\*\*", concise_text, re.M):
        raise RuntimeError(f"{subject} concise report still includes a Status line")
    named_findings = SHORT.extract_md_section(named_text, 2)
    named_impression = SHORT.extract_md_section(named_text, 3)
    named_exam = SHORT.extract_md_section(named_text, 1)
    concise_findings = SHORT.extract_md_section(concise_text, 2)
    concise_exam = SHORT.extract_md_section(concise_text, 1)
    concise_type = SHORT.extract_md_section(concise_text, 4)

    named_hydro = named_phrase(
        named_findings, named_impression, SHORT.hydrocephalus_phrase
    )
    present, absent = hydrocephalus_mentions(concise_findings)
    if named_hydro == "no hydrocephalus":
        if present:
            raise RuntimeError(
                f"{subject} concise Findings inverted hydrocephalus: named report says absent"
            )
        if not absent:
            raise RuntimeError(
                f"{subject} concise Findings omitted named hydrocephalus absence"
            )
    elif named_hydro == "hydrocephalus present":
        if not present:
            raise RuntimeError(
                f"{subject} concise Findings omitted named hydrocephalus presence"
            )
        if absent and not present:
            raise RuntimeError(
                f"{subject} concise Findings inverted hydrocephalus: named report says present"
            )

    named_enhancement = named_phrase(
        named_findings, named_impression, SHORT.enhancement_phrase
    )
    enhancement_present, enhancement_absent = enhancement_mentions(concise_findings)
    if named_enhancement == "no contrast enhancement":
        if enhancement_present:
            raise RuntimeError(
                f"{subject} concise Findings inverted enhancement: named report says absent"
            )
        if not enhancement_absent:
            raise RuntimeError(
                f"{subject} concise Findings omitted named enhancement absence"
            )
    elif named_enhancement and "not stated" not in named_enhancement:
        if not enhancement_present:
            raise RuntimeError(
                f"{subject} concise Findings omitted named enhancement presence"
            )
        if enhancement_absent and not enhancement_present:
            raise RuntimeError(
                f"{subject} concise Findings inverted enhancement: named report says present"
            )

    if re.search(r"there is no [^.]{0,48},\s*there is no", concise_findings, re.I):
        raise RuntimeError(
            f"{subject} concise Findings still uses repeated 'there is no' clauses"
        )
    if re.match(r"^Centered\b", concise_findings):
        raise RuntimeError(f"{subject} concise Findings still starts with a location fragment")
    if re.search(r"^Centered .+, there is\b", named_findings.strip(), re.I | re.M):
        if "is centered" not in concise_findings.lower():
            raise RuntimeError(
                f"{subject} concise Findings dropped the named lesion location"
            )
    if re.search(r"primary site", concise_type, re.I):
        raise RuntimeError(f"{subject} concise Type kept a leftover named-report fragment")
    not_supplied = ""
    match = re.search(r"sequences not supplied:(.*)$", named_exam, re.I | re.S)
    if match:
        not_supplied = match.group(1)
    if re.search(r"\bT2w\b|standard T2-weighted|T2-weighted non-FLAIR", not_supplied, re.I):
        if re.search(r"T2-weighted \(T2w\)", concise_exam):
            raise RuntimeError(
                f"{subject} concise Examination listed T2w even though it was not supplied"
            )
    if re.search(r"T2-FLAIR|T2f", named_exam, re.I) and not re.search(
        r"T2-FLAIR|T2f|(?<!non-)(?<!non )FLAIR", not_supplied, re.I
    ):
        if "T2-FLAIR" not in concise_exam:
            raise RuntimeError(
                f"{subject} concise Examination dropped supplied T2-FLAIR"
            )
    named_clinical = f"{named_findings}\n{named_impression}"
    if (
        re.search(r"fourth[- ]ventricle", named_clinical, re.I)
        and re.search(r"\b(patent|obstruction:\s*absent|remain patent)\b", named_clinical, re.I)
        and not SHORT.ventricle_compressed(named_findings, "fourth")
        and re.search(r"fourth[- ]ventricle compression", concise_findings, re.I)
    ):
        raise RuntimeError(
            f"{subject} concise Findings invented fourth-ventricle compression"
        )


def build_concise_report(subject: str, report_text: str) -> str:
    findings = build_concise_findings(report_text, subject)
    sections = {
        1: compact_examination(SHORT.extract_md_section(report_text, 1)),
        2: findings,
        3: compact_impression(SHORT.extract_md_section(report_text, 3)),
        4: compact_type(SHORT.extract_md_section(report_text, 4)),
        5: compact_characterization(report_text, findings),
        6: compact_grade(SHORT.extract_md_section(report_text, 6)),
        7: compact_volumes(report_text, subject),
        8: compact_anatomy(SHORT.extract_md_section(report_text, 8), subject),
        9: first_sentence(SHORT.extract_md_section(report_text, 9), 40),
        10: compact_any_other(SHORT.extract_md_section(report_text, 10)),
        11: compact_checklist(SHORT.extract_md_section(report_text, 11)),
    }
    lines = [
        "# Brain MRI Report",
        f"**Subject/Case ID:** {subject}",
        f"**Source:** Condensed from {subject}.md. The full named report is unchanged.",
        "",
    ]
    for number, title in SECTIONS:
        lines.append(f"## {number}. {title}")
        lines.append(sections[number])
        lines.append("")
    text = "\n".join(lines).rstrip() + "\n"
    if not findings.strip() or findings.strip().startswith("#"):
        raise RuntimeError(f"{subject} concise Findings are empty or still headed")
    for number, title in SECTIONS:
        if f"## {number}. {title}" not in text:
            raise RuntimeError(f"{subject} concise report missing section {number}")
    return text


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


def render_concise_pdf(report_text: str, output_path: Path) -> Path:
    font_px = max(1, int(round(FONT_PT * DPI / 72.0)))
    font = ImageFont.truetype(FONT_REG, font_px)
    bold = ImageFont.truetype(FONT_BOLD, font_px)
    line_h = int(round(font_px * LINE_GAP))
    page_w = int(round(PAGE_WIDTH_IN * DPI))
    page_h = int(round(PAGE_HEIGHT_IN * DPI))
    margin = int(round(MARGIN_IN * DPI))
    text_w = page_w - 2 * margin

    draw_lines = []
    for raw in report_text.splitlines():
        line = raw.rstrip()
        if not line:
            draw_lines.append(("spacer", "", font))
            continue
        if line.startswith("# "):
            draw_lines.append(("title", SHORT.clean_inline(line[2:]), bold))
            continue
        if line.startswith("## "):
            draw_lines.append(("heading", SHORT.clean_inline(line[3:]), bold))
            continue
        if line.startswith("|"):
            if re.search(r"-{3,}", line):
                continue
            cells = [SHORT.clean_inline(cell) for cell in line.strip("|").split("|")]
            draw_lines.append(("body", f"{cells[0]:<12}  {cells[-1]}", font))
            continue
        use_font = bold if line.startswith("**") else font
        prefix = ""
        text = SHORT.clean_inline(line)
        if line.lstrip().startswith("- "):
            prefix = "• "
            text = SHORT.clean_inline(line.lstrip()[2:])
        for wrapped in wrap_text(prefix + text, use_font, text_w):
            draw_lines.append(("body", wrapped, use_font))

    pages = []
    image = Image.new("RGB", (page_w, page_h), "white")
    draw = ImageDraw.Draw(image)
    y = margin

    def new_page():
        nonlocal image, draw, y
        pages.append(image)
        image = Image.new("RGB", (page_w, page_h), "white")
        draw = ImageDraw.Draw(image)
        y = margin

    for index, (kind, text, use_font) in enumerate(draw_lines):
        needed = int(line_h * 0.16) if kind == "spacer" else line_h
        if kind in {"title", "heading"}:
            needed += int(line_h * 0.12)
            follow = 0
            for next_kind, _, _ in draw_lines[index + 1 :]:
                if next_kind == "spacer":
                    continue
                follow += 1
                if follow == 2:
                    break
            needed += follow * line_h
        if y + needed > page_h - margin:
            new_page()
        if kind == "spacer":
            y += int(line_h * 0.16)
            continue
        if kind in {"title", "heading"}:
            y += int(line_h * 0.08)
        draw.text((margin, y), text, font=use_font, fill=(20, 20, 20))
        y += line_h
    pages.append(image)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    pages[0].save(
        output_path,
        "PDF",
        resolution=DPI,
        save_all=True,
        append_images=pages[1:],
    )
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


def write_subject(subject: str) -> dict:
    report_path = GEMINI_ROOT / subject / "generated" / f"{subject}.md"
    if not report_path.is_file():
        raise FileNotFoundError(f"Named report not found: {report_path}")
    original = report_path.read_text()
    concise = build_concise_report(subject, original)
    validate_concise_report(subject, original, concise)
    if report_path.read_text() != original:
        raise RuntimeError(f"{subject} named report was modified")
    md_path = report_path.with_name(f"{subject}_concise.md")
    pdf_path = report_path.with_name(f"{subject}_concise.pdf")
    shared_pdf = OUTPUT_ROOT / f"{subject}_concise.pdf"
    md_path.write_text(concise)
    render_concise_pdf(concise, pdf_path)
    shared_pdf.parent.mkdir(parents=True, exist_ok=True)
    shared_pdf.write_bytes(pdf_path.read_bytes())
    findings = SHORT.extract_md_section(concise, 2)
    return {
        "subject": subject,
        "md": str(md_path),
        "pdf": str(pdf_path),
        "findings_words": SHORT.word_count(findings),
        "findings": findings,
    }


def check_subject(subject: str) -> None:
    report_path = GEMINI_ROOT / subject / "generated" / f"{subject}.md"
    concise_path = report_path.with_name(f"{subject}_concise.md")
    if not report_path.is_file():
        raise FileNotFoundError(f"Named report not found: {report_path}")
    if not concise_path.is_file():
        raise FileNotFoundError(f"Concise report not found: {concise_path}")
    validate_concise_report(subject, report_path.read_text(), concise_path.read_text())


def parse_args():
    parser = argparse.ArgumentParser(
        description="Write concise all-section reports and PDFs from named reports."
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--subject", help="Write one subject.")
    group.add_argument("--subjects", nargs="+", help="Write selected subjects.")
    group.add_argument(
        "--all",
        action="store_true",
        help="Write every subject that already has a named report.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate existing concise reports without rewriting them.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    if args.subject:
        subjects = [args.subject]
    elif args.subjects:
        subjects = args.subjects
    else:
        subjects = discover_named_reports()
    if not subjects:
        raise SystemExit("No named reports found.")
    for subject in subjects:
        if args.check:
            check_subject(subject)
            print(f"{subject}: concise report checks passed")
            continue
        result = write_subject(subject)
        print(f"{result['subject']}: {result['findings_words']} Findings words")
        print(result["findings"])
        print(result["pdf"])


if __name__ == "__main__":
    main()
