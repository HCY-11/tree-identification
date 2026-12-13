import pymatting as pm
import numpy as np
import argparse

parser = argparse.ArgumentParser()
parser.add_argument("-t", "--trimap_path", type=str)
parser.add_argument("-i", "--image_path", type=str)
parser.add_argument("-d", "--depth_path", type=str)
parser.add_argument("-T", "--threshold", type=float)

args = parser.parse_args()

tree_img = pm.load_image(args.image_path, mode="RGB")
trimap = pm.load_image(args.trimap_path, mode="GRAY")
# depth = pm.load_image(args.depth_path, mode="GRAY")

alpha = pm.estimate_alpha_lkm(
                tree_img,
                trimap,
                laplacian_kwargs={"epsilon": 1e-3},
                cg_kwargs={"maxiter":2000})

image_name = args.image_path[:-4]

pm.save_image(f"{image_name}_alpha.png", alpha)

thresh = args.threshold
alpha_thresh = (alpha > thresh).astype(np.float64)
pm.save_image(f"{image_name}_alpha_thresh={thresh}.png", alpha_thresh)

#pm.save_image(f"{image_name}_summed.png", alpha - depth)

masked = alpha_thresh[:, :, np.newaxis] * tree_img
masked[alpha_thresh == 0] = 255
pm.save_image(f"{image_name}_masked_thresh={thresh}.png", masked)