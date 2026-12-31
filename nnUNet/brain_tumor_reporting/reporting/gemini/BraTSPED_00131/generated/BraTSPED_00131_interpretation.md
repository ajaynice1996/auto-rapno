# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed

The following 10 input images for subject **BraTSPED_00131** were reviewed:

1. `BraTSPED_00131_matched_axial_comparison_v3.png`: Matched 4-sequence axial collage (T1n, T1c, T2f, T2w) without overlays. Primary evidence for multi-sequence signal comparison across matched slices.
2. `BraTSPED_00131_T1n_axial_collage.png`: Original non-contrast T1-weighted axial collage. Primary evidence for native T1 signal, baseline tissue architecture, and intrinsic blood products.
3. `BraTSPED_00131_T1c_axial_collage.png`: Original post-contrast T1-weighted axial collage. Primary evidence for contrast enhancement and ring-enhancing components.
4. `BraTSPED_00131_T2f_axial_collage.png`: Original T2-FLAIR axial collage. Primary evidence for hyperintense non-enhancing lesion, cortical sparing, and peritumoral vasogenic edema.
5. `BraTSPED_00131_T1c_multiplanar_3x3.png`: Multiplanar (axial, coronal, sagittal) post-contrast T1-weighted original MRI. Primary evidence for 3D multiplanar extent, spatial orientation, and midline relationship.
6. `BraTSPED_00131_combined_tumor_anatomy.png`: Model-derived summary figure containing T1n views, segmentation overlays (ET, NET, CC, ED), quantitative volume summary table, and top 5 SynthSeg anatomical overlap table.
7. `BraTSPED_00131_WT_T1c_axial_overlay.png`: Automated whole tumor (WT) segmentation mask overlaid on axial T1c images.
8. `BraTSPED_00131_ET_T1c_axial_overlay.png`: Automated enhancing tumor (ET) segmentation mask overlaid on axial T1c images.
9. `BraTSPED_00131_NET_T2f_axial_overlay.png`: Automated non-enhancing tumor (NET) segmentation mask overlaid on axial T2f images.
10. `BraTSPED_00131_ED_T1c_axial_overlay.png`: Automated edema (ED) segmentation mask overlaid on axial T1c images.

No reference report or prior study was supplied.

---

## 2. Original MRI observations by sequence

### T1-weighted native (T1n)
- **Observations:** On `BraTSPED_00131_T1n_axial_collage.png` and `BraTSPED_00131_matched_axial_comparison_v3.png` (row 1), the right parietal white matter demonstrates a region of decreased signal intensity (hypointensity) compared to normal contralateral white matter. Within this hypointense zone, a small rounded focus with a subtle hypointense central center is discernible.
- **Hemorrhage evaluation:** No focal hyperintense T1 signal is visible on T1n within or around the lesion.

### T1-weighted post-contrast (T1c)
- **Observations:** On `BraTSPED_00131_T1c_axial_collage.png` and `BraTSPED_00131_T1c_multiplanar_3x3.png`, a discrete, well-circumscribed thick ring-enhancing / rim-enhancing nodular focus is visible in the right parietal white matter. It features a moderately thick peripheral ring of enhancement surrounding a central non-enhancing core. The surrounding white matter abnormality seen on FLAIR does not enhance.

### T2-weighted (T2w)
- **Observations:** On `BraTSPED_00131_matched_axial_comparison_v3.png` (row 4), there is a prominent region of hyperintensity centered in the right parietal deep white matter, expanding the white matter architecture while preserving the overlying cortex.

### T2-FLAIR (T2f)
- **Observations:** On `BraTSPED_00131_T2f_axial_collage.png` and `BraTSPED_00131_matched_axial_comparison_v3.png` (row 3), extensive T2-FLAIR hyperintensity is visible throughout the right parietal cerebral white matter, extending into the superior parietal white matter and precuneus regions. The hyperintensity involves both the non-enhancing tumor mass and surrounding finger-like vasogenic edema in the white matter, with relative sparing of the adjacent cerebral cortex.

