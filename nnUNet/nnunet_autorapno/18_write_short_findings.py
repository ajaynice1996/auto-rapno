#!/usr/bin/env python3
"""Write a radiology-style short Findings paragraph and PDF from each named report.

The short report is condensed from the generated named report. It does not call
Gemini and does not use the radiologist reference report.
"""

from __future__ import annotations

import argparse
import re
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
NNUNET_ROOT = SCRIPT_DIR.parent
GEMINI_ROOT = NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "gemini"
OUTPUT_ROOT = NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "report_figures"

MAX_WORDS = 50
DPI = 300
FONT_PT = 11
PAGE_WIDTH_IN = 7.2
MARGIN_IN = 0.7
LINE_GAP = 1.35
FONT_REG = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"

NEGATION = re.compile(
    r"\b(no|not|without|absent|absence|none|negative|neither|nor)\b",
    re.I,
)
UNCERTAIN = re.compile(
    r"cannot be excluded|can't be excluded|not assessable|not available|"
    r"cannot be fully assessed|limiting .{0,40}evaluation|not supplied",
    re.I,
)
LABEL_PREFIX = re.compile(
    r"^(Lesion Location(?:,| and) (?:Laterality|Extent)(?:, and Morphology)?|"
    r"Location and Laterality|Location and Extent|Site and Laterality|"
    r"Anatomical Location and Laterality|Epicenter|Location|"
    r"Peritumoral Edema|Surrounding Edema(?: / FLAIR Abnormality)?|"
    r"Edema(?: and Mass Effect)?|Hemorrhage(?: Assessment)?|"
    r"Midline Shift(?: and Hydrocephalus)?|Hydrocephalus|"
    r"Solid, Cystic, or Necrotic Appearance|Cystic / Necrotic Components|"
    r"Cystic/Necrotic|Enhancement Pattern|T1c Enhancement|"
    r"Mass Effect(?: and Ventricular(?: Hydrodynamics| System| Effects)?)?)"
    r"\s*:\s*",
    re.I,
)


def clean_inline(text: str) -> str:
    text = text.replace("**", "").replace("__", "").replace("`", "")
    text = re.sub(r"\$\\+text\{([^}]+)\}\$", r"\1", text)
    text = re.sub(r"\\+text\{([^}]+)\}", r"\1", text)
    text = re.sub(r"\$([^$]+)\$", r"\1", text)
    text = text.replace("\\(", "").replace("\\)", "").replace("$", "")
    text = text.replace("---", "").replace("*", "")
    text = re.sub(r"^#+\s*", "", text)
    return re.sub(r"\s+", " ", text).strip()


def extract_md_section(report_text: str, heading_number: int) -> str:
    pattern = re.compile(rf"^##\s*{heading_number}\.\s*.*$", re.M)
    match = pattern.search(report_text)
    if not match:
        return ""
    start = match.end()
    nxt = re.search(r"^##\s+\d+\.", report_text[start:], re.M)
    end = start + nxt.start() if nxt else len(report_text)
    return report_text[start:end].strip()


def strip_labels(text: str) -> str:
    lines = []
    for raw in text.splitlines():
        line = clean_inline(raw.lstrip("-* ").strip())
        line = LABEL_PREFIX.sub("", line).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def sentences(text: str) -> list[str]:
    cleaned = clean_inline(strip_labels(re.sub(r"^#+\s*.*$", " ", text, flags=re.M)))
    return [part.strip() for part in re.split(r"(?<=[\.\;])\s+", cleaned) if part.strip()]


def word_count(text: str) -> int:
    return len(text.split())


def clip_words(text: str, limit: int) -> str:
    words = text.split()
    if len(words) <= limit:
        return text
    clipped = " ".join(words[:limit]).rstrip(" ,;:")
    if not clipped.endswith("."):
        clipped += "."
    return clipped


def content_lines(findings: str) -> list[str]:
    lines = []
    for raw in findings.splitlines():
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            continue
        line = clean_inline(stripped.lstrip("-* ").strip())
        line = LABEL_PREFIX.sub("", line).strip(" :")
        if not line or line.endswith(":"):
            continue
        if line.lower().startswith("note on laterality"):
            continue
        lines.append(line)
    return lines


