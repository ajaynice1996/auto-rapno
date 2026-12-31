# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00052  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data
The following MRI sequences were supplied and reviewed:
- T1-weighted pre-contrast (T1n)
- T1-weighted post-contrast (T1c)
- T2-weighted FLAIR (T2f)
- T2-weighted (T2w, reviewed within the multi-sequence matched axial comparison view)

---

## 2. Findings
- **Location and Laterality:** There is a large, expansile mass centered in the pons / brainstem, centered slightly to the right of midline (centroid offset 8.76 mm to the right, anteriorly and inferiorly positioned). The lesion expands the pons diffusely and extends superiorly into the pontomesencephalic junction and midbrain/cerebral peduncles, inferiorly into the upper medulla, and dorsally into the fourth ventricle and middle cerebellar peduncles.
- **Morphology and Margins:** The lesion demonstrates intrinsic, expansile growth within the brainstem with ill-defined peripheral margins extending along intrinsic fiber tracts.
- **Sequence-Specific Signal:** 
  - **T1n:** Diffusely hypointense to mildly isointense relative to adjacent brain parenchyma.
  - **T2-FLAIR / T2w:** Broad, diffuse, relatively homogeneous hyperintensity involving the entire expanded pontine parenchyma and extending into the midbrain and upper medulla.
- **Enhancement Pattern:** Direct comparison between T1n and T1c sequences reveals **no definite abnormal parenchymal contrast enhancement** within the mass (enhancing tumor volume = 0.0 mL).
- **Solid, Cystic, or Necrotic Appearance:** The tumor is solid-appearing and expansile. No macrocystic components, fluid-fluid levels, or areas of central non-enhancing necrosis are identified (cystic cavity volume = 0.0 mL).
- **Hemorrhage:** No areas of intrinsic T1 hyperintensity are observed on T1n to suggest macrohemorrhage. Susceptibility-weighted or T2* gradient-echo sequences were not provided for detailed microhemorrhage evaluation.
- **Surrounding Edema:** No separate peritumoral vasogenic edema is present (edema volume = 0.0 mL); the extensive T2/FLAIR hyperintensity corresponds to non-enhancing infiltrative tumor core.
- **Mass Effect and Ventricular System:** Significant intrinsic expansion causes effacement and posterior displacement of the fourth ventricle. The prepontine cistern is markedly effaced with anterior displacement and partial encasement of the basilar artery. There is mild narrowing of the cerebral aqueduct leading to early, mild dilatation of the supratentorial lateral ventricles (temporal horns).
- **Midline Shift:** No supratentorial midline shift or septal displacement is observed.

---

## 3. Impression
1. Large, expansile, non-enhancing T2/FLAIR-hyperintense intrinsic pontine mass with midbrain and upper medullary extension, causing effacement of the fourth ventricle and prepontine cistern with mild obstructive supratentorial ventricular dilatation.
2. The overall imaging features represent a pontine-centered diffuse intrinsic pontine mass (provisional radiologic impression; not a histopathologic or molecular diagnosis).

---

## 4. Type
Pontine-centered diffusely infiltrative brainstem lesion (radiologic impression, not histopathologic diagnosis).

---

## 5. Characterization
Expansile, solid, non-enhancing, T2/FLAIR-hyperintense intrinsic brainstem mass occupying >50% of the pontine diameter, extending into the midbrain and upper medulla, effacing the fourth ventricle, encasing the basilar artery anteriorly, and causing mild secondary aqueductal narrowing without visible necrosis or surrounding reactive vasogenic edema.

---

## 6. Grade
Radiological grade cannot be estimated as necrosis, marked edema, and aggressive margins are not visible on the provided imaging.

---

## 7. Summary
Expansile, non-enhancing, T2/FLAIR-hyperintense mass centered in the pons with extension into the midbrain and upper medulla, effacing the fourth ventricle and prepontine cistern. The imaging findings demonstrate a diffuse intrinsic pontine mass phenotype.

