# Reporting pipeline commands

Run these from the repository root (`auto-rapno/`).
The pipeline uses `nnUNet/.venv/bin/python` by default.

Reports are written to:

```text
nnUNet/brain_tumor_reporting/reporting/gemini/<subject>/generated/<subject>.md
```

The named `{subject}.md` file keeps only the sections checked in
`../brain_tumor_reporting/reporting/gemini/prompts/04_report_selection.md`. The complete synthesized
report remains in `{subject}_report.md`. Pipeline report generation writes
the named file automatically.

## Full pipeline, one subject

Prepares SynthSeg, overlap, images, case data, then generates the Gemini report.
Default image mode is `auto`: 10-image fast set first, checker correction, then full-image fallback if needed.

```bash
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subject BraTSPED_00028
```

## Fast mode first: 10 images

Use this for quicker reporting. Fast mode uploads about 9-10 high-yield images:

- matched axial comparison
- T1n axial, T1c axial, T2-FLAIR axial, T1c multiplanar
- combined anatomy figure
- WT / ET / NET overlays, plus ED or CC if present

```bash
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subjects BraTSPED_00028 BraTSPED_00029 BraTSPED_00032 BraTSPED_00039 \
  --gemini-image-set fast
```

## Auto, full, and report-only runs

```bash
# Default: fast first, then correct or fall back to full if the checker fails
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subject BraTSPED_00028 --gemini-image-set auto

# Full 35-37 image set
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subject BraTSPED_00028 --gemini-image-set full

# Inputs already prepared: generate or regenerate reports only
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subjects BraTSPED_00028 BraTSPED_00029 BraTSPED_00032 BraTSPED_00039 \
  --gemini-only --gemini-image-set fast --gemini-force
```

`--gemini-force` regenerates existing interpretation and report files.
Leave it off to reuse completed reports.

## Dry run and skip Gemini

```bash
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subject BraTSPED_00028 --gemini-dry-run

./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subject BraTSPED_00028 --skip-gemini
```

## Gemini stages only

```bash
python nnUNet/nnunet_autorapno/11_generate_gemini_report.py \
  --subject BraTSPED_00028 --image-set fast --stage all

python nnUNet/nnunet_autorapno/11_generate_gemini_report.py \
  --subject BraTSPED_00028 --image-set fast --stage images

python nnUNet/nnunet_autorapno/11_generate_gemini_report.py \
  --subject BraTSPED_00028 --stage report
```

## Named selected report

If `{subject}_report.md` already exists and `{subject}.md` is missing or
needs to be rebuilt from the current section list, run:

```bash
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subjects BraTSPED_00003 BraTSPED_00005 BraTSPED_00010 BraTSPED_00017 BraTSPED_00028 \
  --gemini-stage select
```

This does not call Gemini.

## Concise all-section report PDF

The full named report `{subject}.md` stays unchanged. After that report exists,
the pipeline writes a second report with the same 11 sections and a concise
Findings paragraph, then renders it as a PDF:

```text
generated/<subject>_interpretation.md
generated/<subject>_report.md
generated/<subject>.md
generated/<subject>_concise.md
generated/<subject>_concise.pdf
```

This step does not call Gemini. It condenses the generated named report only.
The condenser keeps named-report polarity, including hydrocephalus present or
absent and contrast enhancement present or absent, lists only supplied
sequences, writes one radiology-style Findings paragraph, and keeps Type to the
first named Type line. The pipeline then
checks the concise Findings against the named report and fails if those rules
are broken. After the concise report is written, the pipeline removes other
generated report extras such as short Findings, compact figures, QC JSON, and
vocabulary comparison files. Staged `upload_ready` images are kept.

To write the concise report for subjects that already have named reports:

```bash
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subjects BraTSPED_00002 BraTSPED_00005 BraTSPED_00065 \
  --concise-only
```

`--short-only` does the same thing. Later subjects receive the `_concise`
files automatically after the major report is generated.

## Evaluation outputs

Original radiologist reports, when present under `image_2_report/REPORTS/`,
are used only as an evaluation key. They are not sent to Gemini unless a
comparison section is explicitly requested.

If a fast-mode report is severely incorrect, update
`../brain_tumor_reporting/reporting/gemini/prompts/04_learned_rules.md`,
`../brain_tumor_reporting/reporting/gemini/prompts/05_feature_definitions.md`,
`../brain_tumor_reporting/reporting/gemini/prompts/06_pediatric_tumor_patterns.md`, or
`../brain_tumor_reporting/reporting/gemini/prompts/07_report_correction_checklist.md` and regenerate with
`--gemini-only --gemini-force`.
The local checker now also flags location that ignores the top overlap
regions, extra-axial or CPA wording for a brainstem/cerebellar mass,
a brainstem mass that does not name pons, midbrain, or medulla,
subtle enhancement called absent, cyst or necrosis decided from CC volume,
macroscopic hemorrhage called unassessable because SWI is missing,
hydrocephalus called without upstream ventricular dilatation,
hydrocephalus called absent when ventricular dilatation is described, and
an Impression that still calls the mass non-enhancing after Findings
describe enhancement as present. Enhancement correction rewrites
Findings, Impression, Type, Characterization, and Grade together.
The anterior/posterior check ignores “posterior fossa” and
posterior displacement of a ventricle.
Those warnings are clinical and can trigger correction on future generation.
The source review PDF is
`../brain_tumor_reporting/reporting/gemini/prompts/pediatric_brain_tumor_imaging_review.pdf`.
Gemini receives the condensed pattern and correction files, not the full PDF.

Gemini API keys stay in
`../brain_tumor_reporting/reporting/gemini/.env`. Keep that file private.
Add extra keys as `GEMINI_API_KEY_1`, `GEMINI_API_KEY_2`, and so on, or as a
comma-separated `GEMINI_API_KEYS` list. If the active key expires, is rejected,
or hits quota, the generator switches to the next key automatically. That choice
is saved, so later subjects and later runs keep using the new key until it also
expires or hits quota. Daily quota windows reset at midnight Pacific Time. Logs
record only the key number, never the key value.

If every configured Gemini key is exhausted, wait for the quota reset
and then run report-only generation for the unfinished subjects:

```bash
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh \
  --subjects BraTSPED_00029 BraTSPED_00032 BraTSPED_00039 \
  --gemini-only --gemini-image-set fast --gemini-force
```

Help:

```bash
./nnUNet/nnunet_autorapno/run_reporting_pipeline.sh --help
```