def first_location_sentence(findings: str, side: str | None = None) -> str:
    for line in content_lines(findings):
        sentence = sentences(line)[0] if sentences(line) else line
        sentence = re.sub(r"\([^)]*\)", "", sentence)
        sentence = re.sub(r"\s+", " ", sentence).strip(" .")
        if sentence:
            sentence = sentence.replace(" ,", ",")
            if side and not re.search(r"\b(left|right|midline)\b", sentence, re.I):
                if side == "midline":
                    sentence = sentence.rstrip(".") + ", midline"
                else:
                    rest = re.sub(r"^(a|an|the)\s+", "", sentence, flags=re.I)
                    sentence = f"{side.capitalize()}-sided {rest[0].lower() + rest[1:]}"
            return sentence
    return "Intra-axial mass"


def feature_clause(sentence: str, pattern: re.Pattern) -> str:
    parts = re.split(r"\b(?:but|however|although)\b", sentence, flags=re.I)
    matching = [part.strip(" ,;") for part in parts if pattern.search(part)]
    if matching:
        return matching[-1]
    return sentence


def labeled_feature_state(text: str, label: str) -> str | None:
    pattern = re.compile(rf"^{re.escape(label)}\s*:\s*(.+)$", re.I)
    for raw in text.splitlines():
        line = clean_inline(raw.lstrip("-* ").strip())
        match = pattern.match(line)
        if not match:
            continue
        value = match.group(1)
        if UNCERTAIN.search(value):
            return "uncertain"
        if re.search(r"\b(absent|absence|no|without|none|negative)\b", value, re.I):
            return "absent"
        if re.search(r"\b(present|identified|noted|seen|yes)\b", value, re.I):
            return "present"
    return None


def drop_feature_heading(sentence: str, pattern: re.Pattern) -> str:
    if ":" not in sentence:
        return sentence
    heading, remainder = sentence.split(":", 1)
    if pattern.search(heading) and not pattern.search(remainder):
        return remainder.strip()
    if pattern.search(heading) and pattern.search(remainder):
        return remainder.strip()
    return sentence


def sentence_polarity(sentence: str, pattern: re.Pattern) -> str | None:
    sentence = LABEL_PREFIX.sub("", sentence).strip()
    sentence = drop_feature_heading(sentence, pattern)
    if not pattern.search(sentence):
        return None
    sentence = feature_clause(sentence, pattern)
    if not pattern.search(sentence):
        return None
    if UNCERTAIN.search(sentence) and not re.search(
        r"\b(present|identified|noted|seen)\b", sentence, re.I
    ):
        return "uncertain"
    if re.search(
        r"\b(no|without|absent|absence|excluding|excluded)\b",
        sentence,
        re.I,
    ) or re.search(r"\b0(?:\.0+)?\s*mL\b", sentence, re.I):
        # A denial in the feature clause outweighs the feature keyword.
        return "absent"
    matched = False
    positive = False
    negative = False
    for match in pattern.finditer(sentence):
        matched = True
        prefix = sentence[max(0, match.start() - 90) : match.start()]
        suffix = sentence[match.end() : match.end() + 80]
        if (
            re.search(r"non-?$", prefix, re.I)
            or NEGATION.search(prefix)
            or re.search(r"\b(absent|absence)\b", suffix, re.I)
        ):
            negative = True
        else:
            positive = True
    if not matched:
        return None
    if positive:
        return "present"
    if negative:
        return "absent"
    return "uncertain"


def feature_state(text: str, pattern: re.Pattern) -> str:
    present = False
    absent = False
    for sentence in sentences(text):
        polarity = sentence_polarity(sentence, pattern)
        if polarity == "present":
            present = True
        elif polarity == "absent":
            absent = True
    if present:
        return "present"
    if absent:
        return "absent"
    return "not_mentioned"


