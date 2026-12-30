# Generated report evaluation, 15 cases through BraTSPED_00065

Fifteen generated reports were compared with the matching radiologist `.docx` reports. The set is every completed named report through `BraTSPED_00065`:

`00002`, `00003`, `00005`, `00010`, `00017`, `00028`, `00029`, `00032`, `00039`, `00046`, `00048`, `00052`, `00055`, `00064`, and `00065`.

Radiologist reports were withheld during generation and read only afterward. `BraTSPED_00082` is excluded because Gemini quota stopped correction and the pipeline did not finish cleanly.

Two generated products were scored with the same evaluator:

1. Named report `{subject}.md`
2. Concise all-section report `{subject}_concise.md`

The named Gemini reports were not regenerated after the prompt update. The concise reports were rebuilt locally from those named reports. Checker warnings were recomputed with the updated local checker, because QC JSON files are no longer kept in the generated folders.

Automated metrics are in `evaluation_summary_15.json` and `evaluation_summary_15_concise.json`. Per-case extracted text is in `evaluation_content_15.json`.

These checks are not a blinded radiologist reader study.

## Named-report headline results

| Metric | Earlier 9 | All 15 |
|---|---:|---:|
| Named reports with all 11 sections | 9/9 | 15/15 |
| Mean generated words | 1,092 | 1,085 |
| Mean radiologist words | 156 | 161 |
| Location-keyword recall | 0.95 | 0.93 |
| Location-keyword precision | 0.54 | 0.54 |
| Location F1 | 0.67 | 0.67 |
| Laterality match, original word-count rule | 8/9 | 10/15 |
| Laterality match when radiologist stated a side | 8/9 | 10/12 |
| Left/right reversals | 0 | 0 |
| Radiologist feature recall | 0.75 | 0.77 |
| Feature co-mention agreement | 0.89 | 0.86 |
| Volume values matching case JSON | 54/54 | 90/90 |
| Checker pass, updated checker | 2/9 | 4/15 |
| WHO grade withheld by generator | 9/9 | 14/15 |
| Findings ROUGE-1 F1 | 0.25 | 0.23 |

Named clinical scores match the previous 15-case pass because the named reports themselves were not regenerated. The checker pass rate fell from 11/15 to 4/15 because the checker now also requires explicit feature statements, a T1n–T1c hemorrhage citation, and no volume-as-finding wording.

The drop in the original laterality score is mostly a scoring artifact. Three radiologist brainstem reports (`00055`, `00064`, `00065`) never used left, right, or midline, while the generated drafts used midline. No case reversed left and right. `00052` is a real laterality review item: generated Findings place the mass 8.76 mm to the right, while the radiologist described left middle cerebellar peduncle and left cerebellar extension.

## Concise-report headline results

| Metric | Named 15 | Concise 15 |
|---|---:|---:|
| Reports with all 11 sections | 15/15 | 15/15 |
| Mean generated words | 1,085 | 459 |
| Mean Findings words | 289 | 58 |
| Mean radiologist Findings words | 54 | 54 |
| Findings ROUGE-1 F1 | 0.23 | 0.39 |
| Location-keyword recall | 0.93 | 0.83 |
| Location-keyword precision | 0.54 | 0.64 |
| Location F1 | 0.67 | 0.71 |
| Laterality match, word-count rule | 10/15 | 10/15 |
| Laterality match when radiologist stated a side | 10/12 | 10/12 |
| Left/right reversals | 0 | 0 |
| Radiologist feature recall | 0.77 | 0.73 |
| Volume values matching case JSON | 90/90 | 90/90 |
| Checker pass, updated checker | 4/15 | 1/15 |
| WHO grade withheld by automated constraint | 14/15 | 15/15 |

The concise reports remain closer in length and wording to the radiologist Findings, so ROUGE and location precision stay higher than the named reports. Feature recall rose from 0.72 to 0.73 after the condenser rebuild, mainly because `00029` now keeps minimal edema and mass effect. Laterality is unchanged.

