# image_preprocessing.py
# Arvind Rathnashyam
# 6/1/2022

from PIL import Image
from PIL.ExifTags import TAGS
import dropbox
from dropbox.exceptions import AuthError, ApiError
import requests
import json
import os
from PIL import Image
from wand.image import Image as Img
from datetime import datetime, timedelta
from pydrive.auth import GoogleAuth
from pydrive.drive import GoogleDrive

import time as Time

# gauth = GoogleAuth()
# gauth.LocalWebserverAuth()
# drive = GoogleDrive(gauth)

def dropbox_connect(TOKEN):
    try:
        dbx = dropbox.Dropbox(TOKEN)
        print("Dropbox Connected")
    except AuthError as e:
        print('Error connecting to Dropbox with access token: ' + str(e))
    return dbx


#get the names of the files in the given path
def dropbox_files(dbx, path) -> (list, list):
    names = []
    client_modified = []
    try:
        files = dbx.files_list_folder(path).entries
        for file in files:
            names.append(path + '/' + file.name)
            client_modified.append(file.client_modified)
    except Exception as e:
        print('Error accessing the files to {path}: ' + str(e))
    return names, client_modified

#change name of old path to new path
def file_name_modify(dbx, old_path,new_path): 
    try: 
        dbx.files_move_v2(old_path,new_path)
        return True
    except Exception as e:
        print(str(e))
        return False


def file_download(dbx, db_path,local_path):
    try: 
        with open(local_path, 'wb') as f:
            metadata, res = dbx.files_download(path=db_path)
            f.write(res.content)
            
    except Exception as e:
        print(str(e))
        

def gps_exif_to_decimal(dms,ref):
    degrees = dms[0][0]/dms[0][1]
    minutes = dms[1][0]/dms[1][1]/60

def get_exif_data(local_path):
    time = ""
    #if it is .jpg
    try:
        image = Image.open(local_path)
        exif_data = image.getexif()
        for tag_id in exif_data:
            tag = TAGS.get(tag_id,tag_id)
            data = exif_data.get(tag_id) 
            if isinstance(data, bytes):
                data = data.decode()
            if str(tag) == "DateTime":
                time = data
    #else it is a .heic
    except Exception as e:
        try:
            image = Img(filename=local_path)
            image.format='jpg'
            image.save(filename=local_path.replace(".HEIC",".JPG"))
            exif_data = {
                    k[5:]: v
                    for k, v in image.metadata.items()
                    if k.startswith('exif:')
                }
            time = exif_data["DateTime"]
        except Exception as e:
            pass
    return time

def file_name_parse(string: str) -> str:
    string = string.replace('/TREE-DATA/','')
    string = string.replace('/', '\\')
    return string

# 2022-04-21T22:44:38.833Z
def google_parse_time(time: str) -> str:
    time = time.replace('-','')
    time = time.replace(':','')
    time = time.replace('T','')
    time = time.split('.')[0]
    return time

# 2022-05-02 17:34:47
def exif_parse_time(time: str) -> str:
    chars = ['-',':',' ']
    for char in chars:
        time = time.replace(char, '')
    return time

def get_google_time(tree_num: str, image_name: str):
    fileList = drive.ListFile({'q': "'1jsQMIObyM8qyGJsfpiOpv-uGyFxO-p9R' in parents and trashed=false"}).GetList()
    tree_id = ""
    for file in fileList:
        if file['title'] == tree_num:
            tree_id = file['id']
    imageList = drive.ListFile({'q': f"'{tree_id}' in parents and trashed=false"}).GetList()
    time = ""
    for image in imageList:
        if image['title'] == image_name or image['title'] == image_name.split('.')[0]:
            # image['title'] = 'modified.txt'
            # image.Upload()
            time = google_parse_time(image['createdDate'])
            image['title'] = time
            image.Upload()
    return time

def change_google_time(tree_num: str, image_name: str, title:str):
    fileList = drive.ListFile({'q': "'1jsQMIObyM8qyGJsfpiOpv-uGyFxO-p9R' in parents and trashed=false"}).GetList()
    tree_id = ""
    for file in fileList:
        if file['title'] == tree_num:
            tree_id = file['id']
    imageList = drive.ListFile({'q': f"'{tree_id}' in parents and trashed=false"}).GetList()
    time = ""
    for image in imageList:
        if image['title'] == image_name:
            image['title'] = title
            image.Upload()
    return

def dropbox_parse_time(time: datetime) -> str:
    string = time.strftime("%Y%m%d%H%M%S")
    return string

def str_to_datetime(time: str) -> datetime:
    format = "%Y%m%d%H%M%S"
    dt = datetime.strptime(time, format)
    return dt
