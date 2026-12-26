# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00039  
**Status:** Automated research draft; requires qualified radiologist review.

## 1. Examination and available data
- T1-weighted native (T1n)
- T1-weighted post-contrast (T1c)
- T2-weighted (T2w)
- T2-FLAIR (T2f)

## 2. Findings
- **Lesion Location and Laterality:** There is an expansile mass centered in the posterior fossa within the brainstem (primarily the pons, with rostral expansion into the midbrain and caudal extension into the medulla). The mass extends into the middle cerebellar peduncles and bilateral cerebellar hemispheres, with a left-sided predominance (midline offset of -3.12 mm, dominant named hemisphere left).
- **Morphology and Margins:** The mass is poorly marginated and diffusely infiltrative, causing marked swelling of the pons and surrounding posterior fossa structures. A focal central cavitation/fluid cavity is visible within the posterior aspect of the pontine mass.
- **Sequence-Specific Signal:** The lesion is diffusely hypointense to isointense to normal parenchyma on T1n imaging. On T2w and T2-FLAIR imaging, the mass exhibits widespread diffuse hyperintensity throughout the expanded brainstem and left cerebellar hemisphere. The central cavity demonstrates CSF-equivalent T1 hypointensity and T2 hyperintensity, with central signal suppression and a hyperintense rim on T2-FLAIR.
- **Enhancement Pattern:** Direct comparison of T1n and T1c images demonstrates that the bulk of the expansile infiltrative mass is predominantly non-enhancing. There is a minute, faint focus of subtle nodular/mural enhancement along the margin of the central cavitation. No thick peripheral rim enhancement or diffuse solid enhancement is identified.
- **Hemorrhage:** No hyperacute or acute intrinsic T1 hyperintensity is identified on T1n to suggest gross hemorrhage. Gradient-echo or susceptibility-weighted imaging (SWI/T2*) is not available to assess microhemorrhage.
- **Surrounding Edema:** Model segmentation lists perilesional edema (ED) as 0.0 mL. The diffuse T2/FLAIR hyperintensity corresponds predominantly to expanded, infiltrative tumor tissue rather than a distinct zone of surrounding vasogenic edema.
- **Mass Effect and Ventricular Effects:** The mass produces severe compression and effacement of the fourth ventricle. There is ventral displacement of the basilar artery against the clivus due to massive pontine expansion. Mass effect extends to the cerebral aqueduct, resulting in aqueductal compression and moderate secondary obstructive supratentorial hydrocephalus with expansion of the temporal horns and lateral ventricles. No significant supratentorial midline shift of the septum pellucidum is present.

## 3. Impression
1. Large expansile, infiltrative posterior fossa mass centered in the brainstem (pons, with midbrain and medullary extension) and left-predominant cerebellar hemisphere, containing a central cavitation, exhibiting predominantly non-enhancing signal characteristics with only a tiny focal mural enhancement component.
2. Severe mass effect with fourth ventricle effacement and aqueductal compression leading to secondary obstructive supratentorial hydrocephalus.
3. The imaging appearance is suggestive of an infiltrative pediatric brainstem / diffuse midline tumor spectrum (radiologic impression, not histopathologic diagnosis). Histopathologic and molecular correlation is required for definitive characterization.

## 4. Type
Infiltrative brainstem / diffuse midline tumor spectrum (radiologic impression, not histopathologic diagnosis).

## 5. Characterization
- **Location:** Deep posterior fossa / brainstem-centered (pons, midbrain, medulla) with left-predominant cerebellar extension.
- **Circumscription:** Poorly marginated, diffusely infiltrative.
- **Composition:** Infiltrative solid bulk with a central cavitary/cystic component.
- **Signal Properties:** T1 hypointense/isointense, T2/FLAIR hyperintense.
- **Enhancement:** Minimal/predominantly non-enhancing, with a focal minute highlight along the internal cavitation wall.
- **Mass Effect / Hydrocephalus:** Severe 4th ventricle effacement and obstructive supratentorial hydrocephalus.

## 6. Grade
Radiological grade cannot be reliably estimated from the available imaging data.

