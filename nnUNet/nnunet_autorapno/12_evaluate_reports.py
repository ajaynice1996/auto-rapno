#!/usr/bin/env python3
"""Compute publishable report-evaluation metrics.

The radiologist report is an evaluation key only. It is never required for
report generation. Metrics are computed from the named generated report and
the matching radiologist .docx report.
"""

from __future__ import annotations

import argparse
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree

SCRIPT_DIR = Path(__file__).resolve().parent
NNUNET_ROOT = SCRIPT_DIR.parent
PROJECT_ROOT = NNUNET_ROOT.parent
GEMINI_ROOT = NNUNET_ROOT / "brain_tumor_reporting" / "reporting" / "gemini"
REFERENCE_REPORT_ROOT = PROJECT_ROOT / "image_2_report" / "REPORTS"
DEFAULT_SUBJECTS = [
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
ENSEMBLE_SUBJECTS = {"BraTSPED_00029", "BraTSPED_00032", "BraTSPED_00039"}

NAMED_SECTIONS = [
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
SHARED_SECTIONS = [
    "Findings",
    "Impression",
    "Type",
    "Characterization",
    "Grade",
    "Summary",
    "Any other",
]

LOCATION_SYNONYMS = {
    "thalamus": ("thalamus", "thalamic", "thalami", "bithalamic", "bi-thalamic"),
    "temporal": ("temporal",),
    "parietal": ("parietal", "parieto"),
    "occipital": ("occipital",),
    "frontal": ("frontal", "frontoparietal", "fronto-parietal"),
    "cerebellum": ("cerebell",),
    "vermis": ("vermis",),
    "pons": ("pons", "pontine", "pontomesencephal"),
    "brainstem": ("brainstem", "brain stem"),
    "hypothalamus": ("hypothalam",),
    "chiasm": ("chiasm",),
    "suprasellar": ("suprasellar",),
    "pineal": ("pineal",),
    "ventricle": ("ventric",),
    "insula": ("insula",),
    "capsule": ("capsule", "capsular", "thalamocapsular", "thalamo-capsular"),
    "midbrain": ("midbrain", "mesencephal"),
    "medulla": ("medulla",),
    "pulvinar": ("pulvinar",),
}

FEATURE_PATTERNS = {
    "enhancement": re.compile(
        r"enhanc|post-contrast|post contrast|\bt1c\b|gadolinium", re.I
    ),
    "edema": re.compile(r"edema|oedema|vasogenic", re.I),
    "cyst_or_necrosis": re.compile(
        r"\bcyst|\bnecro|\bcavit|cystic-necrotic|cystic necrotic", re.I
    ),
    "mass_effect": re.compile(
        r"mass effect|compress|effac|obliterat|displac|ventriculomegal", re.I
    ),
    "hydrocephalus": re.compile(r"hydrocephal|ventriculomegal", re.I),
    "hemorrhage": re.compile(r"h[ae]morrh|blood product|\bbleed", re.I),
    "midline_shift": re.compile(
        r"midline shift|subfalcine|septal shift|shift of the septum", re.I
    ),
}

NEGATION_CUES = re.compile(
    r"\b(no|not|without|absent|absence|none|negative|denied|exclude[sd]?|"
    r"unremarkable|neither|nor|cannot|can't|unable|rather than|instead of)\b",
    re.I,
)
UNCERTAIN_CUES = re.compile(
    r"cannot be excluded|can't be excluded|not assessable|not available|"
    r"cannot be fully assessed|microhemorrhage cannot",
    re.I,
)


def extract_docx_text(path: Path) -> str:
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    root = ElementTree.fromstring(xml)
    namespace = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
    paragraphs = []
    for paragraph in root.findall(".//w:p", namespace):
        texts = [node.text or "" for node in paragraph.findall(".//w:t", namespace)]
        line = "".join(texts).strip()
        if line:
            paragraphs.append(line)
    return "\n".join(paragraphs)


def find_reference_report(subject: str) -> Path | None:
    if not REFERENCE_REPORT_ROOT.is_dir():
        return None
    matches = sorted(REFERENCE_REPORT_ROOT.rglob(f"{subject}.docx"))
    return matches[0] if matches else None


def tokenize(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", (text or "").lower())


def ngrams(tokens: list[str], n: int) -> Counter:
    return Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))


def f1_from_overlap(overlap: int, pred_total: int, ref_total: int) -> dict:
    precision = overlap / pred_total if pred_total else 0.0
    recall = overlap / ref_total if ref_total else 0.0
    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall
        else 0.0
    )
    return {
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
    }