---

## 3. Lesion location, morphology, and apparent extent

- **Epicenter and laterality:** Centered predominantly in the **right cerebral hemisphere** within the **right parietal white matter**, confirmed by the burned-in `R` (patient right) and `L` (patient left) orientation markers across axial and coronal images (`BraTSPED_00131_T1c_multiplanar_3x3.png`, `BraTSPED_00131_T1c_axial_collage.png`).
- **Anatomical extent:** The lesion is located within the right parietal deep and subcortical white matter, extending towards the superior parietal region and precuneus white matter. The enhancing core is subcortical/deep parietal white matter.
- **Morphology:** The lesion consists of a compact nodular ring-enhancing component embedded within a broader expansile T2/FLAIR hyperintense white matter abnormality.

---

## 4. Signal and enhancement characteristics

- **Enhancement:** **Present.** Visualized on `BraTSPED_00131_T1c_axial_collage.png` and `BraTSPED_00131_T1c_multiplanar_3x3.png` as a focal, well-defined thick peripheral ring/rim enhancement in the right parietal white matter around a non-enhancing center.
- **Signal intensity:**
  - T1n: Hypointense relative to adjacent normal white matter.
  - T1c: Rim hyperintense (enhancement) with a central non-enhancing hypointense core.
  - T2w / T2-FLAIR: Hyperintense.

---

## 5. Cystic/necrotic/solid components

- **Cyst or necrosis:** **Present.** Visualized on `BraTSPED_00131_T1c_axial_collage.png` and `BraTSPED_00131_T1c_multiplanar_3x3.png` as a central non-enhancing necrotic/cystic cavity contained within the thick rim-enhancing parietal nodule.
- **Solid component:** The enhancing thick rim and adjacent infiltrative/expansile T2/FLAIR hyperintense tissue represent the solid tumor component.

---

## 6. Edema and mass effect

- **Edema:** **Present.** Moderate finger-like T2/FLAIR hyperintensity extending into the surrounding right parietal and subcortical white matter (`BraTSPED_00131_T2f_axial_collage.png`).
- **Mass effect:** **Present.** Localized effacement of adjacent parietal cortical sulci and mild regional effacement/compression of the posterior atrium of the right lateral ventricle (`BraTSPED_00131_T2f_axial_collage.png`).
- **Ventricular system status:**
  - *Local ventricular compression or effacement:* Present (mild compression of the right lateral ventricle atrium).
  - *Third-ventricle, aqueduct, or fourth-ventricle obstruction:* Absent.
  - *Temporal-horn or lateral-ventricle dilatation:* Absent.
  - *Transependymal T2/FLAIR signal:* Absent.
- **Hydrocephalus:** **Absent.** The lateral ventricles, third ventricle, and fourth ventricle are non-dilated without evidence of upstream CSF flow obstruction (`BraTSPED_00131_T1c_multiplanar_3x3.png`).

---

## 7. Midline shift effect

- **Midline shift:** **Absent.** The septum pellucidum and third ventricle remain strictly on the midline without lateral displacement on multiplanar views (`BraTSPED_00131_T1c_multiplanar_3x3.png`).

---

## 8. Hemorrhage status

- **Hemorrhage:** **Macroscopic blood products absent on T1n–T1c comparison.** No intrinsic pre-contrast T1 hyperintensity is present within the lesion on `BraTSPED_00131_T1n_axial_collage.png`. Microhemorrhage is not assessable due to the absence of susceptibility-weighted (SWI/T2*) sequences.

---

## 9. Segmentation overlay observations

*Model-derived observations (provided for context, requiring confirmation against original MRI):*

