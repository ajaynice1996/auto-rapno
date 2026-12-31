# Generated reports versus radiology reports, 41 cases

Named generated reports were compared with matching radiologist reports.
Reference reports were withheld during generation and used only as evaluation keys.
Automated keyword scores are noisy. The case table is a content read of Findings and Impression, with MRI checks on the largest location disagreements.

## Summary

| Item | Value |
| --- | --- |
| Paired reports | 41 / 41 |
| Close content match | 21 |
| Partial match | 13 |
| Major generated issue | 4 |
| Radiology text disagrees with MRI | 3 |
| Mean named report length | 1,168 words |
| Mean radiology report length | 175 words |
| Mean generated Findings length | 359 words |
| Mean radiology Findings length | 67 words |
| Automated laterality agreement | 30 / 41 |
| Left-right reversal | 0 |
| Volume table exact match | 36 / 41 |
| WHO grade withheld by generator | 40 / 41 |

Close means side, broad site, and main imaging pattern agree.
Partial means the site is usable but a clinically important feature or extent statement disagrees.
Major means the generated epicenter or morphology is wrong against the MRI.
MRI mismatch means the radiology text does not match the supplied images.

## Automated feature agreement

Agreement is counted only when the radiology report stated present or absent.
These values are keyword polarity, not a blinded reader study.

| Feature | Agreement | Rate |
| --- | --- | --- |
| Enhancement | 38 / 39 | 97% |
| Mass effect | 34 / 36 | 94% |
| Cyst or necrosis | 29 / 36 | 81% |
| Hemorrhage | 22 / 33 | 67% |
| Hydrocephalus | 13 / 19 | 68% |
| Edema | 13 / 20 | 65% |
| Midline shift | 10 / 10 | 100% |

## Radiology text versus MRI

Do not treat every radiology disagreement as a generation error.
For BraTSPED_00154, BraTSPED_00167, and BraTSPED_00095, the supplied MRI and segmentation agree more closely with the generated location than with the radiology text.
Future reports should follow the images and mask.
Radiology reports remain evaluation-only and must not be used as generation input.

## Highest-priority disagreements

| Case | Radiology report | Generated report | MRI check |
| --- | --- | --- | --- |
| 00154 | Bilateral non-enhancing thalamic DMG | Left mesial temporal / hippocampal mass | FLAIR and mask show a left temporal-occipital lesion |
| 00167 | Right frontal periventricular cystic mass | Right parietal / parieto-occipital cystic mass | FLAIR shows a posterior right hemispheric cystic mass |
| 00095 | Left frontal periventricular / cingulate mass | Left atrial / periventricular mass | FLAIR shows a left posterior periventricular lesion |
| 00082 | Pontine DMG with cerebellar and medullary spread | Right CPA / cerebellar extra-axial mass | FLAIR shows an intra-axial posterior fossa mass |
| 00171 | Right frontal-parietal deep WM, BG, thalamus; mixed solid-cystic; septal enhancement | Solid non-enhancing right thalamo-capsular mass | FLAIR and T1c show a large right deep mass with cystic cavities |
| 00194 | Left hemimidbrain, non-expansile, low-grade | Left pontine expansile mass with MCP / cerebellar extension | FLAIR shows a small left brainstem lesion |
| 00046 | Left dorsal midbrain, non-enhancing, cystic/necrotic | Pontine non-enhancing mass with mild ventriculomegaly | FLAIR shows a large left posterior fossa mass |
| 00115 | Subtle heterogeneous internal enhancement | Enhancement absent | T1c collage is low-contrast; radiology called subtle enhancement |
| 00107 | Cystic/necrotic areas, bilateral thalami, hydrocephalus | No cyst/necrosis; sparse punctate enhancement; hydrocephalus present | Extent and hydrocephalus are closer than internal composition |
| 00142 | Right frontal parasagittal, nodular enhancement, edema | Right superior frontal mass, faint punctate enhancement, edema absent | Mask overlap is right superior frontal; enhancement and edema remain undercalled |

## Content-read verdict for all 41 paired cases

