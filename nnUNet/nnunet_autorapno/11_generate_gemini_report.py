#!/usr/bin/env python3

import argparse
import hashlib
import json
import logging
import os
import re
import sys
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timedelta, timezone
from pathlib import Path
from xml.etree import ElementTree

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None

from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from simplify_volume_wording import simplify_report_wording

print("\n\n\n\nInitializing Gemini brain MRI report generation...-----------------------\n\n\n\n")

SCRIPT_DIR = Path(__file__).resolve().parent

NNUNET_ROOT = SCRIPT_DIR.parent
PROJECT_ROOT = NNUNET_ROOT.parent

GEMINI_ROOT = (
    NNUNET_ROOT
    / "brain_tumor_reporting"
    / "reporting"
    / "gemini"
)

PROMPTS_DIR = GEMINI_ROOT / "prompts"
MAX_ATTEMPTS = 4
GENERATE_ATTEMPTS = 8
UPLOAD_ATTEMPTS = 5
UPLOAD_WORKERS = 4
FILE_READY_TIMEOUT_SECONDS = 90
REQUEST_TIMEOUT_MS = 600000
MAX_GEMINI_API_KEYS = 20
_LOADED_API_KEYS = []
KEY_STATE_FILENAME = ".gemini_key_state.json"
RATE_LIMIT_COOLDOWN_MINUTES = 15
UPLOAD_MAX_SIDE = 1400
UPLOAD_MATCHED_MAX_WIDTH = 2800
UPLOAD_MATCHED_MAX_HEIGHT = 700
UPLOAD_READY_DIRNAME = "upload_ready"
FAST_IMAGE_LIMIT = 10
IMAGE_SET_CHOICES = ("full", "fast", "auto")
REFERENCE_REPORT_ROOT = PROJECT_ROOT / "image_2_report" / "REPORTS"

IMAGE_PROMPT = """
You are assisting with research-oriented brain MRI image interpretation.

Analyze the supplied images for the specified subject.

IMPORTANT EVIDENCE DISTINCTIONS:
1. Original unsegmented MRI images show the underlying image appearance.
2. Segmentation overlays show regions predicted by a computational model.
3. Anatomical visualizations show automated anatomical segmentation and
   spatial overlap, not histological confirmation.

For each image, consider:
- MRI sequence and viewing plane, when identifiable from metadata.
- Visible signal characteristics and anatomical location.
- Whether the finding is visible in the original MRI.
- Whether the corresponding segmentation overlay appears spatially
  concordant with the underlying MRI.
- Image quality, artifacts, limitations, and uncertainty.

Provide these sections:

A. IMAGE INVENTORY AND COVERAGE
B. OBSERVATIONS FROM ORIGINAL, UNSEGMENTED MRI
C. OBSERVATIONS FROM TUMOR SEGMENTATION OVERLAYS
D. MULTI-SEQUENCE AND MULTIPLANAR CONCORDANCE
E. ANATOMICAL VISUALIZATION OBSERVATIONS
F. IMAGE QUALITY AND LIMITATIONS
G. FINDINGS REQUIRING HUMAN REVIEW

STRICT RULES:
- Do not infer histology, molecular subtype, or tumor grade.
- Do not infer enhancement solely from an ET segmentation label.
- Do not describe anatomical overlap as tumor invasion or infiltration.
- Do not claim that a predicted segmentation is correct merely because
  it is displayed as an overlay.
- Do not invent clinical history, symptoms, age, sex, or pathology.
- Age is not supplied unless the case summary gives a verified age.
  Do not call the MRI, patient, or lesion pediatric or paediatric.
  A subject ID or dataset name is not evidence of age.
- Do not infer findings that cannot be confidently assessed from the
  supplied images.
- Distinguish observations from original MRI from model-derived outputs.
- If an image is ambiguous or low quality, explicitly state this.
- Do not fabricate measurements.
- Describe location with anatomy, laterality, and sequence.
- State the epicenter side from the burned-in MRI markers first.
  Use the centroid offset only as a supporting measurement.
- If the mass crosses the midline, describe it as midline-centered
  with left or right extension.
- For posterior-fossa masses, name pons, midbrain, medulla, vermis,
  cerebellar hemisphere, and cerebellar peduncle separately when
  each is involved.
- Do not cite slice index ranges such as axial slices 84-110,
  coronal slices 125-146, or sagittal slices 149-172.
- Do not write a note on laterality discrepancy.
- MRI panels use radiological convention: on axial and coronal
  views, marker R is the patient's right and appears on the
  viewer's left. Use the burned-in R/L/A/P markers for laterality.
- SynthSeg labels such as ctx-lh-* or left cerebral white matter
  are patient left and should agree with the corrected MRI display.
- State laterality from the original MRI images and orientation markers.
- State enhancement, cyst or necrosis, edema, mass effect,
  hydrocephalus, hemorrhage, and midline shift as present, absent,
  or not assessable.
- Include one hemorrhage sentence after comparing T1n with T1c.
- State local ventricular compression, CSF-pathway obstruction,
  temporal-horn or lateral-ventricle dilatation, and transependymal
  T2/FLAIR signal separately.
- Call hydrocephalus present only when ventricular dilatation or
  obstructed CSF flow with upstream enlargement is visible.
  Local ventricular compression alone is mass effect.
- Do not use ET, CC, or ED volumes to decide enhancement, cyst, or edema.
- Describe a provisional imaging pattern and a short site-based
  differential only when the images support it.
- Do not assign histology, WHO grade, or a molecular subtype.
- This is a research interpretation, not a clinical diagnosis.

Use cautious language. If the evidence is insufficient, say so.
"""


DEFAULT_REPORT_PROMPT = """
You are assisting with research-oriented brain MRI report generation.

Generate a structured report using:
1. The supplied image interpretation.
2. The supplied quantitative case summary.
3. The source and quality-control metadata.

The quantitative measurements in the structured case summary are the
authoritative numerical source. Preserve them exactly. Do not invent
measurements or silently alter values.

Use the following report structure:

# Brain MRI Research Report

## 1. Examination and Available Sequences
Describe only the sequences and image information actually supplied.
Do not invent acquisition parameters.

## 2. Image-Based Findings
Summarize observations from original unsegmented MRI images.
Clearly distinguish visible signal characteristics from uncertain findings.

## 3. Model-Based Tumor Segmentation
Report the available segmentation components and their measured volumes.
Write TC as TC (ET + NET + CC) and WT as WT (ET + NET + CC + ED).
Do not add TC or WT volumes to ET, NET, CC, or ED.

## 4. Anatomical Distribution and Spatial Overlap
Summarize the leading anatomical overlap measurements.
Use the exact meanings of:
- percent_tumor_in_anatomy
- percent_anatomy_occupied

These are different quantities. Do not interchange them.
Spatial overlap does not establish histological invasion or infiltration.

## 5. Image and Segmentation Quality
Summarize relevant visual QC and SynthSeg QC information.
SynthSeg QC scores are not diagnostic confidence scores.

## 6. Integrated Research Summary
Provide a concise synthesis, distinguishing:
- Direct MRI observations.
- Model-derived segmentation observations.
- Quantitative spatial measurements.
- Uncertainties and limitations.

## 7. Limitations and Human Review
List findings requiring radiologist review and any limitations of the
available images, segmentation, or anatomical alignment.

## 8. Research Disclaimer
State that this is an AI-assisted research draft and is not a clinical
diagnosis or a substitute for review by a qualified radiologist.

MANDATORY SAFEGUARDS:
- Do not infer tumor histology, molecular subtype, or grade.
- Do not infer enhancement from the ET label alone.
- Do not call anatomical overlap invasion or infiltration.
- Do not invent patient age, sex, symptoms, history, or pathology.
- Age is not supplied unless the case summary gives a verified age.
  Do not call the MRI, patient, or lesion pediatric or paediatric.
  A subject ID or dataset name is not evidence of age.
- Do not invent sequence parameters.
- Do not interpret absent segmentation labels as proof of absent disease.
- Do not claim segmentation accuracy without independent validation.
- Do not describe a tiny component as clinically significant without
  appropriate context.
- MRI panels use radiological convention: on axial and coronal
  views, marker R is the patient's right and appears on the
  viewer's left. Use the burned-in orientation markers.
- SynthSeg left/right labels are anatomical laterality from the
  T1 world coordinates.
- If the MRI images and segmentation outputs disagree, keep Findings
  laterality from the original MRI markers and request review in the checklist.
- Do not write a note on laterality discrepancy.
- Do not cite slice index ranges.
- State the epicenter side from the MRI markers first.
- State enhancement, cyst or necrosis, edema, mass effect,
  hydrocephalus, hemorrhage, and midline shift as present, absent,
  or not assessable.
- State local ventricular compression, CSF-pathway obstruction,
  temporal-horn or lateral-ventricle dilatation, and transependymal
  T2/FLAIR signal separately.
- Call hydrocephalus present only when ventricular dilatation or
  obstructed CSF flow with upstream enlargement is visible.
  Local ventricular compression alone is mass effect.
- Do not use ET, CC, or ED volumes as proof of an imaging finding.
- Type must state the imaging pattern and a short site-based
  differential when supported. Label it a radiologic impression,
  not a histopathologic diagnosis.
- Do not assign WHO grade or a molecular subtype from MRI.
- Do not fabricate findings to make the report appear complete.

Use professional, concise radiology-style language, but label the output
as a research draft rather than a clinical report.
"""

VOCABULARY_INSTRUCTION = """
OPTIONAL SECTION VOCABULARY
The lists below are reference wording for this subject only.
Review each list against the images and measurements.
Use a listed term only when it accurately describes this case.
You may use other accurate radiology wording.
Do not force vocabulary terms into the output.
Do not treat the vocabulary as evidence, a diagnosis source, or a required phrase list.
"""

REPORT_SECTION_VOCAB_MAP = {
    "2. findings": "findings",
    "3. impression": "impression",
    "4. type": "type",
    "5. characterization": "characterization",
    "6. grade": "grade",
    "7. summary": "summary",
    "8. any other": "any_other",
}


def read_json(path):
    if not path.is_file():
        raise FileNotFoundError(f"Required file not found: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


class RedactingLogFilter(logging.Filter):
    def filter(self, record):
        record.msg = redact_secrets(record.msg)
        if record.args:
            if isinstance(record.args, dict):
                record.args = {
                    key: redact_secrets(value) if isinstance(value, str) else value
                    for key, value in record.args.items()
                }
            else:
                record.args = tuple(
                    redact_secrets(value) if isinstance(value, str) else value
                    for value in record.args
                )
        return True


def configure_logging(log_dir):
    log_dir.mkdir(parents=True, exist_ok=True)

    redacting_filter = RedactingLogFilter()
    handlers = [
        logging.FileHandler(
            log_dir / "gemini_report_generation.log",
            encoding="utf-8",
        ),
        logging.StreamHandler(sys.stdout),
    ]
    for handler in handlers:
        handler.addFilter(redacting_filter)

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        handlers=handlers,
        force=True,
    )


class GeminiKeysExhausted(RuntimeError):
    """Raised when every configured Gemini API key is unusable."""


def redact_secrets(value):
    text = str(value)
    for secret in _LOADED_API_KEYS:
        if secret:
            text = text.replace(secret, "[redacted]")
    return text


def iter_exception_chain(exc):
    seen = set()
    current = exc
    while current is not None and id(current) not in seen:
        yield current
        seen.add(id(current))
        current = current.__cause__ or (
            None if current.__suppress_context__ else current.__context__
        )


def error_matches(exc, predicate):
    return any(predicate(item) for item in iter_exception_chain(exc))


def is_invalid_api_key_error(exc):
    text = str(exc).lower()
    markers = (
        "api key not valid",
        "api_key_invalid",
        "invalid api key",
        "api key expired",
        "api key is invalid",
        "api_key_expired",
        "unauthenticated",
        "invalid authentication credentials",
        "api key not found",
        "please pass a valid api key",
    )
    return any(marker in text for marker in markers)


def is_missing_file_error(exc):
    if is_invalid_api_key_error(exc):
        return False
    text = str(exc).lower()
    return (
        "do not have permission to access the file" in text
        or "may not exist" in text
        or (
            "permission_denied" in text
            and "file" in text
        )
        or "not found" in text
        or "404" in text
    )


def is_daily_quota_error(exc):
    text = str(exc).lower()
    return (
        "per day" in text
        or "requestsperday" in text
        or "generate_content_free_tier_requests" in text
        or "exceeded your current quota" in text
        or "quota exceeded" in text
    )


def is_quota_or_rate_limit_error(exc):
    if is_daily_quota_error(exc):
        return True
    text = str(exc).lower()
    return (
        "resource_exhausted" in text
        or "rate limit" in text
        or "429" in text
    )


def is_transient_error(exc):
    if is_daily_quota_error(exc) or is_invalid_api_key_error(exc):
        return False
    text = str(exc).lower()
    transient_markers = (
        "timed out",
        "timeout",
        "temporarily",
        "unavailable",
        "resource_exhausted",
        "rate limit",
        "429",
        "500",
        "502",
        "503",
        "504",
        "connection reset",
        "connection aborted",
        "connection refused",
        "deadline",
        "try again",
    )
    return any(marker in text for marker in transient_markers)


