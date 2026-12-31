# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00032  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data
- **T1-weighted native (T1n):** Supplied (axial collage).
- **T1-weighted post-contrast (T1c):** Supplied (axial collage, multiplanar 3x3).
- **T2-weighted (T2w):** Supplied (matched axial comparison).
- **T2-weighted FLAIR (T2f):** Supplied (axial collage, matched axial comparison).

---

## 2. Findings

### Location and Morphology
- **Site and Laterality:** Solitary, thick-walled mass centered in the deep white matter of the right parieto-occipital region. Location is confirmed on burned-in orientation markers (R on viewer left) and the authoritative location reference (centroid offset +26.31 mm to the right of midline).
- **Morphology:** Large, rounded-to-oval mass-like lesion demonstrating a thick, irregular, and nodular peripheral enhancement wall surrounding a central fluid-intensity necrotic/cystic core.

### Signal Characteristics and Enhancement Pattern
- **T1n (Native):** The central core is uniformly hypointense relative to adjacent gray and white matter. No intrinsic pre-contrast T1 hyperintensity is identified within the lesion core or rim, indicating no gross acute or subacute intralesional hemorrhage.
- **T1c (Post-Contrast):** Prominent, thick, circumferential rim-like enhancement with lobulated, nodular inner and outer borders. The central cavity demonstrates complete non-enhancement.
- **T2w:** The central necrotic/cystic cavity shows marked T2 hyperintensity. The thick outer enhancing rim appears mildly hypointense to isointense relative to cerebral cortex. T2 hyperintensity extends diffusely into the surrounding right parietal and occipital white matter.
- **T2-FLAIR:** Central cavity displays incomplete FLAIR suppression (mild persistent hyperintensity), consistent with proteinaceous or necrotic fluid contents. Extensive perilesional FLAIR hyperintensity extends anteriorly into parietal white matter and posterior-medially into the occipital pole, representing vasogenic edema and infiltrative non-enhancing tumor tissue.
- **Hemorrhage:** No macrohemorrhage is visible on pre-contrast T1-weighted images. Microhemorrhage or hemosiderin deposition cannot be excluded as susceptibility-weighted imaging (SWI/T2*) was not supplied.

### Mass Effect and Ventricular Assessment
- **Ventricular Effects:** Local compression and mild effacement of the occipital horn and posterior body of the right lateral ventricle. No trapped ventricular horn or overt obstructive hydrocephalus is identified.
- **Sulcal Effacement:** Localized effacement of the overlying right parietal and occipital cortical sulci.
- **Midline Shift:** Anterior midline structures, including the septum pellucidum, remain centered without significant (>5 mm) lateral shift. Minor right-to-left pressure on the posterior interhemispheric fissure is visible.

---

## 3. Impression
1. Large, solitary, thick-walled rim-enhancing right parieto-occipital mass with central necrosis/cystic degeneration, surrounding vasogenic edema, and localized compression of the right lateral ventricle occipital horn without significant midline shift.
2. Differential diagnosis primarily includes a pediatric high-grade neuroepithelial/glial neoplasm (such as a pediatric-type diffuse high-grade glioma) or high-grade embryonal tumor with central necrotic degeneration. Non-neoplastic etiology (e.g., brain abscess) remains a secondary theoretical consideration requiring clinical and diffusion-weighted imaging correlation.

---

## 4. Type
Provisional radiologic impression, not histopathologic diagnosis: High-grade neuroepithelial/glial neoplasm spectrum (e.g., pediatric-type high-grade glioma) favored based on imaging features.

---

## 5. Characterization
- **Location:** Deep and subcortical white matter of the right parieto-occipital lobe.
- **Architecture:** Solid-cystic/necrotic with a thick, nodular peripheral rim and fluid-intensity non-enhancing central cavity.
- **Signal & Enhancement:** T1-hypointense core, T2/FLAIR hyperintense central fluid, thick circumferential peripheral enhancement post-contrast.
- **Surrounding Tissue Effects:** Moderate perilesional T2-FLAIR vasogenic edema and local mass effect effacing the right lateral ventricle occipital horn and adjacent parietal-occipital sulci.

---

## 6. Grade
Central necrosis, marked surrounding T2-FLAIR edema, and thick, nodular infiltrative margins are all visible on the supplied MRI sequences. 

The radiological impression is suggestive of higher-grade tumor characteristics (provisional imaging-based estimate). This does not establish the definitive WHO CNS grade, which requires histopathological and molecular confirmation.

---

## 7. Summary
Solitary, thick-walled rim-enhancing necrotic mass centered in the right parieto-occipital white matter with surrounding vasogenic edema and local compression of the right lateral ventricle occipital horn. Imaging findings favor a high-grade pediatric neuroepithelial neoplasm.

