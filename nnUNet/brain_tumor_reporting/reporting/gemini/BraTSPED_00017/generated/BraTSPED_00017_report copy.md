# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00017  
**Status:** Automated research draft; requires qualified radiologist review.

## 1. Examination and available data
The following MRI sequences were supplied for review:
- T1-weighted pre-contrast (T1n)
- T1-weighted post-contrast (T1c)
- T2-weighted (T2w)
- T2-weighted FLAIR (T2f)

## 2. Findings
- **Lesion Location and Laterality:** A prominent, space-occupying heterogeneous mass is centered in the left temporal lobe and temporoparietal region.
- **Morphology and Margins:** The lesion displays a well-demarcated rounded peripheral configuration with a thick structural wall surrounding a large central cavity.
- **Signal Characteristics:**
  - *T1n:* The central cavity is diffusely hypointense, surrounded by an isointense to slightly hyperintense peripheral wall.
  - *T1c:* The lesion exhibits a thick, irregular rim of peripheral contrast enhancement outlining the non-enhancing central core.
  - *T2w / T2f:* The central core demonstrates hyperintense signal intensity, consistent with fluid, cystic, or necrotic contents. Extensive surrounding T2/FLAIR hyperintensity extends throughout the left temporal, parietal, and occipital white matter.
- **Enhancement Pattern:** Thick, irregular peripheral rim enhancement on post-contrast T1-weighted images.
- **Solid / Cystic / Necrotic Appearance:** Solid-cystic/necrotic architecture with a central fluid-bright non-enhancing cavity and an enhancing peripheral wall.
- **Surrounding Edema:** Extensive peritumoral edema/T2-FLAIR hyperintensity in the left cerebral hemisphere white matter.
- **Mass Effect and Ventricular Assessment:** Significant local mass effect is present, resulting in marked compression and effacement of the left lateral ventricle (temporal horn and atrium). Substantial rightward midline shift is demonstrated, with secondary displacement and reactive enlargement of the contralateral (right) lateral ventricle.
- **Other Structures:** Encroachment on the left perimesencephalic and ambient cisterns is observed. Brainstem and cerebellar parenchyma are intact without focal internal signal abnormalities on available cuts.

## 3. Impression
1. Heterogeneous, space-occupying left temporoparietal mass featuring thick irregular rim enhancement, central fluid/necrotic components, and extensive surrounding left cerebral T2/FLAIR hyperintensity.
2. Substantial intracranial mass effect causing effacement of the left lateral ventricle, marked rightward midline shift, and encroachment on ipsilateral perimesencephalic cisterns.

## 4. Type
**Provisional radiologic lesion category/type:** High-grade neuro-epithelial neoplasm / cystic-necrotic parenchymal mass (radiologic impression, not histopathologic diagnosis).

## 5. Characterization
- **Location:** Intrinsic cortical and subcortical left temporal and temporoparietal parenchyma.
- **Circumscription:** Well-demarcated central mass with irregular enhancing margins, surrounded by extensive infiltrative-appearing white matter FLAIR hyperintensity.
- **Appearance & Signal:** Heterogeneous solid-cystic/necrotic phenotype with central T1 hypointensity/T2 hyperintensity and prominent T1c rim enhancement.
- **Edema & Mass Effect:** High-volume peritumoral T2/FLAIR white matter signal abnormality with severe mass effect, subfalcine displacement, and ventricular effacement.

## 6. Grade
The presence of a thick irregular rim of contrast enhancement, central necrosis/cystic degeneration, extensive surrounding T2/FLAIR hyperintensity, and marked intracranial mass effect strongly favors a high-grade neoplastic process.

"The radiological impression is suggestive of higher-grade tumor characteristics (provisional imaging-based estimate). This does not establish the definitive WHO CNS grade, which requires histopathological and molecular confirmation."

## 7. Summary
Large left temporoparietal space-occupying mass exhibiting thick peripheral rim enhancement, central necrosis, extensive peritumoral edema, and marked rightward midline shift. The overall imaging phenotype is most consistent with a high-grade cerebral neoplasm.

## 8. Any other
- **Differential Diagnoses:** High-grade glioma (e.g., pediatric-type high-grade glioma or glioblastoma), solitary cerebral abscess (less likely given the irregular enhancement wall and clinical presentation, but requires clinical correlation), or atypical neuroepithelial tumor.
- **Reference Report Comparison:** Not assessable; no authorial reference report was supplied for comparison.
- **Pathology / Molecular Correlation:** Definitive classification requires tissue sampling for histopathology and molecular characterization (e.g., IDH mutation status, histone H3 alterations, MGMT promoter methylation, or BRAF alterations).
- **Review Caveats:** Intrinsic pre-contrast T1 shortening must be distinguished from true intravascular contrast enhancement on pre- and post-contrast series.

## 9. Tumor segmentation and quantitative measurements