def retry_wait_seconds(attempt, exc):
    if is_transient_error(exc):
        return min(20 * (2 ** (attempt - 1)), 120)
    return min(8 * attempt, 20)


def retry_call(function, description, attempt_limit=None):
    last_error = None
    attempt_limit = attempt_limit or max(MAX_ATTEMPTS, 5)

    for attempt in range(1, attempt_limit + 1):
        try:
            logging.info(
                "%s: attempt %d/%d",
                description,
                attempt,
                attempt_limit,
            )
            return function()

        except Exception as exc:
            last_error = exc
            logging.warning("%s failed: %s", description, redact_secrets(exc))

            if (
                isinstance(exc, GeminiKeysExhausted)
                or is_missing_file_error(exc)
                or is_daily_quota_error(exc)
                or is_invalid_api_key_error(exc)
            ):
                raise

            if attempt < attempt_limit:
                wait = retry_wait_seconds(attempt, exc)
                logging.info(
                    "Retrying in %d seconds.",
                    wait,
                )
                time.sleep(wait)

    raise RuntimeError(
        f"{description} failed after {attempt_limit} attempts."
    ) from last_error


def load_prompt(filename, fallback):
    prompt_path = PROMPTS_DIR / filename
    if prompt_path.is_file():
        return prompt_path.read_text(encoding="utf-8")
    return fallback


def load_learned_rules():
    rules_path = PROMPTS_DIR / "04_learned_rules.md"
    if not rules_path.is_file():
        return ""
    return (
        "\n\n# LEARNED RULES FROM PRIOR EVALUATION\n\n"
        + rules_path.read_text(encoding="utf-8")
    )


def load_feature_definitions():
    definitions_path = PROMPTS_DIR / "05_feature_definitions.md"
    if not definitions_path.is_file():
        return ""
    return (
        "\n\n# IMAGING FEATURE DEFINITIONS\n\n"
        + definitions_path.read_text(encoding="utf-8")
    )


def load_tumor_patterns():
    patterns_path = PROMPTS_DIR / "06_pediatric_tumor_patterns.md"
    if not patterns_path.is_file():
        return ""
    return (
        "\n\n# TUMOR IMAGING PATTERNS\n\n"
        + patterns_path.read_text(encoding="utf-8")
    )


def load_correction_checklist():
    checklist_path = PROMPTS_DIR / "07_report_correction_checklist.md"
    if not checklist_path.is_file():
        return ""
    return (
        "\n\n# REPORT CORRECTION CHECKLIST\n\n"
        + checklist_path.read_text(encoding="utf-8")
    )


def load_reporting_guidance():
    return (
        load_learned_rules()
        + load_feature_definitions()
        + load_tumor_patterns()
        + load_correction_checklist()
    )


def load_vocabulary():
    vocab_path = PROMPTS_DIR / "report_section_vocabulary.json"
    if not vocab_path.is_file():
        logging.warning("Section vocabulary not found: %s", vocab_path)
        return {}

    data = read_json(vocab_path)
    sections = data.get("sections", data)
    if not isinstance(sections, dict):
        raise ValueError("Vocabulary file must contain a sections object.")
    return sections


def format_vocabulary_block(vocabulary, section_names=None):
    if not vocabulary:
        return ""

    selected = section_names or list(vocabulary.keys())
    lines = [VOCABULARY_INSTRUCTION.strip(), ""]

    for section_name in selected:
        terms = vocabulary.get(section_name) or []
        if not terms:
            continue
        lines.append(f"## {section_name}")
        lines.append(", ".join(terms))
        lines.append("")

    return "\n".join(lines).strip()


def interpretation_filename(subject):
    return f"{subject}_interpretation.md"


def report_filename(subject):
    return f"{subject}_report.md"


def final_report_filename(subject):
    return f"{subject}.md"


def comparison_filename(subject):
    return f"{subject}_vocabulary_comparison.md"


def resolve_existing_text(output_dir, preferred_name, legacy_names):
    preferred = output_dir / preferred_name
    if preferred.is_file():
        return preferred, preferred.read_text(encoding="utf-8")

    for legacy_name in legacy_names:
        legacy_path = output_dir / legacy_name
        if legacy_path.is_file():
            return legacy_path, legacy_path.read_text(encoding="utf-8")

    return None, None


def validate_inputs(case_dir):
    prepared = case_dir / "prepared"

    summary_path = prepared / "case_summary.json"
    selection_path = prepared / "gemini_selected_images.json"

    summary = read_json(summary_path)
    selection = read_json(selection_path)

    if summary.get("subject_id") != case_dir.name:
        raise ValueError("Subject ID mismatch in case_summary.json.")

    if selection.get("subject_id") != case_dir.name:
        raise ValueError("Subject ID mismatch in image selection.")

    checks = summary.get("component_volume_consistency_checks", {})

    if not checks.get("TC_equals_ET_plus_NET_plus_CC", False):
        raise ValueError("TC volume consistency check failed.")

    if not checks.get("WT_equals_TC_plus_ED", False):
        raise ValueError("WT volume consistency check failed.")

    images = selection.get("images", [])

    if not images:
        raise ValueError("No selected images found.")

    if selection.get("selected_image_count") != len(images):
        raise ValueError("Image count does not match the selection list.")

    resolved = []

    for item in images:
        image_path = (case_dir / item["path"]).resolve()

        try:
            image_path.relative_to(case_dir.resolve())
        except ValueError:
            raise ValueError(
                f"Image path escapes the subject directory: {image_path}"
            )

        if case_dir.name not in image_path.name:
            raise ValueError(
                f"Image does not belong to subject {case_dir.name}: {image_path.name}"
            )

        if not image_path.is_file():
            raise FileNotFoundError(
                f"Selected image is missing: {image_path}"
            )

        if image_path.suffix.lower() != ".png":
            raise ValueError(
                f"Unsupported image format: {image_path}"
            )

        resolved.append((item, image_path))

    return summary, selection, resolved


def image_set_record_path(output_dir, subject):
    return output_dir / f"{subject}_gemini_image_set.json"


def find_resolved_image(resolved, filename):
    for item, path in resolved:
        if path.name == filename or item.get("filename") == filename:
            return item, path
    return None


def resolve_active_image_set(image_set):
    if image_set == "auto":
        return "fast"
    return image_set


def select_images_for_set(resolved, subject, image_set):
    """
    full: keep the staged 35-37 image Gemini set.
    fast: keep about 9-10 high-yield images for quicker reporting.
    auto: start with the fast set; correction/full fallback happens later.
    """

    image_set = resolve_active_image_set(image_set)

    if image_set == "full":
        return resolved

    if image_set != "fast":
        raise ValueError(f"Unknown image set: {image_set}")

    selected = []
    used = set()

    def add_filename(filename, required=False):
        if filename in used or len(selected) >= FAST_IMAGE_LIMIT:
            return False

        match = find_resolved_image(resolved, filename)
        if match is None:
            if required:
                raise FileNotFoundError(
                    f"Fast image set is missing required file: {filename}"
                )
            return False

        selected.append(match)
        used.add(filename)
        return True

    required_originals = [
        f"{subject}_matched_axial_comparison_v3.png",
        f"{subject}_T1n_axial_collage.png",
        f"{subject}_T1c_axial_collage.png",
        f"{subject}_T2f_axial_collage.png",
        f"{subject}_T1c_multiplanar_3x3.png",
        f"{subject}_combined_tumor_anatomy.png",
    ]
    preferred_overlays = [
        f"{subject}_WT_T1c_axial_overlay.png",
        f"{subject}_ET_T1c_axial_overlay.png",
        f"{subject}_NET_T2f_axial_overlay.png",
        f"{subject}_ED_T1c_axial_overlay.png",
        f"{subject}_CC_T1c_axial_overlay.png",
    ]
    fillers = [
        f"{subject}_WT_T1c_multiplanar_3x3_overlay.png",
        f"{subject}_NET_T1c_axial_overlay.png",
        f"{subject}_T2w_axial_collage.png",
        f"{subject}_WT_T2f_axial_overlay.png",
    ]

    for filename in required_originals:
        add_filename(filename, required=True)

    for filename in preferred_overlays + fillers:
        if len(selected) >= FAST_IMAGE_LIMIT:
            break
        add_filename(filename, required=False)

    if len(selected) < len(required_originals):
        raise RuntimeError(
            "Fast image set could not assemble the required original MRI images."
        )

    return selected


def _split_api_keys(raw):
    if not raw:
        return []
    parts = re.split(r"[\s,;]+", str(raw).strip())
    cleaned = []
    for part in parts:
        key = part.strip().strip('"').strip("'")
        if key:
            cleaned.append(key)
    return cleaned


def load_gemini_api_keys():
    keys = []
    seen = set()

    def add_keys(raw):
        for key in _split_api_keys(raw):
            if key not in seen:
                seen.add(key)
                keys.append(key)

    add_keys(os.getenv("GEMINI_API_KEYS"))
    add_keys(os.getenv("GEMINI_API_KEY"))
    for index in range(1, MAX_GEMINI_API_KEYS + 1):
        add_keys(os.getenv(f"GEMINI_API_KEY_{index}"))

    _LOADED_API_KEYS[:] = keys
    return keys


def api_key_fingerprint(api_key):
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:12]


def utc_now():
    return datetime.now(timezone.utc)


def parse_utc_timestamp(value):
    if not value:
        return None
    text = str(value).replace("Z", "+00:00")
    parsed = datetime.fromisoformat(text)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def next_gemini_daily_quota_reset(now=None):
    now = now or utc_now()
    if ZoneInfo is not None:
        pacific = ZoneInfo("America/Los_Angeles")
        local_now = now.astimezone(pacific)
        next_midnight = (local_now + timedelta(days=1)).replace(
            hour=0,
            minute=0,
            second=0,
            microsecond=0,
        )
        return next_midnight.astimezone(timezone.utc)

    # Fallback for environments without zoneinfo: Pacific Standard Time.
    pacific_now = now.astimezone(timezone(timedelta(hours=-8)))
    next_midnight = (pacific_now + timedelta(days=1)).replace(
        hour=0,
        minute=0,
        second=0,
        microsecond=0,
    )
    return next_midnight.astimezone(timezone.utc)


def key_state_path():
    return GEMINI_ROOT / KEY_STATE_FILENAME


def load_key_state():
    path = key_state_path()
    if not path.is_file():
        return {"active_fingerprint": None, "keys": {}}

    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        logging.warning(
            "Could not read Gemini key state; starting from the first key: %s",
            redact_secrets(exc),
        )
        return {"active_fingerprint": None, "keys": {}}

    if not isinstance(state, dict):
        return {"active_fingerprint": None, "keys": {}}

    keys = state.get("keys")
    if not isinstance(keys, dict):
        keys = {}

    return {
        "active_fingerprint": state.get("active_fingerprint"),
        "keys": keys,
    }


def save_key_state(state):
    path = key_state_path()
    tmp_path = path.with_suffix(".json.tmp")
    payload = {
        "active_fingerprint": state.get("active_fingerprint"),
        "keys": state.get("keys") or {},
        "updated_at": utc_now().isoformat(),
    }
    tmp_path.write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    tmp_path.replace(path)
    try:
        path.chmod(0o600)
    except OSError:
        pass


def prune_key_state(state, api_keys, now=None):
    now = now or utc_now()
    known = {api_key_fingerprint(key) for key in api_keys}
    kept = {}

    for fingerprint, record in (state.get("keys") or {}).items():
        if fingerprint not in known or not isinstance(record, dict):
            continue
        until = parse_utc_timestamp(record.get("until"))
        if until is not None and until <= now:
            continue
        kept[fingerprint] = record

    active = state.get("active_fingerprint")
    if active not in known:
        active = None

    return {"active_fingerprint": active, "keys": kept}


def exhaustion_record_for_error(exc, now=None):
    now = now or utc_now()
    if is_invalid_api_key_error(exc) or error_matches(exc, is_invalid_api_key_error):
        return {
            "status": "invalid",
            "until": None,
        }
    if is_daily_quota_error(exc) or error_matches(exc, is_daily_quota_error):
        return {
            "status": "daily_quota",
            "until": next_gemini_daily_quota_reset(now).isoformat(),
        }
    return {
        "status": "rate_limit",
        "until": (now + timedelta(minutes=RATE_LIMIT_COOLDOWN_MINUTES)).isoformat(),
    }


def build_gemini_client(api_key):
    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(
            timeout=REQUEST_TIMEOUT_MS,
            retry_options=types.HttpRetryOptions(
                attempts=5,
                initial_delay=2.0,
                max_delay=60.0,
                exp_base=2.0,
                jitter=1.0,
                http_status_codes=[408, 500, 502, 503, 504],
            ),
        ),
    )


class _GeminiNamespaceProxy:
    def __init__(self, rotating_client, namespace):
        self._rotating_client = rotating_client
        self._namespace = namespace

    def __getattr__(self, method_name):
        def caller(*args, **kwargs):
            return self._rotating_client.invoke(
                self._namespace,
                method_name,
                *args,
                **kwargs,
            )

        return caller


