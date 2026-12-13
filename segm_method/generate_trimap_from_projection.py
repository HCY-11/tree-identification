import numpy as np
import matplotlib.pyplot as plt
from PIL import Image
import pycolmap
import os
import json
from sklearn.neighbors import KNeighborsClassifier

PATH = os.path.dirname(__file__)
TREE_N = 6

FG_DIR = os.path.join(PATH, f"../../tree_projections/tree{TREE_N}/filtered/")
BG_DIR = os.path.join(PATH, f"../../tree_projections/tree{TREE_N}/background/")
IMG_DIR = os.path.join(PATH, f"../../tree_data_600x800/{TREE_N}/images/")
IMG_JSON = os.path.join(PATH, f"../../colmap/tree{TREE_N}/naked/database.json")

OUT_DIR = os.path.join(PATH, f"../../tree_projections/tree{TREE_N}/trimaps/")

with open(IMG_JSON, "r") as f:
    dict_list = json.load(f)
    id2img = { v["image_id"]: v["name"] for v in dict_list }

sparse = pycolmap.Reconstruction(os.path.join(PATH, f"../../colmap/tree{TREE_N}/naked/sparse/"))

for image_id, _ in sparse.images.items():
    # color_image = np.array(Image.open(os.path.join(IMG_DIR, id2img[image_id])))
    image_name = f"{image_id}_projection.png"

    fg_img = np.array(Image.open(os.path.join(FG_DIR, image_name)).convert("L"))
    bg_img = np.array(Image.open(os.path.join(BG_DIR, image_name)).convert("L"))

    # x1 = color_image[np.where(fg_img == 255)].mean(axis=0)
    # x0 = color_image[np.where(bg_img == 255)].mean(axis=0)

    # color_image_reshaped = color_image.reshape(-1, color_image.shape[-1])
    # preds = np.linalg.norm(color_image - x1, ord=2, axis=2) < np.linalg.norm(color_image - x0, ord=2, axis=2)

    # Find bounds of white:
    # top = 0
    # for i in range(fg_img.shape[0]):
    #     if (fg_img[i] == 255).any():
    #         top = i
    #         break

    # bottom = fg_img.shape[0] - 1
    # for i in range(fg_img.shape[0] - 1, 0, -1):
    #     if (fg_img[i] == 255).any():
    #         bottom = i
    #         break

    # left = 0
    # for i in range(fg_img.shape[1]):
    #     if (fg_img[:, i] == 255).any():
    #         left = i
    #         break

    # right = fg_img.shape[1] - 1
    # for i in range(fg_img.shape[1] - 1, -1, -1):
    #     if (fg_img[:, i] == 255).any():
    #         right = i
    #         break

    trimap = np.zeros_like(fg_img, dtype=np.uint8) + 128
    trimap[np.where(bg_img == 255)] = 0
    # trimap[np.where(preds == True)] = 128
    # trimap[top:bottom, left:right] = fg_img[top:bottom, left:right] + 128
    trimap[np.where(fg_img == 255)] = 255

    plt.imsave(os.path.join(OUT_DIR, f"{image_id}_trimap_points.png"), trimap, cmap="gray")