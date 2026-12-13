import matplotlib.pyplot as plt
import numpy as np
import cv2

"""
    Run grabcut using cv2
    NOTE:
        Other methods than grabcut:
            - FocalClick
            - SimpleClick
        Said methods use deep learning backbones, (ViT in SimpleClick case).
        Maybe worth exploring?
"""
img = cv2.imread("./sample_tree.jpg")

bgd_model = np.zeros((1,65), np.float64)
fgd_model = np.zeros((1,65), np.float64)

mask = np.zeros((img.shape[:2]), np.uint8)

rect = (0, 0, 600, 780)

cv2.grabCut(img, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)

new_mask = np.where((mask == cv2.GC_BGD) | (mask == cv2.GC_PR_BGD), 0, 1).astype(np.uint8)
img = img * new_mask[:, :, np.newaxis]

plt.imshow(img[:, :,::-1])
plt.show()

manual_mask = cv2.imread("./sample_tree_trimap.jpg", cv2.IMREAD_GRAYSCALE)
# wherever it is marked white (sure foreground), change mask=1
# wherever it is marked black (sure background), change mask=0
mask[manual_mask == 0] = 0
mask[manual_mask == 255] = 1
mask, bgdModel, fgdModel = cv2.grabCut(img, mask, None, bgd_model,fgd_model, 20, cv2.GC_EVAL)

mask = np.where((mask==2) | (mask==0), 0, 1).astype(np.uint8)
img1 = img * mask[:,:,np.newaxis]

fig = plt.figure(frameon=False)
fig.set_size_inches(6, 8)
ax = plt.Axes(fig, [0., 0., 1., 1.])
ax.set_axis_off()
fig.add_axes(ax)

ax.imshow(img1[:, :, ::-1], aspect="auto")

manual_mask = cv2.imread("./sample_tree_trimap.jpg", cv2.IMREAD_GRAYSCALE)

plt.imshow(manual_mask)
# wherever it is marked white (sure foreground), change mask=1
# wherever it is marked black (sure background), change mask=0
mask[manual_mask == 0] = 0
mask[manual_mask == 255] = 1
mask, bgdModel, fgdModel = cv2.grabCut(img, mask, None, bgd_model,fgd_model, 20, cv2.GC_EVAL)

mask = np.where((mask==2) | (mask==0), 0, 1).astype(np.uint8)
img2 = img * mask[:,:,np.newaxis]

plt.imshow(img2[:, :, ::-1])
plt.show()