def rouge_n(pred: str, ref: str, n: int) -> dict:
    pred_grams = ngrams(tokenize(pred), n)
    ref_grams = ngrams(tokenize(ref), n)
    overlap = sum((pred_grams & ref_grams).values())
    return f1_from_overlap(overlap, sum(pred_grams.values()), sum(ref_grams.values()))


def lcs_length(a: list[str], b: list[str]) -> int:
    if not a or not b:
        return 0
    prev = [0] * (len(b) + 1)
    for token_a in a:
        curr = [0]
        for j, token_b in enumerate(b, start=1):
            if token_a == token_b:
                curr.append(prev[j - 1] + 1)
            else:
                curr.append(max(prev[j], curr[-1]))
        prev = curr
    return prev[-1]


def rouge_l(pred: str, ref: str) -> dict:
    pred_tokens = tokenize(pred)
    ref_tokens = tokenize(ref)
    overlap = lcs_length(pred_tokens, ref_tokens)
    return f1_from_overlap(overlap, len(pred_tokens), len(ref_tokens))


def extract_md_section(report_text: str, heading_number: int) -> str:
    pattern = re.compile(rf"^##\s*{heading_number}\.\s*.*$", re.M)
    match = pattern.search(report_text)
    if not match:
        return ""
    start = match.end()
    nxt = re.search(r"^##\s+\d+\.", report_text[start:], re.M)
    end = start + nxt.start() if nxt else len(report_text)
    return report_text[start:end].strip()


def extract_reference_sections(text: str) -> dict[str, str]:
    pattern = re.compile(
        r"(?:^|\n)\s*(?:\d+\.\s*)?(Patient ID|Findings|Impression|Type|"
        r"Characterization|Grade|Summary|Any other)\s*[:.]?\s*",
        re.I,
    )
    parts: dict[str, str] = {}
    matches = list(pattern.finditer(text))
    for index, match in enumerate(matches):
        name = match.group(1).lower()
        if name.startswith("any"):
            name = "any other"
        start = match.end()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        parts[name] = text[start:end].strip()
    return parts


def sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text or "")
    return [part.strip() for part in re.split(r"(?<=[\.\;])\s+", cleaned) if part.strip()]


def location_set(text: str) -> set[str]:
    lowered = (text or "").lower()
    found = set()
    for concept, synonyms in LOCATION_SYNONYMS.items():
        if any(synonym in lowered for synonym in synonyms):
            found.add(concept)
    return found


def strip_markup_headers(text: str) -> str:
    text = re.sub(r"\*\*[^*]+:\*\*", " ", text or "")
    text = re.sub(r"\*\*[^*]+\*\*\s*:", " ", text)
    text = re.sub(r"^#+\s*", " ", text, flags=re.M)
    return text


def feature_status(text: str, pattern: re.Pattern) -> str:
    present = False
    absent = False
    uncertain = False
    for sentence in sentences(strip_markup_headers(text)):
        for match in pattern.finditer(sentence):
            prefix = sentence[: match.start()]
            suffix = sentence[match.end() : match.end() + 24]
            local = sentence[max(0, match.start() - 80) : match.end() + 24]
            if UNCERTAIN_CUES.search(sentence):
                uncertain = True
                continue
            negated = bool(
                NEGATION_CUES.search(prefix)
                or re.search(r"\b(absent|absence)\b", suffix, re.I)
                or re.search(r"\b0(?:\.0+)?\s*mL\b", sentence, re.I)
            )
            if negated:
                absent = True
            else:
                present = True
    if present:
        return "present"
    if absent:
        return "absent"
    if uncertain:
        return "uncertain"
    return "not_mentioned"