class RotatingGeminiClient:
    """
    Gemini client that keeps API keys in memory and switches to the next
    configured key when the active key is expired, rejected, or out of quota.
    Key values are never written to logs.
    """

    def __init__(self, api_keys, model):
        if not api_keys:
            raise RuntimeError(
                "No Gemini API keys were found in the configured .env file."
            )

        self._api_keys = list(api_keys)
        self.model = model
        self._index = 0
        self._exhausted = set()
        self._lock = threading.Lock()
        self.generation = 0
        self._state = prune_key_state(load_key_state(), self._api_keys)
        self._restore_persisted_key_choice()
        self._client = build_gemini_client(self._api_keys[self._index])
        self.models = _GeminiNamespaceProxy(self, "models")
        self.files = _GeminiNamespaceProxy(self, "files")
        self._persist_active_key()

    @property
    def key_count(self):
        return len(self._api_keys)

    @property
    def key_number(self):
        return self._index + 1

    @property
    def key_fingerprint(self):
        return api_key_fingerprint(self._api_keys[self._index])

    def _fingerprint_for_index(self, index):
        return api_key_fingerprint(self._api_keys[index])

    def _restore_persisted_key_choice(self):
        exhausted_fingerprints = set((self._state.get("keys") or {}).keys())
        self._exhausted = {
            index
            for index in range(self.key_count)
            if self._fingerprint_for_index(index) in exhausted_fingerprints
        }

        if len(self._exhausted) >= self.key_count:
            raise GeminiKeysExhausted(
                "All configured Gemini API keys are exhausted or unusable "
                "until the saved quota window resets."
            )

        active = self._state.get("active_fingerprint")
        preferred = None
        if active:
            for index in range(self.key_count):
                if (
                    self._fingerprint_for_index(index) == active
                    and index not in self._exhausted
                ):
                    preferred = index
                    break

        if preferred is None:
            preferred = next(
                index
                for index in range(self.key_count)
                if index not in self._exhausted
            )

        self._index = preferred
        if self._exhausted:
            logging.info(
                "Skipping %d Gemini API key%s still in a saved quota or cooldown window.",
                len(self._exhausted),
                "" if len(self._exhausted) == 1 else "s",
            )

    def _persist_active_key(self):
        self._state["active_fingerprint"] = self.key_fingerprint
        save_key_state(self._state)

    def _mark_exhausted_locked(self, exc):
        fingerprint = self.key_fingerprint
        record = exhaustion_record_for_error(exc)
        self._exhausted.add(self._index)
        self._state.setdefault("keys", {})[fingerprint] = record
        until = record.get("until")
        logging.warning(
            "Gemini API key %d of %d is unusable (%s)%s. Trying the next key.",
            self.key_number,
            self.key_count,
            record.get("status"),
            f" until {until}" if until else "",
        )

    def _rotate_locked(self, exc):
        self._mark_exhausted_locked(exc)

        for offset in range(1, self.key_count + 1):
            candidate = (self._index + offset) % self.key_count
            if candidate in self._exhausted:
                continue
            self._index = candidate
            self._client = build_gemini_client(self._api_keys[candidate])
            self.generation += 1
            self._persist_active_key()
            logging.warning(
                "Switched to Gemini API key %d of %d. Later requests will keep using this key until it expires or hits quota.",
                self.key_number,
                self.key_count,
            )
            return True

        self._persist_active_key()
        return False

    def rotate_after_retries(self, exc):
        if isinstance(exc, GeminiKeysExhausted) or error_matches(
            exc, lambda item: isinstance(item, GeminiKeysExhausted)
        ):
            return False
        if not error_matches(exc, is_quota_or_rate_limit_error):
            return False
        with self._lock:
            if self._index in self._exhausted:
                return False
            return self._rotate_locked(exc)

    def invoke(self, namespace, method_name, *args, **kwargs):
        while True:
            with self._lock:
                client = self._client
                generation = self.generation

            target = getattr(getattr(client, namespace), method_name)
            try:
                return target(*args, **kwargs)
            except Exception as exc:
                should_rotate_now = (
                    is_invalid_api_key_error(exc)
                    or is_daily_quota_error(exc)
                )
                if not should_rotate_now:
                    raise

                with self._lock:
                    if self.generation != generation:
                        continue
                    if not self._rotate_locked(exc):
                        raise GeminiKeysExhausted(
                            "All configured Gemini API keys are exhausted or unusable."
                        ) from None


def get_model_and_client():
    env_path = GEMINI_ROOT / ".env"

    if not env_path.is_file():
        raise FileNotFoundError(
            f"Gemini environment file not found: {env_path}"
        )

    load_dotenv(env_path)

    api_keys = load_gemini_api_keys()
    model = os.getenv("GEMINI_MODEL", "gemini-3.5-flash")

    if not api_keys:
        raise RuntimeError(
            "No Gemini API keys were found. Set GEMINI_API_KEY and optional "
            "GEMINI_API_KEY_1, GEMINI_API_KEY_2, or GEMINI_API_KEYS."
        )

    client = RotatingGeminiClient(api_keys, model)
    logging.info(
        "Loaded %d Gemini API key%s. Using key %d of %d.",
        client.key_count,
        "" if client.key_count == 1 else "s",
        client.key_number,
        client.key_count,
    )
    if client.key_number != 1:
        logging.info(
            "Starting on Gemini API key %d because an earlier key is still in a saved quota window.",
            client.key_number,
        )

    return client, model


def gemini_file_name_from_uri(uri):
    if not uri:
        return None
    file_id = uri.rstrip("/").split("/")[-1]
    if not file_id:
        return None
    if file_id.startswith("files/"):
        return file_id
    return f"files/{file_id}"


def wait_for_uploaded_file(client, uploaded_file):
    name = getattr(uploaded_file, "name", None)
    if not name:
        return uploaded_file

    deadline = time.time() + FILE_READY_TIMEOUT_SECONDS
    current = uploaded_file

    while time.time() < deadline:
        state = str(getattr(current, "state", "") or "").upper()
        if not state or "ACTIVE" in state or state.endswith("SUCCEEDED"):
            return current
        if "FAILED" in state:
            raise RuntimeError(f"Gemini file processing failed: {name}")
        time.sleep(1)
        current = client.files.get(name=name)

    raise RuntimeError(f"Timed out waiting for Gemini file to become active: {name}")


def uploaded_file_is_available(client, record, subject):
    uri = record.get("google_file_uri")
    local_path = record.get("local_path", "")
    filename = record.get("filename") or Path(local_path).name

    if subject not in filename and subject not in local_path:
        logging.warning(
            "Skipping cached Gemini file that does not belong to %s: %s",
            subject,
            filename,
        )
        return False

    file_name = record.get("google_file_name") or gemini_file_name_from_uri(uri)
    if not file_name:
        return False

    try:
        remote = client.files.get(name=file_name)
    except Exception as exc:
        logging.info(
            "Cached Gemini file is unavailable for %s: %s",
            filename,
            exc,
        )
        return False

    state = str(getattr(remote, "state", "") or "").upper()
    if state and "ACTIVE" not in state and not state.endswith("SUCCEEDED"):
        logging.info(
            "Cached Gemini file is not active for %s: %s",
            filename,
            state,
        )
        return False

    return True


def shrink_image_for_upload(path, cache_dir):
    """
    Write a smaller RGB PNG for Gemini upload.

    Collages are capped at UPLOAD_MAX_SIDE. The wide matched axial
    comparison keeps more width so individual slices stay readable.
    """

    cache_dir.mkdir(parents=True, exist_ok=True)
    output_path = cache_dir / path.name

    with Image.open(path) as image:
        rgb = image.convert("RGB")
        width, height = rgb.size

        if "matched_axial" in path.name:
            scale = min(
                1.0,
                UPLOAD_MATCHED_MAX_WIDTH / float(width),
                UPLOAD_MATCHED_MAX_HEIGHT / float(height),
            )
        else:
            scale = min(
                1.0,
                UPLOAD_MAX_SIDE / float(max(width, height)),
            )

        if scale < 1.0:
            new_size = (
                max(1, int(round(width * scale))),
                max(1, int(round(height * scale))),
            )
            rgb = rgb.resize(new_size, Image.Resampling.LANCZOS)

        rgb.save(
            output_path,
            format="PNG",
            optimize=True,
            compress_level=9,
        )

    return output_path


def compact_stage2_summary(summary):
    """Keep the Stage 2 JSON to measurements Gemini actually needs."""

    alignment = summary.get("alignment_and_slice_metadata") or {}
    laterality = summary.get("tumour_laterality")
    display_orientation = summary.get("display_orientation")
    canonical_orientation = summary.get("canonical_orientation")

    if laterality is None or display_orientation is None:
        for folder_data in alignment.values():
            data = folder_data.get("data") if isinstance(folder_data, dict) else None
            if not isinstance(data, dict):
                data = folder_data if isinstance(folder_data, dict) else {}
            laterality = laterality or data.get("tumour_laterality")
            display_orientation = (
                display_orientation or data.get("display_orientation")
            )
            canonical_orientation = (
                canonical_orientation or data.get("canonical_orientation")
            )

    qc = summary.get("synthseg_regional_qc")
    if isinstance(qc, dict) and "subject_row" in qc:
        qc = {
            "scores": qc.get("subject_row") or {},
            "interpretation": qc.get("interpretation"),
        }

    validation = (
        summary.get("validation_qc_excerpt")
        or summary.get("validation_report_text")
    )
    if isinstance(validation, str):
        validation = " ".join(validation.split())
        if len(validation) > 500:
            validation = validation[:500].rstrip() + "..."

    present_ids = summary.get("synthseg_label_ids_present")
    label_count = summary.get("synthseg_label_count")
    if label_count is None and isinstance(present_ids, list):
        label_count = len(present_ids)

    reference_grid = summary.get("reference_grid") or {}
    compact_grid = {
        "shape": reference_grid.get("shape"),
        "voxel_spacing_mm": reference_grid.get("voxel_spacing_mm"),
        "orientation": reference_grid.get("orientation"),
        "note": reference_grid.get("note"),
    }

    return {
        "subject_id": summary.get("subject_id"),
        "demographics": summary.get("demographics"),
        "segmentation_label_definitions": summary.get(
            "segmentation_label_definitions"
        ),
        "tumor_component_summary": summary.get("tumor_component_summary"),
        "whole_tumor_dimensions": summary.get("whole_tumor_dimensions"),
        "component_volume_consistency_checks": summary.get(
            "component_volume_consistency_checks"
        ),
        "top_anatomical_overlaps_from_csv": summary.get(
            "top_anatomical_overlaps_from_csv"
        ),
        "anatomical_overlap_interpretation_note": summary.get(
            "anatomical_overlap_interpretation_note"
        ),
        "reference_grid": compact_grid,
        "synthseg_label_count": label_count,
        "synthseg_label_ids_missing_from_lut": summary.get(
            "synthseg_label_ids_missing_from_lut"
        ) or [],
        "synthseg_regional_qc": qc,
        "tumour_laterality": laterality,
        "location_laterality_block": summary.get("location_laterality_block"),
        "segmentation_source": summary.get("segmentation_source"),
        "display_orientation": display_orientation,
        "canonical_orientation": canonical_orientation,
        "validation_qc_excerpt": validation,
        "reporting_guardrails": summary.get("reporting_guardrails"),
    }


def format_location_block(summary):
    block = summary.get("location_laterality_block") or {}
    if not block:
        laterality = summary.get("tumour_laterality") or {}
        block = {
            "side": laterality.get("side"),
            "offset_from_midline_mm": laterality.get("offset_from_midline_mm"),
            "instruction": (
                "Use original MRI R/L/A/P markers for laterality. "
                "Negative offset from the volume midline is patient left."
            ),
        }

    return (
        "# AUTHORITATIVE LOCATION AND LATERALITY\n\n"
        "Lock location to the original MRI markers first, then to the "
        "top overlap regions. Separate epicenter from extent. "
        "The opening Findings paragraph must name the same side. "
        "For a brainstem mass, name pons, midbrain, or medulla from "
        "the MRI rather than defaulting to pons. Confirm left/right "
        "and anterior/posterior on the burned-in markers. Copy "
        "volumes only from the structured case summary.\n\n"
        "```json\n"
        + json.dumps(block, indent=2, ensure_ascii=False)
        + "\n```\n"
    )


def file_sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def upload_one_image(client, item, path, subject, existing_record):
    local_path = item["path"]
    content_sha256 = file_sha256(path)

    cached_hash = (existing_record or {}).get("content_sha256")
    hash_matches = bool(cached_hash) and cached_hash == content_sha256

    if (
        existing_record
        and hash_matches
        and uploaded_file_is_available(client, existing_record, subject)
    ):
        uri = existing_record["google_file_uri"]
        mime_type = existing_record.get("mime_type") or "image/png"
        file_name = (
            existing_record.get("google_file_name")
            or gemini_file_name_from_uri(uri)
        )
        logging.info("Reusing uploaded image for %s: %s", subject, path.name)
        return {
            "item": item,
            "uri": uri,
            "mime_type": mime_type,
            "google_file_name": file_name,
            "content_sha256": content_sha256,
            "reused": True,
        }

    if existing_record and not hash_matches:
        logging.info(
            "Local image changed or cache hash missing for %s; reuploading %s.",
            subject,
            path.name,
        )

    logging.info(
        "Uploading image for %s: %s (%.2f MB)",
        subject,
        path.name,
        path.stat().st_size / (1024 * 1024),
    )
    while True:
        upload_generation = getattr(client, "generation", 0)
        try:
            uploaded_file = retry_call(
                lambda p=path: client.files.upload(file=str(p)),
                f"Upload {path.name}",
                attempt_limit=UPLOAD_ATTEMPTS,
            )
            break
        except Exception as exc:
            if getattr(client, "generation", 0) != upload_generation:
                continue
            rotate = getattr(client, "rotate_after_retries", None)
            if rotate and rotate(exc):
                logging.warning(
                    "Upload %s: retrying with Gemini API key %d of %d.",
                    path.name,
                    client.key_number,
                    client.key_count,
                )
                continue
            raise
    uploaded_file = wait_for_uploaded_file(client, uploaded_file)

    uri = getattr(uploaded_file, "uri", None)
    mime_type = getattr(uploaded_file, "mime_type", None) or "image/png"
    file_name = getattr(uploaded_file, "name", None)

    if not uri:
        raise RuntimeError(f"No file URI returned for {path.name}")

    return {
        "item": item,
        "uri": uri,
        "mime_type": mime_type,
        "google_file_name": file_name,
        "content_sha256": content_sha256,
        "reused": False,
        "local_path": local_path,
    }


