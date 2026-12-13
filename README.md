# Fine-Structure Segmentation with Semi-Automated Trimaps

This repository brings together tree-segmentation code, experiments, and the source files and figures for the accompanying manuscript, “Leveraging Foundation Models for Fine-Structure Segmentation Using Semi-Automated Trimaps.”

The manuscript studies how coarse foreground/background/unknown trimaps can help foundation models segment fine structures such as tree branches. Its semi-automated approach reconstructs a scene from multiple views, labels foreground and background points in the 3D point cloud, and projects those labels into each image to create trimaps.

The repository also contains an interactive, Gaussian-mixture-based tree segmentation prototype described in the original project notes.

## Manuscript

- [Compiled manuscript PDF](manuscript/neurips_2024.pdf)
- [LaTeX source, bibliography, and figures](manuscript/)

## Manuscript figures

### Main figures

| Foundation-model examples | Trimap-guided results |
| --- | --- |
| ![Foundation-model examples of fine-structure segmentation](manuscript/figs/motivation.png)<br>**Columns, left to right:** original tree image; SAM matte; MAM with a text prompt; MAM with a pixel prompt. | ![Trimap-guided mattes](manuscript/figs/motivation_2.png)<br>**Columns, left to right:** manual trimap; ViTMatte matte from the manual trimap; scene-reconstruction semi-automated trimap; ViTMatte matte from the semi-automated trimap. |

| Manual trimaps | Evaluation across ten scenes |
| --- | --- |
| ![Manual-trimap-based results](manuscript/figs/manual_trimaps.png)<br>**For each tree, columns:** original image; coarse manual trimap; ViTMatte output prompted by that trimap. | ![Evaluation results across ten scenes](manuscript/figs/results_all.png)<br>**For each scene, columns:** original image; our semi-automated trimap; our ViTMatte matte; SAM pixel-prompt matte; MAM text-prompt matte; MAM pixel-prompt matte; MVANet zero-shot matte. |

| Ablation study |
| --- |
| ![Ablation study of trimap labels](manuscript/figs/ablation.png)<br>**Columns:** probability of converting selected labels to unknown, from 0 to 1 in steps of 0.2. **Rows 1, 3, 5:** trimaps with foreground, background, or both converted. **Rows 2, 4, 6:** corresponding ViTMatte outputs. |

### Supplementary figures

| Tree scene 0 | Tree scene 6 |
| --- | --- |
| ![Additional segmentation results for tree scene 0](manuscript/figs/tree0/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. | ![Additional segmentation results for tree scene 6](manuscript/figs/tree6/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. |

| Tree scene 17 | Tree scene 18 |
| --- | --- |
| ![Additional segmentation results for tree scene 17](manuscript/figs/tree17/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. | ![Additional segmentation results for tree scene 18](manuscript/figs/tree18/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. |

| Tree scene 47 | Basket |
| --- | --- |
| ![Additional segmentation results for tree scene 47](manuscript/figs/tree47/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. | ![Additional segmentation results for a basket object](manuscript/figs/tree_basket/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. |

| Guitar | Piano |
| --- | --- |
| ![Additional segmentation results for a guitar object](manuscript/figs/tree_guitar/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. | ![Additional segmentation results for a piano object](manuscript/figs/tree_piano/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. |

| Pillow | Remote |
| --- | --- |
| ![Additional segmentation results for a pillow object](manuscript/figs/tree_pillow/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. | ![Additional segmentation results for a remote object](manuscript/figs/tree_remote/panel_0.jpg)<br>**Columns:** original image; our generated trimap; our result; SAM result; MAM text-prompt result; MAM point-prompt result; MVANet result. |

| Manual vs. semi-automated trimaps | Full ablation masks |
| --- | --- |
| ![Comparison of manual and semi-automated trimaps](manuscript/figs/tree0/panel_manual_compare_0.jpg)<br>**Columns:** original image; our generated trimap; our matte; manual trimap; ViTMatte result from the manual trimap. | ![Full set of masks used in the ablation study](manuscript/figs/tree0/panel_ablation_mask.jpg)<br>**Columns:** probability of converting selected labels to unknown from 0 to 1 in steps of 0.1. Rows show the resulting trimaps and ViTMatte outputs, as in the main ablation figure. |

## Repository contents

- `SATS_Panel.py` and `SATS_Algorithm.py`: interactive Gaussian-mixture segmentation prototype.
- `segm_method/`: point-cloud projection and trimap-generation utilities.
- `segm_testing/`: sample inputs, outputs, and experiments.
- `manuscript/`: paper source, compiled PDF, and all manuscript figures.

Dependencies vary by script and are not pinned in a requirements file. Dropbox features in `image_preprocessing.py` require a `DROPBOX_ACCESS_TOKEN` environment variable; do not commit credentials.
