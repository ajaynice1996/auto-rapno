# 02 — Brain MRI Image Interpretation (Stage 1)

**Subject ID:** BraTSPED_00167 
**Analysis Type:** Image-Grounded Research Interpretation (Stage 1 Draft)

---

### 1. Image Inventory and Evidence Reviewed

The following 10 image files were supplied and evaluated:

1. **`BraTSPED_00167_matched_axial_comparison_v3.png`** 
   *Type:* Original MRI (unsegmented matched axial grid comparing T1n, T1c, T2-FLAIR [T2f], and T2-weighted [T2w] across matching axial levels Z=60 through Z=139). Primary co-registered comparative evidence.
2. **`BraTSPED_00167_T1n_axial_collage.png`** 
   *Type:* Original MRI without overlay. Native non-contrast T1-weighted axial series. Primary evidence for baseline signal intensity, anatomy, and intrinsic tissue characteristics.
3. **`BraTSPED_00167_T1c_axial_collage.png`** 
   *Type:* Original MRI without overlay. Post-contrast T1-weighted axial series. Primary evidence for contrast enhancement and wall morphology.
4. **`BraTSPED_00167_T2f_axial_collage.png`** 
   *Type:* Original MRI without overlay. T2-FLAIR axial series. Primary evidence for fluid suppression, cystic fluid attenuation, and surrounding hyperintensity/edema.
5. **`BraTSPED_00167_T1c_multiplanar_3x3.png`** 
   *Type:* Original MRI without overlay. Post-contrast T1-weighted 3x3 multiplanar grid (axial, coronal, sagittal). Provides 3D morphological context and spatial relationships.
6. **`BraTSPED_00167_combined_tumor_anatomy.png`** 
   *Type:* Quantitative and anatomical summary visualization. Contains multiplanar T1n images, model-predicted segmentation overlays, a quantitative component volume table, and top SynthSeg anatomical overlap metrics.
7. **`BraTSPED_00167_WT_T1c_axial_overlay.png`** 
   *Type:* Model-predicted whole tumor (WT) segmentation overlay (cyan) on axial post-contrast T1-weighted images.
8. **`BraTSPED_00167_ET_T1c_axial_overlay.png`** 
   *Type:* Model-predicted enhancing tumor (ET) segmentation overlay (red contour) on axial post-contrast T1-weighted images.
9. **`BraTSPED_00167_NET_T2f_axial_overlay.png`** 
   *Type:* Model-predicted non-enhancing tumor (NET) segmentation overlay (green) on axial T2-FLAIR images.
10. **`BraTSPED_00167_ED_T1c_axial_overlay.png`** 
    *Type:* Model-predicted edema (ED) segmentation overlay (yellow) on axial post-contrast T1-weighted images.

*Note on input completeness:* No images were referenced that were absent. Image 17 or other non-listed indices were not supplied.

---

### 2. Original MRI Observations by Sequence

* **T1-weighted Native Non-Contrast (T1n)** 
  *Observed on `BraTSPED_00167_T1n_axial_collage.png` and `BraTSPED_00167_matched_axial_comparison_v3.png`:* 
  A large, sharply demarcated hypointense non-enhancing central cavity is present in the right cerebral hemisphere, predominantly involving the right parietal and parieto-occipital white matter. The central core shows near-uniform low signal intensity comparable to or slightly hyperintense relative to CSF, consistent with a fluid-filled cavity. No intrinsic foci of T1 hyperintensity are identified within or along the walls of the mass.

* **T1-weighted Post-Contrast (T1c)** 
  *Observed on `BraTSPED_00167_T1c_axial_collage.png` and `BraTSPED_00167_T1c_multiplanar_3x3.png`:* 
  Comparing T1n directly with T1c reveals a prominent peripheral ring-enhancing rim surrounding the central hypointense cavity. The enhancing wall is continuous, moderately thin to locally thickened, with slight outer irregularity and internal nodularity along the medial and posterior margins. No solid enhancing internal mural nodule distinct from the ring-enhancing wall is identified.

* **T2-weighted (T2w)** 
  *Observed on row 4 of `BraTSPED_00167_matched_axial_comparison_v3.png`:* 
  The large central cavity exhibits bright, CSF-like T2 hyperintensity. The surrounding brain parenchyma shows a zone of hyperintensity extending superiorly and anteriorly along the right parietal white matter tracts.