def dominant_side(text: str) -> str | None:
    lowered = (text or "").lower()
    left = len(re.findall(r"\bleft\b", lowered))
    right = len(re.findall(r"\bright\b", lowered))
    midline = len(re.findall(r"\bmidline\b", lowered))
    if left == right == midline == 0:
        return None
    if midline > left and midline > right:
        return "midline"
    if left > right:
        return "left"
    if right > left:
        return "right"
    return "mixed"


def grade_direction(text: str) -> str:
    lowered = (text or "").lower()
    if "cannot be reliably estimated" in lowered or "cannot be estimated" in lowered:
        return "unestimated"
    high = bool(
        re.search(
            r"high[- ]grade|higher[- ]grade|who grade\s*(iii|iv|3|4)|grade iv|grade 4",
            lowered,
        )
    )
    low = bool(
        re.search(
            r"low[- ]grade|lower[- ]grade|intermediate-grade|who grade\s*(i|ii|1|2)|grade 1",
            lowered,
        )
    )
    if high and re.search(r"higher[- ]grade less likely|high[- ]grade less likely", lowered):
        high = False
    if high and not low:
        return "high"
    if low and not high:
        return "low_or_intermediate"
    if high and low:
        return "low_or_intermediate" if re.search(r"grade\s*1", lowered) else "high"
    return "other"


def volume_values(subject: str) -> dict[str, float] | None:
    path = GEMINI_ROOT / subject / "prepared" / "case_summary.json"
    if not path.exists():
        return None
    data = json.loads(path.read_text())
    summary = data.get("tumor_component_summary") or {}
    values = {}
    for key in ("ET", "NET", "CC", "ED", "TC", "WT"):
        if key in summary and summary[key].get("volume_ml") is not None:
            values[key] = float(summary[key]["volume_ml"])
    return values or None


def volume_exact_match(report_text: str, values: dict[str, float] | None) -> dict:
    if not values:
        return {"matched": 0, "total": 0, "exact": False}
    matched = 0
    for value in values.values():
        variants = {str(value), f"{value:.3f}", f"{value:.2f}", f"{value:.1f}"}
        if value == int(value):
            variants.add(str(int(value)))
        if any(variant in report_text for variant in variants):
            matched += 1
    return {
        "matched": matched,
        "total": len(values),
        "exact": matched == len(values),
    }


def set_scores(pred: set[str], ref: set[str]) -> dict:
    overlap = pred & ref
    scores = f1_from_overlap(len(overlap), len(pred), len(ref))
    scores.update(
        {
            "generated": sorted(pred),
            "reference": sorted(ref),
            "shared": sorted(overlap),
        }
    )
    return scores


def mean(values: list[float]) -> float:
    return round(sum(values) / len(values), 4) if values else 0.0