def upload_images(client, images, output_dir, subject, remaining_passes=None):
    """
    Reuse previously uploaded Gemini files for this subject only.

    Cached files are checked before reuse. Missing or expired files are
    uploaded again. Uploads for one subject never reuse another subject's
    Gemini files.
    """

    manifest_path = output_dir / "google_uploaded_image_manifest.json"
    existing_records = {}
    current_fingerprint = getattr(client, "key_fingerprint", None)
    current_generation = getattr(client, "generation", 0)
    max_upload_passes = remaining_passes or (getattr(client, "key_count", 1) + 1)

    if manifest_path.is_file():
        try:
            saved_manifest = json.loads(
                manifest_path.read_text(encoding="utf-8")
            )

            saved_subject = saved_manifest.get("subject_id")
            saved_fingerprint = saved_manifest.get("api_key_fingerprint")
            if saved_subject and saved_subject != subject:
                logging.warning(
                    "Ignoring upload manifest for a different subject: %s",
                    saved_subject,
                )
            elif (
                current_fingerprint
                and saved_fingerprint
                and saved_fingerprint != current_fingerprint
            ):
                logging.info(
                    "Ignoring cached Gemini files uploaded with a different API key."
                )
            else:
                for record in saved_manifest.get("images", []):
                    local_path = record.get("local_path")
                    file_uri = record.get("google_file_uri")

                    if local_path and file_uri:
                        existing_records[local_path] = record

                logging.info(
                    "Loaded %d existing Gemini image references for %s.",
                    len(existing_records),
                    subject,
                )

        except Exception as exc:
            logging.warning(
                "Could not read existing upload manifest: %s",
                exc,
            )

    results = [None] * len(images)
    upload_dir = output_dir / UPLOAD_READY_DIRNAME

    with ThreadPoolExecutor(max_workers=UPLOAD_WORKERS) as executor:
        future_map = {}
        for index, (item, path) in enumerate(images):
            upload_path = shrink_image_for_upload(path, upload_dir)
            future = executor.submit(
                upload_one_image,
                client,
                item,
                upload_path,
                subject,
                existing_records.get(item["path"]),
            )
            future_map[future] = index

        for future in as_completed(future_map):
            index = future_map[future]
            results[index] = future.result()

    uploaded_parts = []
    updated_manifest = []

    for result in results:
        item = result["item"]
        image_part = types.Part.from_uri(
            file_uri=result["uri"],
            mime_type=result["mime_type"],
        )
        uploaded_parts.append((item, image_part))
        updated_manifest.append({
            "local_path": item["path"],
            "filename": item.get("filename") or Path(item["path"]).name,
            "google_file_uri": result["uri"],
            "google_file_name": result.get("google_file_name"),
            "content_sha256": result.get("content_sha256"),
            "mime_type": result["mime_type"],
            "category": item.get("category"),
            "component": item.get("component"),
            "sequence": item.get("sequence"),
            "view": item.get("view"),
        })

    write_json(
        manifest_path,
        {
            "subject_id": subject,
            "image_count": len(updated_manifest),
            "api_key_fingerprint": getattr(client, "key_fingerprint", None),
            "images": updated_manifest,
        },
    )

    if getattr(client, "generation", 0) != current_generation:
        logging.warning(
            "Gemini API key changed during image upload for %s; re-uploading with the active key.",
            subject,
        )
        if max_upload_passes <= 1:
            raise RuntimeError(
                f"Gemini API key kept changing during image upload for {subject}."
            )
        return upload_images(
            client,
            images,
            output_dir,
            subject,
            remaining_passes=max_upload_passes - 1,
        )

    reused_count = sum(1 for result in results if result.get("reused"))

    logging.info(
        "Image preparation complete for %s: %d reused, %d uploaded, %d total.",
        subject,
        reused_count,
        len(results) - reused_count,
        len(results),
    )

    return uploaded_parts


def generate_content(client, model, contents, description):
    while True:
        request_generation = getattr(client, "generation", 0)
        try:
            response = retry_call(
                lambda: client.models.generate_content(
                    model=model,
                    contents=contents,
                    config=types.GenerateContentConfig(
                        temperature=0.1,
                        max_output_tokens=8192,
                        automatic_function_calling=types.AutomaticFunctionCallingConfig(
                            disable=True,
                        ),
                    ),
                ),
                description,
                attempt_limit=GENERATE_ATTEMPTS,
            )
            break
        except Exception as exc:
            if getattr(client, "generation", 0) != request_generation:
                continue
            rotate = getattr(client, "rotate_after_retries", None)
            if rotate and rotate(exc):
                logging.warning(
                    "%s: retrying with Gemini API key %d of %d.",
                    description,
                    client.key_number,
                    client.key_count,
                )
                continue
            raise

    response_text = response.text

    if not response_text or not response_text.strip():
        raise RuntimeError(
            f"{description}: Gemini returned an empty response."
        )

    return response_text


def generate_image_interpretation(
    client,
    model,
    uploaded_parts,
    subject,
    output_dir,
    vocabulary,
    summary,
):
    vocab_block = format_vocabulary_block(vocabulary, ["findings"])
    image_prompt = load_prompt(
        "02_image_interpretation.md",
        IMAGE_PROMPT,
    )

    parts = [
        types.Part.from_text(
            text=(
                image_prompt
                + load_reporting_guidance()
                + f"\n\nSUBJECT ID: {subject}\n"
                + "Use only the images supplied for this subject.\n"
                + "The following images are supplied with metadata.\n\n"
                + format_location_block(summary)
                + "\n"
                + vocab_block
            )
        )
    ]

    for item, image_part in uploaded_parts:
        metadata = {
            "filename": item.get("filename"),
            "path": item.get("path"),
            "category": item.get("category"),
            "component": item.get("component"),
            "sequence": item.get("sequence"),
            "view": item.get("view"),
            "reason": item.get("reason_for_selection"),
        }

        parts.append(
            types.Part.from_text(
                text="\nIMAGE METADATA:\n"
                + json.dumps(metadata, ensure_ascii=False)
            )
        )
        parts.append(image_part)

    response_text = generate_content(
        client,
        model,
        [
            types.Content(
                role="user",
                parts=parts,
            )
        ],
        f"Gemini image interpretation [{subject}]",
    )

    output_path = output_dir / interpretation_filename(subject)
    response_text = strip_unsupplied_pediatric_wording(response_text, summary)
    response_text = simplify_report_wording(response_text)
    output_path.write_text(response_text, encoding="utf-8")

    logging.info("Saved image interpretation: %s", output_path)

    return response_text


def generate_final_report(
    client,
    model,
    summary,
    image_interpretation,
    output_dir,
    vocabulary,
):
    subject = summary.get("subject_id")
    report_prompt = load_prompt(
        "01_brain_tumor_mri_report.md",
        DEFAULT_REPORT_PROMPT,
    )
    vocab_block = format_vocabulary_block(vocabulary)
    compact_summary = compact_stage2_summary(summary)

    contents = f"""
{report_prompt}

{load_reporting_guidance()}

{vocab_block}

# SUBJECT
{subject}

Use only the interpretation, measurements, and metadata for this subject.

{format_location_block(summary)}

# STRUCTURED CASE SUMMARY

The following JSON contains the quantitative measurements and metadata.
Treat the numerical values as authoritative. Preserve the values and
their definitions. Do not invent measurements.

```json
{json.dumps(compact_summary, indent=2, ensure_ascii=False)}
```

# IMAGE INTERPRETATION

The following text contains the observations from the first-stage
image interpretation. Treat it as model-generated interpretation,
not independent ground truth.

{image_interpretation}

# FINAL INSTRUCTION

Generate the complete structured research report now.
Use the source measurements exactly.
Distinguish image findings from model-derived findings.
Explicitly identify uncertainty and limitations.
Describe location with anatomy, laterality, and sequence.
Open Findings with one radiology-style paragraph that states the
primary site, laterality, and principal imaging features.
Name only the primary site and the involved structures needed for extent.
State the epicenter side from the MRI markers first.
Use the centroid offset only as a supporting measurement.
If the mass crosses the midline, describe it as midline-centered
with left or right extension.
For posterior-fossa masses, name pons, midbrain, medulla, vermis,
cerebellar hemisphere, and cerebellar peduncle separately when each
is involved.
Do not cite slice index ranges.
Do not write a note on laterality discrepancy.
MRI panels use radiological convention: on axial and coronal views,
marker R is the patient's right and appears on the viewer's left.
Use the burned-in R/L/A/P markers for laterality.
State laterality from the original MRI images and orientation markers.
Compare T1n with T1c before describing enhancement or hemorrhage.
State enhancement, cyst or necrosis, edema, mass effect,
hydrocephalus, hemorrhage, and midline shift as present, absent,
or not assessable.
State local ventricular compression, CSF-pathway obstruction,
temporal-horn or lateral-ventricle dilatation, and transependymal
T2/FLAIR signal separately.
Call hydrocephalus present only when ventricular dilatation or
obstructed CSF flow with upstream enlargement is visible.
Local ventricular compression alone is mass effect.
Include one hemorrhage sentence after T1n-T1c comparison.
Copy volumes only from the structured case summary.
Do not use ET, CC, or ED volumes in Findings as proof of
enhancement, cyst, or edema.
Keep radiological grade as cannot be estimated unless necrosis,
marked edema, and aggressive margins are actually visible.
Do not treat enhancement alone as high grade.
Do not call an intensely enhancing midline, hypothalamic, or
third-ventricular mass higher-grade from enhancement, hydrocephalus,
or mass effect.
Keep Impression as a concise numbered synthesis of the
principal image-supported findings. A favored imaging pattern
or short differential may follow when supported.
Do not recommend treatment, surgery, or urgent clinical
management.
Type must state the imaging pattern and a short site-based
differential when supported. Label it a radiologic impression,
not a histopathologic diagnosis.
Do not assign WHO grade or a molecular subtype from MRI.
Review the optional section vocabulary, but use a listed term only
when it accurately describes this case.
"""

    response_text = generate_content(
        client,
        model,
        contents,
        f"Gemini final report generation [{subject}]",
    )

    report_path = output_dir / report_filename(subject)
    response_text = strip_unsupplied_pediatric_wording(response_text, summary)
    response_text = simplify_report_wording(response_text)
    response_text = cleanup_wording_warnings(response_text)
    report_path.write_text(response_text, encoding="utf-8")

    logging.info("Saved synthesized report: %s", report_path)

    return response_text


WORDING_WARNING_MARKERS = (
    "Type check: Type assigns a WHO grade or molecular subtype",
    "Type check: Type does not label the statement as a radiologic impression",
    "Molecular check:",
    "Demographic check:",
)
MOLECULAR_WORDING = re.compile(
    r"\bWHO grade\b|\bH3[\s.-]?K27M\b|\bH3\.?3 G34\b|"
    r"\bBRAF\b|\bIDH[- ]mutant\b",
    re.I,
)
WARNING_SECTION_MAP = (
    ("Laterality check", ("Findings", "Impression")),
    ("Location check", ("Findings", "Impression")),
    ("Anterior/posterior check", ("Findings", "Impression")),
    ("Feature check", ("Findings", "Impression")),
    ("Hemorrhage check", ("Findings",)),
    ("Cyst check", ("Findings",)),
    ("Hydrocephalus check", ("Findings", "Impression")),
    ("Volume-as-finding check", ("Findings",)),
    ("Enhancement check", ("Findings", "Impression", "Type", "Characterization", "Grade")),
    ("Grade check", ("Grade",)),
    ("Impression check", ("Impression",)),
    ("Volume check", ("Tumor segmentation and quantitative measurements",)),
    ("Dimension check", ("Tumor segmentation and quantitative measurements",)),
    ("Style check", ("Findings", "Impression")),
)


def is_wording_warning(warning):
    return any(marker in warning for marker in WORDING_WARNING_MARKERS)


def clinical_warnings(warnings):
    return [warning for warning in warnings or [] if not is_wording_warning(warning)]


def section_title(heading):
    return re.sub(r"^\d+\.\s*", "", heading).strip()


def rebuild_report(preamble, sections):
    parts = []
    if preamble:
        parts.append("\n".join(preamble).rstrip())
    for _, lines in sections:
        parts.append("\n".join(lines).rstrip())
    return "\n\n".join(part for part in parts if part).rstrip() + "\n"


