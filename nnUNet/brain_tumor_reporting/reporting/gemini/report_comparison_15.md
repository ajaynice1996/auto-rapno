# Generated report comparison with radiologist reports

Fifteen named research-draft reports were compared with the matching radiologist `.docx` reports. The set is every completed named report through `BraTSPED_00065`:

`00002`, `00003`, `00005`, `00010`, `00017`, `00028`, `00029`, `00032`, `00039`, `00046`, `00048`, `00052`, `00055`, `00064`, and `00065`.

Radiologist reports were withheld during generation and read only afterward. `BraTSPED_00082` is excluded because Gemini quota stopped correction and the pipeline did not finish cleanly.

This comparison extends the earlier 9-case screen. That earlier screen checked laterality and location keywords and labeled every case acceptable if there was no left/right reversal. The 15-case review adds feature agreement, grade direction, mask-source groups, a first-9 versus new-6 split, and a Findings-level content read.

Automated metrics are in `evaluation_summary_15.json`. Per-case extracted text is in `evaluation_content_15.json`.

## What was compared

1. Automated text metrics from `12_evaluate_reports.py`: section completeness, ROUGE, laterality, location keywords, negation-aware feature status, volume copying, constraint checks, and checker warnings.
2. Manual content review of Findings, Impression, Type, and Grade against the radiologist text.

These checks are not a blinded radiologist reader study.

## Headline results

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
| Checker pass | 5/9 | 11/15 |
| WHO grade withheld by generator | 9/9 | 14/15 |
| Findings ROUGE-1 F1 | 0.25 | 0.23 |

The earlier manuscript screen reported location recall 0.92 and mean lengths 1,084 / 172 from a slightly different pass. The table above uses the current evaluator and the current text extraction.

The drop in the original laterality score is mostly a scoring artifact. Three radiologist brainstem reports (`00055`, `00064`, `00065`) never used left, right, or midline, while the generated drafts used midline. No case reversed left and right. `00052` is a real laterality review item: generated Findings place the mass 8.76 mm to the right, while the radiologist described left middle cerebellar peduncle and left cerebellar extension.

## First 9 vs the 6 new labelsTr drafts

| Set | Laterality, word-count | Laterality if side stated | Location F1 | Feature recall | Checker pass | Findings ROUGE-1 |
|---|---:|---:|---:|---:|---:|---:|
| Earlier 9 | 8/9 | 8/9 | 0.67 | 0.75 | 5/9 | 0.25 |
| New 6 | 2/6 | 2/3 | 0.66 | 0.81 | 6/6 | 0.19 |
| All 15 | 10/15 | 10/12 | 0.67 | 0.77 | 11/15 | 0.23 |

The new six drafts improved checker pass and feature recall. Their word-count laterality score fell because three radiologist reports omitted side words and because `00052` needs laterality review.

## Feature recovery

| Feature | Radiologist stated | Recovered | Recall |
|---|---:|---:|---:|
| Enhancement | 15 | 14 | 0.93 |
| Mass effect | 12 | 12 | 1.00 |
| Cyst or necrosis | 13 | 10 | 0.77 |
| Hemorrhage | 13 | 9 | 0.69 |
| Edema | 8 | 5 | 0.63 |
| Hydrocephalus | 9 | 4 | 0.44 |
| Midline shift | 1 | 1 | 1.00 |

Hydrocephalus and edema remain the weakest recovered features. Keyword matching can also misread a negated enhancement sentence as enhancement present. On content read, `00046` and `00065` both describe non-enhancing masses, matching the radiologist reports.

## Mask-source groups

| Mask source | Cases | Laterality match | Location F1 | Feature recall | Checker pass |
|---|---|---:|---:|---:|---:|
| Unrecorded earlier masks | 00002, 00003 | 2/2 | 0.73 | 0.67 | 0/2 |
| Earlier prediction folder | 00005, 00010 | 1/2 | 0.58 | 0.57 | 1/2 |
| Class ensemble | 00029, 00032, 00039 | 3/3 | 0.72 | 0.93 | 2/3 |
| labelsTr | 00017, 00028, 00046, 00048, 00052, 00055, 00064, 00065 | 4/8 | 0.65 | 0.78 | 8/8 |

The class-ensemble drafts still have the strongest feature recall. The labelsTr drafts have a clean checker record, but several are posterior-fossa cases where laterality wording and hydrocephalus differ from the radiologist text.

## Case-level screen

