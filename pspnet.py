#Arvind Rathnashyam
#6/20/2022
#Preprocessing the data with semantic segmentation
#https://github.com/divamgupta/image-segmentation-keras/blob/master/README.md

import os
from keras_segmentation.pretrained import pspnet_50_ADE_20K
from PIL import Image
import time as Time

def pspnet_process(model, input_path: str, output_path: str):
    out = model.predict_segmentation(
        inp = input_path,
        out_fname = output_path
    )
    return

def get_pixel(pix_val: list, width: int, x: int, y:int) -> tuple:
    return pix_val[y*width + x]

def white_out_back(input_path, processed_path, output_path):
    im = Image.open(input_path)
    im_copy = im.copy()
    proc_im = Image.open(processed_path)
    pix_val = proc_im.getdata()
    width, height = im.size

    white = (255,255,255)
    tree = (128,48,71)

    for i in range(width):
        for j in range(height):
            val = j * width + i
            if get_pixel(pix_val, width,i,j) != tree:
                im_copy.putpixel((i,j),white)        

    im_copy.save(output_path)

def main():
    model = pspnet_50_ADE_20K()
    data_path = "../tree_data_1000x1333/"
    out_path = "../tree_data_1000x1333_pspnet/"

    start = Time.perf_counter()
    for i in range(55):
        curr_out_path = out_path + str(i)
        os.mkdir(out_path + str(i))
        curr_data_path = data_path + str(i)
        files = os.listdir(curr_data_path)
        c = 0
        for file in files:
            curr_out_path_file = curr_out_path + "/" + file
            input_file = data_path + str(i) + "/" + file
            pspnet_process(model, input_file, "test.png")
            white_out_back(input_file, "test.png",curr_out_path_file)
            lap = Time.perf_counter()
            print(f"{c}: {int((lap - start)//60)}: {(lap - start)%60}")
            c = c + 1
    #pspnet_process(model, "../tree_data_raw/38/TREE_38_20220423222641_PM.jpg", "test.png")
    #white_out_back("../tree_data_raw/38/TREE_38_20220423222641_PM.jpg","test.png", "post.png")

if __name__ == "__main__":
    main()