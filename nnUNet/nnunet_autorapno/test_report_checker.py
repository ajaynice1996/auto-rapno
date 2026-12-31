#!/usr/bin/env python3
"""Regression checks for the local report checker."""

from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
GEMINI_ROOT = (
    SCRIPT_DIR.parent / "brain_tumor_reporting" / "reporting" / "gemini"
)


def load_generator():
    spec = importlib.util.spec_from_file_location(
        "gemini_report", SCRIPT_DIR / "11_generate_gemini_report.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GEN = load_generator()


def named_report(subject: str) -> str:
    return (GEMINI_ROOT / subject / "generated" / f"{subject}.md").read_text()


def case_summary(subject: str) -> dict:
    return json.loads(
        (GEMINI_ROOT / subject / "prepared" / "case_summary.json").read_text()
    )


def checker_warnings(report_text: str, summary: dict, subject: str) -> list[str]:
    with tempfile.TemporaryDirectory() as tmp:
        result = GEN.check_generated_report(
            report_text, summary, subject, Path(tmp)
        )
    return result.get("warnings") or []


class ReportCheckerTests(unittest.TestCase):
    def test_00082_flags_extra_axial_cpa_wording(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00082"),
            case_summary("BraTSPED_00082"),
            "BraTSPED_00082",
        )
        self.assertTrue(
            any("extra-axial or CPA wording" in warning for warning in warnings),
            warnings,
        )

    def test_00003_flags_laterality_discrepancy_note(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00003"),
            case_summary("BraTSPED_00003"),
            "BraTSPED_00003",
        )
        self.assertTrue(
            any("laterality-discrepancy note" in warning for warning in warnings),
            warnings,
        )

    def test_subtle_enhancement_called_absent_is_flagged(self):
        report = """
## 2. Findings
A right frontal mass is centered in the right frontal lobe. Comparison of T1n and T1c shows faint punctate enhancement, but enhancement is absent. Cyst or necrosis is absent. Edema is absent. Mass effect is present. Hydrocephalus is absent. Macroscopic hemorrhage is absent on T1n-T1c. Midline shift is absent.

## 3. Impression
Right frontal mass.
"""
        summary = {
            "location_laterality_block": {
                "side": "right",
                "top_wt_synthseg_regions": [
                    {"anatomy_label_name": "right cerebral white matter"}
                ],
            },
            "tumor_component_summary": {
                "ET": {"volume_ml": 0.0},
                "NET": {"volume_ml": 1.0},
                "CC": {"volume_ml": 0.0},
                "ED": {"volume_ml": 0.0},
                "TC": {"volume_ml": 1.0},
                "WT": {"volume_ml": 1.0},
            },
        }
        warnings = checker_warnings(report, summary, "BraTSPED_TEST")
        self.assertTrue(
            any("Treat subtle enhancement as present" in warning for warning in warnings),
            warnings,
        )

    def test_cyst_denied_from_zero_cc_volume_is_flagged(self):
        report = """
## 2. Findings
A left thalamic mass is centered in the left thalamus. Enhancement is absent on T1c. Cyst or necrosis is absent because CC volume is 0.0 mL. Edema is absent. Mass effect is present. Hydrocephalus is absent. Macroscopic hemorrhage is absent on T1n-T1c. Midline shift is absent.

## 3. Impression
Left thalamic mass.
"""
        summary = {
            "location_laterality_block": {
                "side": "left",
                "top_wt_synthseg_regions": [
                    {"anatomy_label_name": "left thalamus"}
                ],
            },
            "tumor_component_summary": {
                "ET": {"volume_ml": 0.0},
                "NET": {"volume_ml": 1.0},
                "CC": {"volume_ml": 0.0},
                "ED": {"volume_ml": 0.0},
                "TC": {"volume_ml": 1.0},
                "WT": {"volume_ml": 1.0},
            },
        }
        warnings = checker_warnings(report, summary, "BraTSPED_TEST")
        self.assertTrue(
            any("CC volume" in warning for warning in warnings),
            warnings,
        )

    def test_macroscopic_hemorrhage_unassessable_without_swi_is_flagged(self):
        report = """
## 2. Findings
A left thalamic mass is centered in the left thalamus. Enhancement is absent on T1c. Cyst or necrosis is absent. Edema is absent. Mass effect is present. Hydrocephalus is absent. Macroscopic hemorrhage is not assessable because SWI/T2* was not supplied. Midline shift is absent.

## 3. Impression
Left thalamic mass.
"""
        summary = {
            "location_laterality_block": {
                "side": "left",
                "top_wt_synthseg_regions": [
                    {"anatomy_label_name": "left thalamus"}
                ],
            },
            "tumor_component_summary": {},
        }
        warnings = checker_warnings(report, summary, "BraTSPED_TEST")
        self.assertTrue(
            any("SWI is missing" in warning for warning in warnings),
            warnings,
        )

    def test_hydrocephalus_without_dilatation_is_flagged(self):
        report = """
## 2. Findings
A midline pontine mass is centered in the pons. Enhancement is absent on T1c. Cyst or necrosis is absent. Edema is absent. Mass effect is present with fourth-ventricle compression. Hydrocephalus is present. Macroscopic hemorrhage is absent on T1n-T1c. Midline shift is absent.

## 3. Impression
Pontine mass with hydrocephalus.
"""
        summary = {
            "location_laterality_block": {
                "side": "midline",
                "top_wt_synthseg_regions": [
                    {"anatomy_label_name": "brain-stem"}
                ],
            },
            "tumor_component_summary": {},
        }
        warnings = checker_warnings(report, summary, "BraTSPED_TEST")
        self.assertTrue(
            any("upstream ventricular dilatation" in warning for warning in warnings),
            warnings,
        )

    def test_00055_does_not_flag_minimal_to_no_enhancement(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00055"),
            case_summary("BraTSPED_00055"),
            "BraTSPED_00055",
        )
        self.assertFalse(
            any("Treat subtle enhancement as present" in warning for warning in warnings),
            warnings,
        )

    def test_00095_does_not_flag_microhemorrhage_swi_limit(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00095"),
            case_summary("BraTSPED_00095"),
            "BraTSPED_00095",
        )
        self.assertFalse(
            any("SWI is missing" in warning for warning in warnings),
            warnings,
        )

    def test_00171_flags_impression_that_denies_findings_enhancement(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00171"),
            case_summary("BraTSPED_00171"),
            "BraTSPED_00171",
        )
        self.assertTrue(
            any("Impression still calls the mass non-enhancing" in warning for warning in warnings),
            warnings,
        )

    def test_00194_does_not_flag_negated_punctate_enhancement(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00194"),
            case_summary("BraTSPED_00194"),
            "BraTSPED_00194",
        )
        self.assertFalse(
            any("Impression still calls the mass non-enhancing" in warning for warning in warnings),
            warnings,
        )
        self.assertFalse(
            any("Treat subtle enhancement as present" in warning for warning in warnings),
            warnings,
        )

    def test_00194_does_not_flag_negated_cavity_wording(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00194"),
            case_summary("BraTSPED_00194"),
            "BraTSPED_00194",
        )
        self.assertFalse(
            any("cavity or cystic/necrotic appearance" in warning for warning in warnings),
            warnings,
        )

    def test_00107_no_longer_uses_cc_volume_to_deny_cyst(self):
        report = named_report("BraTSPED_00107")
        self.assertNotRegex(
            report,
            r"CC volume.{0,80}(confirm|prove|indicat).{0,40}(absence|absent)",
        )
        warnings = checker_warnings(
            report,
            case_summary("BraTSPED_00107"),
            "BraTSPED_00107",
        )
        self.assertFalse(
            any("CC volume" in warning for warning in warnings),
            warnings,
        )

    def test_00052_flags_cyst_decided_from_cc_volume(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00052"),
            case_summary("BraTSPED_00052"),
            "BraTSPED_00052",
        )
        self.assertTrue(
            any("CC volume" in warning for warning in warnings),
            warnings,
        )

    def test_00046_flags_missing_hydrocephalus_statement(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00046"),
            case_summary("BraTSPED_00046"),
            "BraTSPED_00046",
        )
        self.assertTrue(
            any("do not state hydrocephalus" in warning for warning in warnings),
            warnings,
        )

    def test_hydrocephalus_absent_with_dilatation_is_flagged(self):
        report = """
## 2. Findings
A midline pontine mass is centered in the pons. Enhancement is absent on T1c. Cyst or necrosis is absent. Edema is absent. Mass effect is present. The lateral ventricles are dilated. Hydrocephalus is absent. Macroscopic hemorrhage is absent on T1n-T1c. Midline shift is absent.

## 3. Impression
Pontine mass.
"""
        summary = {
            "location_laterality_block": {
                "side": "midline",
                "top_wt_synthseg_regions": [
                    {"anatomy_label_name": "brain-stem"}
                ],
            },
            "tumor_component_summary": {},
        }
        warnings = checker_warnings(report, summary, "BraTSPED_TEST")
        self.assertTrue(
            any("ventricular dilatation is described" in warning for warning in warnings),
            warnings,
        )

    def test_00201_does_not_flag_posterior_fossa_as_ap_error(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00201"),
            case_summary("BraTSPED_00201"),
            "BraTSPED_00201",
        )
        self.assertFalse(
            any("Anterior/posterior check" in warning for warning in warnings),
            warnings,
        )

    def test_00180_keeps_non_enhancing_pontine_location(self):
        warnings = checker_warnings(
            named_report("BraTSPED_00180"),
            case_summary("BraTSPED_00180"),
            "BraTSPED_00180",
        )
        clinical = GEN.clinical_warnings(warnings)
        location_or_feature = [
            warning
            for warning in clinical
            if warning.startswith(
                (
                    "Location check",
                    "Laterality check",
                    "Enhancement check",
                    "Cyst check",
                    "Hydrocephalus check",
                )
            )
        ]
        self.assertEqual(location_or_feature, [], location_or_feature)


if __name__ == "__main__":
    unittest.main()
