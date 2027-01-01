# 02 — Brain MRI Image Interpretation (Stage 1)

## 1. Image inventory and evidence reviewed

The following image files were supplied and evaluated for subject **BraTSPED_00028**:

1. `BraTSPED_00028_matched_axial_comparison_v3.png`: Original multi-sequence axial panel comparing co-registered T1n, T1c, T2-FLAIR (T2f), and T2w across slice levels. Primary evidence for multi-sequence signal comparison.
2. `BraTSPED_00028_T1n_axial_collage.png`: Original non-contrast T1-weighted (T1n) axial series. Primary evidence for native T1 baseline signal and macroscopic blood products.
3. `BraTSPED_00028_T1c_axial_collage.png`: Original post-contrast T1-weighted (T1c) axial series. Primary evidence for contrast enhancement patterns and necrosis/cavitation.
4. `BraTSPED_00028_T2f_axial_collage.png`: Original T2-FLAIR (T2f) axial series. Primary evidence for peritumoral edema, parenchymal signal alteration, and ventricular effacement.
5. `BraTSPED_00028_T1c_multiplanar_3x3.png`: Original T1c orthogonal grid displaying multiplanar axial, coronal, and sagittal views. Primary evidence for 3D lesion extent, anatomical relationships, and midline shift.
6. `BraTSPED_00028_combined_tumor_anatomy.png`: Model-derived multiplanar overlay visualization with summary quantitative volume tables and anatomical overlap percentages.
7. `BraTSPED_00028_WT_T1c_axial_overlay.png`: Automated whole tumor (WT) segmentation boundary overlaid on T1c axial images.
8. `BraTSPED_00028_ET_T1c_axial_overlay.png`: Automated enhancing tumor (ET) segmentation boundary overlaid on T1c axial images.
9. `BraTSPED_00028_NET_T2f_axial_overlay.png`: Automated non-enhancing tumor (NET) segmentation boundary overlaid on T2-FLAIR axial images.
10. `BraTSPED_00028_ED_T1c_axial_overlay.png`: Automated peritumoral edema (ED) segmentation boundary overlaid on T1c axial images.

---

## 2. Original MRI observations by sequence

* **T1n (`BraTSPED_00028_T1n_axial_collage.png`, `BraTSPED_00028_matched_axial_comparison_v3.png`)**: 
  A bulky, hypointense mass is centered within the left deep cerebral hemisphere / posterior thalamo-capsular and mesial temporal region. The central core demonstrates homogeneous low T1 signal without high T1 intrinsic signal to suggest hyperacute or subacute macroscopic blood products.

* **T1c (`BraTSPED_00028_T1c_axial_collage.png`, `BraTSPED_00028_T1c_multiplanar_3x3.png`)**: 
  Comparison of T1n with T1c demonstrates intense, heterogeneous, peripheral thick ring-like and nodular enhancement surrounding a central non-enhancing fluid-equivalent necrotic/cystic cavity. The thick enhancing wall displays irregular inner and outer margins, particularly along its anterior and medial borders.

* **T2w (`BraTSPED_00028_matched_axial_comparison_v3.png`)**: 
  The central cavity is hyperintense relative to normal gray matter, while the surrounding enhancing wall is heterogeneous (iso- to mildly hypointense). Extensive hyperintensity surrounds the solid core, expanding the adjacent deep cerebral white matter.

* **T2f (`BraTSPED_00028_T2f_axial_collage.png`)**: 
  The central cavity demonstrates partial suppression/fluid-like hyperintensity, bounded by a thick wall of heterogeneous FLAIR signal. Broad, finger-like T2-FLAIR hyperintensity extends extensively into the left temporal white matter, insula, corona radiata, and parieto-occipital white matter, consistent with severe peritumoral vasogenic edema.

---

## 3. Lesion location, morphology, and apparent extent

* **Primary site & Epicenter**: Left-sided deep cerebral lesion, with its epicenter located in the left posterior thalamus, deep temporo-parietal white matter, and adjacent mesial temporal structure.
* **Laterality**: Left hemisphere dominant, aligned with burned-in image markers (R/L) and location summary offset (-33.4 mm).
* **Anatomical extent**: The core mass involves the left posterior thalamus, retrolenticular internal capsule, and mesial temporal cortex/subcortex. Peritumoral signal alteration and mass effect extend superiorly into the left corona radiata, laterally into the middle and superior temporal gyri and insula, and posteriorly into the left parieto-occipital white matter.

---

## 4. Signal and enhancement characteristics

* **Signal Profile**: Central non-enhancing T1 hypointensity and T2/FLAIR hyperintensity; outer rim iso- to hypointense on T1n, markedly enhancing on T1c, and heterogeneous on T2/FLAIR.
* **Enhancement Pattern**: **Present**. Heterogeneous, thick peripheral/ring-like and nodular enhancement. Prominent interior non-enhancing region.
* **Hemorrhage**: **Absent on T1n–T1c for macroscopic blood products**. No intrinsic T1 hyperintensity is seen on pre-contrast T1n. Microhemorrhage is not assessable on the supplied images due to the absence of SWI/T2* sequences.

---

## 5. Cystic/necrotic/solid components