---

## 8. Any other
- **Differential Diagnosis:** Diffuse intrinsic pontine glioma; less likely low-grade brainstem glioma; pontine encephalitis/rhombencephalitis (requires clinical correlation).
- **Reference-Report Comparison:** Not assessable (no external radiologist reference report was supplied).
- **Clinical / Molecular Correlation:** Histopathological and molecular characterization is recommended if tissue is obtained or clinically indicated.

---

## 9. Tumor segmentation and quantitative measurements

| Segmentation Component | Volume (mL) | Voxel Count | Description / Notes |
| :--- | :--- | :--- | :--- |
| **ET** (Enhancing Tumor, Label 1) | 0.0 | 0 | Absent |
| **NET** (Non-Enhancing Tumor, Label 2) | 48.097 | 48,097 | Present; represents solid non-enhancing tumor core |
| **CC** (Cystic Cavity, Label 3) | 0.0 | 0 | Absent |
| **ED** (Peritumoral Edema, Label 4) | 0.0 | 0 | Absent |
| **TC** (Tumor Core, Labels 1+2+3) | 48.097 | 48,097 | Composite total (ET + NET + CC) |
| **WT** (Whole Tumor, Labels 1+2+3+4) | 48.097 | 48,097 | Composite total (TC + ED) |

*Note: All values are model-derived automated segmentations grid-aligned to the reference frame. TC and WT are composite totals and must not be added to component volumes.*

---

## 10. Anatomical distribution / spatial overlap
Top automated spatial overlap measurements for Whole Tumor (WT / NET):
- **Brain-stem:** 21.883 mL (45.50% of tumor volume; 77.58% of regional brainstem volume occupied)
- **CSF (cisternal/ventricular spaces):** 12.115 mL (25.19% of tumor volume)
- **Left cerebellum white matter:** 3.041 mL (6.32% of tumor volume; 24.17% of region occupied)
- **Right cerebellum white matter:** 1.874 mL (3.89% of tumor volume; 16.66% of region occupied)
- **4th ventricle:** 1.455 mL (3.03% of tumor volume; 63.73% of 4th ventricle occupied)

*Note: Automated spatial overlaps describe voxel-wise anatomical co-location on normalized atlas grids; they do not establish histological invasion or tissue destruction.*

---

## 11. Image, segmentation, and anatomical QC
- **Image Quality:** Adequate contrast and anatomic detail across supplied T1n, T1c, T2f, and T2w views.
- **Segmentation Mask QC:** Automated NET mask (green) and WT mask (cyan) show accurate spatial correspondence with the T2/FLAIR hyperintensity and T1 hypointensity on visual overlay inspection.
- **SynthSeg Regional QC Scores:** Brainstem (0.8740), Cerebellum (0.8730), Thalamus (0.8486), Putamen+Pallidum (0.8918), Hippocampus+Amygdala (0.8231), General White Matter (0.8100), General Grey Matter (0.6971), General CSF (0.7654). These scores indicate acceptable automated anatomical segmentation quality and do not reflect diagnostic confidence.

---

## 12. Limitations and data discrepancies
- **Demographics:** Patient age and sex were not provided in the case summary.
- **Sequences:** Susceptibility-weighted imaging (SWI/T2*) and diffusion-weighted imaging (DWI/ADC) were not provided, limiting microhemorrhage and cellular restriction assessment.
- **Diagnostic Boundaries:** Non-invasive imaging cannot definitively establish histological WHO grade or molecular alterations.

---

## 13. Review checklist
- [ ] Confirm total absence of contrast enhancement on T1c across all brainstem and exophytic components.
- [ ] Assess degree of cerebral aqueduct compression and monitor for progressive obstructive hydrocephalus.
- [ ] Evaluate basilar artery patency within the effaced prepontine cistern.
- [ ] Verify non-enhancing tumor core boundaries against high-resolution T2-FLAIR sequences.