The concise Grade line now says “A numeric WHO CNS grade is not assigned from imaging.” The automated constraint no longer treats that sentence as a WHO-grade assignment, so the concise withheld-rate is 15/15.

The updated checker flags most concise reports because the shortened Findings often say “no hemorrhage” without citing T1n or T1c. That is a checker-rule effect, not a new clinical disagreement.

## First 9 vs the 6 new labelsTr drafts

| Set | Laterality, word-count | Laterality if side stated | Location F1 | Feature recall | Checker pass | Findings ROUGE-1 |
|---|---:|---:|---:|---:|---:|---:|
| Named earlier 9 | 8/9 | 8/9 | 0.67 | 0.75 | 2/9 | 0.25 |
| Named new 6 | 2/6 | 2/3 | 0.66 | 0.81 | 2/6 | 0.19 |
| Named all 15 | 10/15 | 10/12 | 0.67 | 0.77 | 4/15 | 0.23 |
| Concise earlier 9 | 8/9 | 8/9 | 0.77 | 0.70 | 0/9 | 0.43 |
| Concise new 6 | 2/6 | 2/3 | 0.63 | 0.78 | 1/6 | 0.35 |
| Concise all 15 | 10/15 | 10/12 | 0.71 | 0.73 | 1/15 | 0.39 |

## Feature recovery

| Feature | Radiologist stated | Named recovered | Named recall | Concise recovered | Concise recall |
|---|---:|---:|---:|---:|---:|
| Enhancement | 15 | 14 | 0.93 | 14 | 0.93 |
| Mass effect | 12 | 12 | 1.00 | 10 | 0.83 |
| Cyst or necrosis | 13 | 10 | 0.77 | 10 | 0.77 |
| Hemorrhage | 13 | 9 | 0.69 | 8 | 0.62 |
| Edema | 8 | 5 | 0.63 | 5 | 0.63 |
| Hydrocephalus | 9 | 4 | 0.44 | 4 | 0.44 |
| Midline shift | 1 | 1 | 1.00 | 1 | 1.00 |

Hydrocephalus remains the weakest recovered feature in both products. Concise edema recall now matches the named reports. Concise mass-effect recall is still 0.83. On `00002` and `00052`, the concise Findings do contain a mass-effect clause, but the keyword scorer treats an earlier “no” in the same sentence as negation of that later clause.

## Mask-source groups, named reports

| Mask source | Cases | Laterality match | Location F1 | Feature recall | Checker pass |
|---|---|---:|---:|---:|---:|
| Unrecorded earlier masks | 00002, 00003 | 2/2 | 0.73 | 0.67 | 0/2 |
| Earlier prediction folder | 00005, 00010 | 1/2 | 0.58 | 0.57 | 0/2 |
| Class ensemble | 00029, 00032, 00039 | 3/3 | 0.72 | 0.93 | 1/3 |
| labelsTr | 00017, 00028, 00046, 00048, 00052, 00055, 00064, 00065 | 4/8 | 0.65 | 0.78 | 3/8 |

## Case-level screen, named reports