* **Cystic / Necrotic Component**: **Present**. A prominent central non-enhancing T1-hypointense, T2-hyperintense cavity is identified within the core of the mass, compatible with central necrosis or cystic degeneration.
* **Solid Component**: **Present**. Comprising the thick, nodular enhancing peripheral wall.

---

## 6. Edema and mass effect

* **Edema**: **Present**. Severe finger-like peritumoral T2-FLAIR hyperintensity involves the left temporal lobe, insula, deep parieto-occipital white matter, and corona radiata.
* **Mass Effect**: **Present**. Significant compression and effacement of the left lateral ventricle (atrium and occipital/temporal horns) and left thalamus. The third ventricle is compressed and displaced rightward.
* **Ventricular Assessment**: 
  1. *Local ventricular compression*: Present (left lateral ventricle body, atrium, and temporal horn).
  2. *CSF-pathway obstruction*: Present at the level of the third ventricle.
  3. *Temporal-horn / lateral-ventricle dilatation*: Mild contralateral (right) lateral ventricle enlargement is observed secondary to third ventricle compression.
  4. *Transependymal T2/FLAIR signal*: Not definitively identified.
* **Hydrocephalus**: **Present** (mild non-communicating hydrocephalus of the contralateral right lateral ventricle due to third ventricle compression/obstruction).

---

## 7. Midline shift effect

* **Midline Shift**: **Present**. Rightward displacement of the septum pellucidum and third ventricle across the midline by approximately 5–7 mm (observed on T1c axial slice 83 and coronal slice 92 of `BraTSPED_00028_T1c_multiplanar_3x3.png`).

---

## 8. Segmentation overlay observations

* **ET (`BraTSPED_00028_ET_T1c_axial_overlay.png`)**: Model label accurately captures the thick, irregular rim of contrast enhancement surrounding the necrotic core (structured volume: 9.987 mL).
* **NET (`BraTSPED_00028_NET_T2f_axial_overlay.png`)**: Model label corresponds to the non-enhancing core component (structured volume: 7.194 mL).
* **CC (`BraTSPED_00028_combined_tumor_anatomy.png`)**: Central cavity segmentation volume is 16.598 mL. Total Tumor Core (TC = ET + NET + CC) measures 33.779 mL.
* **ED (`BraTSPED_00028_ED_T1c_axial_overlay.png`)**: Model label outlines the extensive T2-FLAIR hyperintensity extending throughout the left cerebral white matter (structured volume: 68.734 mL; Whole Tumor WT = 102.513 mL).

---

## 9. Anatomical visualization observations

* Top automated anatomical overlap regions for Whole Tumor (WT) from `BraTSPED_00028_combined_tumor_anatomy.png`:
  1. Left cerebral white matter: 58.936 mL (57.49% of WT)
  2. `ctx-lh-middletemporal`: 7.909 mL (7.72% of WT)
  3. `ctx-lh-superiortemporal`: 7.121 mL (6.95% of WT)
  4. Left thalamus: 4.454 mL (4.34% of WT)
  5. `ctx-lh-insula`: 4.085 mL (3.98% of WT)
* *Note*: Spatial overlap reflects atlas alignment and includes peritumoral edema; it does not constitute histological proof of direct tumor invasion.

---

## 10. Cross-sequence synthesis and provisional imaging pattern

* **Synthesis**: Large, solid-cystic/necrotic, thick rim-enhancing left thalamo-capsular and deep temporal mass with severe peritumoral edema, mass effect, rightward midline shift, and mild contralateral ventricular entrapment/hydrocephalus.
* **Provisional Radiologic Pattern**: High-grade neuroepithelial / high-grade glioma pattern (thick nodular rim-enhancement, central necrosis, marked surrounding white matter edema, and significant mass effect).
* **Differential Considerations** (Radiologic impression, not a histopathologic diagnosis):
  1. High-grade glioma (e.g., glioblastoma / high-grade diffuse midline or hemispheric glioma).
  2. Anaplastic pleomorphic xanthoastrocytoma (PXA) or high-grade ganglioglioma (if cortical/subcortical component is prominent).
  3. Infectious cerebral abscess (clinical correlate required; DWI was not supplied to evaluate central diffusion restriction).

---

## 11. Image quality, uncertainty, and limitations

* **Image Quality**: Multi-sequence structural MRI (T1n, T1c, T2w, T2f) is of good technical quality with clear anatomical resolution.
* **Limitations**: 
  - Advanced sequences (DWI/ADC, SWI/T2*, PWI, MRS) are absent. Central diffusion restriction cannot be evaluated to definitively differentiate tumor necrosis from pyogenic abscess.
  - Microhemorrhage cannot be assessed due to missing susceptibility-weighted imaging.
  - Patient age, sex, and clinical history are withheld.

---

## 12. Items requiring radiologist verification

1. Confirm exact anatomical epicenter (posterior thalamus vs. mesial temporal white matter).
2. Verify degree of rightward midline shift and involvement of the internal capsule.
3. Correlate with DWI/ADC images if available to confirm necrotic core versus abscess.

---

## 13. Reference-report comparison

* No radiologist reference report was supplied with this case batch.