def evaluate_subject(subject: str) -> dict:
    named_path = GEMINI_ROOT / subject / "generated" / f"{subject}.md"
    if not named_path.exists():
        raise FileNotFoundError(named_path)
    named = named_path.read_text()
    generated_sections = {
        name: extract_md_section(named, number) for number, name in NAMED_SECTIONS
    }
    reference_path = find_reference_report(subject)
    if reference_path is None:
        raise FileNotFoundError(f"No radiologist report for {subject}")
    reference_text = extract_docx_text(reference_path)
    reference_sections = extract_reference_sections(reference_text)

    generated_shared = "\n".join(generated_sections[name] for name in SHARED_SECTIONS)
    reference_shared = "\n".join(
        reference_sections.get(name.lower(), "") for name in SHARED_SECTIONS
    )
    findings_gen = generated_sections["Findings"]
    findings_ref = reference_sections.get("findings", "")
    impression_gen = generated_sections["Impression"]
    impression_ref = reference_sections.get("impression", "")
    clinical_gen = f"{findings_gen}\n{impression_gen}"
    clinical_ref = f"{findings_ref}\n{impression_ref}"

    location_scores = set_scores(location_set(clinical_gen), location_set(clinical_ref))
    generated_side = dominant_side(clinical_gen)
    reference_side = dominant_side(clinical_ref)
    laterality_agree = generated_side == reference_side
    laterality_reversal = {generated_side, reference_side} == {"left", "right"}

    feature_rows = {}
    radiologist_stated = 0
    radiologist_recovered = 0
    co_mentioned = 0
    co_agreed = 0
    for feature, pattern in FEATURE_PATTERNS.items():
        gen_status = feature_status(clinical_gen, pattern)
        ref_status = feature_status(clinical_ref, pattern)
        feature_rows[feature] = {
            "generated": gen_status,
            "reference": ref_status,
        }
        if ref_status in {"present", "absent"}:
            radiologist_stated += 1
            if gen_status == ref_status:
                radiologist_recovered += 1
        if gen_status in {"present", "absent"} and ref_status in {"present", "absent"}:
            co_mentioned += 1
            if gen_status == ref_status:
                co_agreed += 1

    volumes = volume_exact_match(named, volume_values(subject))
    generated_grade = grade_direction(generated_sections["Grade"])
    reference_grade = grade_direction(reference_sections.get("grade", ""))
    who_assigned = bool(re.search(r"\bwho grade\b", generated_sections["Grade"], re.I))
    type_labeled = bool(
        re.search(
            r"radiologic impression|not histopathologic",
            generated_sections["Type"],
            re.I,
        )
    )
    draft_labeled = "research draft" in named.lower()
    sections_complete = all(generated_sections[name] for _, name in NAMED_SECTIONS)

    qc_path = GEMINI_ROOT / subject / "generated" / f"{subject}_report_qc.json"
    checker_warnings = None
    if qc_path.exists():
        checker_warnings = json.loads(qc_path.read_text()).get("warning_count")

    return {
        "subject_id": subject,
        "mask_group": "class_ensemble" if subject in ENSEMBLE_SUBJECTS else "earlier_mask",
        "reference_path": str(reference_path),
        "section_completeness": {
            "generated_named_sections": sum(
                1 for _, name in NAMED_SECTIONS if generated_sections[name]
            ),
            "required_named_sections": len(NAMED_SECTIONS),
            "complete": sections_complete,
        },
        "lexical": {
            "findings_rouge1": rouge_n(findings_gen, findings_ref, 1),
            "findings_rouge2": rouge_n(findings_gen, findings_ref, 2),
            "findings_rougeL": rouge_l(findings_gen, findings_ref),
            "impression_rougeL": rouge_l(impression_gen, impression_ref),
            "shared_sections_rougeL": rouge_l(generated_shared, reference_shared),
        },
        "laterality": {
            "generated": generated_side,
            "reference": reference_side,
            "agree": laterality_agree,
            "left_right_reversal": laterality_reversal,
        },
        "location": location_scores,
        "features": feature_rows,
        "feature_scores": {
            "radiologist_stated": radiologist_stated,
            "radiologist_recovered": radiologist_recovered,
            "radiologist_feature_recall": (
                round(radiologist_recovered / radiologist_stated, 4)
                if radiologist_stated
                else None
            ),
            "co_mentioned": co_mentioned,
            "co_agreed": co_agreed,
            "co_mention_agreement": (
                round(co_agreed / co_mentioned, 4) if co_mentioned else None
            ),
        },
        "volumes": volumes,
        "grade": {
            "generated": generated_grade,
            "reference": reference_grade,
            "who_grade_assigned_by_generator": who_assigned,
            "directional_agree": generated_grade == reference_grade
            and generated_grade in {"high", "low_or_intermediate"},
        },
        "constraints": {
            "research_draft_labeled": draft_labeled,
            "type_labeled_as_radiologic_impression": type_labeled,
            "all_named_sections_present": sections_complete,
            "volumes_exact": volumes["exact"],
            "who_grade_withheld": not who_assigned,
        },
        "checker_warnings": checker_warnings,
    }