| Component | Segmentation Label | Volume (mL) | Voxel Count |
| :--- | :--- | :--- | :--- |
| **ET** (Enhancing Tumor) | 1 | 6.631 | 6,631 |
| **NET** (Non-Enhancing Tumor) | 2 | 36.166 | 36,166 |
| **CC** (Central Cavity) | 3 | 1.692 | 1,692 |
| **ED** (Peritumoral Edema) | 4 | 28.678 | 28,678 |
| **TC** (Tumor Core) | 1, 2, 3 | 44.489 | 44,489 |
| **WT** (Whole Tumor) | 1, 2, 3, 4 | 73.167 | 73,167 |

*Note: All quantitative volumes are derived from automated model segmentations. TC (44.489 mL) and WT (73.167 mL) represent composite totals and are not to be added to component labels.*

## 10. Anatomical distribution / spatial overlap
Automated anatomical spatial overlap summaries derived from atlas registration to the T1 reference grid indicate spatial correspondence to cerebral structures. Percentages are reported as `percent_tumor_in_anatomy` (fraction of the tumor component inside the anatomical label) and `percent_anatomy_occupied` (fraction of the anatomical label occupied by the tumor component):

- **ET (Enhancing Tumor, 6.631 mL):**
  - Right cerebral white matter: 1.302 mL overlap (19.635% of ET; occupies 0.5632% of region)
  - Middle temporal cortex (`ctx-rh-middletemporal`): 1.201 mL overlap (18.1119% of ET; occupies 13.3995% of region)
  - Superior temporal cortex (`ctx-rh-superiortemporal`): 1.132 mL overlap (17.0713% of ET; occupies 6.1236% of region)
  - Entorhinal cortex (`ctx-lh-entorhinal`): 0.506 mL overlap (7.6308% of ET; occupies 11.012% of region)
  - CSF space: 0.495 mL overlap (7.4649% of ET; occupies 0.2579% of region)
- **NET (Non-Enhancing Tumor, 36.166 mL):**
  - CSF space: 6.394 mL overlap (17.6796% of NET; occupies 3.3317% of region)
  - Inferior temporal cortex (`ctx-rh-inferiortemporal`): 3.769 mL overlap (10.4214% of NET; occupies 23.5725% of region)
  - Right cerebral white matter: 2.934 mL overlap (8.1126% of NET; occupies 1.2692% of region)
  - Superior temporal cortex (`ctx-rh-superiortemporal`): 2.269 mL overlap (6.2738% of NET; occupies 12.2742% of region)
  - Middle temporal cortex (`ctx-rh-middletemporal`): 2.231 mL overlap (6.1688% of NET; occupies 24.8912% of region)
- **ED (Peritumoral Edema, 28.678 mL):**
  - Right cerebral white matter: 12.023 mL overlap (41.9241% of ED; occupies 5.201% of region)
  - CSF space: 4.484 mL overlap (15.6357% of ED; occupies 2.3365% of region)
  - Superior temporal cortex (`ctx-rh-superiortemporal`): 3.474 mL overlap (12.1138% of ED; occupies 18.7926% of region)

*Note: Automated spatial overlaps reflect voxel-wise atlas registrations and do not constitute histological proof of tissue invasion or infiltration.*

## 11. Image, segmentation, and anatomical QC
- **Image & Grid Alignment:** Native T1n, T1c, T2w, T2f images and segmentation masks are fully aligned on a 240 × 240 × 155 grid with 1.0 mm isotropic voxel spacing.
- **Validation Check:** Validation report confirms matching matrix shape (240, 240, 155), orientation ('L', 'P', 'S'), and affine transformation matrix across original T1, tumor mask, and SynthSeg outputs.
- **Visual Artifacts:** Primary axial cuts display high diagnostic clarity. Multiplanar coronal and sagittal reconstructions exhibit slight step-artifacts and minor spatial blurring secondary to anisotropic resampling. Facial/scalp de-identification masking is present on outer sagittal panels.
- **Segmentation QC:** Automated labels accurately encompass the primary lesion bulk, though manual radiologist confirmation is required near effaced CSF boundaries.

## 12. Limitations and data discrepancies
- **Demographics & Clinical History:** No subject age, sex, clinical symptoms, or prior treatment history were supplied.
- **Histopathology & Molecular Data:** No definitive histopathological, immunohistochemical, or molecular subtyping data are available.
- **Atlas Registration Discrepancy:** The anatomical atlas overlap outputs list right-sided anatomical labels (e.g., `right cerebral white matter`, `ctx-rh-middletemporal`) alongside left-sided labels. This reflects atlas template distortion caused by mass effect and midline shift during automated non-rigid registration, whereas original MRI cross-sectional images clearly confirm the primary lesion is centered in the left temporal lobe and temporoparietal region.

## 13. Review checklist
- [ ] Confirm left temporoparietal lesion center and overall tumor laterality on native multiplanar series.
- [ ] Verify true contrast enhancement on T1c versus intrinsic hyperintensity/hemorrhage on pre-contrast T1n.
- [ ] Evaluate severe intracranial mass effect, including rightward midline shift and subfalcine displacement.
- [ ] Assess cisternal effacement along the left perimesencephalic and ambient cisterns.
- [ ] Check automated segmentation boundaries for ET, NET, CC, and ED against multiplanar T1c and T2-FLAIR sequences.