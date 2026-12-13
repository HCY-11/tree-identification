#metadata.py
#Arvind Rathnashyam
#6/11/2022

import os
import sys
from PIL import Image
from PIL.ExifTags import TAGS
import csv
import piexif
import exifread

def get_exif_data(filename: str): 
    exif_data = piexif.load(filename)
    exif = {}
    try:
        for ifd in exif_data:
            for tag in exif_data[ifd]:
                tag_name = piexif.TAGS[ifd][tag]["name"]
                tag_value = exif_data[ifd][tag]
                if isinstance(tag_value, bytes):
                    tag_value = tag_value.decode("utf-8")
                exif[tag_name] = tag_value
    except Exception as e:
        pass
    return exif

def write_to_csv(filename: str, exif_data: dict):
    f = open(filename, 'w',newline='')
    writer = csv.writer(f)
    for tag in exif_data:
        writer.writerow([tag,exif_data[tag]])


def main():
    path = "../tree_data_1000x1333"
    res_path = "../metadata_high_res"
    trees = os.listdir(path)
    for t in trees: 
        tree_path = os.path.join(path, t)
        curr_res_path = os.path.join(res_path, t)
        os.mkdir(curr_res_path)
        images = os.listdir(tree_path)
        for image in images:
            exif_data = get_exif_data(tree_path + "/" + image)
            result_csv_path = res_path + "/" + t +"/" + image
            result_csv_path = result_csv_path.replace("jpg", "csv")
            write_to_csv(result_csv_path, exif_data)

if __name__ == "__main__":
    main()