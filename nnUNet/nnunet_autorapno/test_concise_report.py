#!/usr/bin/env python3
"""Regression checks for concise-report generation from named reports."""

from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
GEMINI_ROOT = (
    SCRIPT_DIR.parent / "brain_tumor_reporting" / "reporting" / "gemini"
)


def load_concise_module():
    spec = importlib.util.spec_from_file_location(
        "concise_report", SCRIPT_DIR / "19_write_concise_report.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CONCISE = load_concise_module()


def named_report(subject: str) -> str:
    path = GEMINI_ROOT / subject / "generated" / f"{subject}.md"
    return path.read_text()


class ConciseReportTests(unittest.TestCase):
    def test_00082_keeps_hydrocephalus_absent_and_supplied_sequences(self):
        named = named_report("BraTSPED_00082")
        concise = CONCISE.build_concise_report("BraTSPED_00082", named)
        CONCISE.validate_concise_report("BraTSPED_00082", named, concise)
        findings = CONCISE.SHORT.extract_md_section(concise, 2).lower()
        examination = CONCISE.SHORT.extract_md_section(concise, 1)
        self.assertIn("no supratentorial hydrocephalus", findings)
        self.assertNotIn("hydrocephalus is present", findings)
        self.assertIn("T2-FLAIR (T2f)", examination)
        self.assertNotIn("T2-weighted (T2w)", examination)

    def test_00083_keeps_location_and_combined_negatives(self):
        named = named_report("BraTSPED_00083")
        concise = CONCISE.build_concise_report("BraTSPED_00083", named)
        CONCISE.validate_concise_report("BraTSPED_00083", named, concise)
        findings = CONCISE.SHORT.extract_md_section(concise, 2)
        report_type = CONCISE.SHORT.extract_md_section(concise, 4)
        self.assertIn("left thalamus, displaying", findings)
        self.assertIn(
            "there is no hydrocephalus, hemorrhage, or midline shift",
            findings.lower(),
        )
        self.assertNotIn("Primary site", report_type)
        self.assertNotRegex(findings, r"there is no [^.]{0,48},\s*there is no")
        volumes = CONCISE.SHORT.extract_md_section(concise, 7)
        self.assertIn("TC (ET + NET + CC)", volumes)
        self.assertIn("WT (ET + NET + CC + ED)", volumes)
        self.assertNotIn("model-derived", volumes.lower())
        self.assertNotIn("composite totals", volumes.lower())
        self.assertTrue(concise.startswith("# Brain MRI Report\n"))
        self.assertNotIn("Concise Research Draft", concise)
        self.assertNotIn("**Status:**", concise)

    def test_existing_named_reports_keep_hydrocephalus_polarity(self):
        subjects = CONCISE.discover_named_reports()
        self.assertTrue(subjects)
        for subject in subjects:
            named = named_report(subject)
            concise = CONCISE.build_concise_report(subject, named)
            CONCISE.validate_concise_report(subject, named, concise)

    def test_non_enhancing_reports_keep_enhancement_absent(self):
        for subject in (
            "BraTSPED_00117",
            "BraTSPED_00180",
            "BraTSPED_00194",
            "BraTSPED_00212",
            "BraTSPED_00215",
        ):
            named = named_report(subject)
            concise = CONCISE.build_concise_report(subject, named)
            CONCISE.validate_concise_report(subject, named, concise)
            findings = CONCISE.SHORT.extract_md_section(concise, 2).lower()
            self.assertIn("there is no contrast enhancement", findings)
            self.assertNotIn("contrast enhancement present", findings)
            self.assertNotRegex(
                findings,
                r"there is (?:rim|nodular|focal|heterogeneous|minimal) enhancement",
            )

    def test_enhancing_reports_keep_enhancement_present(self):
        expected = {
            "BraTSPED_00088": "there is rim enhancement",
            "BraTSPED_00107": "there is focal enhancement",
            "BraTSPED_00115": "there is focal enhancement",
            "BraTSPED_00142": "there is minimal enhancement",
            "BraTSPED_00171": "there is focal enhancement",
        }
        for subject, phrase in expected.items():
            named = named_report(subject)
            concise = CONCISE.build_concise_report(subject, named)
            CONCISE.validate_concise_report(subject, named, concise)
            findings = CONCISE.SHORT.extract_md_section(concise, 2).lower()
            self.assertIn(phrase, findings)
            self.assertNotIn("there is no contrast enhancement", findings)

    def test_00194_keeps_cyst_absent(self):
        named = named_report("BraTSPED_00194")
        concise = CONCISE.build_concise_report("BraTSPED_00194", named)
        CONCISE.validate_concise_report("BraTSPED_00194", named, concise)
        findings = CONCISE.SHORT.extract_md_section(concise, 2).lower()
        self.assertIn("no cyst or necrosis", findings)
        self.assertNotIn("cystic or necrotic components are present", findings)

    def test_00231_keeps_hydrocephalus_and_midline_absent(self):
        named = named_report("BraTSPED_00231")
        concise = CONCISE.build_concise_report("BraTSPED_00231", named)
        CONCISE.validate_concise_report("BraTSPED_00231", named, concise)
        findings = CONCISE.SHORT.extract_md_section(concise, 2).lower()
        self.assertIn("there is no hydrocephalus", findings)
        self.assertNotIn("hydrocephalus is present", findings)
        self.assertRegex(findings, r"there is no (?:hydrocephalus, hemorrhage, or )?midline shift")
        self.assertNotIn("midline shift is present", findings)


if __name__ == "__main__":
    unittest.main()