- **Whole Tumor (WT):** Overlay `BraTSPED_00131_WT_T1c_axial_overlay.png` delineates a volume encompassing both the enhancing nodule and the surrounding T2/FLAIR hyperintense signal in the right parietal lobe. Structured summary measurement: **74.515 mL**.
- **Enhancing Tumor (ET):** Overlay `BraTSPED_00131_ET_T1c_axial_overlay.png` correctly captures the ring-enhancing rim in the right parietal subcortical white matter. Structured summary measurement: **4.412 mL**.
- **Non-Enhancing Tumor (NET):** Overlay `BraTSPED_00131_NET_T2f_axial_overlay.png` covers the central non-enhancing core and the main bulk of T2/FLAIR signal abnormality. Structured summary measurement: **62.824 mL**.
- **Peritumoral Edema (ED):** Overlay `BraTSPED_00131_ED_T1c_axial_overlay.png` captures the peripheral white matter hyperintensity. Structured summary measurement: **7.279 mL**.
- **Cavity/Cyst (CC):** Structured summary volume: **0.000 mL**. (Note: While CC is classified as 0 mL in the pipeline tables, original MRI demonstrates a distinct central non-enhancing core within the ring-enhancing nodule).

---

## 10. Anatomical visualization observations

*Atlas spatial correspondence context (from `BraTSPED_00131_combined_tumor_anatomy.png` and structured JSON location block):*

- Dominant lateralized volume: **Right hemisphere** (71.088 mL).
- Centroid offset: **24.96 mm right** of midline (`side: right`).
- Top anatomical atlas overlap regions (WT):
  1. **Right cerebral white matter:** 48.663 mL (65.31% of tumor volume)
  2. **ctx-rh-superiorparietal:** 10.745 mL (14.42% of tumor volume)
  3. **CSF:** 3.409 mL (4.57% of tumor volume)
  4. **ctx-rh-inferiorparietal:** 3.332 mL (4.47% of tumor volume)
  5. **ctx-rh-precuneus:** 2.959 mL (3.97% of tumor volume)

*Spatial overlap indicates atlas anatomical location only and does not establish tissue invasion.*

---

## 11. Cross-sequence synthesis and provisional imaging pattern

- **Summary of features:**
  - Primary location: Right parietal subcortical and deep white matter.
  - Enhancement: Present (thick rim/ring-enhancing nodule).
  - Cyst or necrosis: Present (central non-enhancing core).
  - Edema: Present (finger-like peritumoral T2/FLAIR white matter hyperintensity).
  - Mass effect: Present (mild local sulcal effacement and mild right lateral ventricular atrial compression).
  - Hydrocephalus: Absent.
  - Hemorrhage: Absent on T1n-T1c (macroscopic); microhemorrhage not assessable.
  - Midline shift: Absent.

- **Provisional imaging pattern (radiologic impression, not histopathologic diagnosis):**
  - **Pattern:** Solitary subcortical/deep hemispheric ring-enhancing mass with central necrosis/non-enhancing core and surrounding peritumoral white matter edema.
  - **Differential considerations:**
    - High-grade neuroepithelial tumor / high-grade hemispheric glioma pattern.
    - Infectious / inflammatory etiology (e.g., cerebral abscess) if clinically appropriate (DWI/ADC maps not supplied to evaluate central diffusion restriction).
    - Circumscribed high-grade or atypical glial neoplasm.

---

## 12. Image quality, uncertainty, and limitations

- **Quality:** Image quality across T1n, T1c, T2w, and T2f is adequate with clear contrast differentiation and anatomical detail.
- **Limitations:**
  - Absence of Diffusion-Weighted Imaging (DWI/ADC) prevents assessment of central diffusion restriction (critical for differentiating necrotic neoplasm from cerebral abscess).
  - Absence of susceptibility-weighted imaging (SWI/T2*) prevents evaluation of microhemorrhage or calcification.
  - Image interpretation is a research draft based solely on supplied MRI panels and automated segmentations; clinical and histopathologic correlation is required.

---

## 13. Items requiring radiologist verification

1. Confirm the exact boundary between non-enhancing tumor core and vasogenic edema in the right parietal white matter on T2/FLAIR.
2. Verify that the central non-enhancing area within the ring-enhancing nodule represents central necrosis versus microcystic changes.
3. Confirm absence of subtle leptomeningeal or subependymal enhancement along the adjacent sulci or right lateral ventricular margin.