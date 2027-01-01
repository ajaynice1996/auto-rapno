# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed

The following 10 image files were supplied and evaluated for subject `BraTSPED_00039`:

1. `BraTSPED_00039_matched_axial_comparison_v3.png`: Multi-sequence aligned axial grid across slice levels Z=12 through Z=69 (Original MRI without overlays).
2. `BraTSPED_00039_T1n_axial_collage.png`: Non-contrast axial T1-weighted collage (Axial 12–69).
3. `BraTSPED_00039_T1c_axial_collage.png`: Post-contrast axial T1-weighted collage (Axial 12–69).
4. `BraTSPED_00039_T2f_axial_collage.png`: Axial T2-FLAIR collage (Axial 12–69).
5. `BraTSPED_00039_T1c_multiplanar_3x3.png`: Orthogonal 3x3 multiplanar grid on post-contrast T1w (Axial 34, 40, 46; Coronal 80, 88, 96; Sagittal 109, 115, 121).
6. `BraTSPED_00039_combined_tumor_anatomy.png`: Quantitative summary table, multiplanar T1n images, model-derived overlays, and top 5 SynthSeg anatomical overlap regions.
7. `BraTSPED_00039_WT_T1c_axial_overlay.png`: Whole Tumor (WT) segmentation overlay on axial T1c.
8. `BraTSPED_00039_NET_T2f_axial_overlay.png`: Non-Enhancing Tumor (NET) segmentation overlay on axial T2-FLAIR.
9. `BraTSPED_00039_ED_T1c_axial_overlay.png`: Peritumoral Edema (ED) segmentation overlay on axial T1c.
10. `BraTSPED_00039_CC_T1c_axial_overlay.png`: Cystic/Necrotic Core (CC) segmentation overlay on axial T1c.

*Note on image availability:* Image 17 was not supplied in this case input.

---

## 2. Original MRI observations by sequence

### Non-contrast T1-weighted (T1n)
- **Observed on original MRI:** (`BraTSPED_00039_T1n_axial_collage.png`, `BraTSPED_00039_matched_axial_comparison_v3.png`)
  - A large expansile posterior fossa mass is centered in the brainstem (pons, midbrain, and upper medulla) extending into the vermis and left cerebellar hemisphere.
  - The bulk of the lesion demonstrates intrinsic low-to-intermediate T1 signal intensity relative to normal brain parenchyma.
  - A well-defined central hypointense core is noted in the posterior midbrain/dorsal pontine region (Axial 34–47).
  - No areas of intrinsic T1 hyperintensity suggestive of acute or subacute macroscopic blood products are identified.

### Post-contrast T1-weighted (T1c)
- **Observed on original MRI:** (`BraTSPED_00039_T1c_axial_collage.png`, `BraTSPED_00039_T1c_multiplanar_3x3.png`)
  - Comparison of T1n with T1c shows **no abnormal nodular, rim, patchy, or serpiginous contrast enhancement** within the brainstem or cerebellar components of the lesion.
  - The central cavity remains non-enhancing and markedly hypointense (Axial 40, 46; Coronal 80, 88; Sagittal 109, 115).
  - Normal physiological dural, venous sinus, and vascular mucosal enhancement is preserved.

### T2-FLAIR (T2f) & T2-weighted (T2w)
- **Observed on original MRI:** (`BraTSPED_00039_T2f_axial_collage.png`, `BraTSPED_00039_matched_axial_comparison_v3.png`)
  - The mass demonstrates diffuse, markedly hyperintense T2-FLAIR signal throughout the enlarged pons, midbrain, medulla, left cerebellar peduncle, left cerebellar hemisphere, and cerebellar vermis (Axial 22–55).
  - A distinct central fluid-like core showing central signal suppression on FLAIR with a surrounding hyperintense rim is visible in the dorsal brainstem/tegmentum region (Axial 39–49).
  - Diffuse transependymal periventricular T2-FLAIR hyperintensity is present surrounding the body and frontal horns of the dilated lateral ventricles (Axial 59–69).

---

## 3. Lesion location, morphology, and apparent extent

- **Observed on original MRI:** (`BraTSPED_00039_T1n_axial_collage.png`, `BraTSPED_00039_T1c_multiplanar_3x3.png`, `BraTSPED_00039_T2f_axial_collage.png`)
  - **Primary epicenter:** Intra-axial posterior fossa, centered at the brainstem (pons, midbrain, and upper medulla) with midline-centered location favoring the left side (offset -3.54 mm from volume midline).
  - **Anatomical extent:** The mass diffusely expands the pons, tectum/tegmentum of the midbrain, and upper medulla, with extension across the middle and superior cerebellar peduncles into the left cerebellar hemisphere and vermis, as well as minor extension into the right cerebellar hemisphere.
  - **Morphology:** Large, expansile, non-enhancing solid mass containing a focal dorsal cystic/necrotic central cavity.

---

## 4. Signal and enhancement characteristics

- **Observed on original MRI:** (`BraTSPED_00039_T1n_axial_collage.png`, `BraTSPED_00039_T1c_axial_collage.png`, `BraTSPED_00039_T2f_axial_collage.png`)
  - **T1 signal:** Predominantly T1 hypointense relative to adjacent brain parenchyma.
  - **T2/FLAIR signal:** Diffusely hyperintense.
  - **Enhancement pattern:** **Enhancement is absent.** Direct comparison between T1n and T1c confirms no measurable enhancement across the primary tumor volume (ET volume = 0.000 mL).

---

## 5. Cystic/necrotic/solid components