def summarize(rows: list[dict]) -> dict:
    def collect(path):
        values = []
        for row in rows:
            current = row
            for key in path:
                current = current[key]
            if current is not None:
                values.append(current)
        return values

    feature_stated = sum(row["feature_scores"]["radiologist_stated"] for row in rows)
    feature_recovered = sum(row["feature_scores"]["radiologist_recovered"] for row in rows)
    co_mentioned = sum(row["feature_scores"]["co_mentioned"] for row in rows)
    co_agreed = sum(row["feature_scores"]["co_agreed"] for row in rows)
    volume_matched = sum(row["volumes"]["matched"] for row in rows)
    volume_total = sum(row["volumes"]["total"] for row in rows)

    per_feature = {}
    for feature in FEATURE_PATTERNS:
        stated = 0
        recovered = 0
        mentioned_both = 0
        agreed_both = 0
        for row in rows:
            ref_status = row["features"][feature]["reference"]
            gen_status = row["features"][feature]["generated"]
            if ref_status in {"present", "absent"}:
                stated += 1
                if gen_status == ref_status:
                    recovered += 1
            if gen_status in {"present", "absent"} and ref_status in {"present", "absent"}:
                mentioned_both += 1
                if gen_status == ref_status:
                    agreed_both += 1
        per_feature[feature] = {
            "radiologist_stated": stated,
            "recovered": recovered,
            "recall": round(recovered / stated, 4) if stated else None,
            "co_mentioned": mentioned_both,
            "co_agreed": agreed_both,
            "agreement": round(agreed_both / mentioned_both, 4) if mentioned_both else None,
        }

    return {
        "n_reports": len(rows),
        "section_completeness": mean(
            [
                row["section_completeness"]["generated_named_sections"]
                / row["section_completeness"]["required_named_sections"]
                for row in rows
            ]
        ),
        "findings_rouge1_f1": mean(collect(["lexical", "findings_rouge1", "f1"])),
        "findings_rouge2_f1": mean(collect(["lexical", "findings_rouge2", "f1"])),
        "findings_rougeL_f1": mean(collect(["lexical", "findings_rougeL", "f1"])),
        "impression_rougeL_f1": mean(collect(["lexical", "impression_rougeL", "f1"])),
        "shared_sections_rougeL_f1": mean(
            collect(["lexical", "shared_sections_rougeL", "f1"])
        ),
        "laterality_accuracy": mean(
            [1.0 if row["laterality"]["agree"] else 0.0 for row in rows]
        ),
        "left_right_reversals": sum(
            1 for row in rows if row["laterality"]["left_right_reversal"]
        ),
        "location_precision": mean(collect(["location", "precision"])),
        "location_recall": mean(collect(["location", "recall"])),
        "location_f1": mean(collect(["location", "f1"])),
        "radiologist_feature_recall": (
            round(feature_recovered / feature_stated, 4) if feature_stated else None
        ),
        "feature_co_mention_agreement": (
            round(co_agreed / co_mentioned, 4) if co_mentioned else None
        ),
        "volume_exact_match_rate": (
            round(volume_matched / volume_total, 4) if volume_total else None
        ),
        "constraint_pass_rate": mean(
            [
                1.0
                if all(row["constraints"].values())
                else 0.0
                for row in rows
            ]
        ),
        "who_grade_withheld_rate": mean(
            [1.0 if row["constraints"]["who_grade_withheld"] else 0.0 for row in rows]
        ),
        "checker_pass_rate": mean(
            [
                1.0 if row["checker_warnings"] == 0 else 0.0
                for row in rows
                if row["checker_warnings"] is not None
            ]
        ),
        "per_feature": per_feature,
    }


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--subject", action="append", dest="subjects")
    parser.add_argument(
        "--output",
        type=Path,
        default=GEMINI_ROOT / "evaluation_summary.json",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    subjects = args.subjects or DEFAULT_SUBJECTS
    rows = [evaluate_subject(subject) for subject in subjects]
    ensemble_rows = [row for row in rows if row["subject_id"] in ENSEMBLE_SUBJECTS]
    payload = {
        "note": (
            "Radiologist reports were used only as evaluation keys. "
            "These metrics are automated text comparisons and are not a "
            "blinded radiologist reader study."
        ),
        "subjects": rows,
        "summary_all": summarize(rows),
        "summary_ensemble": summarize(ensemble_rows) if ensemble_rows else None,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload["summary_all"], indent=2))
    if payload["summary_ensemble"]:
        print("ENSEMBLE")
        print(json.dumps(payload["summary_ensemble"], indent=2))
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
