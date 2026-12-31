# Generated versus radiology reports: through 00083 and after 00083

Named reports under `nnUNet/brain_tumor_reporting/reporting/gemini/<subject>/generated/` were compared with matching radiology reports.
Radiology reports were used only as evaluation keys.

Current named-report set: 40 cases.
BraTSPED_00002 is no longer present in the gemini reporting folder, so it is excluded from this split.

Split used here:

- Through 00083: 16 reports, BraTSPED_00003 to BraTSPED_00083
- After 00083: 24 reports, BraTSPED_00088 to BraTSPED_00199

Reports after 00083 were generated with the later prompt set, including learned rules, feature definitions, pediatric tumor patterns, and the correction checklist.
BraTSPED_00082 and BraTSPED_00083 were also generated after those prompt updates, so they sit on the through-00083 side of the requested split.

## Answer

Reports after 00083 are more accurate overall.

They are more complete, more consistent, and closer on content read.
The gain is clearest for hydrocephalus, enhancement, volume tables, laterality, and explicit feature statements.
Location keyword F1 is lower after 00083 because later reports name more involved structures.
Cyst/necrosis, edema, and hemorrhage remain weak in both eras.

## Summary comparison

| Metric | Through 00083 (n=16) | After 00083 (n=24) | After better? |
| --- | --- | --- | --- |
| Content-read close match | 7 / 16 (44%) | 13 / 24 (54%) | Yes |
| Close match excluding MRI-text mismatches | 7 / 16 (44%) | 13 / 21 (62%) | Yes |
| Major generated error | 2 / 16 | 2 / 24 | Yes, lower rate |
| Automated feature recall | 60 / 73 (82%) | 97 / 114 (85%) | Yes |
| Enhancement agreement | 15 / 16 (94%) | 22 / 22 (100%) | Yes |
| Hydrocephalus agreement | 4 / 8 (50%) | 9 / 10 (90%) | Yes |
| Laterality agreement | 11 / 16 (69%) | 18 / 24 (75%) | Yes |
| Volume table exact match | 11 / 16 (69%) | 24 / 24 (100%) | Yes |
| WHO grade withheld | 15 / 16 | 24 / 24 | Yes |
| Explicit enhancement/edema/hydrocephalus/hemorrhage/midline wording | 12 / 16 | 24 / 24 | Yes |
| Location F1 | 0.680 | 0.592 | No |
| Cyst or necrosis agreement | 12 / 14 (86%) | 17 / 21 (81%) | No |
| Edema agreement | 5 / 7 (71%) | 8 / 12 (67%) | No |
| Hemorrhage agreement | 10 / 14 (71%) | 12 / 18 (67%) | No |
| Mean named-report length | 1,124 words | 1,203 words | Longer after |

Automated keyword scores are noisy. Content-read verdicts are the primary accuracy check.

## Content-read verdicts

| Verdict | Through 00083 | After 00083 |
| --- | --- | --- |
| Close | 7 | 13 |
| Partial | 7 | 6 |
| Major | 2 | 2 |
| MRI mismatch | 0 | 3 |

Close means side, broad site, and main imaging pattern agree.
Partial means the site is usable but a clinically important feature or extent statement disagrees.
Major means the generated epicenter or morphology is wrong against the MRI.
MRI mismatch means the radiology text does not match the supplied images.

After 00083, three radiology texts disagree with the MRI: 00095, 00154, and 00167.
Those cases should not be counted as generation failures.

## What improved after 00083

1. Every later report states enhancement, edema, hydrocephalus, hemorrhage, and midline shift.
2. Hydrocephalus agreement rose from 50% to 90%.
3. Enhancement agreement rose from 94% to 100% on the automated check.
4. Volume tables now match exactly in every later report.
5. Later reports more often keep a usable site and main pattern: 00117, 00131, 00146, 00147, 00180, and 00199 are close matches.
6. Later reports withhold WHO grade and molecular diagnosis.

## What did not improve enough after 00083

1. Location epicenter errors remain: 00171 under-calls frontal-parietal extent; 00194 writes a left pontine expansile mass where radiology describes a left hemimidbrain lesion.
2. Subtle or septal enhancement is still missed: 00115, 00142, 00171.
3. Cyst or necrosis is still missed when the CC label is 0: 00107, 00171, 00095.
4. Hemorrhage is still often written absent because SWI is missing: 00088, 00091, 00099.
5. Edema is still often treated as inseparable tumor FLAIR: 00142, 00099.
6. Hydrocephalus can still be overcalled: 00168.
7. Reports remain much longer than radiology reports.
8. Through-00083 reports still include older defects, including the unresolved laterality note in 00003 and the extra-axial CPA wording in 00082.

## Suggested changes to improve future reports

### Clinical accuracy

1. Lock location to the original MRI plus overlap top regions. Separate epicenter from extent. Use extra-axial wording only when a CSF cleft is visible.
2. Treat subtle, faint, punctate, and septal enhancement as present.
3. Call cyst or necrosis from T2/FLAIR cavities even when the CC label volume is 0.
4. Assess macroscopic hemorrhage on T1/T2 even when SWI is missing.
5. Require upstream ventricular dilatation before calling hydrocephalus.
6. Separate a perilesional edema halo from infiltrative tumor FLAIR.
7. Add a post-generation checker that flags location words that disagree with the top overlap regions, and that flags missing present/absent statements.

### Report quality

8. Shorten Impression to site, key features, mass effect, and a radiologic impression. Keep the histopathology disclaimer. Do not assign WHO grade or H3 status.
9. Resolve laterality before the named report is written.
10. Regenerate the through-00083 reports with the current prompt set so the full folder is consistent.
11. Keep the concise condenser locked to named-report polarity.
12. Re-score after any checker change. Content read against the MRI remains required.

## Files

- `generated_vs_radiology_after_00083.md` — this comparison
- `generated_vs_radiology_after_00083.csv` — case-level verdicts with era
- `generated_vs_radiology_after_00083.png` — before/after accuracy figure
