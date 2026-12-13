# Progress

- GrabCut algorithm
    - Uses GMM + graph cut to propogate foreground/background to unknown areas of image
    - Rather unsuccessful: could not remove sky

- Image Matting
    - **Large Kernel Matting Laplacians technique (LKM)**:
        - Assumes $\alpha$ is a linear transformation of pixel colors
        - Uses Lagrange Multipliers to solve a linear system subject to trimap constraint
        - Performs reasonably well and gives $\alpha$ mask
        that make trees more salient.
        - Unable to remove background when foreground and background colors are too similar.

## Method
- ViTMatte, deep learning method, seems to provide good generalization for this task
- Task of generating trimaps
    - Use COLMAP (SfM and MVS pipeline) to generate dense 3D point cloud based on images and estimate camera positions
        - Use Meshlab to create point clouds with and without the tree of interest
    - Project points in tree and non-tree point cloud onto each of the cameras to create white and
        black regions of trimap respectively
    - Pass these projected trimaps into ViTMatte to obtain semi-automatic, zero-shot mattes
    - Threshold to produce final segmentations