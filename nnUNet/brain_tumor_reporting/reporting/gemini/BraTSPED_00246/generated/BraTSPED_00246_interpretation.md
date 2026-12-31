# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed
The following input images were reviewed for subject `BraTSPED_00246`:

- **Original MRI without overlays (Primary Evidence)**:
  - `BraTSPED_00246_matched_axial_comparison_v3.png`: 4-row multi-sequence axial montage displaying T1n, T1c, T2-FLAIR (T2f), and T2w sequences across matched axial levels.
  - `BraTSPED_00246_T1n_axial_collage.png`: Axial native T1-weighted (T1n) images.
  - `BraTSPED_00246_T1c_axial_collage.png`: Axial post-contrast T1-weighted (T1c) images.
  - `BraTSPED_00246_T2f_axial_collage.png`: Axial T2-FLAIR (T2f) images.
  - `BraTSPED_00246_T1c_multiplanar_3x3.png`: Multiplanar (axial, coronal, sagittal) post-contrast T1-weighted views.

- **Segmentation overlays (Model-Derived)**:
  - `BraTSPED_00246_WT_T1c_axial_overlay.png`: Whole Tumor (WT) mask overlaid on axial T1c.
  - `BraTSPED_00246_NET_T2f_axial_overlay.png`: Non-Enhancing Tumor (NET) mask overlaid on axial T2-FLAIR.
  - `BraTSPED_00246_ED_T1c_axial_overlay.png`: Peritumoral Edema (ED) mask overlaid on axial T1c.
  - `BraTSPED_00246_WT_T1c_multiplanar_3x3_overlay.png`: WT mask overlaid on multiplanar T1c.

- **Anatomical visualizations & Quantitative summary**:
  - `BraTSPED_00246_combined_tumor_anatomy.png`: Summary panel containing structured tumor volumes, triplanar T1n with WT overlays, and top SynthSeg anatomical overlap percentages.

*Note: Susceptibility-weighted imaging (SWI/T2*) and Diffusion-weighted imaging (DWI) are not supplied in this dataset.*

---

## 2. Original MRI observations by sequence

### T1n (Native T1-weighted)
- Observed on `BraTSPED_00246_T1n_axial_collage.png` and `BraTSPED_00246_matched_axial_comparison_v3.png`:
  - Demonstrates a large, expansile, predominantly hypointense to subtly heterogeneous intra-axial mass occupying the brainstem (pons) and extending into the left cerebellar peduncle and left cerebellar hemisphere.
  - No intrinsic macroscopic T1 hyperintensity (such as subacute blood products or fat) is identified within the mass.

### T1c (Post-contrast T1-weighted)
- Observed on `BraTSPED_00246_T1c_axial_collage.png` and `BraTSPED_00246_T1c_multiplanar_3x3.png`:
  - The lesion shows clear internal and peripheral contrast enhancement.
  - The enhancement pattern is heterogeneous, characterized by thick irregular peripheral ring-like enhancement surrounding a non-enhancing central core, along with internal nodular components.
  - Note: Automated model summary reports ET volume as 0.000 mL; however, contrast enhancement is unequivocally **present** on visual inspection of the original T1c images.

### T2w (T2-weighted)
- Observed on `BraTSPED_00246_matched_axial_comparison_v3.png` (bottom row):
  - The bulk of the lesion is markely T2-hyperintense with central fluid-like signal intensity corresponding to necrosis or central fluid breakdown.
  - Smooth expansion of the pontine parenchyma with compression of surrounding posterior fossa cisterns and fourth ventricle.

### T2-FLAIR (T2f)
- Observed on `BraTSPED_00246_T2f_axial_collage.png`:
  - Broad, intense hyperintensity involving the expanded pons, midbrain, and left cerebellar hemisphere.
  - Peritumoral edema appears mild and limited primarily to adjacent left cerebellar white matter tracts, as most of the hyperintense signal represents intrinsic expanding tumor tissue.

---

## 3. Lesion location, morphology, and apparent extent
- **Epicenter**: Brainstem (specifically centered in the pons) with a centroid offset of -2.11 mm from midline, indicating a predominantly midline position with dominant leftward extension.
- **Anatomical extent**:
  - The mass markedly expands the pons and pontomesencephalic/pontomedullary junction.
  - Extends laterally into the left middle cerebellar peduncle, left cerebellar white matter, and left cerebellar cortex.
  - Minor extension across midline into the right cerebellar peduncle and right cerebellar white matter.
  - Rostral extension involves the midbrain; caudal extension reaches the superior medulla.
- **Morphology**: Large, rounded, expansile, heterogeneous solid-cystic intra-axial mass causing severe mass effect on surrounding neural structures.

---

## 4. Signal and enhancement characteristics
- **T1 Signal**: Predominantly hypointense relative to adjacent normal pons and cerebellar cortex.
- **T2/FLAIR Signal**: Markedly hyperintense, with heterogeneous internal areas of fluid-like high signal intensity.
- **Enhancement Pattern**: Present. Displays a thick, irregular, heterogeneous ring-enhancing margin surrounding a non-enhancing core, with additional patchy nodular internal enhancement.

---

## 5. Cystic/necrotic/solid components
- **Cystic / Necrotic component**: **Present**. Central non-enhancing fluid-like cavity visible on T1c and T2/FLAIR images within the mass, compatible with central intratumoral necrosis or cystic degeneration (despite automated model CC volume of 0.0 mL).
- **Solid component**: **Present**. Thick peripheral rim and solid nodular internal regions that demonstrate contrast enhancement on T1c.

---