* **T2-FLAIR (T2f)** 
  *Observed on `BraTSPED_00167_T2f_axial_collage.png` and `BraTSPED_00167_matched_axial_comparison_v3.png`:* 
  The central cavity shows suppressed T2-FLAIR hypointensity with some mild internal heterogeneity, confirming its fluid/cystic character. A high-signal rim outlines the cavity wall, and a surrounding regional zone of finger-like T2-FLAIR hyperintensity extends into the adjacent right parietal and parieto-occipital white matter, consistent with peritumoral vasogenic edema.

---

### 3. Lesion Location, Morphology, and Apparent Extent

* **Primary Location and Centroid:** Centered in the right cerebral hemisphere, predominantly within the right parietal cerebral white matter, extending into the parieto-occipital region (cuneus, precuneus, and superior parietal lobule context).
* **Laterality:** Right-sided epicenter, confirmed by burned-in 'R' and 'L' markers on axial and coronal projections (`BraTSPED_00167_T1c_axial_collage.png`, `BraTSPED_00167_T1c_multiplanar_3x3.png`). Structured coordinate data confirms a positive offset from midline to the right side (centroid offset +16.44 mm right).
* **Morphology & Boundaries:** Large, rounded to lobular dominant fluid-filled cavity with well-defined outer contrast-enhancing margins. The mass abuts the medial parieto-occipital cortex and precuneus without macroscopically crossing the falx cerebri or extending across the midline.

---

### 4. Signal and Enhancement Characteristics

* **Baseline Signal:** T1 hypointense, T2 markedly hyperintense, FLAIR hypointense (fluid suppressed).
* **Enhancement Pattern:** Peripheral rim/ring enhancement (heterogeneous, with thin and thicker nodular segments along the inner and medial capsule).
* **Enhancement Presence:** Contrast enhancement is **present**.

---

### 5. Cystic/Necrotic/Solid Components

* **Cystic / Necrotic Core:** **Present**. The lesion is dominated by a large fluid-filled cavity exhibiting T1 hypointensity, T2 hyperintensity, and FLAIR suppression, surrounded by an enhancing rim. This appearance represents a large cystic cavity or central necrotic core.
* **Solid Component:** **Present** as the contrast-enhancing outer capsule/rim. No separate discrete macroscopic intra-cystic mural nodule is identified.

---

### 6. Edema and Mass Effect

* **Peritumoral Edema:** **Present**. Finger-like T2-FLAIR hyperintensity is clearly visible extending into the right parietal white matter superior and anterior to the primary mass (`BraTSPED_00167_T2f_axial_collage.png`).
* **Mass Effect:** **Present**. Local compression and mild effacement of the atrium and posterior body of the right lateral ventricle, as well as narrowing of adjacent right parietal cortical sulci (`BraTSPED_00167_T1c_multiplanar_3x3.png`).
* **Ventricular & CSF Pathway Statements:**
  * *Local ventricular compression/effacement:* Present (right lateral ventricle posterior body/atrium compressed).
  * *Third-ventricle, aqueduct, or fourth-ventricle obstruction:* Absent.
  * *Temporal-horn or lateral-ventricle dilatation:* Absent.
  * *Transependymal T2/FLAIR signal:* Absent.
* **Hydrocephalus:** **Absent**. There is no temporal horn enlargement, no supratentorial ventriculomegaly, and no obstruction of third/fourth ventricular outflow. Localized ventricular effacement represents mass effect, not hydrocephalus.

---

### 7. Midline Shift Effect

* **Midline Shift:** **Absent** to minimal localized falcine displacement. The septum pellucidum and third ventricle are maintained on the midline without significant lateral displacement (`BraTSPED_00167_T1c_multiplanar_3x3.png`).

---

### 8. Segmentation Overlay Observations

*(Model-derived computational labels; not direct histopathologic boundaries)*

