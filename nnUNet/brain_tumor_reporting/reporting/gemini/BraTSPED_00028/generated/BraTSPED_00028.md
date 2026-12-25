# Brain MRI Report — Research Draft
**Subject/Case ID:** BraTSPED_00028  
**Status:** Automated research draft; requires qualified radiologist review.

---

## 1. Examination and available data
- Non-contrast T1-weighted (T1n)
- Post-contrast T1-weighted (T1c)
- T2-weighted (T2w)
- T2-FLAIR (T2f)

---

## 2. Findings
- **Location and Laterality:** A large intra-axial mass centered in the deep left cerebral white matter is identified, showing extension into the left middle temporal gyrus, superior temporal gyrus, insula, and deep subcortical region toward the left thalamus. Burned-in image markers and volume coordinates confirm predominant left-sided laterality (midline offset -33.4 mm).
- **Morphology and Margins:** The lesion exhibits a solid-necrotic / solid-cystic architecture with irregularly marginated, thick peripheral walls surrounding a central cavity.
- **Signal Characteristics:** On non-contrast T1-weighted images (T1n), the mass is predominantly hypointense relative to surrounding parenchyma without intrinsic macro-hemorrhagic T1 hyperintensity. On T2-weighted and T2-FLAIR sequences, the central cavity shows moderate-to-high hyperintensity, while the peripheral wall demonstrates mixed lower signal intensity.
- **Enhancement Pattern:** Direct comparison between native T1n and post-contrast T1c images demonstrates strong, heterogeneous, thick rim-like and nodular peripheral contrast enhancement surrounding the central non-enhancing core.
- **Solid / Cystic / Necrotic Features:** Prominent central fluid-equivalent/necrotic cavity (non-enhancing on T1c, T2/FLAIR hyperintense) surrounded by a thick, nodular solid enhancing rim.
- **Surrounding Edema / T2-FLAIR Abnormality:** Extensive, confluent peritumoral T2-FLAIR hyperintensity spreads widely throughout the left temporal lobe, insula, parieto-occipital white matter, and deep thalamocapsular region.
- **Mass Effect and Ventricular Effects:** Significant local mass effect results in effacement and compression of the left lateral ventricle temporal horn and atrium, mild compression of the posterior body of the left lateral ventricle, and medial displacement of the left thalamus.
- **Midline Shift:** Mild rightward midline shift is present at the level of the septum pellucidum and third ventricle.

---

## 3. Impression
1. Large, heterogeneously enhancing solid-necrotic deep left cerebral intra-axial mass centered in the left cerebral white matter with left temporal, insular, and thalamic extension.
2. Prominent thick rim-like enhancement, central non-enhancing necrotic cavity, extensive surrounding vasogenic edema/T2-FLAIR hyperintensity, compression of the left lateral ventricle, and mild rightward midline shift.
3. The imaging spectrum is highly suspicious for a pediatric high-grade intra-axial neoplasm (such as a pediatric-type diffuse high-grade glioma). Non-neoplastic differential possibilities (such as a cerebral abscess) or atypical embryonal tumors are secondary theoretical considerations.

---

## 4. Type
Pediatric-type deep cerebral intra-axial high-grade glioma spectrum / solid-necrotic neoplasm (radiologic impression, not histopathologic diagnosis).

---

## 5. Characterization
- **Location:** Deep subcortical / cerebral white matter (left-sided dominant, extending to temporal lobe, insula, and thalamus).
- **Circumscription:** Irregularly marginated enhancing wall with ill-defined peritumoral edema boundaries.
- **Appearance:** Solid-necrotic / solid-cystic multi-component intra-axial lesion.
- **Signal:** Non-contrast T1 hypointense central cavity; no intrinsic T1 hyperintensity suggestive of acute blood products; T2/FLAIR hyperintense central core.
- **Enhancement:** Thick, heterogeneous rim-like and nodular peripheral enhancement.
- **Edema and Mass Effect:** Extensive peritumoral vasogenic edema; effacement of left lateral ventricle atrium/temporal horn; mild rightward midline shift.

---

## 6. Grade
Necrosis, marked peritumoral edema, and aggressive/infiltrative margins are all visible on the supplied MRI.

The radiological impression is suggestive of higher-grade tumor characteristics (provisional imaging-based estimate). This does not establish the definitive WHO CNS grade, which requires histopathological and molecular confirmation.

---

## 7. Tumor segmentation and quantitative measurements