ENHANCEMENT_SKIP = re.compile(
    r"vascular enhancement|dural venous|leptomeningeal|enhancing tumor volume|"
    r"\bET\b volume|choroid plexus enhance|vascular structures .{0,40}enhance",
    re.I,
)
ENHANCEMENT_ABSENT = re.compile(
    r"non-enhancing|"
    r"\b(?:no|without|absent|absence of|lack of|lacking|none)\b.{0,140}enhanc|"
    r"enhanc\w*(?:\s+\S+){0,8}\s+(?:is\s+|are\s+|was\s+|were\s+)?"
    r"(?:absent|not present|not identified|not seen|not visible)|"
    r"enhanc\w*.{0,80}\bare absent\b|"
    r"\benhancement\s*:\s*(?:absent|none|no)\b|"
    r"\b(?:does|do|did) not enhance\b|"
    r"complete lack of contrast enhancement",
    re.I,
)
ENHANCEMENT_PRESENT = re.compile(
    r"\benhancement\s*:\s*present\b|"
    r"\benhancement is present\b|"
    r"\benhancement present\b|"
    r"(?<!non-)(?<!non )enhancing (?:mass|wall|rim|nodule|component|peripheral)|"
    r"(?:rim|ring)[- ]?(?:like |enhancing )?(?:enhancement|enhancing)|"
    r"peripheral[/\s-]*rim|"
    r"nodular[\w/-]*(?:\s+\S+){0,4}\s+(?:enhancement|enhancing)|"
    r"focal(?:\s+\S+){0,5}\s+(?:enhancement|enhancing)|"
    r"punctate(?:\s+\S+){0,5}\s+(?:enhancement|enhancing)|"
    r"patchy(?:\s+\S+){0,5}\s+(?:enhancement|enhancing)|"
    r"heterogeneous(?:ly)?(?:\s+\S+){0,4}\s+(?:enhancement|enhancing)|"
    r"intense(?:ly)?(?:\s+\S+){0,4}\s+(?:enhancement|enhancing)|"
    r"(?:solid|internal|peripheral|post-contrast|contrast)\s+(?:enhancement|enhancing)|"
    r"foci of (?:internal )?enhancement|"
    r"enhancement foci",
    re.I,
)
ENHANCEMENT_NEGATION_BEFORE = re.compile(
    r"\b(?:no|without|absent|absence of|lack of|lacking|none)\b.{0,140}$",
    re.I,
)


def enhancement_match_negated(sentence: str, match: re.Match) -> bool:
    prefix = sentence[: match.start()]
    suffix = sentence[match.end() :]
    if ENHANCEMENT_NEGATION_BEFORE.search(prefix):
        return True
    if re.search(
        r"^[:\s]*(?:ement|ing|ed|es|e)?\s*(?:is\s+|are\s+|was\s+|were\s+)?"
        r"(?:absent|not present|not identified|not seen|not visible)\b",
        suffix,
        re.I,
    ):
        return True
    token = match.group(0).lower()
    if token.startswith("non-enhancing") or token.startswith("non enhancing"):
        return True
    return False


def enhancement_pattern_bits(sentence: str) -> list[str]:
    bits = []
    lowered = sentence.lower()
    if re.search(
        r"(?:rim|ring)[- ]?(?:like |enhancing )?(?:enhancement|enhancing)|"
        r"peripheral[/\s-]*rim|peripheral ring|"
        r"thick.{0,12}(?:rim|ring)",
        lowered,
    ) and not re.search(r"\b(?:no|without|absent)\b.{0,140}(?:rim|ring)", lowered):
        bits.append("rim")
    if re.search(
        r"nodular[\w/-]*(?:\s+\S+){0,4}\s+(?:enhancement|enhancing)|nodular enhancement",
        lowered,
    ):
        bits.append("nodular")
    if re.search(
        r"(?:focal|subtle|punctate|patchy)(?:[\w/-]*)(?:\s+\S+){0,5}\s+(?:enhancement|enhancing)|"
        r"enhancement foci|foci of (?:internal )?enhancement",
        lowered,
    ):
        bits.append("focal")
    if re.search(r"intense|near-complete|heterogeneous", lowered) and re.search(r"enhanc", lowered):
        bits.append("heterogeneous")
    return bits


def enhancement_sentence_state(sentence: str) -> tuple[str | None, list[str]]:
    if ENHANCEMENT_SKIP.search(sentence):
        return None, []
    if not re.search(r"enhanc", sentence, re.I):
        return None, []
    present_matches = [
        match
        for match in ENHANCEMENT_PRESENT.finditer(sentence)
        if not enhancement_match_negated(sentence, match)
    ]
    absent = bool(ENHANCEMENT_ABSENT.search(sentence))
    if present_matches:
        bits = enhancement_pattern_bits(sentence)
        if re.search(
            r"predominantly non-enhancing|overwhelmingly non-enhancing|"
            r"minimal to absent enhancement|minute, faint|sparse, faint|"
            r"rare, faint|faint, minimal",
            sentence,
            re.I,
        ) and not bits:
            return "minimal", []
        return "present", bits
    if absent:
        return "absent", []
    return None, []


