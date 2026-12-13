import pycolmap
import numpy as np
import matplotlib.pyplot as plt
import scipy
import os

TREE_N = 6
TYPE = "filtered"
PATH = os.path.dirname(__file__)

dense = pycolmap.Reconstruction(os.path.join(PATH, f"../../colmap/tree{TREE_N}/naked/dense/{TYPE}/"))
sparse = pycolmap.Reconstruction(os.path.join(PATH, f"../../colmap/tree{TREE_N}/naked/sparse/"))

cam = None
for _, camera in sparse.cameras.items():
    cam = camera
    break

for image_id, image in sparse.images.items():
    out_img = np.zeros((800, 600))
    for _, point3D in dense.points3D.items():
        # project each point in dense reconstruction onto each image in sparse reconstruction
        if point3D.color[2] > point3D.color[1] and point3D.color[2] > point3D.color[0]:
            continue

        uv = cam.img_from_cam(image.cam_from_world * point3D.xyz)
        u, v = int(uv[0][0]), int(uv[0][1])

        # cut off pixels outside bounds
        if u >= 0 and u < 600 and v >= 0 and v < 800:
            out_img[v, u] = 1

    # each pixel is median of sliding 5x5 window
    # out_img = scipy.ndimage.median_filter(out_img, size=5)
    print(image_id)
    plt.imsave(os.path.join(PATH, f"../../tree_projections/tree{TREE_N}/{TYPE}/{image_id}_projection.png"), out_img, cmap="gray")