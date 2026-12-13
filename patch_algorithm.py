# -*- coding: utf-8 -*-
"""
Created on Sun Sep  4 20:29:04 2022

@author: Arvind Rathnashyam
Challenge here is with the 800x600 img
"""

import os
import cv2
import numpy as np
from matplotlib import pyplot as plt
from keras_unet_collection import models
from tensorflow.keras.models import load_model

"""get the patches of the images with first 44 step"""
def patchify(img, step: int):
    IMG_SIZE = 256
    i = 0
    j = 0
    height = img.shape[0]
    width = img.shape[1]
    
    patches = []
    dim_0 = 0
    while dim_0 < height-IMG_SIZE:
        row = []
        dim_0 = 44 * min(1, i) + step * (i - min(1,i))
        dim_1 = 0
        j = 0
        while dim_1 < width-IMG_SIZE:
            dim_1 = 44 * min(1, j) + step * (j - min(1,j))
            patch = img[dim_0:dim_0 + IMG_SIZE,dim_1:dim_1+IMG_SIZE]
            row.append(patch)
            j+=1
        row = np.array(row)
        #print(row.shape)
        patches.append(row)
        i+=1 
    return patches
        
def unpatchify(img, patches, step: int):
    freq = np.zeros((img.shape[0],img.shape[1]))
    img = np.zeros((img.shape[0],img.shape[1]))
    IMG_SIZE = 256
    one = np.ones((IMG_SIZE,IMG_SIZE))
    i = 0
    j = 0
    height = img.shape[0]
    width = img.shape[1]

    dim_0 = 0
    while dim_0 < height-IMG_SIZE:
        dim_0 = 44 * min(1, i) + step * (i - min(1,i))
        dim_1 = 0
        j = 0
        while dim_1 < width-IMG_SIZE:
            dim_1 = 44 * min(1, j) + step * (j - min(1,j))
            img[dim_0:dim_0 + IMG_SIZE,dim_1:dim_1+IMG_SIZE] += patches[i][j]
            freq[dim_0:dim_0 + IMG_SIZE,dim_1:dim_1+IMG_SIZE] += one
            j+=1
        i+=1 
    img = img / freq
    return img, freq
    
def infer(patches, model):
    new_patches = []
    for i in range(len(patches)):
        row = []
        for j in range(len(patches[0])):
            patch = patches[i][j]
            patch = patch / 255.
            patch_in = np.expand_dims(patch, 0)
            new_patch = model.predict(patch_in)
            patch_pred=np.argmax(new_patch, axis=3)
            res = patch_pred[0]
            res[res==2] = 1
            row.append(res)
        new_patches.append(row)
    return new_patches

#def main():
def large_predict(img_path, STEP, model,output_path):        
    img = cv2.imread(img_path)
    #plt.imshow(img)
    patches = patchify(img,STEP)
    infered_patches = infer(patches,model)
    new_img, freq = unpatchify(img,infered_patches,STEP)
    
    THRESHOLD = 0.4
    thresh = new_img.copy()
    thresh[thresh >= THRESHOLD] = 1
    thresh[thresh < THRESHOLD] = 0
    bin_img = np.expand_dims(thresh,2)
    bin_img = np.dstack((bin_img,bin_img,bin_img))
    res_img = img.copy()
    res_img[bin_img == 0] = 255
    #plt.imshow(res_img)
    plt.imsave(output_path, res_img)
#if __name__ == "__main__":
#    main()

model = models.transunet_2d((256,256,3), filter_num=[64, 128, 256, 512, 1024], n_labels=3, stack_num_down=2, stack_num_up=2,
                                embed_dim=768, num_mlp=3072, num_heads=2, num_transformer=2,
                                activation='ReLU', mlp_activation='GELU', output_activation='Softmax', 
                                batch_norm=True, pool=True, unpool='bilinear', name='transunet')
model.load_weights("cycle_transunet_new.hdf5")
#large_predict("tree_34.jpg",20,model, "segmentation.png")

"""Predict on all the images in the 600x800 folder"""
output_dir = "../segmentation_600x800"
for i in range(55):
    tree_dir = os.path.join(output_dir,str(i))
    if not os.path.exists(tree_dir):
        os.makedirs(tree_dir)
        
input_dir = "../tree_data_600x800"
for i in range(8,55):
    tree_dir = os.path.join(input_dir,str(i))
    output_tree_dir = os.path.join(output_dir,str(i))
    for image_dir in os.listdir(tree_dir):
        image_path = os.path.join(tree_dir,image_dir)
        output_path = os.path.join(output_tree_dir,image_dir)
        large_predict(image_path,50,model,output_path)