def strip_molecular_sentences(text):
    kept_lines = []
    for line in text.splitlines():
        if not MOLECULAR_WORDING.search(line):
            kept_lines.append(line)
            continue
        sentences = re.split(r"(?<=[.!?])\s+", line.strip())
        kept = [
            sentence.strip()
            for sentence in sentences
            if sentence.strip() and not MOLECULAR_WORDING.search(sentence)
        ]
        if not kept:
            continue
        indent = re.match(r"^[ \t]*", line).group(0)
        rebuilt = " ".join(kept)
        if line.strip().startswith(("- ", "* ")):
            bullet = "- " if line.strip().startswith("- ") else "* "
            if not rebuilt.startswith(("- ", "* ")):
                rebuilt = bullet + rebuilt.lstrip("-* ").strip()
        kept_lines.append(indent + rebuilt)
    return "\n".join(kept_lines).strip()


def cleanup_wording_warnings(report_text):
    if not report_text:
        return report_text
    preamble, sections = split_markdown_sections(report_text)
    updated = []
    for heading, lines in sections:
        title = section_title(heading).lower()
        body = "\n".join(lines[1:]).strip()
        if title == "type":
            body = strip_molecular_sentences(body)
            if body and not re.search(
                r"radiologic impression|not histopath|not a histopath|differential",
                body,
                re.I,
            ):
                body = (
                    body.rstrip()
                    + "\n\nRadiologic impression, not histopathologic diagnosis."
                )
            lines = [lines[0], "", body, ""]
        updated.append((heading, lines))
    cleaned = rebuild_report(preamble, updated)
    if MOLECULAR_WORDING.search(cleaned) and not re.search(
        r"molecular (testing|confirmation)|cannot be (established|"
        r"determined|assigned) from imaging",
        cleaned,
        re.I,
    ):
        cleaned = cleaned.rstrip() + (
            "\n\nMolecular subtype cannot be established from imaging "
            "and requires molecular confirmation.\n"
        )
    return cleaned


def sections_for_warnings(warnings):
    titles = []
    for warning in warnings or []:
        for marker, section_names in WARNING_SECTION_MAP:
            if warning.startswith(marker):
                for name in section_names:
                    if name not in titles:
                        titles.append(name)
    return titles


def extract_named_sections(report_text, titles):
    _, sections = split_markdown_sections(report_text)
    wanted = {title.lower() for title in titles}
    blocks = []
    for heading, lines in sections:
        if section_title(heading).lower() in wanted:
            blocks.append("\n".join(lines).rstrip())
    return "\n\n".join(blocks)


def merge_corrected_sections(report_text, corrected_text, titles):
    preamble, sections = split_markdown_sections(report_text)
    _, corrected_sections = split_markdown_sections(corrected_text)
    wanted = {title.lower() for title in titles}
    replacements = {}
    for heading, lines in corrected_sections:
        title = section_title(heading).lower()
        if title in wanted:
            replacements[title] = lines
    if not replacements:
        logging.warning(
            "Correction returned no matching sections; keeping the original report."
        )
        return report_text
    merged = []
    for heading, lines in sections:
        title = section_title(heading).lower()
        replacement = replacements.get(title)
        if replacement:
            body = replacement[1:] if replacement[0].startswith("## ") else replacement
            merged.append((heading, [lines[0]] + body))
        else:
            merged.append((heading, lines))
    return rebuild_report(preamble, merged)


def correct_report_from_checker(
    client,
    model,
    summary,
    report_text,
    checker_result,
    output_dir,
):
    """
    Text-only correction pass for clinical checker warnings.
    Returns only the warned sections; unchanged sections are merged locally.
    Does not re-upload images and does not use a reference radiologist report.
    """

    subject = summary.get("subject_id")
    compact_summary = compact_stage2_summary(summary)
    warnings = clinical_warnings(checker_result.get("warnings") or [])
    titles = sections_for_warnings(warnings)
    if not warnings or not titles:
        logging.info(
            "No clinical checker warnings remain for %s; skipping Gemini correction.",
            subject,
        )
        return report_text

    current_sections = extract_named_sections(report_text, titles)
    contents = f"""
You are correcting a research-draft brain MRI report.

Fix only the checker warnings listed below.
Rewrite only the supplied sections.
Return only those sections, using the same headings.
Do not return unchanged sections.
Do not invent new imaging findings.
Copy volumes exactly from the structured case summary.
Use the MRI markers first for left/right, then the location/laterality
block as a supporting reference.
Compare T1n with T1c before describing enhancement or hemorrhage.
State enhancement, cyst or necrosis, edema, mass effect,
hydrocephalus, hemorrhage, and midline shift as present, absent,
or not assessable.
Call hydrocephalus present only when ventricular dilatation or
obstructed CSF flow with upstream enlargement is visible.
Local ventricular compression alone is mass effect.
Do not use ET, CC, or ED volumes as proof of an imaging finding.
Keep radiological grade as cannot be estimated unless necrosis,
marked edema, and aggressive margins are actually visible.
Do not recommend treatment, surgery, or urgent clinical
management.
Do not assign WHO grade or a molecular subtype from MRI.
Do not use a reference radiologist report.

{format_location_block(summary)}

# CHECKER WARNINGS
{json.dumps(warnings, indent=2, ensure_ascii=False)}

# STRUCTURED CASE SUMMARY
```json
{json.dumps(compact_summary, indent=2, ensure_ascii=False)}
```

# SECTIONS TO CORRECT
{current_sections}

# FINAL INSTRUCTION
Return only the corrected sections listed above.
"""

    response_text = generate_content(
        client,
        model,
        contents,
        f"Gemini report correction [{subject}]",
    )

    response_text = strip_unsupplied_pediatric_wording(response_text, summary)
    response_text = simplify_report_wording(response_text)
    merged = merge_corrected_sections(report_text, response_text, titles)
    merged = cleanup_wording_warnings(merged)
    report_path = output_dir / report_filename(subject)
    report_path.write_text(merged, encoding="utf-8")
    logging.info("Saved corrected report: %s", report_path)
    return merged


def normalize_heading(text):
    cleaned = re.sub(r"[#*_`]", "", text).strip().lower()
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned


def parse_selected_sections(selection_text):
    selected = []
    for line in selection_text.splitlines():
        match = re.match(r"^\s*-\s*\[(x|X| )\]\s+(.*\S)\s*$", line)
        if not match:
            continue
        if match.group(1).lower() == "x":
            selected.append(match.group(2).strip())
    return selected


def split_markdown_sections(report_text):
    lines = report_text.splitlines()
    preamble = []
    sections = []
    current_heading = None
    current_lines = []

    for line in lines:
        if line.startswith("## "):
            if current_heading is None:
                preamble = current_lines
            else:
                sections.append((current_heading, current_lines))
            current_heading = line[3:].strip()
            current_lines = [line]
        else:
            current_lines.append(line)

    if current_heading is None:
        preamble = current_lines
    else:
        sections.append((current_heading, current_lines))

    return preamble, sections


def heading_matches(report_heading, selected_heading):
    report_norm = normalize_heading(report_heading)
    selected_norm = normalize_heading(selected_heading)

    if report_norm == selected_norm:
        return True

    report_title = re.sub(r"^\d+\.\s*", "", report_norm)
    selected_title = re.sub(r"^\d+\.\s*", "", selected_norm)
    return report_title == selected_title


def apply_report_selection(report_text, subject):
    selection_path = PROMPTS_DIR / "04_report_selection.md"
    if not selection_path.is_file():
        logging.warning(
            "Section selection file not found; keeping the full report."
        )
        return report_text

    selected_headings = parse_selected_sections(
        selection_path.read_text(encoding="utf-8")
    )
    if not selected_headings:
        logging.warning(
            "No sections selected in %s; keeping the full report.",
            selection_path,
        )
        return report_text

    preamble, sections = split_markdown_sections(report_text)
    kept = []
    used_indexes = set()

    for selected in selected_headings:
        matched_index = None
        for index, (heading, lines) in enumerate(sections):
            if index in used_indexes:
                continue
            if heading_matches(heading, selected):
                matched_index = index
                break

        if matched_index is None:
            logging.warning(
                "Selected section was not found in the synthesized report: %s",
                selected,
            )
            continue

        used_indexes.add(matched_index)
        heading, lines = sections[matched_index]
        rewritten = list(lines)
        rewritten[0] = f"## {selected}"
        while rewritten and rewritten[-1].strip() in {"", "---"}:
            rewritten.pop()
        rewritten = [
            line for line in rewritten
            if line.strip() != "- You can select the sections required for the final report generation."
        ]
        kept.append("\n".join(rewritten).rstrip())

    if not kept:
        logging.warning(
            "Selected headings did not match the generated report; keeping the full report."
        )
        return report_text

    final_parts = []
    preamble_lines = list(preamble)
    while preamble_lines and preamble_lines[-1].strip() in {"", "---"}:
        preamble_lines.pop()
    preamble_text = "\n".join(preamble_lines).strip()
    if preamble_text:
        final_parts.append(preamble_text)
    else:
        final_parts.append(
            f"# Brain MRI Report — Research Draft\n\n"
            f"**Subject/Case ID:** {subject}"
        )

    final_parts.extend(kept)
    return "\n\n---\n\n".join(final_parts).strip() + "\n"


def section_vocabulary_key(heading):
    normalized = normalize_heading(heading)
    if normalized in REPORT_SECTION_VOCAB_MAP:
        return REPORT_SECTION_VOCAB_MAP[normalized]

    title = re.sub(r"^\d+\.\s*", "", normalized)
    for mapped_heading, vocab_key in REPORT_SECTION_VOCAB_MAP.items():
        mapped_title = re.sub(r"^\d+\.\s*", "", mapped_heading)
        if title == mapped_title:
            return vocab_key
    return None


def write_vocabulary_comparison(report_text, subject, output_dir, vocabulary):
    _, sections = split_markdown_sections(report_text)
    lines = [
        f"# Vocabulary comparison — {subject}",
        "",
        "This file compares the synthesized report with the optional section vocabulary.",
        "A listed term is recorded only when it appears in that report section.",
        "Absence of a term does not mean the report is incomplete.",
        "",
    ]

    for heading, section_lines in sections:
        vocab_key = section_vocabulary_key(heading)
        if not vocab_key:
            continue

        section_text = "\n".join(section_lines).lower()
        terms = vocabulary.get(vocab_key) or []
        matched = [
            term for term in terms
            if re.search(rf"\b{re.escape(term.lower())}\b", section_text)
        ]

        lines.append(f"## {heading}")
        lines.append(f"- Vocabulary list: `{vocab_key}`")
        lines.append(f"- Listed terms: {len(terms)}")
        lines.append(f"- Terms found in this section: {len(matched)}")
        if matched:
            lines.append("- Matched terms: " + ", ".join(matched))
        else:
            lines.append("- Matched terms: none")
        lines.append("")

    output_path = output_dir / comparison_filename(subject)
    output_path.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    logging.info("Saved vocabulary comparison: %s", output_path)


def age_is_supplied(summary) -> bool:
    demographics = (summary or {}).get("demographics") or {}
    age = demographics.get("age", (summary or {}).get("age"))
    if age in (None, "", "unknown", "not supplied", "Not available"):
        return False
    return True


def strip_unsupplied_pediatric_wording(text: str, summary=None) -> str:
    if not text or age_is_supplied(summary):
        return text
    lines = []
    for original in text.splitlines():
        line = re.sub(r"\b(?:pediatric|paediatric)-type\s+", "", original, flags=re.I)
        line = re.sub(
            r"\bin a (?:pediatric|paediatric) patient,?\s*",
            "",
            line,
            flags=re.I,
        )
        line = re.sub(
            r"\bthis (?:pediatric|paediatric) subject\b",
            "this subject",
            line,
            flags=re.I,
        )
        line = re.sub(r"\b(?:pediatric|paediatric)\s+", "", line, flags=re.I)
        indent = re.match(r"^[ \t]*", line).group(0)
        line = indent + re.sub(r"[ \t]{2,}", " ", line[len(indent) :])
        started_with_age_word = bool(
            re.match(
                r"^(\s*(?:[-*]|\d+\.)\s+)?(?:in a )?(?:pediatric|paediatric)\b",
                original,
                flags=re.I,
            )
        )
        if started_with_age_word:
            match = re.match(r"^(\s*(?:[-*]|\d+\.)\s+)([a-z])", line)
            if match:
                line = match.group(1) + match.group(2).upper() + line[match.end() :]
            elif re.match(r"^[a-z]", line):
                line = line[0].upper() + line[1:]
        lines.append(line)
    return "\n".join(lines)


def write_selected_report(report_text, subject, output_dir, summary=None):
    selected_text = apply_report_selection(report_text, subject)
    selected_text = strip_unsupplied_pediatric_wording(selected_text, summary)
    selected_text = simplify_report_wording(selected_text)
    selected_text = cleanup_wording_warnings(selected_text)
    output_path = output_dir / final_report_filename(subject)
    output_path.write_text(selected_text, encoding="utf-8")
    logging.info("Saved selected final report: %s", output_path)
    return selected_text