---

## 8. Any other
- **Differential Diagnoses:** High-grade neuroepithelial/glial neoplasm (e.g., pediatric-type high-grade glioma), embryonal neoplasm with central necrotic degeneration, or atypical infectious cerebral abscess (less likely given thick nodular rim morphology).
- **Reference Report Comparison:** Not assessable (no reference radiologist report supplied with this dataset).
- **Clinical/Pathology Correlation:** Histopathological biopsy/resection and molecular profiling (including IDH, H3, and BRAF status where clinically indicated) are necessary for definitive diagnosis.

---

## 9. Tumor segmentation and quantitative measurements

*The measurements below are derived from automated model segmentation algorithms.*

| Component Label | Volume (mL) | Voxel Count | Units |
| :--- | :--- | :--- | :--- |
| **ET** (Enhancing Tumor, Label 1) | 7.391 | 7,391 | mL / mm³ |
| **NET** (Non-Enhancing Tumor, Label 2) | 50.126 | 50,126 | mL / mm³ |
| **CC** (Cystic Component, Label 3) | 0.059 | 59 | mL / mm³ |
| **ED** (Perilesional Edema, Label 4) | 7.261 | 7,261 | mL / mm³ |
| **TC** (Tumor Core: ET + NET + CC) | 57.576 | 57,576 | mL / mm³ |
| **WT** (Whole Tumor: TC + ED) | 64.837 | 64,837 | mL / mm³ |

*Note: TC and WT represent composite union volumes and are not additive to their component labels.*

---

## 10. Anatomical distribution / spatial overlap

*Spatial overlap percentages are model-derived atlas mappings after nearest-neighbor registration to the native T1 reference grid. Overlap does not establish histological tissue invasion, infiltration, or tumor origin.*

### Top Whole Tumor (WT) Spatial Overlaps
- **Right cerebral white matter:** 8.946 mL (13.80% of tumor component; 6.91% of anatomical structure occupied)
- **ctx-lh-entorhinal:** 6.974 mL (10.76% of tumor component; 32.14% of anatomical structure occupied) *(Note: template anatomical atlas label mapping near posterior midline coordinates)*
- **ctx-lh-lingual:** 6.002 mL (9.26% of tumor component; 50.62% of anatomical structure occupied) *(Note: template anatomical atlas label mapping near posterior midline coordinates)*
- **CSF:** 5.091 mL (7.85% of tumor component; 2.56% of anatomical structure occupied)
- **ctx-rh-cuneus:** 3.041 mL (4.69% of tumor component; 34.66% of anatomical structure occupied)

---

## 11. Image, segmentation, and anatomical QC
- **Image Quality:** Structural MRI sequences (T1n, T1c, T2w, T2f) demonstrate good signal-to-noise ratio without substantial motion artifacts.
- **Model Mask Alignment:** ET overlay aligns accurately with the thick rim-enhancing wall on post-contrast T1-weighted images; NET and ED overlays correspond well with T2-FLAIR hyperintensity in the lesion core and adjacent right-sided white matter.
- **SynthSeg Regional QC Scores:** General white matter: 0.6662; General grey matter: 0.5555; CSF: 0.5893; Cerebellum: 0.7613; Brainstem: 0.6889; Thalamus: 0.6710; Putamen + Pallidum: 0.6113; Hippocampus + Amygdala: 0.4936. *(These scores describe anatomical segmentation consistency and do not reflect diagnostic confidence or tumor presence.)*

---

## 12. Limitations and data discrepancies
- **Missing Data:** Demographic details (age, sex) and clinical presentation are not provided.
- **Sequence Limitations:** Diffusion-weighted imaging (DWI/ADC) and susceptibility-weighted imaging (SWI/T2*) were not supplied. Consequently, restricted diffusion within the necrotic core (to definitively exclude pyogenic abscess) and microhemorrhages/calcifications cannot be assessed.
- **Atlas Mapping Discrepancy:** Certain automated atlas labels (e.g., `ctx-lh-*`) appear in the overlap output due to registration template mapping near posterior interhemispheric midline structures, whereas visual inspection and burned-in radiological markers confirm the lesion is predominantly located within the right hemisphere.

---

## 13. Review checklist
- [ ] Confirm lateralization and deep anatomical extents on native DICOM images using burned-in orientation markers.
- [ ] Evaluate DWI and ADC maps (if available in DICOM archive) to evaluate central core diffusion characteristics.
- [ ] Assess SWI/T2* sequence for microhemorrhage or calcification within the thick enhancing rim.
- [ ] Inspect total spine and ventricular system to exclude leptomeningeal drop metastases.
- [ ] Verify automated segmentation subcomponent boundaries (ET, NET, ED) against clinical diagnostic criteria.