def enhancement_phrase(text: str) -> str:
    positive = False
    negative = False
    minimal = False
    pattern_bits = []
    for sentence in sentences(text):
        state, bits = enhancement_sentence_state(sentence)
        if state == "present":
            positive = True
            pattern_bits.extend(bits)
        elif state == "minimal":
            minimal = True
        elif state == "absent":
            negative = True
    if positive:
        if "rim" in pattern_bits:
            return "rim enhancement"
        if "nodular" in pattern_bits:
            return "nodular enhancement"
        if "focal" in pattern_bits:
            return "focal enhancement"
        if "heterogeneous" in pattern_bits:
            return "heterogeneous enhancement"
        return "contrast enhancement present"
    if minimal:
        return "minimal enhancement"
    if negative or re.search(r"non-enhancing", text, re.I):
        return "no contrast enhancement"
    return "enhancement not stated"


def cyst_phrase(text: str) -> str:
    if re.search(r"rather than .{0,40}(cyst|necro)", text, re.I):
        return "no cyst or necrosis"
    pattern = re.compile(r"\bcystic\b|\bcysts?\b|\bnecro|\bmicrocyst|\bcavitation\b", re.I)
    state = feature_state(text, pattern)
    if state == "present":
        return "cystic or necrotic components present"
    if state == "absent":
        return "no cyst or necrosis"
    if re.search(r"\bsolid\b", text, re.I):
        return "solid appearance"
    return "cyst or necrosis not stated"


def edema_phrase(text: str) -> str:
    pattern = re.compile(r"edema|oedema|vasogenic", re.I)
    state = feature_state(text, pattern)
    if re.search(r"minimal to absent|minimal or absent|minimal perilesional edema", text, re.I) and re.search(
        r"edema|oedema", text, re.I
    ):
        return "minimal edema"
    if re.search(r"rather than a distinct zone of surrounding vasogenic edema|edema.{0,30}0\.0+\s*mL|ED\) as 0\.0", text, re.I):
        return "no significant edema"
    if state == "present":
        if re.search(r"negligible|minimal|trace", text, re.I) and re.search(
            r"edema|oedema", text, re.I
        ):
            return "minimal edema"
        return "surrounding edema present"
    if state == "absent":
        return "no significant edema"
    return "edema not stated"


def mass_effect_phrase(text: str) -> str:
    if re.search(r"\bno (significant |local )?mass effect\b", text, re.I) and not re.search(
        r"\b(mild|moderate|marked|local) mass effect|mass effect is present|mass effect with",
        text,
        re.I,
    ):
        return "no mass effect"
    if not re.search(
        r"mass effect|compress|effac|obliterat|ventriculomegal|obstruction of the|displacement",
        text,
        re.I,
    ):
        return "mass effect not stated"
    if ventricle_compressed(text, "fourth"):
        return "fourth-ventricle mass effect"
    if ventricle_compressed(text, "third"):
        return "third-ventricle mass effect"
    if ventricle_compressed(text, "lateral") or re.search(
        r"lateral ventricle|occipital horn|temporal horn|frontal horn",
        text,
        re.I,
    ):
        return "ventricular mass effect"
    return "mass effect present"


def ventricle_compressed(text: str, which: str) -> bool:
    names = {
        "fourth": r"fourth[- ]ventricle",
        "third": r"third[- ]ventricle",
        "lateral": r"(lateral ventricle|frontal horn|temporal horn)",
    }
    name = names[which]
    for sentence in sentences(text):
        if not re.search(name, sentence, re.I):
            continue
        if re.search(
            r"\b(absent|patent|not compress|no .{0,24}obstruct|remain patent)\b",
            sentence,
            re.I,
        ):
            continue
        if re.search(r"compress|effac|displace|obstruct|indent", sentence, re.I):
            return True
    return False