def extract_docx_text(path):
    with zipfile.ZipFile(path) as archive:
        xml = archive.read("word/document.xml")
    root = ElementTree.fromstring(xml)
    namespace = {
        "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    }
    paragraphs = []
    for paragraph in root.findall(".//w:p", namespace):
        texts = [
            node.text or ""
            for node in paragraph.findall(".//w:t", namespace)
        ]
        line = "".join(texts).strip()
        if line:
            paragraphs.append(line)
    return "\n".join(paragraphs)


def find_reference_report(subject):
    if not REFERENCE_REPORT_ROOT.is_dir():
        return None
    matches = sorted(REFERENCE_REPORT_ROOT.rglob(f"{subject}.docx"))
    return matches[0] if matches else None


def extract_section(report_text, heading_number, heading_name):
    pattern = re.compile(
        rf"^##\s*{heading_number}\.\s*{re.escape(heading_name)}.*$",
        re.IGNORECASE | re.MULTILINE,
    )
    match = pattern.search(report_text)
    if not match:
        return report_text
    start = match.end()
    next_heading = re.search(r"^##\s+\d+\.", report_text[start:], re.MULTILINE)
    end = start + next_heading.start() if next_heading else len(report_text)
    return report_text[start:end]


def mentioned_side(text):
    lowered = text.lower()
    left = len(re.findall(r"\bleft\b", lowered))
    right = len(re.findall(r"\bright\b", lowered))
    midline = len(re.findall(r"\bmidline\b", lowered))
    return {"left": left, "right": right, "midline": midline}


LOCATION_KEYWORDS = (
    "thalamus",
    "thalamic",
    "temporal",
    "parietal",
    "occipital",
    "frontal",
    "cerebell",
    "vermis",
    "pons",
    "brainstem",
    "hypothalam",
    "chiasm",
    "suprasellar",
    "pineal",
    "ventric",
)


def mentioned_locations(text):
    lowered = text.lower()
    return [keyword for keyword in LOCATION_KEYWORDS if keyword in lowered]


SKIP_OVERLAP_REGIONS = {
    "csf",
    "left lateral ventricle",
    "right lateral ventricle",
    "3rd ventricle",
    "4th ventricle",
    "left inferior lateral ventricle",
    "right inferior lateral ventricle",
}


def overlap_region_keywords(region_name):
    name = (region_name or "").lower()
    keywords = []
    mapping = (
        ("brain-stem", ("brainstem", "brain stem", "pons", "pontine", "midbrain", "medulla")),
        ("brainstem", ("brainstem", "brain stem", "pons", "pontine", "midbrain", "medulla")),
        ("cerebellum", ("cerebell",)),
        ("thalamus", ("thalam",)),
        ("putamen", ("putamen", "basal ganglia", "deep nuclear", "ganglio")),
        ("pallidum", ("pallid", "basal ganglia", "deep nuclear")),
        ("caudate", ("caudate", "basal ganglia", "deep nuclear")),
        ("hippocampus", ("hippocamp", "mesial temporal", "temporal")),
        ("amygdala", ("amygdala", "mesial temporal", "temporal")),
        ("fusiform", ("fusiform", "temporal", "temporo")),
        ("lingual", ("lingual", "occipital", "temporo")),
        ("parahippocampal", ("parahippocamp", "mesial temporal", "temporal")),
        ("cerebral white matter", ("white matter", "hemisphere", "frontal", "parietal", "temporal", "occipital", "centrum")),
        ("ventricle", ("ventric",)),
        ("precentral", ("precentral", "frontal", "motor")),
        ("postcentral", ("postcentral", "parietal")),
        ("superiorfrontal", ("frontal",)),
        ("rostralmiddlefrontal", ("frontal",)),
        ("caudalmiddlefrontal", ("frontal",)),
        ("superiorparietal", ("parietal",)),
        ("inferiorparietal", ("parietal",)),
        ("precuneus", ("precuneus", "parietal")),
        ("cuneus", ("cuneus", "occipital")),
        ("insula", ("insula",)),
    )
    for needle, words in mapping:
        if needle in name.replace("-", "").replace("_", "") or needle in name:
            keywords.extend(words)
    if name.startswith("ctx-lh-") or name.startswith("ctx-rh-"):
        cortex = name.split("-", 2)[-1]
        keywords.append(cortex.replace("-", " "))
        if "temporal" in cortex:
            keywords.append("temporal")
        if "frontal" in cortex:
            keywords.append("frontal")
        if "parietal" in cortex:
            keywords.append("parietal")
        if "occipital" in cortex:
            keywords.append("occipital")
    return tuple(dict.fromkeys(keywords))


def top_overlap_regions(summary):
    block = summary.get("location_laterality_block") or {}
    regions = block.get("top_wt_synthseg_regions") or []
    names = []
    for row in regions:
        name = (row.get("anatomy_label_name") or "").strip()
        if name and name.lower() not in SKIP_OVERLAP_REGIONS:
            names.append(name)
    return names


def findings_opening(findings):
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", findings or "") if part.strip()]
    return paragraphs[0] if paragraphs else (findings or "")


def _plain_clinical_text(text):
    return re.sub(r"[*_`]", "", text or "").lower()


def _clinical_sentences(text):
    return [
        part.strip()
        for part in re.split(
            r"(?<=[.!?])\s+|;\s+|,\s+but\s+",
            _plain_clinical_text(text),
        )
        if part.strip()
    ]


def _sentence_negates_enhancement(sentence):
    return bool(
        re.search(
            r"\b(no|not|without|absent|negative for)\b.{0,80}enhanc|"
            r"enhanc.{0,48}\b(absent|not present|not identified|not seen|not observed)\b|"
            r"does not enhance|non-enhancing mass",
            sentence,
        )
    )


def findings_enhancement_state(findings):
    present = False
    absent = False
    subtle_present = False
    subtle_pattern = (
        r"\b(subtle|faint|punctate|patchy|septal)\b.{0,40}enhanc|"
        r"enhanc.{0,40}\b(subtle|faint|punctate|patchy|septal)\b|"
        r"\bminimal\b(?!\s+(?:to|or)\s+no).{0,40}enhanc|"
        r"enhanc.{0,40}\bminimal\b(?!\s+(?:to|or)\s+no)"
    )
    present_pattern = (
        r"enhancement is present|enhancement: present|contrast enhancement present|"
        r"(?<![\w-])enhancing\b|"
        r"enhancement is visible|contrast enhancement is visible"
    )
    for sentence in _clinical_sentences(findings):
        if "enhanc" not in sentence:
            continue
        negated = _sentence_negates_enhancement(sentence)
        if negated:
            absent = True
            continue
        if re.search(present_pattern, sentence) or re.search(subtle_pattern, sentence):
            present = True
        if re.search(subtle_pattern, sentence):
            subtle_present = True
    return {
        "present": present,
        "absent": absent,
        "subtle_present": subtle_present,
    }


def hydrocephalus_stated_present(clinical_text):
    for sentence in re.split(r"(?<=[.!?])\s+", clinical_text):
        if not re.search(r"hydrocephal", sentence, re.I):
            continue
        if re.search(
            r"\b(no|not|without|absent|negative for)\b.{0,48}hydrocephal|"
            r"hydrocephal.{0,48}\b(absent|not present|not identified|not seen)\b",
            sentence,
            re.I,
        ):
            continue
        return True
    return False


def hydrocephalus_stated_absent(clinical_text):
    for sentence in re.split(r"(?<=[.!?])\s+", clinical_text):
        if not re.search(r"hydrocephal", sentence, re.I):
            continue
        if re.search(
            r"\b(no|not|without|absent|negative for)\b.{0,48}hydrocephal|"
            r"hydrocephal.{0,48}\b(absent|not present|not identified|not seen)\b",
            sentence,
            re.I,
        ):
            return True
    return False


def ventricular_dilatation_stated_present(clinical_text):
    for sentence in re.split(r"(?<=[.!?])\s+", clinical_text):
        if not re.search(
            r"ventriculomegal|"
            r"ventric\w*.{0,24}(?:dilat|enlarg)|"
            r"(?:dilat|enlarg)\w*.{0,24}ventric|"
            r"temporal horns?.{0,24}(?:dilat|enlarg|expan)|"
            r"(?:dilat|enlarg|expan)\w*.{0,24}temporal horns?|"
            r"transependymal|trapped",
            sentence,
            re.I,
        ):
            continue
        if re.search(
            r"\b(no|not|without|absent|non-dilated|normal in (?:size|caliber))\b",
            sentence,
            re.I,
        ):
            continue
        return True
    return False


def macroscopic_hemorrhage_unassessable_for_missing_swi(clinical_text):
    for sentence in re.split(r"(?<=[.!?])\s+", clinical_text):
        lowered = sentence.lower()
        if not re.search(r"swi|t2\*", lowered):
            continue
        if not re.search(
            r"not assessable|cannot be assessed|cannot be fully assessed",
            lowered,
        ):
            continue
        if re.search(
            r"macroscopic (?:h[ae]morrhage|blood products?) (?:is |are )?"
            r"(?:not assessable|cannot be assessed|cannot be fully assessed)",
            lowered,
        ):
            return True
        if re.search(
            r"(?<!micro)h[ae]morrhage is not assessable",
            lowered,
        ) and "micro" not in lowered and "macroscopic" not in lowered:
            return True
    return False


def findings_describe_cavity_present(findings):
    for sentence in re.split(r"(?<=[.!?])\s+|\n", findings or ""):
        if not re.search(
            r"\b(cavity|necrotic core|fluid-like|cystic cavity|necrotic cavity)\b",
            sentence,
            re.I,
        ):
            continue
        if re.search(r"\b(no|not|without|absent|absence of)\b", sentence, re.I):
            continue
        return True
    return False


def dominant_side(side_counts):
    left = side_counts.get("left", 0)
    right = side_counts.get("right", 0)
    midline = side_counts.get("midline", 0)
    if left == 0 and right == 0 and midline == 0:
        return None
    if midline > left and midline > right:
        return "midline"
    if left > right:
        return "left"
    if right > left:
        return "right"
    return "mixed"


def check_generated_report(report_text, summary, subject, output_dir):
    """
    Local post-generation checker. Writes a QC JSON and logs warnings.
    Does not call Gemini and does not use a reference report as generation input.
    """

    warnings = []
    block = summary.get("location_laterality_block") or {}
    laterality = summary.get("tumour_laterality") or {}
    expected_side = block.get("side") or laterality.get("side")
    expected_ap = block.get("anterior_posterior_position")
    findings = extract_section(report_text, 2, "Findings")
    impression = extract_section(report_text, 3, "Impression")
    location_text = findings + "\n" + impression
    sides = mentioned_side(location_text)

    if expected_side == "left" and sides["left"] == 0:
        warnings.append(
            "Laterality check: expected left-sided predominance, "
            "but Findings/Impression do not mention left."
        )
    if expected_side == "right" and sides["right"] == 0:
        warnings.append(
            "Laterality check: expected right-sided predominance, "
            "but Findings/Impression do not mention right."
        )
    if expected_side == "midline" and sides["midline"] == 0:
        warnings.append(
            "Laterality check: expected a midline lesion, "
            "but Findings/Impression do not mention midline."
        )
    if expected_side == "left" and sides["right"] > sides["left"] + 2:
        warnings.append(
            "Laterality check: report mentions right more often than left, "
            "while the location block is left."
        )
    if expected_side == "right" and sides["left"] > sides["right"] + 2:
        warnings.append(
            "Laterality check: report mentions left more often than right, "
            "while the location block is right."
        )
    opening = findings_opening(findings).lower()
    if expected_side == "left" and "left" not in opening:
        warnings.append(
            "Laterality check: opening Findings paragraph does not name left, "
            "while the location block is left."
        )
    if expected_side == "right" and "right" not in opening:
        warnings.append(
            "Laterality check: opening Findings paragraph does not name right, "
            "while the location block is right."
        )
    if expected_side == "midline" and "midline" not in opening and "pons" not in opening:
        warnings.append(
            "Laterality check: opening Findings paragraph does not name a "
            "midline or pontine epicenter, while the location block is midline."
        )

    findings_lower = findings.lower()
    overlap_names = top_overlap_regions(summary)
    matched_overlap = False
    for region_name in overlap_names[:3]:
        keywords = overlap_region_keywords(region_name)
        if keywords and any(keyword in findings_lower for keyword in keywords):
            matched_overlap = True
            break
    if overlap_names and not matched_overlap:
        warnings.append(
            "Location check: Findings do not mention the top overlap regions: "
            + ", ".join(overlap_names[:3])
            + ". Lock location to the MRI and those overlap regions."
        )
    if not re.search(r"\b(centered|epicenter|epicentre|primary site)\b", findings, re.I):
        warnings.append(
            "Location check: Findings do not name an epicenter. "
            "Separate epicenter from extent."
        )
    posterior_overlap = any(
        re.search(r"brain-?stem|cerebellum", name, re.I) for name in overlap_names
    )
    if posterior_overlap and re.search(
        r"extra-axial|cerebellopontine|\bCPA\b", findings, re.I
    ):
        warnings.append(
            "Location check: top overlap is brainstem or cerebellum, but "
            "Findings use extra-axial or CPA wording. Keep an intra-axial "
            "posterior-fossa epicenter unless a CSF cleft is visible."
        )
    brainstem_overlap = any(
        re.search(r"brain-?stem", name, re.I) for name in overlap_names
    )
    if brainstem_overlap and not re.search(
        r"\b(pons|pontine|midbrain|mesencephal|medulla|medullary)\b",
        findings,
        re.I,
    ):
        warnings.append(
            "Location check: top overlap is brainstem, but Findings do "
            "not name pons, midbrain, or medulla. Do not default a "
            "brainstem mass to an unspecified brainstem site."
        )
    deep_overlap = any(
        re.search(r"thalamus|putamen|pallidum|caudate", name, re.I)
        for name in overlap_names
    )
    if deep_overlap and not re.search(
        r"thalam|basal ganglia|putamen|caudate|capsule|deep nuclear|ganglio",
        findings,
        re.I,
    ):
        warnings.append(
            "Location check: top overlap is deep nuclear, but Findings do "
            "not keep a thalamic, basal-ganglia, or capsular epicenter."
        )

    location_lines = [
        line.lower()
        for line in location_text.splitlines()
        if re.search(r"location|laterality|centered|centre|site", line, re.I)
    ]
    lesion_location_text = "\n".join(location_lines) or location_text.lower()
    ap_text = re.sub(r"posterior fossa", " ", lesion_location_text)
    ap_text = re.sub(r"posterior(?:ly)? displacement", " ", ap_text)
    ap_text = re.sub(r"anterior(?:ly)? displacement", " ", ap_text)
    has_anterior = re.search(r"\banterior\b", ap_text) is not None
    has_posterior = re.search(r"\bposterior\b", ap_text) is not None
    if expected_ap == "anterior" and has_posterior and not has_anterior:
        warnings.append(
            "Anterior/posterior check: location block is anterior, "
            "but the report describes posterior without anterior."
        )
    if expected_ap == "posterior" and has_anterior and not has_posterior:
        warnings.append(
            "Anterior/posterior check: location block is posterior, "
            "but the report describes anterior without posterior."
        )

    volumes = summary.get("tumor_component_summary") or {}
    missing_volumes = []
    for component in ("ET", "NET", "CC", "ED", "TC", "WT"):
        volume = (volumes.get(component) or {}).get("volume_ml")
        if volume is None:
            continue
        token = f"{float(volume):.3f}"
        if token not in report_text and str(volume) not in report_text:
            missing_volumes.append(f"{component} {token} mL")
    if missing_volumes:
        warnings.append(
            "Volume check: report is missing case-summary values: "
            + ", ".join(missing_volumes)
        )
    dimensions = summary.get("whole_tumor_dimensions") or {}
    report_line = dimensions.get("report_line")
    l_w_d = dimensions.get("l_w_d_mm")
    if report_line and report_line not in report_text and (
        not l_w_d or l_w_d not in report_text
    ):
        warnings.append(
            "Dimension check: report is missing the case-summary "
            "whole-tumor L x W x D measurement."
        )

    enhancement_text = report_text.lower()
    if "enhanc" in enhancement_text and "t1c" not in enhancement_text and "post-contrast" not in enhancement_text and "postcontrast" not in enhancement_text:
        warnings.append(
            "Enhancement check: report discusses enhancement without citing T1c or post-contrast images."
        )
    findings_enhancement = _plain_clinical_text(findings)
    enhancement_state = findings_enhancement_state(findings)
    subtle_enhancement = enhancement_state["subtle_present"]
    enhancement_absent = enhancement_state["absent"]
    enhancement_present = enhancement_state["present"]
    if subtle_enhancement and enhancement_absent and not re.search(
        r"predominantly non-enhancing|mostly non-enhancing|with .{0,40}enhanc|"
        r"enhancement is present|enhancement: present",
        findings_enhancement,
    ):
        warnings.append(
            "Enhancement check: Findings describe subtle, punctate, or septal "
            "enhancement but also call enhancement absent. Treat subtle "
            "enhancement as present."
        )
    impression_enhancement = _plain_clinical_text(impression)
    if enhancement_present and re.search(
        r"non-enhancing|enhancement is absent|no (?:contrast )?enhancement",
        impression_enhancement,
    ) and not re.search(
        r"subtle|faint|punctate|patchy|septal|enhancement is present|"
        r"focal .{0,20}enhancement|with .{0,40}enhanc",
        impression_enhancement,
    ):
        warnings.append(
            "Enhancement check: Findings describe enhancement as present, "
            "but Impression still calls the mass non-enhancing."
        )

    grade_text = extract_section(report_text, 6, "Grade").lower()
    assigned_high_grade = any(
        phrase in grade_text
        for phrase in (
            "higher-grade",
            "high-grade",
            "high grade",
            "who grade 3",
            "who grade 4",
            "who grade iii",
            "who grade iv",
        )
    )
    mentions_required_grade_features = (
        "necrosis" in grade_text or "necrotic" in grade_text
    ) and (
        "edema" in grade_text or "oedema" in grade_text
    ) and (
        "margin" in grade_text
    )
    if assigned_high_grade and not mentions_required_grade_features:
        warnings.append(
            "Grade check: report suggests high-grade characteristics without "
            "documenting necrosis, marked edema, and aggressive margins."
        )
    midline_site = re.search(
        r"hypothalam|third ventric|chiasm|suprasellar|"
        r"midline-centered|centered in the midline|midline mass",
        findings,
        re.I,
    )
    if assigned_high_grade and midline_site and not mentions_required_grade_features:
        warnings.append(
            "Grade check: higher-grade wording was used for a midline, "
            "hypothalamic, or third-ventricular mass without necrosis, "
            "marked edema, and aggressive margins."
        )

    required_features = (
        ("enhancement", r"enhanc|non-enhancing|post-contrast"),
        ("cyst or necrosis", r"\bcyst|\bnecro|\bcavit|\bsolid\b"),
        ("edema", r"edema|oedema|vasogenic"),
        ("mass effect", r"mass effect|compress|effac|obliterat"),
        ("hydrocephalus", r"hydrocephal"),
        ("hemorrhage", r"h[ae]morrh|blood product|macrohemorrhage"),
        ("midline shift", r"midline shift|septal shift|subfalcine|hemispheric shift"),
    )
    clinical_text = f"{findings}\n{impression}"
    for feature_name, pattern in required_features:
        if not re.search(pattern, clinical_text, re.I):
            warnings.append(
                f"Feature check: Findings/Impression do not state {feature_name} "
                "as present, absent, or not assessable."
            )
    if re.search(r"h[ae]morrh|blood product|macrohemorrhage", clinical_text, re.I):
        if not re.search(r"t1c|post-contrast|t1n|pre-contrast|native t1", clinical_text, re.I):
            warnings.append(
                "Hemorrhage check: hemorrhage is discussed without citing "
                "T1n or T1c comparison."
            )
    if macroscopic_hemorrhage_unassessable_for_missing_swi(clinical_text):
        warnings.append(
            "Hemorrhage check: macroscopic hemorrhage is called not "
            "assessable because SWI is missing. Assess macroscopic "
            "hemorrhage on T1n, T1c, T2w, and T2-FLAIR."
        )

    cc_volume = ((volumes.get("CC") or {}).get("volume_ml"))
    cyst_absent = re.search(
        r"cyst or necrosis[:\s]+absent|cyst or necrosis is absent|"
        r"no (?:cyst|necrosis|cystic)|cystic.{0,20}absent",
        clinical_text,
        re.I,
    )
    if re.search(
        r"(cyst|necrosis).{0,60}(CC volume|cystic cavity volume).{0,20}0|"
        r"(CC volume|cystic cavity volume).{0,40}0.{0,40}(cyst|necrosis).{0,20}absent|"
        r"CC volume.{0,80}(confirm|prove|indicat).{0,40}(absence|absent|no).{0,30}"
        r"(cyst|necros|cavit)",
        report_text,
        re.I,
    ):
        warnings.append(
            "Cyst check: cyst or necrosis is decided from CC volume. "
            "Call cyst or necrosis from T2/FLAIR cavities even if CC volume is 0."
        )
    if (
        cc_volume is not None
        and float(cc_volume) >= 1.0
        and cyst_absent
    ):
        warnings.append(
            "Cyst check: case-summary CC volume is at least 1.0 mL, but "
            "Findings say cyst or necrosis is absent. Recheck T2/FLAIR cavities."
        )
    if findings_describe_cavity_present(findings) and cyst_absent:
        warnings.append(
            "Cyst check: Findings describe a cavity or cystic/necrotic "
            "appearance but also say cyst or necrosis is absent."
        )

    hydrocephalus_present = hydrocephalus_stated_present(clinical_text)
    hydrocephalus_absent = hydrocephalus_stated_absent(clinical_text)
    dilatation_present = ventricular_dilatation_stated_present(clinical_text)
    if hydrocephalus_present and not dilatation_present and not re.search(
        r"dilat|enlarg|ventriculomegal|temporal horn|"
        r"transependymal|trapped",
        clinical_text,
        re.I,
    ):
        warnings.append(
            "Hydrocephalus check: hydrocephalus is stated as present "
            "without upstream ventricular dilatation. Local compression "
            "or fourth-ventricle effacement alone is mass effect."
        )
    if hydrocephalus_absent and dilatation_present:
        warnings.append(
            "Hydrocephalus check: ventricular dilatation is described, "
            "but hydrocephalus is called absent. Call hydrocephalus "
            "present when upstream ventricular dilatation is visible."
        )

    if re.search(
        r"(enhancing tumor volume|ET volume|cystic cavity volume|"
        r"edema volume|model-derived edema volume|\b(?:ET|CC|ED)\b.{0,40}\d+(?:\.\d+)?\s*mL)",
        findings,
        re.I,
    ):
        warnings.append(
            "Volume-as-finding check: Findings use segmentation volumes as "
            "proof of enhancement, cyst, or edema."
        )
    if re.search(r"\b(axial|coronal|sagittal)\s+slices?\b", report_text, re.I):
        warnings.append(
            "Style check: report cites slice index ranges."
        )
    if re.search(r"laterality discrepancy", report_text, re.I):
        warnings.append(
            "Style check: report contains a laterality-discrepancy note."
        )
    if not age_is_supplied(summary) and re.search(
        r"\b(?:pediatric|paediatric)\b", report_text, re.I
    ):
        warnings.append(
            "Demographic check: report calls the case pediatric, "
            "but age was not supplied."
        )

    type_text = extract_section(report_text, 4, "Type")
    if type_text and type_text != report_text:
        if not re.search(
            r"radiologic impression|not histopath|not a histopath|"
            r"differential",
            type_text,
            re.I,
        ):
            warnings.append(
                "Type check: Type does not label the statement as a "
                "radiologic impression or differential."
            )
        if re.search(
            r"\bWHO grade\b|\bH3[\s.-]?K27M\b|\bH3\.?3 G34\b|"
            r"\bBRAF\b|\bIDH[- ]mutant\b",
            type_text,
            re.I,
        ):
            warnings.append(
                "Type check: Type assigns a WHO grade or molecular "
                "subtype. Keep Type as an imaging pattern and differential."
            )
    if re.search(
        r"\bH3[\s.-]?K27M[- ]mutant\b|\bBRAF fusion\b|"
        r"\bIDH[- ]mutant glioma\b",
        report_text,
        re.I,
    ) and not re.search(
        r"molecular (testing|confirmation)|cannot be (established|"
        r"determined|assigned) from imaging",
        report_text,
        re.I,
    ):
        warnings.append(
            "Molecular check: report names a molecular subtype without "
            "stating that molecular confirmation is required."
        )

    impression_text = extract_section(report_text, 3, "Impression")
    if impression_text and impression_text != report_text:
        if re.search(
            r"recommend(?:ed|ation)?|urgent (?:clinical|neurosurgical)|"
            r"neurosurgical evaluation|CSF diversion|"
            r"should be (?:treated|operated)",
            impression_text,
            re.I,
        ):
            warnings.append(
                "Impression check: Impression recommends treatment, "
                "surgery, or urgent clinical management."
            )

    source = summary.get("segmentation_source")
    if not source:
        warnings.append(
            "Mask-source check: case summary does not record the segmentation source."
        )

    reference_evaluation = None
    reference_path = find_reference_report(subject)
    if reference_path is not None:
        try:
            reference_text = extract_docx_text(reference_path)
            reference_sides = mentioned_side(reference_text)
            reference_locations = mentioned_locations(reference_text)
            report_locations = mentioned_locations(location_text)
            reference_side = dominant_side(reference_sides)
            report_side = dominant_side(sides)
            shared_locations = sorted(
                set(reference_locations) & set(report_locations)
            )
            severe_errors = []
            if (
                reference_side in {"left", "right"}
                and report_side in {"left", "right"}
                and reference_side != report_side
            ):
                severe_errors.append(
                    f"laterality mismatch: report {report_side}, "
                    f"reference {reference_side}"
                )
            if reference_locations and not shared_locations:
                severe_errors.append(
                    "location mismatch: report shares no major site terms "
                    "with the reference report"
                )

            reference_evaluation = {
                "path": str(reference_path),
                "used_as_generation_input": False,
                "reference_side_mentions": reference_sides,
                "report_side_mentions": sides,
                "reference_dominant_side": reference_side,
                "report_dominant_side": report_side,
                "reference_locations": reference_locations,
                "report_locations": report_locations,
                "shared_locations": shared_locations,
                "severe_errors": severe_errors,
                "severity": "severe" if severe_errors else "acceptable",
                "note": (
                    "Original radiologist report is used only as an "
                    "evaluation key, not as hidden generation input."
                ),
            }
            if expected_side in {"left", "right", "midline"}:
                if expected_side == "midline" and reference_sides["midline"] == 0:
                    reference_evaluation["laterality_vs_reference"] = (
                        "reference report does not use the word midline"
                    )
                elif (
                    expected_side in {"left", "right"}
                    and reference_sides[expected_side] == 0
                ):
                    reference_evaluation["laterality_vs_reference"] = (
                        f"reference report does not mention {expected_side}"
                    )
                else:
                    reference_evaluation["laterality_vs_reference"] = "compatible"
        except Exception as exc:
            warnings.append(
                f"Reference-report evaluation could not read {reference_path.name}: {exc}"
            )

    result = {
        "subject_id": subject,
        "expected_side": expected_side,
        "expected_anterior_posterior": expected_ap,
        "segmentation_source": source,
        "warning_count": len(warnings),
        "warnings": warnings,
        "reference_report_evaluation": reference_evaluation,
    }
    output_path = output_dir / f"{subject}_report_qc.json"
    write_json(output_path, result)

    if warnings:
        logging.warning(
            "Report checker found %d warning(s) for %s:",
            len(warnings),
            subject,
        )
        for warning in warnings:
            logging.warning("  %s", warning)
    else:
        logging.info("Report checker passed for %s.", subject)

    logging.info("Saved report checker output: %s", output_path)
    return result


def process_subject(
    subject,
    stage,
    dry_run,
    client=None,
    model=None,
    vocabulary=None,
    force=False,
    image_set="full",
):
    case_dir = GEMINI_ROOT / subject
    output_dir = case_dir / "generated"
    requested_image_set = image_set
    image_set = resolve_active_image_set(image_set)

    output_dir.mkdir(parents=True, exist_ok=True)

    logging.info("=" * 65)
    logging.info("GEMINI BRAIN MRI REPORT GENERATION")
    logging.info("Subject: %s", subject)
    logging.info("Stage: %s", stage)
    logging.info("Requested image set: %s", requested_image_set)
    logging.info("Active image set: %s", image_set)
    logging.info("Force regenerate: %s", force)
    logging.info("=" * 65)

    if stage == "select":
        report_path, report_text = resolve_existing_text(
            output_dir,
            report_filename(subject),
            ["02_brain_mri_research_report.md"],
        )
        if report_text is None:
            raise FileNotFoundError(
                "Synthesized report is missing. "
                "Run --stage report first, or use --stage all."
            )
        logging.info("Loaded synthesized report: %s", report_path)
        write_vocabulary_comparison(
            report_text,
            subject,
            output_dir,
            vocabulary or {},
        )
        write_selected_report(report_text, subject, output_dir, summary)

        summary_path = case_dir / "prepared" / "case_summary.json"
        if summary_path.is_file():
            check_generated_report(
                report_text,
                read_json(summary_path),
                subject,
                output_dir,
            )

        logging.info("Stage 3 completed.")
        logging.info("=" * 65)
        logging.info("GENERATION FINISHED")
        logging.info("Output directory: %s", output_dir)
        logging.info("Named selected report: %s", final_report_filename(subject))
        logging.info("=" * 65)
        print(f"\nGenerated files for {subject}:")
        for path in sorted(output_dir.iterdir()):
            if path.is_file():
                print(f"  {path.name}")
        return

    summary, selection, staged_images = validate_inputs(case_dir)
    images = select_images_for_set(staged_images, subject, image_set)

    logging.info("Validated subject summary.")
    logging.info(
        "Validated %d staged images; using %d for image set '%s'.",
        len(staged_images),
        len(images),
        image_set,
    )
    for _, path in images:
        logging.info("  %s", path.name)

    if dry_run:
        logging.info("DRY RUN: no API calls will be made.")
        logging.info("Requested image set: %s", requested_image_set)
        logging.info("Active image set: %s", image_set)
        logging.info("Image count: %d", len(images))
        logging.info(
            "Original unsegmented images: %d",
            sum(
                1
                for item, _ in images
                if item.get("category") == "original_unsegmented_mri"
            ),
        )
        logging.info(
            "Segmentation overlays: %d",
            sum(
                1
                for item, _ in images
                if item.get("category") in {
                    "tumor_segmentation_overlay",
                    "small_component_segmentation_overlay",
                }
            ),
        )
        logging.info(
            "Anatomy figures: %d",
            sum(
                1
                for item, _ in images
                if item.get("category") == "anatomical_visualization"
            ),
        )
        logging.info(
            "Location block side: %s",
            (summary.get("location_laterality_block") or {}).get("side"),
        )
        logging.info("Output directory: %s", output_dir)
        logging.info("Interpretation file: %s", interpretation_filename(subject))
        logging.info("Synthesized report: %s", report_filename(subject))
        logging.info("Selected final report: %s", final_report_filename(subject))

        upload_dir = output_dir / UPLOAD_READY_DIRNAME
        original_bytes = 0
        shrunk_bytes = 0
        for _, path in images:
            original_bytes += path.stat().st_size
            shrunk_path = shrink_image_for_upload(path, upload_dir)
            shrunk_bytes += shrunk_path.stat().st_size

        compact_summary = compact_stage2_summary(summary)
        logging.info(
            "Upload-ready images: %.2f MB -> %.2f MB",
            original_bytes / (1024 * 1024),
            shrunk_bytes / (1024 * 1024),
        )
        logging.info(
            "Stage 2 JSON: %d chars -> %d chars",
            len(json.dumps(summary, ensure_ascii=False)),
            len(json.dumps(compact_summary, ensure_ascii=False)),
        )
        existing_report = output_dir / report_filename(subject)
        if existing_report.is_file():
            check_generated_report(
                existing_report.read_text(encoding="utf-8"),
                summary,
                subject,
                output_dir,
            )
        print(f"\nDRY RUN PASSED for {subject}. Inputs are ready.")
        return

    image_interpretation = None
    interpretation_path = output_dir / interpretation_filename(subject)
    report_path = output_dir / report_filename(subject)

    previous_image_set = "full"
    image_set_path = image_set_record_path(output_dir, subject)
    if image_set_path.is_file():
        try:
            previous_record = read_json(image_set_path)
            previous_image_set = (
                previous_record.get("requested_image_set")
                or previous_record.get("image_set")
                or "full"
            )
        except Exception as exc:
            logging.warning(
                "Could not read previous image-set record: %s",
                exc,
            )

    image_set_changed = (
        interpretation_path.is_file()
        and previous_image_set != requested_image_set
    )
    if image_set_changed:
        logging.warning(
            "Image set changed from %s to %s; regenerating interpretation and report.",
            previous_image_set,
            requested_image_set,
        )

    resume_interpretation = (
        stage == "all"
        and not force
        and not image_set_changed
        and interpretation_path.is_file()
    )
    resume_report = (
        stage == "all"
        and not force
        and not image_set_changed
        and report_path.is_file()
        and (interpretation_path.is_file() or resume_interpretation)
    )

    if stage in ("all", "images"):
        if resume_interpretation:
            image_interpretation = interpretation_path.read_text(encoding="utf-8")
            logging.info(
                "Resuming from existing image interpretation: %s",
                interpretation_path,
            )
        else:
            interpretation_passes = getattr(client, "key_count", 1) + 1
            while True:
                upload_generation = getattr(client, "generation", 0)
                uploaded_parts = upload_images(
                    client,
                    images,
                    output_dir,
                    subject,
                )

                try:
                    image_interpretation = generate_image_interpretation(
                        client,
                        model,
                        uploaded_parts,
                        subject,
                        output_dir,
                        vocabulary,
                        summary,
                    )
                    break
                except GeminiKeysExhausted:
                    raise
                except Exception as exc:
                    key_changed = getattr(client, "generation", 0) != upload_generation
                    if (
                        key_changed
                        and interpretation_passes > 1
                        and error_matches(exc, is_missing_file_error)
                    ):
                        interpretation_passes -= 1
                        logging.warning(
                            "Gemini API key changed during interpretation for %s; "
                            "re-uploading images with the active key.",
                            subject,
                        )
                        continue
                    raise

            write_json(
                image_set_path,
                {
                    "subject_id": subject,
                    "requested_image_set": requested_image_set,
                    "image_set": image_set,
                    "image_count": len(images),
                    "filenames": [path.name for _, path in images],
                },
            )
            logging.info("Stage 1 completed.")

    if stage in ("all", "report"):
        report_text = None

        if image_interpretation is None:
            interpretation_path, image_interpretation = resolve_existing_text(
                output_dir,
                interpretation_filename(subject),
                ["01_image_interpretation.md"],
            )

            if image_interpretation is None:
                raise FileNotFoundError(
                    "Image interpretation is missing. "
                    "Run --stage images first, or use --stage all."
                )

            logging.info(
                "Loaded image interpretation: %s",
                interpretation_path,
            )

        if resume_report:
            report_text = report_path.read_text(encoding="utf-8")
            logging.info(
                "Resuming from existing synthesized report: %s",
                report_path,
            )
        else:
            report_text = generate_final_report(
                client,
                model,
                summary,
                image_interpretation,
                output_dir,
                vocabulary,
            )
            logging.info("Stage 2 completed.")

        write_vocabulary_comparison(
            report_text,
            subject,
            output_dir,
            vocabulary or {},
        )
        write_selected_report(report_text, subject, output_dir, summary)
        checker_result = check_generated_report(
            report_text, summary, subject, output_dir
        )

        remaining_clinical = clinical_warnings(checker_result.get("warnings") or [])
        if (
            requested_image_set == "auto"
            and not dry_run
            and client is not None
            and remaining_clinical
        ):
            logging.info(
                "Auto mode: correcting clinical checker warnings for %s.",
                subject,
            )
            report_text = correct_report_from_checker(
                client,
                model,
                summary,
                report_text,
                {"warnings": remaining_clinical},
                output_dir,
            )
            write_selected_report(report_text, subject, output_dir, summary)
            checker_result = check_generated_report(
                report_text, summary, subject, output_dir
            )
        elif checker_result.get("warning_count"):
            logging.info(
                "Skipping Gemini correction for %s; remaining warnings are wording-only.",
                subject,
            )

        remaining_clinical = clinical_warnings(checker_result.get("warnings") or [])
        if (
            requested_image_set == "auto"
            and not dry_run
            and client is not None
            and stage == "all"
            and remaining_clinical
        ):
            logging.warning(
                "Auto mode: clinical checker warnings remain for %s; "
                "falling back to the full image set.",
                subject,
            )
            process_subject(
                subject,
                "all",
                dry_run=False,
                client=client,
                model=model,
                vocabulary=vocabulary,
                force=True,
                image_set="full",
            )
            return

        logging.info("Stage 3 completed.")

    logging.info("=" * 65)
    logging.info("GENERATION FINISHED")
    logging.info("Output directory: %s", output_dir)
    logging.info("=" * 65)

    print(f"\nGenerated files for {subject}:")
    for path in sorted(output_dir.iterdir()):
        if path.is_file():
            print(f"  {path.name}")


def main():
    parser = argparse.ArgumentParser(
        description="Two-stage Gemini brain MRI report generation."
    )

    parser.add_argument(
        "--subject",
        default=None,
        help="Subject identifier.",
    )

    parser.add_argument(
        "--subjects",
        nargs="+",
        default=None,
        help="One or more subject identifiers.",
    )

    parser.add_argument(
        "--stage",
        choices=["all", "images", "report", "select"],
        default="all",
        help=(
            "Run both generation stages, image interpretation only, "
            "report synthesis only, or local section selection only."
        ),
    )

    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Validate all inputs without uploading or calling Gemini.",
    )

    parser.add_argument(
        "--force",
        action="store_true",
        help="Regenerate interpretation and report even if checkpoint files exist.",
    )

    parser.add_argument(
        "--image-set",
        choices=list(IMAGE_SET_CHOICES),
        default="auto",
        help=(
            "auto starts with the fast set, corrects checker warnings, "
            "and falls back to full if needed. "
            "full uploads the staged 35-37 image set, including the anatomy figure. "
            "fast uploads about 9-10 high-yield images for quicker reporting."
        ),
    )

    args = parser.parse_args()

    if args.subject and args.subjects:
        raise ValueError("Use either --subject or --subjects, not both.")

    if args.subjects:
        subjects = args.subjects
    elif args.subject:
        subjects = [args.subject]
    else:
        subjects = ["BraTSPED_00002"]

    log_dir = GEMINI_ROOT / "logs"
    configure_logging(log_dir)

    vocabulary = load_vocabulary()
    logging.info(
        "Loaded optional vocabulary for %d sections.",
        len(vocabulary),
    )

    client = None
    model = None

    needs_gemini = (not args.dry_run) and args.stage in ("all", "images", "report")
    if needs_gemini:
        client, model = get_model_and_client()
        logging.info("Configured Gemini model: %s", model)
        logging.info(
            "Gemini API key failover is enabled for %d configured key%s.",
            getattr(client, "key_count", 1),
            "" if getattr(client, "key_count", 1) == 1 else "s",
        )

    for subject in subjects:
        process_subject(
            subject,
            args.stage,
            args.dry_run,
            client=client,
            model=model,
            vocabulary=vocabulary,
            force=args.force,
            image_set=args.image_set,
        )


if __name__ == "__main__":
    try:
        main()
    except Exception:
        logging.exception("Report generation failed.")
        raise