| Component | Volume (mL) | Voxel Count / Volume (mm³) |
| :--- | :--- | :--- |
| **Enhancing Tumor (ET, Label 1)** | 9.987 | 9,987 |
| **Non-Enhancing Tumor (NET, Label 2)** | 7.194 | 7,194 |
| **Cavitary Core (CC, Label 3)** | 16.598 | 16,598 |
| **Peritumoral Edema (ED, Label 4)** | 68.734 | 68,734 |
| **Tumor Core (TC, Labels 1+2+3)** | 33.779 | 33,779 |
| **Whole Tumor (WT, Labels 1+2+3+4)** | 102.513 | 102,513 |

*Note: Quantities are derived from automated model segmentation. TC and WT are composite totals and must not be added to component volumes.*

---

## 8. Anatomical distribution / spatial overlap
Top automated atlas overlaps for the Whole Tumor (WT) volume (102.513 mL):
- **Left cerebral white matter:** 58.936 mL overlap (57.49% of WT; 24.98% of region occupied)
- **Left middle temporal gyrus (`ctx-lh-middletemporal`):** 7.909 mL overlap (7.72% of WT; 32.56% of region occupied)
- **Left superior temporal gyrus (`ctx-lh-superiortemporal`):** 7.121 mL overlap (6.95% of WT; 50.39% of region occupied)
- **Left thalamus:** 4.454 mL overlap (4.34% of WT; 49.71% of region occupied)
- **Left insula (`ctx-lh-insula`):** 4.085 mL overlap (3.98% of WT; 51.85% of region occupied)

Top automated atlas overlaps for the Tumor Core (TC) volume (33.779 mL):
- **Left cerebral white matter:** 16.865 mL overlap (49.93% of TC; 7.15% of region occupied)
- **Left insula (`ctx-lh-insula`):** 2.873 mL overlap (8.51% of TC; 36.46% of region occupied)
- **Left superior temporal gyrus (`ctx-lh-superiortemporal`):** 2.512 mL overlap (7.44% of TC; 17.77% of region occupied)
- **Left thalamus:** 2.190 mL overlap (6.48% of TC; 24.44% of region occupied)
- **Left putamen:** 2.150 mL overlap (6.36% of TC; 43.75% of region occupied)

*Note: Spatial overlap describes geometric coincidence on normalized grids and does not establish histological tissue invasion or destruction.*

---

## 9. Image, segmentation, and anatomical QC
- **Image Quality:** Structural sequences (T1n, T1c, T2w, T2f) are clear and diagnostic without significant motion artifact.
- **SynthSeg Regional QC Scores:** General white matter: 0.7821; General grey matter: 0.6379; General CSF: 0.7828; Cerebellum: 0.8661; Brainstem: 0.8443; Thalamus: 0.8222; Putamen+Pallidum: 0.7946; Hippocampus+Amygdala: 0.7587.
- *Note:* QC scores reflect automated segmentation algorithm consistency and do not indicate diagnostic certainty or clinical tumor probability.

---

## 10. Limitations and data discrepancies
- **Demographics:** Patient age, sex, and clinical history were not supplied.
- **Sequence Availability:** Diffusion-weighted imaging (DWI / ADC maps), magnetic resonance perfusion (MRP), and MR spectroscopy (MRS) were not provided, limiting evaluation of microstructural restriction within the central cavity and peritumoral tissue.
- **Tissue Differentiation:** Conventional structural MRI alone cannot definitively differentiate pure vasogenic edema from non-enhancing infiltrative tumor within the extensive peritumoral FLAIR hyperintensity.

---

## 11. Summary
A large, rim-enhancing solid-necrotic intra-axial mass centered in the deep left cerebral white matter with left temporal, insular, and thalamic involvement. The mass is associated with extensive surrounding peritumoral T2-FLAIR hyperintensity, effacement of the left lateral ventricle, and mild rightward midline shift, representing an imaging pattern concerning for a pediatric high-grade glioma.

---

## 12. Review checklist
- [ ] Confirm measurement of rightward midline shift in millimeters at the septum pellucidum.
- [ ] Evaluate deep left gray matter structures (thalamus, putamen, internal capsule) for direct tumor involvement versus compression.
- [ ] Verify automated ET and ED segmentation boundaries on multiplanar T1c and T2-FLAIR displays.
- [ ] Correlate with clinical presentation and DWI/ADC imaging (if performed) to rule out non-neoplastic infectious etiology (abscess).

---

## 13. Any other
- **Differential Diagnoses:** Pediatric-type diffuse high-grade glioma; less likely atypical embryonal tumor or non-neoplastic infectious/inflammatory cavity (e.g., abscess), subject to clinical correlation.
- **Reference-Report Comparison:** Not assessable (no radiologist-authored reference report was supplied).
- **Pathology / Molecular Correlation:** Definitive characterization requires formal histopathological examination and integrated molecular diagnostic testing (e.g., histone and IDH mutation status).
