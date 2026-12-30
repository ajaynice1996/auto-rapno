# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00082  
**Status:** Automated research draft; requires qualified radiologist review.

## 1. Examination and available data
- T1-weighted non-contrast (T1n)
- T1-weighted post-contrast (T1c)
- T2-weighted (T2w)
- T2-weighted FLAIR (T2f)

## 2. Findings
- **Lesion Location and Laterality:** The primary lesion epicenter is located in the right posterior fossa, predominantly centered within the right middle cerebellar peduncle and right cerebellar hemisphere, with extension across the pontocerebellar interface into the brainstem (pons and medulla) and fourth ventricle. Laterality is confirmed as right-sided based on burned-in image markers (R on the viewer's left) and spatial localization metrics (centroid offset 7.37 mm to the right of midline).
- **Morphology and Margins:** The lesion forms an expansile, rounded-to-lobulated mass with well-demarcated to slightly irregular margins, demonstrating a complex solid-cystic architecture.
- **Sequence-Specific Signal:** On T1-weighted non-contrast images (T1n), the lesion is predominantly hypointense to isointense relative to adjacent normal cerebellar parenchyma. On T2-weighted (T2w) and T2-FLAIR (T2f) images, the mass demonstrates confluent, intense hyperintensity throughout its expanded components.
- **Enhancement Pattern:** Direct comparison between T1n and T1c post-contrast sequences reveals strong, highly heterogeneous, nodular and solid contrast enhancement within the lateral and posterior aspects of the mass situated in the right cerebellar hemisphere and middle cerebellar peduncle. Deep medial portions extending into the brainstem exhibit non-enhancing tumor (NET) signal.
- **Solid, Cystic, or Necrotic Appearance:** The mass exhibits a prominent solid enhancing component alongside internal non-enhancing central cavities (CC) with fluid-equivalent signal, representing central cystic or necrotic degeneration.
- **Hemorrhage Assessment:** Pre-contrast T1n imaging demonstrates no intrinsic high T1 signal within the lesion, excluding acute macrohemorrhage. In the absence of susceptibility-weighted sequences (SWI/T2*), microscopic petechial hemorrhage or calcification cannot be definitively evaluated.
- **Surrounding Edema:** No surrounding peritumoral vasogenic edema is identified beyond the margin of the expansive mass (automated peritumoral edema volume ED = 0.000 mL).
- **Mass Effect and Ventricular Effects:** The expansile mass causes notable local mass effect, displacing the pons, medulla, and fourth ventricle leftward across the posterior fossa midline. The fourth ventricle is compressed and effaced, resulting in mild secondary upstream dilatation of the third and lateral ventricles (mild hydrocephalus).

## 3. Impression
1. Expansile, heterogeneously enhancing right posterior fossa mass centered in the right middle cerebellar peduncle and right cerebellar hemisphere, extending into the brainstem (pons and medulla) and effacing the fourth ventricle.
2. Local mass effect with leftward displacement of the brainstem and fourth ventricle, accompanied by mild secondary supratentorial hydrocephalus.
3. Automated quantitative segmentation reveals an enhancing tumor volume of 15.451 mL, non-enhancing tumor volume of 22.986 mL, central cystic/necrotic cavity volume of 2.833 mL, and an absence of peritumoral edema (0.000 mL). Differential diagnosis includes pediatric glioneuronal/glial tumors (such as pilocytic astrocytoma or peduncular/brainstem glioma) as well as ependymal or embryonal neoplasms. Definitive histopathological and molecular correlation is required.

## 4. Type
Radiologic impression, not histopathologic diagnosis: Pediatric posterior fossa mass centered in the pontocerebellar region / right middle cerebellar peduncle (differential includes pilocytic astrocytoma, brainstem/peduncular glioma, ependymoma, or embryonal neoplasm).

## 5. Characterization
- **Location:** Right posterior fossa (right middle cerebellar peduncle, right cerebellar hemisphere, brainstem extension).
- **Circumscription:** Expansile, moderately well-demarcated to lobulated mass.
- **Solid/Cystic/Necrotic:** Mixed solid-cystic appearance with central non-enhancing cavities.
- **Signal Characteristics:** T1 hypointense/isointense, T2/FLAIR hyperintense.
- **Enhancement:** Robust, heterogeneous nodular/solid enhancement in cerebellar and peduncular regions; non-enhancing tumor component in the brainstem.
- **Edema and Mass Effect:** Minimal-to-absent peritumoral edema; moderate posterior fossa mass effect effacing the fourth ventricle with mild upstream ventriculomegaly.

## 6. Grade
Radiological grade cannot be reliably estimated from the available imaging data.

## 7. Summary
An expansile right posterior fossa pediatric mass centered in the right middle cerebellar peduncle and right cerebellar hemisphere extends into the brainstem, demonstrating heterogeneous nodular enhancement, central cystic/necrotic cavities, fourth ventricle effacement, and mild secondary hydrocephalus. Definitive characterization requires integrated histopathological and molecular analysis.

## 8. Any other
- **Differential Diagnoses:** Pilocytic astrocytoma, diffuse/infiltrative peduncular or brainstem glioma, ependymoma, or medulloblastoma/embryonal tumor (listed as radiologic possibilities).
- **Reference-Report Comparison:** Not assessable (no radiologist reference report was supplied).
- **Clinical / Pathology / Molecular Correlation:** Histopathological analysis and molecular testing (such as *BRAF* status or histone mutation profiling) are necessary to determine definitive WHO classification.
- **Radiologist Review Items:** Whole-spine MRI evaluation is recommended to exclude cerebrospinal fluid dissemination given the posterior fossa intraventricular involvement.

## 9. Tumor segmentation and quantitative measurements

| Segmentation Component | Volume (mL) | Voxel Count |
| :--- | :--- | :--- |
| **Enhancing Tumor (ET)** | 15.451 | 15,451 |
| **Non-Enhancing Tumor (NET)** | 22.986 | 22,986 |
| **Central Cavity (CC)** | 2.833 | 2,833 |
| **Peritumoral Edema (ED)** | 0.000 | 0 |
| **Tumor Core (TC)** | 41.27 | 41,270 |
| **Whole Tumor (WT)** | 41.27 | 41,270 |

*Note: All measurements are derived from automated model segmentations. TC (union of ET, NET, CC) and WT (union of TC and ED) represent composite total volumes and must not be summed with component labels. Peritumoral edema (ED) is reported as zero as no ED voxels were identified.*

## 10. Anatomical distribution / spatial overlap
Top automated atlas overlaps (SynthSeg spatial correspondence):
- **Brain-stem:** 11.732 mL overlap (28.43% of total tumor volume; occupies 59.91% of total brainstem structure).
- **CSF Space:** 11.095 mL overlap (26.88% of total tumor volume; occupies 6.11% of total CSF volume).
- **Right Cerebellum Cortex:** 6.857 mL overlap (16.62% of total tumor volume; occupies 11.72% of structure).
- **Right Cerebellum White Matter:** 1.473 mL overlap (3.57% of total tumor volume; occupies 15.78% of structure).
- **Left Cerebellum Cortex:** 1.337 mL overlap (3.24% of total tumor volume; occupies 2.03% of structure).

*Spatial overlap metrics reflect anatomical correspondence following grid alignment and do not establish histological invasion or parenchymal destruction.*

## 11. Image, segmentation, and anatomical QC
- **Image Quality:** Co-registered axial panels and multiplanar post-contrast reconstructions display high spatial resolution and contrast differentiation.
- **Mask Concordance:** Automated subcomponent masks (ET, NET, CC, WT) align accurately with visual signal boundaries across T1c and T2-FLAIR sequences.
- **SynthSeg Regional Quality Control:** Regional QC scores for general white matter (0.8446), general grey matter (0.7277), CSF (0.7012), cerebellum (0.8686), brainstem (0.7757), thalamus (0.8237), putamen/pallidum (0.9378), and hippocampus/amygdala (0.8456) confirm reliable atlas registration. QC scores measure segmentation fit quality and do not reflect clinical confidence.

## 12. Limitations and data discrepancies
- **Demographics & Clinical Data:** Patient age, sex, clinical history, and histopathological findings were not provided.
- **Sequence Limitations:** Lack of susceptibility-weighted sequences (SWI/T2*) prevents evaluation for subtle microhemorrhage or calcifications. Advanced imaging (perfusion/diffusion MRI) was not supplied.
- **Model-Derived Data:** Spatial overlap calculations are computational estimates and should not be interpreted as definitive tissue infiltration.

## 13. Review checklist
- [ ] Confirm lesion epicenter (middle cerebellar peduncle vs. primary brainstem/pontine origin).
- [ ] Verify non-enhancing tumor (NET) boundaries within the brainstem on T2-FLAIR.
- [ ] Assess fourth ventricle obstruction severity and evaluate need for CSF diversion.
- [ ] Review indication for full neuroaxis (spinal) MRI staging.