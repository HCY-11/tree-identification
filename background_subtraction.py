import os
from PIL import Image

#(128,48,71) represents the rgb value for a tree

def get_pixel(pix_val: list, width: int, x: int, y:int) -> tuple:
    return pix_val[y*width + x]

def match_image(pix_val:list, width: int, height:int, image_name: str, output_path: str):
    im = Image.open(image_name)
    im_copy = im.copy()

    white = (255,255,255)
    tree = (128,48,71)

    for i in range(width):
        for j in range(height):
            val = j * width + i
            if get_pixel(pix_val, width,i,j) != tree:
                im_copy.putpixel((i,j),white)        

    im_copy.save(output_path)


def main():
    annotated_path = "../tree_results/"
    orig_path = "../tree_test_20_orig/"
    res_path = "../tree_test_20_bkgd_sub_psp/"
    for i in range(20):
        image_name = f"{annotated_path}{str(i)}.png"
        orig_image = f"{orig_path}{str(i)}.jpg"
        res_image = f"{res_path}{str(i)}.jpg"
        print(f"Filename: {image_name}")
        im = Image.open(image_name)
        width,height = im.size
        pix_val = list(im.getdata())
        match_image(pix_val,width,height,orig_image,res_image)
        


if __name__ == "__main__":
    main()