def explicit_hydrocephalus_state(text: str) -> str | None:
    present = False
    absent = False
    for sentence in sentences(text):
        if re.search(r"hydrocephalus is present|hydrocephalus:\s*present", sentence, re.I):
            present = True
        if re.search(
            r"hydrocephalus is absent|hydrocephalus:\s*absent|"
            r"\bno (?:supratentorial )?hydrocephalus\b|"
            r"without .{0,40}hydrocephalus",
            sentence,
            re.I,
        ):
            absent = True
    if present and not absent:
        return "present"
    if absent and not present:
        return "absent"
    if present:
        return "present"
    return None


def hydrocephalus_phrase(text: str) -> str:
    labeled = labeled_feature_state(text, "Hydrocephalus")
    if labeled == "present":
        return "hydrocephalus present"
    if labeled == "absent":
        return "no hydrocephalus"
    explicit = explicit_hydrocephalus_state(text)
    if explicit == "present":
        return "hydrocephalus present"
    if explicit == "absent":
        return "no hydrocephalus"
    state = feature_state(text, re.compile(r"hydrocephal|ventriculomegal", re.I))
    if state == "present":
        return "hydrocephalus present"
    if state == "absent":
        return "no hydrocephalus"
    return "hydrocephalus not stated"


def hemorrhage_phrase(text: str) -> str:
    state = feature_state(
        text,
        re.compile(r"(?<!micro)h[ae]morrh|blood product|\bbleed|macrohemorrhage", re.I),
    )
    if state == "present":
        return "hemorrhage present"
    if state == "absent":
        return "no hemorrhage"
    if re.search(
        r"no (focal |intrinsic |gross |evidence of )?(acute or subacute )?(intralesional |subacute )?hemorrhage|"
        r"no intrinsic T1 hyperintensity|no .{0,40}T1 hyperintensity",
        text,
        re.I,
    ):
        return "no macroscopic hemorrhage"
    return "hemorrhage not stated"


def midline_phrase(text: str) -> str | None:
    explicit_present = False
    explicit_absent = False
    for sentence in sentences(text):
        if re.search(r"midline shift is present", sentence, re.I) and not re.search(
            r"\b(no|without|absent)\b.{0,48}midline shift|midline shift is absent",
            sentence,
            re.I,
        ):
            explicit_present = True
        if re.search(
            r"midline shift is absent|no .{0,48}midline shift",
            sentence,
            re.I,
        ):
            explicit_absent = True
    if explicit_present and not explicit_absent:
        return "midline shift present"
    if explicit_absent and not explicit_present:
        return "no midline shift"
    state = feature_state(
        text,
        re.compile(r"midline shift|hemispheric shift|septal shift", re.I),
    )
    if state == "present":
        return "midline shift present"
    if state == "absent":
        return "no midline shift"
    return None


def signal_phrase(text: str) -> str | None:
    lowered = text.lower()
    t2 = bool(re.search(r"t2(?:-|\s|/)?(?:flair|f|w)?[^\.]{0,50}hyperintens", lowered))
    t1 = bool(re.search(r"t1[^\.]{0,50}hypointens", lowered))
    if t2 and t1:
        return "T2/FLAIR hyperintense and T1 hypointense"
    if t2:
        return "T2/FLAIR hyperintense"
    if t1:
        return "T1 hypointense"
    return None


def assemble(parts: list[str]) -> str:
    opening = parts[0].rstrip(".")
    rest = [part for part in parts[1:] if part]
    if not rest:
        return opening + "."
    return opening + ". " + "; ".join(rest) + "."


def case_side(subject: str | None) -> str | None:
    if not subject:
        return None
    path = GEMINI_ROOT / subject / "prepared" / "case_summary.json"
    if not path.is_file():
        return None
    import json

    data = json.loads(path.read_text())

    def find_side(node):
        if isinstance(node, dict):
            if "side" in node and str(node.get("side") or "").strip().lower() in {
                "left",
                "right",
                "midline",
            }:
                if any(
                    key in node
                    for key in (
                        "offset_from_midline_mm",
                        "centroid_voxel_xyz",
                        "anterior_posterior_position",
                    )
                ):
                    return str(node["side"]).strip().lower()
            for value in node.values():
                found = find_side(value)
                if found:
                    return found
        elif isinstance(node, list):
            for value in node:
                found = find_side(value)
                if found:
                    return found
        return None

    return find_side(data)


