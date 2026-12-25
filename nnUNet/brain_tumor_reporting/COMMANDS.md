# Reporting pipeline commands

Run these from the repository root (`auto-rapno/`).
The pipeline uses `nnUNet/.venv/bin/python` by default.

Reports are written to:

```text
nnUNet/brain_tumor_reporting/reporting/gemini/<subject>/generated/<subject>.md
```

The named `{subject}.md` file keeps only the sections checked in
`reporting/gemini/prompts/04_report_selection.md`. The complete synthesized
report remains in `{subject}_report.md`. Pipeline report generation writes
the named file automatically.

## Full pipeline, one subject

Prepares SynthSeg, overlap, images, case data, then generates the Gemini report.
Default image mode is `auto`: 10-image fast set first, checker correction, then full-image fallback if needed.

```bash
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00028
```

## Fast mode first: 10 images

Use this for quicker reporting. Fast mode uploads about 9-10 high-yield images:

- matched axial comparison
- T1n axial, T1c axial, T2-FLAIR axial, T1c multiplanar
- combined anatomy figure
- WT / ET / NET overlays, plus ED or CC if present

```bash
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subjects BraTSPED_00028 BraTSPED_00029 BraTSPED_00032 BraTSPED_00039 \
  --gemini-image-set fast
```

## Auto, full, and report-only runs

```bash
# Default: fast first, then correct or fall back to full if the checker fails
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00028 --gemini-image-set auto

# Full 35-37 image set
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00028 --gemini-image-set full

# Inputs already prepared: generate or regenerate reports only
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subjects BraTSPED_00028 BraTSPED_00029 BraTSPED_00032 BraTSPED_00039 \
  --gemini-only --gemini-image-set fast --gemini-force
```

`--gemini-force` regenerates existing interpretation and report files.
Leave it off to reuse completed reports.

## Dry run and skip Gemini

```bash
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00028 --gemini-dry-run

./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subject BraTSPED_00028 --skip-gemini
```

## Gemini stages only

```bash
python nnUNet/brain_tumor_reporting/11_generate_gemini_report.py \
  --subject BraTSPED_00028 --image-set fast --stage all

python nnUNet/brain_tumor_reporting/11_generate_gemini_report.py \
  --subject BraTSPED_00028 --image-set fast --stage images

python nnUNet/brain_tumor_reporting/11_generate_gemini_report.py \
  --subject BraTSPED_00028 --stage report
```

## Named selected report

If `{subject}_report.md` already exists and `{subject}.md` is missing or
needs to be rebuilt from the current section list, run:

```bash
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subjects BraTSPED_00003 BraTSPED_00005 BraTSPED_00010 BraTSPED_00017 BraTSPED_00028 \
  --gemini-stage select
```

This does not call Gemini.

## Evaluation outputs

After each report, the checker writes:

```text
generated/<subject>_report_qc.json
```

Original radiologist reports, when present under `image_2_report/REPORTS/`,
are used only as an evaluation key. They are not sent to Gemini unless a
comparison section is explicitly requested.

If a fast-mode report is severely incorrect, update
`reporting/gemini/prompts/04_learned_rules.md` and regenerate with
`--gemini-only --gemini-force`.

If Gemini returns a daily free-tier quota error, wait for the quota reset
and then run report-only generation for the unfinished subjects:

```bash
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh \
  --subjects BraTSPED_00029 BraTSPED_00032 BraTSPED_00039 \
  --gemini-only --gemini-image-set fast --gemini-force
```

Help:

```bash
./nnUNet/brain_tumor_reporting/run_reporting_pipeline.sh --help
```