| Case | Verdict | Location | Main note |
| --- | --- | --- | --- |
| 00002 | Close | Left thalamus agrees | Generated edema absent; radiology mild edema |
| 00003 | Partial | Left frontoparietal agrees | Named report still flags unresolved right vs left laterality |
| 00005 | Close | Midline chiasm/hypothalamus and hydrocephalus agree | Generated wording is more diagnosis-forward |
| 00010 | Partial | Bithalamic site agrees | Missed hemorrhage, cyst/necrosis, and explicit hydrocephalus |
| 00017 | Close | Right temporal, edema, mass effect agree | Missed hemorrhage; rim vs serpiginous enhancement |
| 00028 | Partial | Left deep mass; radiology thalamo-capsular | Hydrocephalus and hemorrhage not stated |
| 00029 | Close | Left thalamus, cyst, enhancement agree | Hemorrhage and mild edema differ |
| 00032 | Close | Right parieto-occipital solid-cystic mass agrees | Closest content match in the original set |
| 00039 | Partial | Pons and left cerebellum shared | Missed vermis/pulvinar; hydrocephalus overcalled |
| 00046 | Major | Brainstem laterality agrees | Epicenter pons vs left dorsal midbrain; cyst missed; hydrocephalus added |
| 00048 | Partial | Brainstem, left MCP agree | Radiology midbrain epicenter and necrotic core; generated omitted necrosis |
| 00052 | Partial | Pontine site agrees | Missed thalamic and cerebellar extent |
| 00055 | Close | Pons, enhancement, cyst agree | Radiology omitted side words |
| 00064 | Close | Pons, midbrain, medulla, enhancement, cyst agree | Edema wording is near-zero vs absent |
| 00065 | Partial | Pons and midbrain, non-enhancing agree | Generated hydrocephalus; radiology none |
| 00082 | Major | Right posterior fossa laterality agrees | Generated extra-axial CPA; MRI and radiology are intra-axial brainstem/cerebellum |
| 00083 | Close | Left thalamus, rim enhancement, cyst agree | Grade wording differs; features align |
| 00088 | Close | Right thalamus, rim, cyst, hydrocephalus agree | Missed hemorrhage |
| 00091 | Close | Right frontal solid-cystic mass, edema, shift agree | Missed suspected hemorrhage |
| 00095 | MRI mismatch | Generated left atrial/periventricular site matches MRI | Radiology says left frontal; generated also missed cystic components |
| 00099 | Partial | Left deep mass involving pulvinar | Missed hemorrhage and infiltrative edema |
| 00101 | Close | Left deep gray, enhancement, hydrocephalus agree | Generated added microcystic/necrotic foci |
| 00103 | Close | Pontine mass with focal enhancement agrees | Extent wording is broader in the generated report |
| 00107 | Partial | Brainstem mass and hydrocephalus agree | Missed cystic/necrotic areas and bilateral thalamic involvement |
| 00115 | Partial | Pontine DIPG pattern and no hydrocephalus agree | Missed subtle heterogeneous internal enhancement |
| 00117 | Close | Non-enhancing pontine mass, no hydrocephalus agree | Strong match |
| 00131 | Close | Right parietal ring-enhancing necrotic mass agrees | Strong match |
| 00142 | Partial | Right frontal mass agrees | Nodular enhancement and perilesional edema undercalled |
| 00143 | Close | Left basitemporal rim-enhancing cystic mass agrees | Edema wording differs slightly |
| 00146 | Close | Right frontoparietal mass, necrosis, hemorrhage, shift agree | Strong match |
| 00147 | Close | Right precentral enhancing mass, no shift agree | Automated mass-effect disagreement is a scorer artifact |
| 00154 | MRI mismatch | Generated left mesial temporal site matches MRI and mask | Radiology describes bilateral non-enhancing thalami |
| 00167 | MRI mismatch | Generated right parietal/occipital cystic mass matches MRI | Radiology describes a right frontal periventricular mass |
| 00168 | Partial | Pontine DIPG pattern agrees | Generated focal enhancement and hydrocephalus; radiology minimal/no enhancement |
| 00170 | Close | Right temporal solid-cystic rim-enhancing mass agrees | Generated added hydrocephalus wording |
| 00171 | Major | Right deep hemispheric mass and shift agree | Missed frontal-parietal extent, cystic change, and septal enhancement |
| 00176 | Partial | Right hemispheric mass agrees | Radiology temporal serpiginous enhancement; generated broader site and low-grade wording |
| 00180 | Close | Non-enhancing pontine DIPG/DMG pattern agrees | Strong match |
| 00182 | Close | Left deep non-enhancing infiltrative mass agrees | Extent wording differs; insula understated |
| 00194 | Major | Left brainstem, non-enhancing agree | Generated pontine expansile mass; radiology left hemimidbrain, non-expansile |
| 00199 | Close | Pontine mass, subtle enhancement, no hydrocephalus agree | Strong match |

## What needs to change in future reports

### Clinical accuracy

1. Lock location to the original MRI plus overlap top regions. Reject extra-axial CPA wording unless a CSF cleft is visible. Separate epicenter from extent: midbrain versus pons, frontal versus parietal, thalamus versus atrium.
2. Treat subtle, faint, punctate, and septal enhancement as present. Do not convert a non-enhancing mass into enhancement absent if T1c shows internal foci.
3. Call cyst or necrosis from T2/FLAIR cavities even when the CC label volume is 0. This is the miss on 00171, 00107, 00046, 00048, and 00095.
4. Look for T1 hyperintensity and T2 heterogeneity before writing hemorrhage absent. Missing SWI does not make macroscopic hemorrhage unassessable.
5. Require upstream ventricular dilatation for hydrocephalus. Fourth-ventricle compression alone is local mass effect.
6. Separate infiltrative tumor FLAIR from a perilesional edema halo. Radiology more often calls edema present.

### Report quality

7. Shorten Impression toward the radiology style: site, key features, mass effect, and a radiologic impression. Keep the histopathology disclaimer. Do not assign WHO grade or H3 status.
8. Resolve laterality before the named report is written. BraTSPED_00003 still contains an unresolved right-versus-left note.
9. Older reports from 00002 through 00065 still omit some explicit feature statements and use older heading styles. Regenerating them would make the set consistent.
10. Add a post-generation checker that flags location words that disagree with the top overlap regions, and that flags missing present/absent statements for enhancement, cyst, edema, hemorrhage, hydrocephalus, and midline shift.
11. Keep the concise condenser locked to named-report polarity, including enhancement. Named reports remain the source of truth.
12. Re-score after any location or feature-checker change. Keyword metrics will stay noisy; content read against the MRI is required.

## What is already working

Newer reports usually get laterality, broad compartment, and strong enhancement patterns right.
00117, 00131, 00146, 00147, 00180, and 00199 are close to the radiology reports.
Generated reports correctly avoid histopathologic and molecular diagnosis, which radiology reports often assign from imaging alone.

## Files

- `generated_vs_radiology_comparison.md` — this comparison
- `generated_vs_radiology_comparison.csv` — case-level verdicts
- `generated_vs_radiology_comparison.png` — feature agreement and verdict counts