| Case | Mask | Laterality G / R | Loc F1 | Feature recall | Checker warnings | Content note |
|---|---|---|---:|---:|---:|---|
| 00002 | unrecorded | left / left | 0.67 | 0.33 | 1 | Left thalamus agrees; generated edema absent vs radiologist mild edema |
| 00003 | unrecorded | left / left | 0.80 | 1.00 | 2 | Left frontoparietal agrees; draft flags Stage 1 right vs atlas left |
| 00005 | earlier prediction | midline / midline | 0.71 | 1.00 | 1 | Site agrees; generated higher-grade wording vs radiologist WHO 1–2 |
| 00010 | earlier prediction | left / midline | 0.44 | 0.40 | 0 | Missed hemorrhage, cyst, and hydrocephalus |
| 00017 | labelsTr | right / right | 0.67 | 0.75 | 0 | Right temporal agrees; missed hemorrhage; enhancement pattern differs |
| 00028 | labelsTr | left / left | 0.60 | 0.67 | 0 | Left deep mass; missed hydrocephalus and hemorrhage |
| 00029 | class ensemble | left / left | 0.80 | 1.00 | 0 | Left thalamus agrees; hemorrhage and mild edema differ on content read |
| 00032 | class ensemble | right / right | 0.80 | 1.00 | 0 | Closest content match |
| 00039 | class ensemble | left / left | 0.57 | 0.75 | 1 | Missed vermis and pulvinar; hydrocephalus differs |
| 00046 | labelsTr | left / left | 0.67 | 0.75 | 0 | Non-enhancement agrees; cyst/necrosis differs |
| 00048 | labelsTr | left / left | 0.80 | 0.75 | 0 | Site and enhancement agree; necrotic core missed |
| 00052 | labelsTr | rightward / left extension | 0.77 | 1.00 | 0 | Pontine site agrees; laterality and thalamic extension need review |
| 00055 | labelsTr | midline / unstated | 0.33 | 1.00 | 0 | Pons, enhancement, and cyst agree |
| 00064 | labelsTr | midline / unstated | 0.80 | 0.83 | 0 | Site, enhancement, cyst, and edema agree on content |
| 00065 | labelsTr | midline / unstated | 0.60 | 0.67 | 0 | Non-enhancement agrees; generated hydrocephalus vs radiologist none |

## Findings content comparison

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

## New labelsTr drafts, Findings read

**BraTSPED_00046.** Radiologist: expansile left dorsal hemimidbrain/pons lesion, no enhancement, necrotic/cystic areas. Generated: pons-centered non-enhancing mass with fourth-ventricle compression and no cystic cavity. Site and non-enhancement agree. Cyst differs.

**BraTSPED_00048.** Radiologist: left hemimidbrain, pons, left middle cerebellar peduncle, ring enhancement, necrotic cystic core. Generated: pontine mass with left MCP extension and nodular enhancement. Site and enhancement agree. The necrotic/cystic core was not recovered.

**BraTSPED_00052.** Radiologist: pontine lesion extending to midbrain and thalami, left middle cerebellar peduncle and left cerebellum, minimal enhancement. Generated: pontine mass with 8.76 mm rightward offset and no definite enhancement. Site and low enhancement agree. Laterality and thalamic extension need review.

**BraTSPED_00055.** Radiologist: pontine lesion with heterogeneous enhancement and small cysts. Generated: pontine mass with rim enhancement and central cavitation. This is one of the stronger new matches.

**BraTSPED_00064.** Radiologist: pontine lesion to midbrain and pontomedullary junction, heterogeneous enhancement, tiny cysts, no edema. Generated: pontine mass with ring-enhancing necrotic core and negligible 0.005 mL edema. Site, enhancement, cyst, and edema agree on content. The keyword screen marked generated edema present because the volume was nonzero.

**BraTSPED_00065.** Radiologist: pontine-midbrain non-enhancing mass, no cyst, no edema, no hydrocephalus. Generated: same site and non-enhancement, but describes fourth-ventricle compression and obstructive hydrocephalus. Hydrocephalus is the main disagreement.

## Grade

Radiologist reports assigned a grade or grade range in all 15 cases. Generated drafts withheld a WHO grade in 14/15. Directional agreement occurred in 4/15 (`00002`, `00003`, `00028`, `00032`). Ten generated reports left grade unestimated while the radiologist assigned high grade. `00005` used higher-grade wording while the radiologist favored WHO 1–2. `00048` mentioned WHO grade only in a caveat that enhancement alone does not establish grade.

Grade is therefore not a match metric under the current reporting rule.

## Priority review cases

- `00005`: grade direction disagrees with the radiologist.
- `00010`: missed hemorrhage, cyst, and hydrocephalus.
- `00052`: generated rightward laterality against radiologist left cerebellar extension, and missed thalamic involvement.
- `00003`: internal laterality conflict between Stage 1 and atlas overlap.
- `00065`: generated obstructive hydrocephalus against radiologist no hydrocephalus.

## Limits

- Automated laterality uses word counts.
- Keyword features can miss paraphrases and negated statements.
- Mask sources are mixed, so the 15 reports should not be pooled as one segmentation pathway.
- Generated drafts are longer and more structured than the radiologist reports.
- These results support draft feasibility. They do not establish clinical equivalence.