## 6. Edema and mass effect
- **Edema**: **Present**. Mild vasogenic edema in adjacent left cerebellar white matter. Intrinsic FLAIR hyperintensity overwhelmingly reflects tumor extent rather than broad vasogenic edema.
- **Mass Effect**: **Present** (marked):
  - **Local Ventricular Compression/Effacement**: Severe compression and near-total effacement of the fourth ventricle.
  - **Cisternal crowding**: Effacement of the prepontine, interpeduncular, and ambient cisterns, with distortion of the basilar trunk anteriorly.
  - **CSF-Pathway Obstruction & Hydrocephalus**: **Hydrocephalus is present**. Fourth ventricle compression leads to upstream aqueductal obstruction, resulting in mild-to-moderate dilatation of the third and lateral ventricles, including temporal horn visibility.
  - **Transependymal Signal**: Noted as minimal or absent on the supplied upper supratentorial FLAIR levels.

---

## 7. Midline shift effect
- **Supratentorial Midline Shift**: **Absent**. The septum pellucidum and third ventricle remain centrally located without lateral displacement across the supratentorial midline.
- **Infratentorial Displacement**: Marked distortion of brainstem architecture and leftward posterior fossa mass displacement.

---

## 8. Segmentation overlay observations
- **Model-Derived Segmentation (`BraTSPED_00246_WT_T1c_axial_overlay.png`, `BraTSPED_00246_NET_T2f_axial_overlay.png`, `BraTSPED_00246_ED_T1c_axial_overlay.png`)**:
  - **WT (Whole Tumor)**: 43.185 mL (covers pontine mass and left cerebellar extension).
  - **NET (Non-Enhancing Tumor)**: 42.044 mL (captures the vast majority of the hyperintense pontine mass).
  - **ED (Edema)**: 1.141 mL (confined to small posterior/left cerebellar white matter margins).
  - **ET (Enhancing Tumor)**: 0.000 mL (automated label failure).
  - **CC (Cystic Component)**: 0.000 mL (automated label failure).
- **Segmentation Mismatch**:
  - The model incorrectly assigned 0.000 mL to ET despite distinct peripheral thick rim and nodular enhancement visible on `BraTSPED_00246_T1c_axial_collage.png` and `BraTSPED_00246_WT_T1c_multiplanar_3x3_overlay.png`.

---

## 9. Anatomical visualization observations
- Based on `BraTSPED_00246_combined_tumor_anatomy.png`:
  - **Brainstem**: 12.480 mL (28.90% of tumor; 68.79% of brainstem region occupied).
  - **CSF**: 8.766 mL (20.30% of tumor; effacement of fourth ventricle and cisterns).
  - **Left Cerebellum White Matter**: 6.666 mL (15.44% of tumor; 54.06% of region occupied).
  - **Left Cerebellum Cortex**: 6.406 mL (14.83% of tumor).
  - **Right Cerebellum White Matter**: 3.613 mL (8.37% of tumor).

---

## 10. Cross-sequence synthesis and provisional imaging pattern
- **Synthesis**: A large, expansile brainstem (pontine) centered intra-axial lesion extending into the left middle cerebellar peduncle and left cerebellar hemisphere. The mass shows central necrosis/cavitation, peripheral rim and internal nodular enhancement, severe fourth ventricle compression, and resulting obstructive hydrocephalus.
- **Provisional Imaging Pattern**:
  - Primary site: Brainstem (pons) / infratentorial intra-axial.
  - Imaging phenotype: Expansile heterogeneous mass with central necrosis and irregular rim/nodular enhancement.
  - Differential considerations (radiologic impression, not histopathologic diagnosis):
    1. High-grade brainstem neuroepithelial tumor / diffuse midline glioma pattern (with central breakdown and exophytic cerebellar extension).
    2. Posterior fossa embryonal tumor / high-grade neuroepithelial tumor.
    3. Focal exophytic brainstem low-grade glioma (e.g., pilocytic astrocytoma variant with cystic breakdown, though aggressive necrosis/edema makes a higher-grade pattern suspect).

---

## 11. Image quality, uncertainty, and limitations
- **Image Quality**: Multi-sequence axial and multiplanar reconstructions are adequate for structural evaluation.
- **Sequence Limitations**: Missing SWI/T2* sequence limits evaluation of microhemorrhages or subtle calcification.
- **Hemorrhage Assessment**: Macroscopic blood products are **absent on T1n-T1c** (no pre-contrast intrinsic T1 hyperintensity). Microhemorrhage is not assessable without SWI/T2*.

---

## 12. Items requiring radiologist verification
1. **Contrast Enhancement Correction**: Re-evaluate T1c sequence to override automated segmentation error (ET reported as 0.0 mL despite visible enhancing rim/nodules).
2. **Obstructive Hydrocephalus**: Confirm temporal horn dilatation and necessity of CSF diversion.
3. **Tumor Epicenter**: Confirm whether origin is primarily intrinsic pontine with exophytic left cerebellar extension versus primary left middle cerebellar peduncle origin.

---

## Summary of Mandatory Feature Statements
- **Enhancement**: Present (heterogeneous peripheral rim and internal nodular enhancement visually present; automated model ET 0.0 mL is inaccurate).
- **Cyst or Necrosis**: Present (central non-enhancing necrotic cavity visual on T1c/T2; automated model CC 0.0 mL is inaccurate).
- **Edema**: Present (mild vasogenic edema in adjacent left cerebellar white matter).
- **Mass Effect**: Present (marked expansion of pons, fourth ventricle effacement, cisternal crowding).
- **Hydrocephalus**: Present (obstructive supratentorial ventriculomegaly secondary to fourth ventricle compression).
- **Hemorrhage**: Macroscopic blood products absent on T1n–T1c; microhemorrhage not assessable due to missing SWI/T2*.
- **Midline Shift**: Absent (supratentorial septum pellucidum midline shift is absent).