def build_short_findings(report_text: str, subject: str | None = None) -> str:
    findings = extract_md_section(report_text, 2)
    impression = extract_md_section(report_text, 3)
    clinical = f"{findings}\n{impression}"
    parts = [first_location_sentence(findings, case_side(subject))]
    signal = signal_phrase(clinical)
    if signal:
        parts.append(signal)
    parts.extend(
        [
            enhancement_phrase(clinical),
            cyst_phrase(clinical),
            edema_phrase(clinical),
            mass_effect_phrase(clinical),
            hydrocephalus_phrase(clinical),
            hemorrhage_phrase(clinical),
        ]
    )
    midline = midline_phrase(clinical)
    if midline:
        parts.append(midline)

    text = assemble(parts)
    if word_count(text) <= MAX_WORDS:
        return text

    drop_order = [
        "T2/FLAIR hyperintense and T1 hypointense",
        "T2/FLAIR hyperintense",
        "T1 hypointense",
        "no midline shift",
        "midline shift present",
        "solid appearance",
        "mass effect not stated",
        "edema not stated",
        "cyst or necrosis not stated",
        "enhancement not stated",
        "hydrocephalus not stated",
        "hemorrhage not stated",
    ]
    kept = parts[:]
    for item in drop_order:
        if word_count(assemble(kept)) <= MAX_WORDS:
            break
        if item in kept:
            kept.remove(item)
    text = assemble(kept)
    if word_count(text) > MAX_WORDS:
        reserved = word_count(assemble(["X"] + kept[1:])) - 1
        opening_limit = max(10, MAX_WORDS - reserved)
        opening = kept[0]
        if "," in opening:
            opening = opening.split(",", 1)[0]
        kept[0] = clip_words(opening, opening_limit).rstrip(".")
        text = assemble(kept)
        text = re.sub(r"\band\.\s*", ". ", text)
    if word_count(text) > MAX_WORDS:
        text = clip_words(text, MAX_WORDS)
    return text


def wrap_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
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


def render_short_pdf(text: str, output_path: Path) -> Path:
    font_px = max(1, int(round(FONT_PT * DPI / 72.0)))
    font = ImageFont.truetype(FONT_REG, font_px)
    line_h = int(round(font_px * LINE_GAP))
    page_w = int(round(PAGE_WIDTH_IN * DPI))
    margin = int(round(MARGIN_IN * DPI))
    text_w = page_w - 2 * margin
    lines = wrap_text(text, font, text_w)
    page_h = max(int(round(2.4 * DPI)), 2 * margin + line_h * len(lines) + 20)
    image = Image.new("RGB", (page_w, page_h), "white")
    draw = ImageDraw.Draw(image)
    y = margin
    for line in lines:
        draw.text((margin, y), line, font=font, fill=(20, 20, 20))
        y += line_h
    output_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(output_path, "PDF", resolution=DPI)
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
    short_text = build_short_findings(report_path.read_text(), subject)
    words = word_count(short_text)
    if words > MAX_WORDS:
        raise RuntimeError(f"{subject} short Findings exceed {MAX_WORDS} words: {words}")
    if re.search(r"^#+\s|^(Findings|Impression)\b", short_text):
        raise RuntimeError(f"{subject} short Findings still contain a heading")
    md_path = report_path.with_name(f"{subject}_short.md")
    pdf_path = report_path.with_name(f"{subject}_short.pdf")
    shared_pdf = OUTPUT_ROOT / f"{subject}_short.pdf"
    md_path.write_text(short_text + "\n")
    render_short_pdf(short_text, pdf_path)
    shared_pdf.parent.mkdir(parents=True, exist_ok=True)
    shared_pdf.write_bytes(pdf_path.read_bytes())
    return {
        "subject": subject,
        "words": words,
        "text": short_text,
        "md": str(md_path),
        "pdf": str(pdf_path),
    }


def parse_args():
    parser = argparse.ArgumentParser(
        description="Write heading-free short Findings PDFs from named reports."
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--subject", help="Write one subject.")
    group.add_argument("--subjects", nargs="+", help="Write selected subjects.")
    group.add_argument(
        "--all",
        action="store_true",
        help="Write every subject that already has a named report.",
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
        result = write_subject(subject)
        print(f"{result['subject']}: {result['words']} words")
        print(result["text"])
        print(result["pdf"])


if __name__ == "__main__":
    main()