| Case | Mask | Laterality G / R | Loc F1 | Feature recall | Checker warnings | Content note |
|---|---|---|---:|---:|---:|---|
| 00002 | unrecorded | left / left | 0.67 | 0.33 | 5 | Left thalamus agrees; generated edema absent vs radiologist mild edema |
| 00003 | unrecorded | left / left | 0.80 | 1.00 | 6 | Left frontoparietal agrees; draft flags Stage 1 right vs atlas left |
| 00005 | earlier prediction | midline / midline | 0.71 | 1.00 | 3 | Site agrees; generated higher-grade wording vs radiologist WHO 1–2 |
| 00010 | earlier prediction | left / midline | 0.44 | 0.40 | 4 | Missed hemorrhage, cyst, and hydrocephalus |
| 00017 | labelsTr | right / right | 0.67 | 0.75 | 0 | Right temporal agrees; missed hemorrhage; enhancement pattern differs |
| 00028 | labelsTr | left / left | 0.60 | 0.67 | 1 | Left deep mass; missed hydrocephalus and hemorrhage |
| 00029 | class ensemble | left / left | 0.80 | 1.00 | 1 | Left thalamus agrees; hemorrhage and mild edema differ on content read |
| 00032 | class ensemble | right / right | 0.80 | 1.00 | 0 | Closest content match |
| 00039 | class ensemble | left / left | 0.57 | 0.75 | 2 | Missed vermis and pulvinar; hydrocephalus differs |
| 00046 | labelsTr | left / left | 0.67 | 0.75 | 1 | Non-enhancement agrees; cyst/necrosis differs |
| 00048 | labelsTr | left / left | 0.80 | 0.75 | 0 | Site and enhancement agree; necrotic core missed |
| 00052 | labelsTr | midline / left | 0.77 | 1.00 | 2 | Pontine site agrees; laterality and thalamic extension need review |
| 00055 | labelsTr | midline / unstated | 0.33 | 1.00 | 1 | Pons, enhancement, and cyst agree |
| 00064 | labelsTr | midline / unstated | 0.80 | 0.83 | 0 | Site, enhancement, cyst, and edema agree on content |
| 00065 | labelsTr | midline / unstated | 0.60 | 0.67 | 1 | Non-enhancement agrees; generated hydrocephalus vs radiologist none |

## Case-level screen, concise reports

| Case | Laterality G / R | Loc F1 | Feature recall | Checker | Findings ROUGE-1 | Note vs named report |
|---|---|---:|---:|---:|---:|---|
| 00002 | left / left | 0.80 | 0.17 | 5 | 0.52 | Mass-effect clause present; keyword scorer marks it absent after earlier “no” |
| 00003 | left / left | 0.80 | 1.00 | 3 | 0.50 | Feature recovery unchanged |
| 00005 | midline / midline | 1.00 | 1.00 | 3 | 0.51 | Extra location keywords removed |
| 00010 | left / midline | 0.80 | 0.40 | 4 | 0.44 | Location precision improved; missed features remain |
| 00017 | right / right | 1.00 | 0.75 | 1 | 0.44 | Extra location keywords removed |
| 00028 | left / left | 0.29 | 0.67 | 4 | 0.28 | Concise Findings omit capsule and occipital |
| 00029 | left / left | 0.80 | 0.83 | 1 | 0.39 | Edema and mass effect restored; hemorrhage still absent vs radiologist present |
| 00032 | right / right | 0.80 | 1.00 | 2 | 0.39 | Feature recovery unchanged |
| 00039 | left / left | 0.62 | 0.75 | 2 | 0.35 | Feature recovery unchanged |
| 00046 | left / left | 0.57 | 0.75 | 2 | 0.35 | Midbrain keyword dropped |
| 00048 | left / left | 0.80 | 0.75 | 0 | 0.27 | Feature recovery unchanged |
| 00052 | midline / left | 0.73 | 0.75 | 2 | 0.35 | Mass-effect clause present; keyword scorer marks it absent after earlier “no” |
| 00055 | midline / unstated | 0.33 | 1.00 | 1 | 0.26 | Feature recovery unchanged |
| 00064 | midline / unstated | 0.80 | 0.83 | 1 | 0.49 | Feature recovery unchanged |
| 00065 | midline / unstated | 0.57 | 0.67 | 1 | 0.36 | Hydrocephalus disagreement remains |

## Findings content comparison, named reports

