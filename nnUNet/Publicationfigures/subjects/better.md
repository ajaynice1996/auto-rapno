# Better Figure 2 and Figure 3 results

These picks are for the first 15 validation subjects in `VAL.TXT`.
DSC is scored against `labelsTr`. Both-empty classes receive DSC 1.0.
The higher result is the one with the larger subject DSC. If scores tie, Figure 2 prefers the class ensemble and Figure 3 prefers ET union.

Class-ensemble maps were checked against the selected majority rule and match `best_class_ensemble`.
MedNeXt k5 raw is omitted from Figure 2. Figure 3 shows ET union.

## Figure 2 picks

| Subject | Pick | Mean ET/NET/CC/ED | Class ensemble | Figure |
| --- | --- | --- | --- | --- |
| BraTSPED_00003 | nnU-Net | 0.603 | 0.599 | `Figure2_better/BraTSPED_00003_Figure2_better.png` |
| BraTSPED_00005 | ResEncUNet-L | 0.651 | 0.634 | `Figure2_better/BraTSPED_00005_Figure2_better.png` |
| BraTSPED_00010 | MedNeXt k5 pp | 0.427 | 0.423 | `Figure2_better/BraTSPED_00010_Figure2_better.png` |
| BraTSPED_00017 | MedNeXt k5 pp | 0.178 | 0.105 | `Figure2_better/BraTSPED_00017_Figure2_better.png` |
| BraTSPED_00028 | MedNeXt k5 pp | 0.750 | 0.748 | `Figure2_better/BraTSPED_00028_Figure2_better.png` |
| BraTSPED_00029 | Primus V3S | 0.850 | 0.843 | `Figure2_better/BraTSPED_00029_Figure2_better.png` |
| BraTSPED_00032 | nnU-Net | 0.723 | 0.646 | `Figure2_better/BraTSPED_00032_Figure2_better.png` |
| BraTSPED_00039 | MedNeXt k3 pp | 0.224 | 0.217 | `Figure2_better/BraTSPED_00039_Figure2_better.png` |
| BraTSPED_00046 | MedNeXt k5 pp | 0.471 | 0.470 | `Figure2_better/BraTSPED_00046_Figure2_better.png` |
| BraTSPED_00048 | nnU-Net | 0.433 | 0.430 | `Figure2_better/BraTSPED_00048_Figure2_better.png` |
| BraTSPED_00052 | MedNeXt k3 pp | 0.991 | 0.991 | `Figure2_better/BraTSPED_00052_Figure2_better.png` |
| BraTSPED_00055 | MedNeXt k5 pp | 0.888 | 0.835 | `Figure2_better/BraTSPED_00055_Figure2_better.png` |
| BraTSPED_00064 | MedNeXt k5 pp | 0.659 | 0.651 | `Figure2_better/BraTSPED_00064_Figure2_better.png` |
| BraTSPED_00065 | nnU-Net | 0.490 | 0.489 | `Figure2_better/BraTSPED_00065_Figure2_better.png` |
| BraTSPED_00082 | MedNeXt k5 pp | 0.853 | 0.824 | `Figure2_better/BraTSPED_00082_Figure2_better.png` |

## Figure 3 picks

| Subject | Pick | ET DSC | ET union | Figure |
| --- | --- | --- | --- | --- |
| BraTSPED_00003 | ET union | 0.899 | 0.899 | `Figure3_better/BraTSPED_00003_Figure3_better.png` |
| BraTSPED_00005 | MedNeXt k5 pp | 0.910 | 0.884 | `Figure3_better/BraTSPED_00005_Figure3_better.png` |
| BraTSPED_00010 | MedNeXt k5 pp | 0.770 | 0.735 | `Figure3_better/BraTSPED_00010_Figure3_better.png` |
| BraTSPED_00017 | ET-only model | 0.544 | 0.543 | `Figure3_better/BraTSPED_00017_Figure3_better.png` |
| BraTSPED_00028 | ET-only model | 0.860 | 0.838 | `Figure3_better/BraTSPED_00028_Figure3_better.png` |
| BraTSPED_00029 | ET-only model | 0.906 | 0.898 | `Figure3_better/BraTSPED_00029_Figure3_better.png` |
| BraTSPED_00032 | ET union | 0.914 | 0.914 | `Figure3_better/BraTSPED_00032_Figure3_better.png` |
| BraTSPED_00039 | ET union | 0.000 | 0.000 | `Figure3_better/BraTSPED_00039_Figure3_better.png` |
| BraTSPED_00046 | ET union | 0.000 | 0.000 | `Figure3_better/BraTSPED_00046_Figure3_better.png` |
| BraTSPED_00048 | MedNeXt k5 pp | 0.860 | 0.839 | `Figure3_better/BraTSPED_00048_Figure3_better.png` |
| BraTSPED_00052 | ET union | 1.000 | 1.000 | `Figure3_better/BraTSPED_00052_Figure3_better.png` |
| BraTSPED_00055 | ET-only model | 0.856 | 0.794 | `Figure3_better/BraTSPED_00055_Figure3_better.png` |
| BraTSPED_00064 | MedNeXt k5 pp | 0.871 | 0.858 | `Figure3_better/BraTSPED_00064_Figure3_better.png` |
| BraTSPED_00065 | ET union | 0.000 | 0.000 | `Figure3_better/BraTSPED_00065_Figure3_better.png` |
| BraTSPED_00082 | MedNeXt k5 pp | 0.927 | 0.909 | `Figure3_better/BraTSPED_00082_Figure3_better.png` |

## How to open a pick

Figure 2 comparison: `subjects/Figure2/<subject>_Figure2_model_comparison.png`
Figure 2 better result: `subjects/Figure2_better/<subject>_Figure2_better.png`
Figure 3 comparison: `subjects/Figure3/<subject>_Figure3_et_comparison.png`
Figure 3 better result: `subjects/Figure3_better/<subject>_Figure3_better.png`