'''
- get names of all folders in tree_data on dropbox
- loop through all folders
- for each file in folder
- download it, parse it for exif data
    - if it has exif data, change name
    - else look for google drive upload time
    - else for now look at upload date
- change name on dropbox
'''
def main():
    start = Time.perf_counter()

    TOKEN = os.environ.get("DROPBOX_ACCESS_TOKEN", "")
    if not TOKEN:
        raise RuntimeError("Set DROPBOX_ACCESS_TOKEN before using Dropbox features.")
    dbx = dropbox_connect(TOKEN)
    tree_nums = [str(i) for i in range(37,56)]
    for t in tree_nums:
        lap = Time.perf_counter()

        folder_path = t
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
        file_names, client_modified = dropbox_files(dbx, "/TREE-DATA/" + str(t))
        local_path = r"C:\Users\Arvind Rathnashyam\source\tree_identification"
        for file in file_names:
            if "TREE_" not in file:
                AM = True
                time = file[file.rfind('/')+1:file.rfind('.')]
                dt = str_to_datetime(time)
                if dt.hour < 4 or dt.hour > 15:
                    AM = False
                last_index = file.rfind('/')
                new_file_path = file[:last_index+1]
                new_file_path += "TREE_"
                new_file_path += t
                new_file_path += "_"
                new_file_path += time
                new_file_path += "_"
                if AM: 
                    new_file_path += "AM"
                else:
                    new_file_path += "PM"
                new_file_path += file[file.rfind('.'):]
                file_name_modify(dbx,file,new_file_path)   

        end = Time.perf_counter()
        print(f"Lap Time: {(end - lap)/60}:{(end-lap)%60}")
        print(f"Total Time: {int((end - start)/3600)}:{int((end - start)/60)}:{(end-start)%60}")
        # folder_path = t
        # if not os.path.exists(folder_path):
        #     os.makedirs(folder_path)
        # file_names, client_modified = dropbox_files(dbx, "/TREE-DATA/" + str(t))
        # local_path = r"C:\Users\Arvind Rathnashyam\source\tree_identification"
        # for file in file_names:
        #     if "img" in file or "IMG" in file:
        #         new_file =  file_name_parse(file)
        #         file_download(dbx, f"{file}", f"{new_file}")
        #         time = get_exif_data(f"{new_file}")
        #         if time != "":
        #             time = exif_parse_time(time)
        #             print(f"{file}: {time}")
        #             last_index = file.rfind('/')
        #             new_file_path = file[:last_index+1]
        #             new_file_path += time
        #             new_file_path += file[file.rfind('.'):]
        #             dt = str_to_datetime(time)
        #             time_match = True
        #             while time_match:
        #                 if not file_name_modify(dbx, file, new_file_path):
        #                     time_match = True
        #                     dt = dt + timedelta(seconds = 1)
        #                     time = dropbox_parse_time(dt)
        #                     new_file_path = file[:last_index+1]
        #                     new_file_path += time
        #                     new_file_path += file[file.rfind('.'):]
        #                 else:
        #                     time_match = False 
        
    # for t in tree_nums:
    #     lap = Time.perf_counter()
    #     file_names, client_modified = dropbox_files(dbx, "/TREE-DATA/" + str(t))
    #     local_path = r"C:\Users\Arvind Rathnashyam\source\tree_identification"
    #     new_path = r'\test'
    #     new_path = str(t) + new_path
    #     if not os.path.exists(new_path):
    #         os.makedirs(new_path)
    #     i = 0
    #     for file in file_names:
    #         time = ""
    #         print(f"filename: {file}")
    #         #print(file[file.rfind('.'):])
    #         new_file = file_name_parse(file)
    #         #print(new_file)
    #         #create the file locally
    #         t = open(f'{new_file}', "w+").close()
    #         windows_file = new_file
    #         #go to windows file standards
    #         new_file = new_file.replace('\\','/')
    #         file_download(dbx, f"{file}", f"{new_file}")
    #         time = get_exif_data(f"{new_file}")
    #         google_tree_num = new_file.split('/')[0]
    #         google_tree_name = new_file.split('/')[1]
    #         word = ""
    #         if time == "":
    #             time = get_google_time(google_tree_num, google_tree_name)
    #             if time != "":
    #                 word = "google"
    #             else:
    #                 word = "dropbox"
    #                 time = dropbox_parse_time(client_modified[i])
    #         else:
    #             time = exif_parse_time(time)
    #             change_google_time(google_tree_num, google_tree_name, time+file[file.rfind('.'):])
    #             word = "exif"

    #         last_index = file.rfind('/')
    #         new_file_path = file[:last_index+1]
    #         new_file_path += time
    #         new_file_path += file[file.rfind('.'):]

    #         new_windows_file = windows_file[:windows_file.rfind('\\')+1]
    #         new_windows_file += time + file[file.rfind('.'):]
    #         #os.rename(windows_file, new_windows_file)

    #         file_name_modify(dbx,file,new_file_path)
            
    #         print(f"{i:3} - {word:10}: {time}")
    #         i += 1
        
        

        

if __name__ == "__main__":
    main()