## 7. Summary
Expansile, infiltrative pontine-centered brainstem mass extending into the left cerebellar hemisphere with central cavitation, minimal faint enhancement, and secondary obstructive hydrocephalus. Findings are most suggestive of a diffuse brainstem/midline tumor phenotype, requiring histopathologic and molecular verification.

## 8. Any other
- **Differential Diagnosis:** Diffuse midline glioma (e.g., H3-altered spectrum), high-grade or low-grade brainstem astrocytoma, or other pediatric infiltrative posterior fossa neoplasms (hypotheses requiring molecular and tissue testing).
- **Reference Report Comparison:** Not assessable (no external radiologist reference report was supplied).
- **Clinical/Molecular Correlation:** Correlation with clinical presentation, cranial nerve examinations, and prospective tissue sampling for molecular profiling (e.g., H3 K27 status) is recommended.

## 9. Tumor segmentation and quantitative measurements

| Component | Volume (mL) | Voxel Count | Units |
| :--- | :--- | :--- | :--- |
| **ET** (Enhancing Tumor, Label 1) | 0.617 | 617 | mL |
| **NET** (Non-Enhancing Tumor, Label 2) | 53.2 | 53200 | mL |
| **CC** (Cavitation Component, Label 3) | 2.882 | 2882 | mL |
| **ED** (Perilesional Edema, Label 4) | 0.0 | 0 | mL |
| **TC** (Tumor Core: ET + NET + CC) | 56.699 | 56699 | mL |
| **WT** (Whole Tumor: TC + ED) | 56.699 | 56699 | mL |

*Note: All numerical values are automated model-derived measurements from the structured case summary. TC and WT represent composite union volumes and must not be added to their individual constituent components.*

## 10. Anatomical distribution / spatial overlap
Top automated anatomical overlaps for Whole Tumor (WT):
- **Brainstem:** 13.886 mL spatial overlap (24.49% of tumor volume; occupies 60.79% of anatomical region volume).
- **Left Cerebellum Cortex:** 12.061 mL spatial overlap (21.27% of tumor volume; occupies 20.84% of anatomical region volume).
- **Left Cerebellum White Matter:** 11.745 mL spatial overlap (20.71% of tumor volume; occupies 67.25% of anatomical region volume).
- **Right Cerebellum Cortex:** 7.782 mL spatial overlap (13.73% of tumor volume; occupies 12.95% of anatomical region volume).
- **CSF Space:** 4.466 mL spatial overlap (7.88% of tumor volume; occupies 3.50% of CSF region volume, reflecting ventricular compression).

*Note: Anatomical overlap percentages represent spatial voxel co-localization based on automated registration and do not establish direct histological tissue invasion.*

## 11. Image, segmentation, and anatomical QC
- **SynthSeg Regional Quality Control Scores:**
  - Cerebellum: 0.9178
  - Brainstem: 0.8838
  - Putamen + Pallidum: 0.8668
  - General CSF: 0.8648
  - Thalamus: 0.8467
  - Hippocampus + Amygdala: 0.8276
  - General White Matter: 0.8108
  - General Grey Matter: 0.7022
- **Technical QC Note:** SynthSeg QC scores evaluate technical segmentation quality and anatomical atlas mapping; they do not represent diagnostic confidence or tumor probability.

## 12. Limitations and data discrepancies
- **Missing Clinical Data:** No patient age, sex, or clinical history was provided.
- **Sequence Limitations:** Susceptibility-weighted imaging (SWI/T2*) and diffusion-weighted imaging (DWI/ADC) were not supplied, limiting evaluation for microhemorrhage and cellular restriction.
- **Computational Data:** Segmentation boundaries and volumes are model-generated and require human visual confirmation.

## 13. Review checklist
- [ ] Confirm anatomical extent of rostral (midbrain) and caudal (medulla/spinal cord junction) tumor involvement.
- [ ] Confirm degree of aqueductal compression and clinical severity of obstructive supratentorial hydrocephalus.
- [ ] Verify subtle focus of wall enhancement (0.617 mL ET) on T1c vs background non-enhancing tumor (NET).
- [ ] Confirm automated segmentation mask alignment with multiplanar anatomical boundaries.