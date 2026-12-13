import os
import shutil
import json

PATH = os.path.dirname(__file__)

TREE_N = 6
CATEGORY = "naked"
JSON_PATH = os.path.join(PATH, f"../../colmap/tree{TREE_N}/{CATEGORY}/database.json")
IN_PATH = os.path.join(PATH, f"../../colmap/tree{TREE_N}/images/")
OUT_PATH = os.path.join(PATH, f"../../tree_projections/tree{TREE_N}/raw_images/")

with open(JSON_PATH, "r") as f:
    raw_json = json.load(f)
    name_to_id = { v["name"]: v["image_id"] for v in raw_json }

for img in os.listdir(IN_PATH):
    in_name = os.path.join(IN_PATH, img)
    out_name = os.path.join(OUT_PATH, f"tree_{name_to_id[img]}.jpg")

    shutil.copy(in_name, out_name)