* **ET (Enhancing Tumor overlay, red):** `BraTSPED_00167_ET_T1c_axial_overlay.png` contours the circumferential rim-enhancing capsule of the mass on T1c. Volume from structured summary: **19.013 mL**.
* **NET (Non-Enhancing Tumor overlay, green):** `BraTSPED_00167_NET_T2f_axial_overlay.png` labels regions along the immediate fluid-solid wall interface on FLAIR. Volume from structured summary: **14.361 mL**.
* **CC (Cystic Component overlay, blue):** `BraTSPED_00167_combined_tumor_anatomy.png` isolates the central fluid-filled cavity. Volume from structured summary: **45.870 mL**.
* **ED (Edema overlay, yellow):** `BraTSPED_00167_ED_T1c_axial_overlay.png` highlights the regional T2-FLAIR hyperintense white matter signal superiorly and anteriorly. Volume from structured summary: **29.230 mL**.
* **Composite Measures (from structured case summary):**
  * **TC (Tumor Core = ET + NET + CC):** **79.244 mL**
  * **WT (Whole Tumor = ET + NET + CC + ED):** **108.474 mL**

---

### 9. Anatomical Visualization Observations

*(Spatial correspondence based on atlas alignment; does not establish tissue invasion)*

* **Atlas Overlap Metrics (`BraTSPED_00167_combined_tumor_anatomy.png`):**
  * *Right cerebral white matter:* 49.062 mL overlap (45.23% of tumor volume).
  * *ctx-rh-cuneus:* 6.011 mL overlap (5.54% of tumor volume).
  * *CSF:* 6.000 mL overlap (5.53% of tumor volume).
  * *ctx-rh-superiorparietal:* 5.347 mL overlap (4.93% of tumor volume).
  * *ctx-rh-precuneus:* 4.508 mL overlap (4.16% of tumor volume).
* Spatial distribution confirms dominant right parietal/parieto-occipital centrum semiovale and deep white matter location with secondary cortical/subcortical proximity.

---

### 10. Cross-Sequence Synthesis and Provisional Imaging Pattern

* **Summary of Required Findings:**
  * **Enhancement:** Present (ring/peripheral enhancement).
  * **Cyst or Necrosis:** Present (large central fluid-like cavity).
  * **Edema:** Present (regional parietal vasogenic edema).
  * **Mass Effect:** Present (compression of right lateral ventricle atrium and adjacent sulci).
  * **Hydrocephalus:** Absent.
  * **Hemorrhage:** Macroscopic blood products absent on T1n–T1c. Microhemorrhage not assessable (missing SWI/T2*).
  * **Midline Shift:** Absent.

* **Provisional Imaging Pattern:** 
  Large cystic/necrotic parieto-occipital intra-axial mass with continuous peripheral ring enhancement and peritumoral edema. 
  *Radiologic impression, not histopathologic diagnosis.* 
  *Differential considerations for a rim-enhancing cystic/necrotic hemispheric mass include:*
  1. High-grade neuroepithelial lesion / high-grade hemispheric glioma pattern.
  2. Cystic low-grade neuroepithelial lesion (e.g., cystic pilocytic astrocytoma variant or pleomorphic xanthoastrocytoma pattern, though usually associated with a prominent mural nodule).
  3. Non-neoplastic infectious/inflammatory differential (e.g., cerebral abscess), requiring clinical correlation.

---

### 11. Image Quality, Uncertainty, and Limitations

* **Image Quality:** Multiplanar T1c, axial T1n, T1c, and T2-FLAIR collages show crisp brain-tissue contrast and clear structural definition.
* **Limitations:**
  * Gradient echo / Susceptibility-Weighted Imaging (SWI/T2*) sequences were not supplied; therefore, small punctate microhemorrhages or calcifications cannot be fully excluded.
  * Diffusion-Weighted Imaging (DWI/ADC) maps were not provided; restricted diffusion within the central fluid core or rim cannot be verified to definitively exclude infectious abscess vs. tumor necrosis.
  * Patient age and clinical history are withheld per protocol; imaging pattern alone is non-specific for definitive histopathology or molecular subtype.

---

### 12. Items Requiring Radiologist Verification

1. Confirmation of accurate delineation between peritumoral edema vs. non-enhancing infiltrative tumor margin along the superior parietal lobule.
2. Verification of absence of discrete internal solid mural nodules along the anterior wall of the cyst on coronal post-contrast projections.
3. Review of clinical history and DWI/ADC parameters (if available in clinical PACS) to exclude non-neoplastic inflammatory/infectious etiologies.

---

### 13. Reference-Report Comparison

*No radiologist reference report was supplied with this case.*