| Case | Site | Enhancement | Cyst/necrosis | Edema | Hydrocephalus | Hemorrhage | Grade direction |
|---|---|---|---|---|---|---|---|
| 00002 | Agree | Agree | Radiologist absent; generated omitted | Differ | Radiologist absent; generated omitted | Radiologist absent; generated omitted | Agree, lower |
| 00003 | Agree, with internal laterality note | Agree | Agree, absent | Agree | Agree, absent | Not stated | Agree, higher |
| 00005 | Agree | Agree | Generated microcystic; radiologist not stated | Not comparable | Agree | Not stated | Differ |
| 00010 | Shared thalamic site | Both present; pattern differs | Missed | Not stated | Missed | Missed | Generated unestimated |
| 00017 | Agree | Both present; rim vs serpiginous | Generated central core; radiologist not stated as cyst | Agree | Generated absent; radiologist not stated | Missed | Generated unestimated |
| 00028 | Partial: left deep vs thalamo-capsular | Agree | Agree | Agree | Missed | Missed | Agree, higher |
| 00029 | Agree | Agree | Agree | Generated minimal; radiologist mild | Agree, absent | Differ: generated no convincing blood | Generated unestimated |
| 00032 | Agree | Agree | Agree | Agree | Generated absent; radiologist not stated | Agree, absent | Agree, higher |
| 00039 | Partial: missed vermis and pulvinar | Differ | Agree | Generated 0.0 mL; radiologist not stated | Differ | Agree, absent | Generated unestimated |
| 00046 | Partial: pons vs left dorsal midbrain | Agree, non-enhancing | Differ | Not stated | Generated ventriculomegaly; radiologist not stated | Agree, absent | Generated unestimated |
| 00048 | Agree | Agree | Differ | Generated minimal; radiologist not stated | Generated absent; radiologist not stated | Agree, absent | Generated unestimated |
| 00052 | Partial: missed thalami | Agree, low/none | Agree, absent | Generated absent; radiologist not stated | Generated mild dilatation; radiologist not stated | Agree, absent | Generated unestimated |
| 00055 | Agree | Agree | Agree | Generated absent; radiologist not stated | Generated absent; radiologist not stated | Agree, absent | Generated unestimated |
| 00064 | Agree | Agree | Agree | Agree, none/negligible | Agree, absent | Agree, absent | Generated unestimated |
| 00065 | Agree | Agree, non-enhancing | Agree, absent | Agree, none/negligible | Differ | Agree, absent | Generated unestimated |

## Grade

Radiologist reports assigned a grade or grade range in all 15 cases. Named drafts withheld a WHO grade in 14/15. Directional agreement occurred in 4/15 (`00002`, `00003`, `00028`, `00032`). Ten generated reports left grade unestimated while the radiologist assigned high grade. `00005` used higher-grade wording while the radiologist favored WHO 1–2. `00048` mentioned WHO grade only in a caveat that enhancement alone does not establish grade.

Concise reports keep the same directional grade calls. Their Grade sections now state that a numeric WHO CNS grade is not assigned from imaging, and the automated constraint scores that as withheld in 15/15.

## Priority review cases

- `00005`: grade direction disagrees with the radiologist.
- `00010`: missed hemorrhage, cyst, and hydrocephalus.
- `00052`: generated laterality against radiologist left cerebellar extension, and missed thalamic involvement.
- `00003`: internal laterality conflict between Stage 1 and atlas overlap.
- `00065`: generated hydrocephalus against radiologist no hydrocephalus.
- `00029` concise: hemorrhage still absent against radiologist present; edema and mass effect are now retained.

## Limits

- Automated laterality uses word counts.
- Keyword features can miss paraphrases and can treat a later positive clause as negated when an earlier “no” appears in the same sentence.
- Mask sources are mixed, so the 15 reports should not be pooled as one segmentation pathway.
- Named drafts are longer and more structured than the radiologist reports. Concise drafts are closer in length, but they can omit stated named-report findings.
- Named Gemini reports have not yet been regenerated with the updated prompts.
- These results support draft feasibility. They do not establish clinical equivalence.