- **Observed on original MRI:** (`BraTSPED_00039_T2f_axial_collage.png`, `BraTSPED_00039_T1c_multiplanar_3x3.png`)
  - **Cyst or necrosis:** **Present.** A well-delineated focal non-enhancing fluid cavity is identified in the dorsal pontine/tegmental region (Axial 39–49 on T2f; Coronal 80, 88 and Sagittal 109, 115 on T1c multiplanar).
  - **Solid component:** The remainder of the expanded brainstem and cerebellar extension constitutes a non-enhancing infiltrative solid component.

---

## 6. Edema and mass effect

- **Observed on original MRI:** (`BraTSPED_00039_T2f_axial_collage.png`, `BraTSPED_00039_T1c_multiplanar_3x3.png`)
  - **Edema:** Peritumoral vasogenic edema is minimal to not clearly separable from intrinsic infiltrative tumor FLAIR signal.
  - **Mass effect:** **Present.** Marked expansile swelling of the brainstem and left cerebellar hemisphere results in near-complete effacement of the fourth ventricle, crowding of the prepontine and perimesencephalic cisterns, and anterior displacement of the basilar artery.
  - **Hydrocephalus:** **Present.** Severe effacement of the fourth ventricle causes obstructive hydrocephalus with upstream enlargement of the third ventricle and lateral ventricles (temporal horns and frontal horns), accompanied by bilateral periventricular transependymal T2-FLAIR hyperintensity (Axial 57–69).

---

## 7. Midline shift effect

- **Observed on original MRI:** (`BraTSPED_00039_T1c_multiplanar_3x3.png`, `BraTSPED_00039_T2f_axial_collage.png`)
  - **Midline shift:** **Absent supratentorially.** Midline structures of the supratentorial brain (septum pellucidum and third ventricle) remain aligned in the sagittal plane, despite posterior fossa mass effect.

---

## 8. Segmentation overlay observations

- **Suggested by segmentation overlays:** (`BraTSPED_00039_WT_T1c_axial_overlay.png`, `BraTSPED_00039_NET_T2f_axial_overlay.png`, `BraTSPED_00039_CC_T1c_axial_overlay.png`, `BraTSPED_00039_ED_T1c_axial_overlay.png`, `BraTSPED_00039_combined_tumor_anatomy.png`)
  - **WT Overlay:** Accurately delineates the expansile brainstem and left cerebellar mass (measured volume: 48.904 mL).
  - **NET Overlay:** Covers the majority of the infiltrative T2/FLAIR hyperintense non-enhancing lesion (measured volume: 48.855 mL).
  - **CC Overlay:** Isolates the focal dorsal non-enhancing cavity (measured volume: 0.046 mL).
  - **ET Overlay:** Absent / 0.000 mL, concordant with non-contrast vs post-contrast visual MRI comparison.
  - **ED Overlay:** Minimal (measured volume: 0.003 mL).

---

## 9. Anatomical visualization observations

- **Suggested by anatomical visualizations:** (`BraTSPED_00039_combined_tumor_anatomy.png`, Authoritative Location Block)
  - Top 5 SynthSeg anatomical overlap regions for Whole Tumor (WT):
    1. Left cerebellum white matter: 11.508 mL (23.53% of tumor)
    2. Brain-stem: 11.184 mL (22.87% of tumor)
    3. Left cerebellum cortex: 10.766 mL (22.01% of tumor)
    4. Right cerebellum cortex: 6.709 mL (13.72% of tumor)
    5. Right cerebellum white matter: 3.610 mL (7.38% of tumor)
  - Hemispheric overlap breakdown: Left hemisphere 23.11 mL, Right hemisphere 10.329 mL, Non-lateralized (brainstem/vermis) 15.465 mL.

---

## 10. Cross-sequence synthesis and provisional imaging pattern

- **Synthesis:**
  - Large expansile non-enhancing intra-axial brainstem mass centered in the pons, midbrain, medulla, and left cerebellum/vermis, containing a small dorsal focal necrotic/cystic cavity.
  - The mass exerts significant mass effect resulting in severe fourth ventricular effacement and obstructive hydrocephalus with transependymal edema.
  - **Hemorrhage statement:** Macroscopic blood products are **absent on T1n–T1c** comparison. (Microhemorrhage is not assessable as SWI/T2* sequences were not supplied).
  - **Provisional Imaging Pattern:** Diffuse intrinsic pontine / diffuse midline glioma pattern (radiologic impression, not histopathologic diagnosis).
  - **Differential considerations:**
    1. Diffuse intrinsic pontine glioma / diffuse midline glioma
    2. Low-grade brainstem astrocytoma (e.g., pilocytic astrocytoma)
    3. Ependymoma or glioneuronal lesion (less likely given brainstem epicenter and lack of exophytic focal enhancement)

---

## 11. Image quality, uncertainty, and limitations

- Images demonstrate acceptable diagnostic clarity on standard multiplanar and axial collages.
- Diffusion-weighted imaging (DWI), Susceptibility-weighted imaging (SWI/T2*), MRS, perfusion MRI, patient age, and clinical history are withheld.
- Histopathologic, WHO grade, and molecular classifications (e.g., H3 K27M mutation status) cannot be assigned based on neuroimaging alone.

---

## 12. Items requiring radiologist verification

1. Confirm exact anatomical boundaries between pontine intrinsic tumor vs cerebellar peduncular extension.
2. Verify subtle central dorsal fluid cavity (CC) vs focal necrosis on fine-thin-slice sequences.
3. Confirm absence of subtle patchy enhancement on full raw DICOM post-contrast T1 series.
4. Assess severity of obstructive hydrocephalus and need for CSF diversion.

---

## 13. Reference-report comparison

- No radiologist reference report was supplied for comparison.