# -*- coding: utf-8 -*-
"""
Created on Tue Sep  6 19:03:00 2022

@author: Arvind Rathnashyam
"""

import tensorflow as tf
import glob
import cv2
import os
import numpy as np
from matplotlib import pyplot as plt
from unet import multi_unet_model
from tensorflow.keras.utils import normalize
import segmentation_models as sm
from tensorflow.keras import Sequential
from tensorflow.keras.layers import Conv2D, Flatten, Dense
from alexnet import get_vgg,get_basic

"""load in the data, label is the folder name"""
train_images = []
train_labels = []

input_dir = "../segmentation_600x800"
for label in range(55):
    label_dir = os.path.join(input_dir, str(label))
    for image_path in os.listdir(label_dir)[:100]:
        image_file = os.path.join(label_dir,image_path)
        image = cv2.imread(image_file, 1)
        train_images.append(image)
        label_arr = np.zeros((55,))
        label_arr[label] = 1
        train_labels.append(label_arr)
        
train_images = np.array(train_images)
train_labels = np.array(train_labels)

from sklearn.model_selection import train_test_split
X_train, X_test, y_train, y_test = train_test_split(train_images, train_labels, test_size = 0.2, random_state = 0)

#print("Class values in the dataset are ... ", np.unique(y_train))

model = get_basic()
model.compile(optimizer = 'rmsprop',loss = 'categorical_crossentropy', metrics = ['accuracy'])
print(model.summary())

model = get_vgg()
from tensorflow.keras.optimizers import SGD
opt = SGD(lr=0.001,momentum=0.9)
model.compile(optimizer = opt,loss = 'categorical_crossentropy', metrics = ['accuracy'])
print(model.summary())

batch_size = 4
steps_per_epoch = X_train.shape[0] // batch_size

history = model.fit(
        X_train,y_train,
        steps_per_epoch = steps_per_epoch,
        epochs = 100,
        #validation_data = (X_test, y_test)
)