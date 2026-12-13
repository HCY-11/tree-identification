# -*- coding: utf-8 -*-
"""
Created on Tue Sep  6 19:17:46 2022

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
from tensorflow.keras.layers import Conv2D, Flatten, Dense, BatchNormalization,MaxPooling2D

def get_basic(input_shape=(800,600,3),classes=55):
    activation = 'sigmoid'
    model = Sequential()
    model.add(Conv2D(16, 3, activation = activation, padding = 'same', input_shape = input_shape))
    model.add(BatchNormalization())
    
    model.add(Conv2D(16, 3, activation = activation, padding = 'same', kernel_initializer = 'he_uniform'))
    model.add(BatchNormalization())
    model.add(MaxPooling2D())
    
    model.add(Conv2D(32, 3, activation = activation, padding = 'same', kernel_initializer = 'he_uniform'))
    model.add(BatchNormalization())
    
    model.add(Conv2D(32, 3, activation = activation, padding = 'same', kernel_initializer = 'he_uniform'))
    model.add(BatchNormalization()) 
    model.add(MaxPooling2D())
    
    model.add(Flatten())
    model.add(Dense(64, activation = activation, kernel_initializer = 'he_uniform'))
    model.add(Dense(classes, activation = 'softmax'))
    
    #model.compile(optimizer = 'rmsprop',loss = 'categorical_crossentropy', metrics = ['accuracy'])
    #print(model.summary()) 
    return model

def get_vgg(input_shape=(800,600,3),classes=55):
    model_drop_norm = Sequential()
    model_drop_norm.add(Conv2D(32, (3, 3), activation='relu', kernel_initializer='he_uniform', padding='same', input_shape=input_shape))
    model_drop_norm.add(BatchNormalization())
    
    model_drop_norm.add(Conv2D(32, (3, 3), activation='relu', kernel_initializer='he_uniform', padding='same'))
    model_drop_norm.add(BatchNormalization())
    model_drop_norm.add(MaxPooling2D((2, 2)))
    
    model_drop_norm.add(Conv2D(64, (3, 3), activation='relu', kernel_initializer='he_uniform', padding='same'))
    model_drop_norm.add(BatchNormalization())
    
    model_drop_norm.add(Conv2D(64, (3, 3), activation='relu', kernel_initializer='he_uniform', padding='same'))
    model_drop_norm.add(BatchNormalization())
    model_drop_norm.add(MaxPooling2D((2, 2)))
    
    model_drop_norm.add(Conv2D(128, (3, 3), activation='relu', kernel_initializer='he_uniform', padding='same'))
    model_drop_norm.add(BatchNormalization())
    
    model_drop_norm.add(Conv2D(128, (3, 3), activation='relu', kernel_initializer='he_uniform', padding='same'))
    model_drop_norm.add(BatchNormalization())
    model_drop_norm.add(MaxPooling2D((2, 2)))
    
    model_drop_norm.add(Flatten())
    model_drop_norm.add(Dense(128, activation='relu', kernel_initializer='he_uniform'))
    model_drop_norm.add(BatchNormalization())
    
    model_drop_norm.add(Dense(classes, activation='softmax'))
    
    return model_drop_norm
    
    
    
    