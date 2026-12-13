#(Semi-Automatic Tree Segmentation)_Panel.py
#Arvind Rathnashyam
#6/21/2022

import os
import tkinter as tk
from tkinter.filedialog import askdirectory
from PIL import Image, ImageTk
import numpy as np
from functools import partial
from SATS_Algorithm import Algorithm
import matplotlib.pyplot as plt 
import matplotlib 
import scipy.spatial.distance as SSD
import cv2
#import winsound

class Panel: 
    #initialize the tkinter
    def __init__(self, root):
        self.algo = Algorithm()
        #create canvas
        self.i = 0
        self.root = root
        self.root.title('Semi-automatic Fine Structure Segmentation')
        self.root.geometry('1920x1080')
        self.flood = set()
        self.flood_steps = []
        self.kmeans_fg = []
        self.kmeans_border = []
        self.kmeans_bg = []
        self.kmeans = []
        self.kmeans_labels = []
        self.kmeans_radios = []
        self.kmeans_selections = []
        self.canny_edges = []
        self.drawn_bounding = False
        self.bounding = set()
        self.bounding_pixels = []
        self.unknown = set()
        self.unknown_pixels = []
        self.prev_point = None
        self.gmm_done = False
        self.brush = tk.StringVar()
        self.brush.set('draw')
        self.img_panel_left = tk.Label(self.root)
        self.img_panel_right = tk.Label(self.root)
        # self.img_bounding_panel = tk.Label(self.root)
        # self.img_unknown_panel = tk.Label(self.root)
        # self.img_gmm_panel = tk.Label(self.root)
        # self.img_panel_two = tk.Label(self.root)
        
        self.final_img = None
        self.final_img_fg = None
        self.mask = None
        self.mask_fg = None

        vcmd = (self.root.register(self.callback))

        self.radius = tk.StringVar()
        self.radius.set('4')
        radius_entry = tk.Entry(self.root, textvariable=self.radius, validate='all', validatecommand=(vcmd, '%P')) 
        radius_entry.place(x=750, y=750)

        self.brush_mode = tk.OptionMenu(self.root, self.brush, *['draw', 'erase'])
        self.brush_mode.place(x=750,y=775)
                
        #create upload dir button
        upload_text = tk.StringVar()
        upload_text.set("Upload Folder")
        upload_btn = tk.Button(self.root,textvariable=upload_text,command=lambda:self.open_dir(),height=2, width=15)
        upload_btn.place(x=350,y=850)
        #upload_btn.grid(column=1,row=4)

        #create kmeans button
        kmeans_text = tk.StringVar()
        kmeans_text.set("KMeans")
        kmeans_btn = tk.Button(self.root,textvariable=kmeans_text,command=lambda:self.algo.apply_kmeans()(),height=2,width=22)
        kmeans_btn.place(relx=0.85,y=25)

        #create canny edge button
        canny_edge_text = tk.StringVar()
        canny_edge_text.set("Canny Edge Detection")
        canny_edge_btn = tk.Button(self.root,textvariable=canny_edge_text,command=lambda:self.algo.apply_canny_edge(),height=2,width=22)
        canny_edge_btn.place(relx=0.85,y=125)

        #Gaussian Mixture Model button
        gmm_text = tk.StringVar()
        gmm_text.set("Gaussian Mixture Models")
        gmm_btn = tk.Button(self.root,textvariable=gmm_text,command=lambda:self.algo.gmm(),height=2,width=22)
        gmm_btn.place(relx=0.85,y=225)

        #Bounding Area Button 
        bounding_text = tk.StringVar()
        bounding_text.set("Confirm Bounding Area")
        bounding_btn = tk.Button(self.root, textvariable=bounding_text,command=self.confirm_bounding(),height=2,width=22)
        bounding_btn.place(relx=0.85,y=325)

        #undo button
        undo_text = tk.StringVar()
        undo_text.set("Undo")
        undo_btn = tk.Button(self.root,textvariable=undo_text,command=lambda:self.undo_flood(), height=2,width=22)
        undo_btn.place(relx=0.85, y=425)

        #create save button
        save_text = tk.StringVar()
        save_text.set("Save")
        save_btn = tk.Button(self.root,textvariable=save_text,command=lambda:self.save(),height=2,width=22)
        save_btn.place(relx=0.85,y=650)

    def callback(self, P):
        if (str.isdigit(P) and int(P) >= 0 and int(P) <= 50) or P == "":
            return True
        else:
            return False
    # returns white or black depending on luminosity for text
    def get_fg(self, bg: tuple):
        r,b,g = bg
        y = 0.2126*r + 0.7152*g + 0.0722*b
        if y < 140:
            return "#ffffff"
        else:
            return "#000000"

    def rgb_to_hex(self, rgb: tuple):
        return "#%02x%02x%02x" % rgb 

    def get_pixel(self, width: int, x: int, y:int) -> tuple:
        return self.pix_val[y*width + x]
    
    def gp(self, pix_val, width, x, y) -> tuple:
        return pix_val[y*width + x]

    #args show before event when using partial
    def left_click(self, event):
        # print("event: left_click")
        # print(f"x: {event.x}, y: {event.y}")
        pixel_box = tk.Text(self.root, height=2,width=25,padx=15,pady=15)
        pixel_box.insert(1.0, f"x: {event.x}, y: {event.y}\n")

        self.pix_val = self.img.getdata()
        width, height = self.img.size
        #fix bug that is allowing event.x and event.y to go past 600x800
        pixel = self.get_pixel(width, event.x, event.y)
        pixel_box.insert(2.0,f"pixel: {pixel}")
        pixel_box.place(x=750,y=25,width=200)

        #display pixel color
        self.pixel_label = tk.Label(self.root,bg=f"{self.rgb_to_hex(pixel)}", fg="black")
        self.pixel_label.place(x=750,y=100,width=200,height=25)

        pixels = self.algo.flood_fill(event.x, event.y)
        for pix in pixels:
            self.flood.add(pix)
        self.flood_steps.append(pixels)
        self.update_image_flood(pixels)

    def update_kmeans(self):
        x_t = 750
        y_t = 25
        i = 0
        space = 35
        for j in range(len(self.kmeans_labels)):
            self.kmeans_labels[j].destroy()
            self.kmeans_radios[j].destroy()
        self.kmeans_labels = []
        self.kmeans = []
        self.kmeans_radios = []
        self.kmeans_selections = []
        for kmean in self.kmeans_fg:
            background = f"{self.rgb_to_hex(kmean)}"
            foreground = self.get_fg(kmean)
            self.kmeans_labels.append(tk.Label(self.root,bg=background,fg=foreground,text=str(kmean)))
            self.kmeans_labels[i].place(x=x_t,y=y_t,width=100,height=25)
            # self.kmeans_labels[i].bind("<Button-1>", partial(self.remove_kmean, i))
            # self.kmeans_labels[i].bind("<Button-3>", partial(self.change_kmean_status,i))
            self.kmeans.append(kmean)
            radiogroup = tk.Frame(self.root)
            selection = tk.StringVar()
            r_fg = tk.Radiobutton(radiogroup, text='FG', value='FG', variable=selection, command=self.change_kmean_radio)
            r_leaf = tk.Radiobutton(radiogroup, text='Leaf', value='Leaf', variable=selection, command=self.change_kmean_radio)
            r_bg = tk.Radiobutton(radiogroup, text='BG', value='BG', variable=selection, command=self.change_kmean_radio)
            selection.set('FG')
            r_fg.grid(row=0,column=0)
            r_leaf.grid(row=0,column=2)
            r_bg.grid(row=0,column=1)
            # radiogroup.bind("<Button-1>", partial(self.change_kmean_radio,i))
            radiogroup.place(x=x_t + 110, y=y_t)
            self.kmeans_radios.append(radiogroup)
            self.kmeans_selections.append(selection)
            i = i + 1
            y_t = y_t + space
        # x_b = 750
        # y_b = 800
        for kmean in self.kmeans_bg:
            background = f"{self.rgb_to_hex(kmean)}"
            foreground = self.get_fg(kmean)
            self.kmeans_labels.append(tk.Label(self.root,bg=background,fg=foreground,text=str(kmean)))
            self.kmeans_labels[i].place(x=x_t,y=y_t,width=100,height=25)
            # self.kmeans_labels[i].bind("<Button-1>", partial(self.remove_kmean, i))
            # self.kmeans_labels[i].bind("<Button-3>", partial(self.change_kmean_status,i))
            self.kmeans.append(kmean)
            radiogroup = tk.Frame(self.root)
            selection = tk.StringVar()
            r_fg = tk.Radiobutton(radiogroup, text='FG', value='FG', variable=selection, command=self.change_kmean_radio)
            r_leaf = tk.Radiobutton(radiogroup, text='Leaf', value='Leaf', variable=selection, command=self.change_kmean_radio)
            r_bg = tk.Radiobutton(radiogroup, text='BG', value='BG', variable=selection, command=self.change_kmean_radio)
            selection.set('BG')
            r_fg.grid(row=0,column=0)
            r_leaf.grid(row=0,column=2)
            r_bg.grid(row=0,column=1)
            # radiogroup.bind("<Button-1>", partial(self.change_kmean_radio,i))
            radiogroup.place(x=x_t + 110, y=y_t)
            self.kmeans_radios.append(radiogroup)
            self.kmeans_selections.append(selection)
            i = i + 1
            y_t = y_t + space
        # x_border = x_b
        # y_border = 800 + space
        for kmean in self.kmeans_border:
            background = f"{self.rgb_to_hex(kmean)}"
            foreground = self.get_fg(kmean)
            self.kmeans_labels.append(tk.Label(self.root,bg=background,fg=foreground,text=str(kmean)))
            self.kmeans_labels[i].place(x=x_t,y=y_t,width=100,height=25)
            # self.kmeans_labels[i].bind("<Button-1>", partial(self.remove_kmean, i))
            # self.kmeans_labels[i].bind("<Button-3>", partial(self.change_kmean_status,i))
            self.kmeans.append(kmean)
            radiogroup = tk.Frame(self.root)
            selection = tk.StringVar()
            r_fg = tk.Radiobutton(radiogroup, text='FG', value='FG', variable=selection, command=self.change_kmean_radio)
            r_leaf = tk.Radiobutton(radiogroup, text='Leaf', value='Leaf', variable=selection, command=self.change_kmean_radio)
            r_bg = tk.Radiobutton(radiogroup, text='BG', value='BG', variable=selection, command=self.change_kmean_radio)
            selection.set('Leaf')
            r_fg.grid(row=0,column=0)
            r_leaf.grid(row=0,column=2)
            r_bg.grid(row=0,column=1)
            # radiogroup.bind("<Button-1>", partial(self.change_kmean_radio,i))
            radiogroup.place(x=x_t + 110, y=y_t)
            self.kmeans_radios.append(radiogroup)
            self.kmeans_selections.append(selection)
            i = i + 1
            y_t = y_t + space
        self.algo.kmeans = self.kmeans
        if self.gmm_done:
            self.update_gmm_colors()
    
    def change_kmean_status(self, i, event):
        k = self.kmeans[i]
        if k in self.kmeans_fg:
            self.kmeans_fg.remove(k)
            self.kmeans_bg.append(k)
        elif k in self.kmeans_bg:
            self.kmeans_bg.remove(k)
            self.kmeans_border.append(k)
        else:
            self.kmeans_border.remove(k)
            self.kmeans_fg.append(k)
        self.update_kmeans()
    
    def change_kmean_radio(self):
        for i in range(len(self.kmeans)):
            k = self.kmeans[i]
            selection = self.kmeans_selections[i].get()
            if k in self.kmeans_fg and selection != 'FG':
                self.kmeans_fg.remove(k)
                if selection == 'Leaf':    
                    self.kmeans_border.append(k)
                else:
                    self.kmeans_bg.append(k)
                break
            elif k in self.kmeans_border and selection != 'Leaf':
                self.kmeans_border.remove(k)
                if selection == 'FG':    
                    self.kmeans_fg.append(k)
                else:
                    self.kmeans_bg.append(k)
                break
            elif k in self.kmeans_bg and selection != 'BG':
                self.kmeans_bg.remove(k)
                if selection == 'FG':    
                    self.kmeans_fg.append(k)
                else:
                    self.kmeans_border.append(k)
                break
        self.update_kmeans()
        
    
    def left_click_bounding(self, event):
        self.cursor_x = event.x
        self.cursor_y = event.y

    def left_click_unknown(self, event):
        self.cursor_x = event.x
        self.cursor_y = event.y

    def left_click_remove_prev(self, event):
        # print("event: left_click mouse release")
        self.img_panel_left.destroy()
        self.prev_point = None
        return
    
    def left_click_bounding_draw(self, event):
        # print(f"left_click bounding x: {event.x}, y: {event.y}")
        if event.x > 599 or event.x < 0 or event.y < 0 or event.y > 799:
            self.left_click_remove_prev(event)
            return
        x = event.x 
        y = event.y
        if self.prev_point == None:
            self.prev_point = (x,y)
            return
        points = self.algo.xiaoline(self.prev_point[0], self.prev_point[1],x,y)

        #draw a circle around the cursor
        circle_points = []
        for point in points:
            x = point[0]
            y = point[1]
            r = int(self.radius.get())
            min_x = (x-r) if (x-r) >= 0 else 0
            max_x = (x+r) if (x+r) < 600 else 599
            min_y = (y-r) if (y-r) >= 0 else 0
            max_y = (y+r) if (y+r) < 800 else 799
            #loop through all points in square and check if in inscribed circle
            for i in range(min_x, max_x+1):
                for j in range(min_y, max_y+1):
                    x_a = abs(i - x)
                    y_a = abs(j - y)
                    dist = (x_a**2 + y_a**2) ** 0.5
                    if dist <= r:
                        if self.brush.get() == 'draw':
                            self.bounding.add((i,j))
                            self.bounding_pixels.append(self.gp(self.pix_val_orig,600,i,j))
                            circle_points.append((i,j))
                        else:
                            if (i,j) in self.bounding:
                                self.bounding.remove((i,j))
                                self.bounding_pixels.remove(self.gp(self.pix_val_orig,600,i,j))
                                self.img.putpixel((i, j), self.gp(self.pix_val_orig,600,i,j))
        # print(f"bounding size: {len(self.bounding)}")
        self.update_image_bounding(circle_points)
        self.prev_point = (event.x,event.y)

    def left_click_unknown_draw(self, event):
        # print(f"left_click bounding x: {event.x}, y: {event.y}")
        if event.x > 599 or event.x < 0 or event.y < 0 or event.y > 799:
            self.left_click_remove_prev(event)
            return
        x = event.x 
        y = event.y
        if self.prev_point == None:
            self.prev_point = (x,y)
            return
        points = self.algo.xiaoline(self.prev_point[0], self.prev_point[1],x,y)

        pix_val = self.algo.gmm_img.getdata()
        width,height = self.algo.gmm_img.size

        #draw a circle around the cursor
        circle_points = []
        for point in points:
            x = point[0]
            y = point[1]
            r = int(self.radius.get())
            min_x = (x-r) if (x-r) >= 0 else 0
            max_x = (x+r) if (x+r) < 600 else 599
            min_y = (y-r) if (y-r) >= 0 else 0
            max_y = (y+r) if (y+r) < 800 else 799
            #loop through all points in square and check if in inscribed circle
            for i in range(min_x, max_x+1):
                for j in range(min_y, max_y+1):
                    pixel = self.gp(pix_val, width, i, j)
                    if pixel not in self.kmeans_fg and pixel not in self.kmeans_border:
                        continue
                    x_a = abs(i - x)
                    y_a = abs(j - y)
                    dist = (x_a**2 + y_a**2) ** 0.5
                    if dist <= r:
                        if self.brush.get() == 'draw':
                            self.unknown.add((i,j))
                            self.unknown_pixels.append(self.gp(self.pix_val_orig,600,i,j))
                            circle_points.append((i,j))
                        else:
                            if (i,j) in self.unknown:
                                self.unknown.remove((i,j))
                                self.unknown_pixels.remove(self.gp(self.pix_val_orig,600,i,j))
                                self.final_img.putpixel((i, j), self.gp(self.pix_val_orig,600,i,j))
        # print(f"bounding size: {len(self.bounding)}")

        self.update_image_unknown(circle_points)
        self.prev_point = (event.x,event.y)

    def left_click_add_kmean(self, event):
        if self.gmm_done:
            return
        print("Event: Left Click - Add Kmean")
        print(f"x: {event.x}, y: {event.y}")

        pix_val = self.img_two.getdata()
        width,height= self.img_two.size

        pixel_box = tk.Text(self.root, height=2,width=25,padx=15,pady=15)
        pixel_box.insert(1.0, f"x: {event.x}, y: {event.y}\n")
        pixel = self.gp(pix_val, width, event.x, event.y)
        pixel_box.insert(2.0,f"pixel: {pixel}")
        pixel_box.place(x=750,y=25,width=200)

        self.pixel_label = tk.Label(self.root,bg=f"{self.rgb_to_hex(pixel)}", fg="black")
        self.pixel_label.place(x=750,y=100,width=200,height=25)
        
        pixel = self.gp(pix_val,width,event.x,event.y)
        if len(self.kmeans) < 25 and pixel not in self.kmeans:
            self.kmeans_fg.append(pixel)
            self.kmeans.append(pixel)
            self.update_kmeans()
        else:
            print("Cannot exceed 10 user-selected kmeans")

    def remove_kmean(self, index, event):
        if not self.gmm_done:
            k = self.kmeans[index]
            if k in self.kmeans_fg:
                self.kmeans_fg.remove(k)
            elif k in self.kmeans_bg:
                self.kmeans_bg.remove(k)
            else:
                self.kmeans_border.remove(k)
            self.kmeans.pop(index)
            self.kmeans_labels[index].destroy()
            self.kmeans_labels.pop(index)
            self.update_kmeans()

    def disp_image_flood_steps(self):
        self.img = Image.open(self.image_path)
        self.pix_val = self.img.getdata()
        self.algo.set_img(self.image_path)

        width, height = self.cv_img.size
        self.cv_pix_val = self.cv_img.getdata()
        white = (255,255,255)
        pink = (255,192,203)
        #first put the white canny edges
        for pixel in self.canny_edges:
            self.img.putpixel(pixel, white)
        #then overlay with the flood
        for step in self.flood_steps:
            for pixel in step:
                self.img.putpixel((pixel[1], pixel[0]), pink)
        self.disp_image_non_path()

    def undo_flood(self):
        if len(self.flood_steps) > 0:
            self.flood_steps.pop()
            self.disp_image_flood_steps()
        return

    def right_click(self, event):
        global right
        print("event: right_click")
        print(f"x: {event.x}, y: {event.y}")
        kmean_box = tk.Text(self.root, height=2,width=25,padx=15,pady=15)
        kmean_box.insert(1.0, f"x: {event.x}, y: {event.y}\n")
        
        pix_val = self.kmeans_img.getdata()
        width,height = self.img.size
        kmean_pixel = self.gp(pix_val,width,event.x,event.y)
        kmean_box.insert(2.0,f"kmean: {kmean_pixel}")
        kmean_box.place(x=750,y=25)
        #kmean_box.grid(column=5,row=1)

        pixels = self.algo.kmean_fill(event.x, event.y, kmean_pixel)

        for pix in pixels:
            self.flood.add(pix)
        self.flood_steps.append(pixels)
        self.update_image_flood(pixels)

    def middle_click(self, event):
        print("event: middle_click")
        print(f"x: {event.x}, y: {event.y}")
        self.x_1 = event.x
        self.y_1 = event.y
    
    def middle_release(self, event):
        print("event: middle_release")
        print(f"x: {event.x}, y: {event.y}")
        self.x_2 = event.x
        self.y_2 = event.y
        
        pixels = self.algo.kmeans_rect(self.x_1, self.y_1, self.x_2, self.y_2)

        for pix in pixels:
            self.flood.add(pix)
        self.flood_steps.append(pixels)
        self.update_image_flood(pixels)

    def update_image_bounding(self, pixels):
        red = (255,0,0)
        for pixel in pixels:
            self.img.putpixel((pixel[0],pixel[1]),red)
        self.disp_image_bounding()
    
    def update_image_unknown(self, pixels):
        for pixel in pixels:
            rgb = self.gp(self.pix_val_orig, 600, pixel[0], pixel[1])
            self.final_img.putpixel((pixel[0],pixel[1]), (int(0.3*rgb[0]),int(0.3*rgb[1]),int(0.3*rgb[2])))
        self.disp_image_unknown()

    def update_image_flood(self, pixels):
        pink = (255,192,203)
        for pixel in pixels:
            self.img.putpixel((pixel[1],pixel[0]),pink)
        self.disp_image_non_path()

    def reset(self):
        self.bounding = set()
        self.kmeans = []
        self.kmeans_fg = []
        self.kmeans_bg = []
        self.kmeans_border = []
        self.unknown = set()
        self.unknown_pixels = []
        self.update_kmeans()
        self.prev_point = None
        self.foreground = []
        self.gmm_done = False

    #traverse to previous image
    def prev_img(self):
        self.reset()
        if self.i > 0: 
            self.i = self.i - 1
        print(f"previous - i: {self.i}")
        self.disp_image()

    #traverse to next image
    def next_img(self):
        self.reset()
        if self.i < len(self.images) - 1:
            self.i = self.i + 1
        print(f"next - i: {self.i} file: {self.images[self.i]}")
        self.disp_image()

    #displays the image on the panel based on folder
    def disp_image(self):
        self.image_path = os.path.join(self.dir, self.images[self.i])
        self.img = Image.open(self.image_path)
        self.img_orig = self.img.copy()
        self.pix_val_orig = self.img_orig.getdata()
        self.pix_val = self.img.getdata()
        self.algo.set_img(self.image_path)
        img_tk = ImageTk.PhotoImage(self.img)

        # self.img_panel_left.destroy()
        self.img_panel_left = tk.Label(self.root, image=img_tk)
        self.img_panel_left.image = img_tk
        
        #self.img_panel_left.grid(column=1, row=0)
        self.img_panel_left.place(x=100,y=25)
        self.img_panel_left.bind("<Button-1>", self.left_click_bounding)
        self.img_panel_left.bind("<B1-Motion>",self.left_click_bounding_draw)
        self.img_panel_left.bind("<ButtonRelease-1>",self.left_click_remove_prev)
        self.img_panel_left.bind("<Button-3>", self.right_click_fill_bound)
        self.algo.edge_debug()
    
    def disp_image_non_path(self):
        img_tk = ImageTk.PhotoImage(self.img)

        self.img_panel_left.destroy()
        self.img_panel_left = tk.Label(self.root, image=img_tk)
        self.img_panel_left.image = img_tk
        
        self.img_panel_left.place(x=100,y=25)
        #self.img_panel.grid(column=1, row=0)
        self.img_panel_left.bind("<Button-1>", self.left_click)
        self.img_panel_left.bind("<ButtonPress-2>", self.middle_click)
        self.img_panel_left.bind("<ButtonRelease-2>", self.middle_release)
        self.img_panel_left.bind("<B3-Motion>", self.right_click)
    
    def disp_image_bounding(self):
        img_tk = ImageTk.PhotoImage(self.img)

        # self.img_panel_left.destroy()
        self.img_panel_left = tk.Label(self.root, image=img_tk)
        self.img_panel_left.image = img_tk

        self.img_panel_left.place(x=100,y=25)
        #self.img_panel.grid(column=1, row=0)
        self.img_panel_left.bind("<Button-1>", self.left_click_bounding)
        self.img_panel_left.bind("<B1-Motion>",self.left_click_bounding_draw)
        self.img_panel_left.bind("<ButtonRelease-1>",self.left_click_remove_prev)
        self.img_panel_left.bind("<Button-3>", self.right_click_fill_bound)

    def disp_image_unknown(self):
        img_tk = ImageTk.PhotoImage(self.final_img)

        # self.img_panel_left.destroy()
        self.img_panel_left = tk.Label(self.root, image=img_tk)
        self.img_panel_left.image = img_tk

        self.img_panel_left.place(x=100,y=25)
        #self.img_panel.grid(column=1, row=0)
        self.img_panel_left.bind("<Button-1>", self.left_click_unknown)
        self.img_panel_left.bind("<B1-Motion>",self.left_click_unknown_draw)
        self.img_panel_left.bind("<ButtonRelease-1>",self.left_click_remove_prev)

    def disp_image_two(self, img):
        img_tk = ImageTk.PhotoImage(img)

        self.img_panel_right.destroy()
        self.img_panel_right = tk.Label(self.root,image=img_tk)
        self.img_panel_right.image = img_tk
        
        self.img_panel_right.place(x=1000, y=25)
        #self.img_panel_two.bind("<Button-1>",self.left_click_add_kmean)

    def remove_kmeans(self):
        self.kmeans = []
        self.kmeans_bg = []
        self.kmeans_fg = []
        self.kmeans_border = []
        self.kmeans_selections = []
        for j in range(len(self.kmeans_labels)):
            self.kmeans_labels[j].destroy()
            self.kmeans_radios[j].destroy()
    
    ''' user differentiates fg from bg in gmm image '''
    def gmm_fg_bg(self):
        self.img_panel_left.destroy()
        self.remove_kmeans()
        kmeans_orig = self.algo.clusters
        self.kmeans = []
        for kmean in kmeans_orig:
            p = kmean
            if (p[0],p[1],p[2]) not in self.kmeans_fg:
                self.kmeans_fg.append((p[0],p[1],p[2]))
        
        self.update_kmeans()
        self.update_gmm_colors()
        # winsound.Beep(440,500)
    
    ''' changes all the background colors to dark shaded '''
    def update_gmm_colors(self):
        new_img = Image.new("RGB", (600,800),(255,255,255))
        self.mask = Image.new("RGB", (600,800), (0,0,0))
        self.mask_fg = Image.new("RGB", (600,800), (0,0,0))
        self.final_img_fg = Image.new("RGB", (600,800),(255,255,255))

        pix_val = self.algo.gmm_img.getdata()
        width,height = self.algo.gmm_img.size

        for (i,j) in self.foreground:
            pixel = self.gp(pix_val,width,i,j)
            pixel2 = self.gp(self.pix_val_orig,width,i,j)
            if pixel in self.kmeans_bg:
                rgb = pixel
                new_rgb = (int(0.3*rgb[0]),int(0.3*rgb[1]),int(0.3*rgb[2]))
                self.algo.img_kmeans.putpixel((i,j), new_rgb)
                self.mask.putpixel((i,j), (0,0,0))
            elif pixel in self.kmeans_fg:
                rgb = pixel
                self.algo.img_kmeans.putpixel((i,j),rgb)
                if (i,j) in self.unknown:
                    new_img.putpixel((i,j), (int(0.3*pixel2[0]),int(0.3*pixel2[1]),int(0.3*pixel2[2])))
                    self.mask.putpixel((i,j), (180,180,180))
                else:
                    new_img.putpixel((i,j),self.gp(self.pix_val_orig,width,i,j))
                    self.final_img_fg.putpixel((i,j),self.gp(self.pix_val_orig,width,i,j))
                    self.mask.putpixel((i,j), (255,255,255))
                    self.mask_fg.putpixel((i,j), (255,255,255))
            elif pixel in self.kmeans_border:
                rgb = pixel
                self.algo.img_kmeans.putpixel((i,j),rgb)
                new_img.putpixel((i,j),self.gp(self.pix_val_orig,width,i,j))
                self.mask.putpixel((i,j), (128,128,128))

        self.disp_image_gmm_save(new_img)
        self.final_img = new_img
        self.disp_image_two(self.algo.img_kmeans)
        return

    def disp_image_gmm_save(self, img):
        img_tk = ImageTk.PhotoImage(img)

        self.img_panel_left.destroy()
        self.img_panel_left = tk.Label(self.root, image=img_tk)
        self.img_panel_left.image = img_tk
        
        self.img_panel_left.place(x=100,y=25)

        self.img_panel_left.bind("<Button-1>", self.left_click_unknown)
        self.img_panel_left.bind("<B1-Motion>",self.left_click_unknown_draw)
        self.img_panel_left.bind("<ButtonRelease-1>",self.left_click_remove_prev)
        #self.img_panel.grid(column=1, row=0)

    def upload_kmeans(self, kmeans_image):
        self.kmeans_img = Image.fromarray(kmeans_image)
        width,height = self.kmeans_img.size
        img_tk = ImageTk.PhotoImage(self.kmeans_img)

        self.img_panel = tk.Label(self.root, image=img_tk)
        self.img_panel.image = img_tk
        #self.img_panel.grid(column=1, row=0)
        self.img_panel.place(x=100,y=25)

        self.img_panel.bind("<Button-1>", self.left_click_add_kmean)

    def upload_canny(self, cv_image):
        self.canny_edges = []
        self.cv_img = Image.fromarray(cv_image)
        width, height = self.cv_img.size
        self.cv_pix_val = self.cv_img.getdata()
        white = (255,255,255)
        pink = (255,192,203)
        for i in range(width):
            for j in range(height):
                if self.gp(self.cv_pix_val, width, i, j) == 255:
                    self.canny_edges.append((i,j))
                    self.img.putpixel((i,j), white)
        img_tk = ImageTk.PhotoImage(self.img)
        
        self.img_panel = tk.Label(self.root, image=img_tk)
        self.img_panel.image = img_tk
        
        #self.img_panel.grid(column=1, row=0)
        self.img_panel.place(x=100,y=25)
        self.img_panel.bind("<Button-1>", self.left_click)
        self.img_panel.bind("<ButtonPress-2>", self.middle_click)
        self.img_panel.bind("<ButtonRelease-2>", self.middle_release)
        self.img_panel.bind("<B3-Motion>", self.right_click)

    #open dir from user
    def open_dir(self):
        self.i = 0
        self.dir = askdirectory(parent=self.root,title="choose a dir")
        if self.dir:
            print(f"directory: {self.dir}")
        #get all images in dir
        self.images = os.listdir(self.dir)
        #open image on the gui
        self.disp_image()
        #prev and next button to iter through directory
        prev_text = tk.StringVar()
        prev_text.set("Previous")
        prev_btn = tk.Button(self.root,textvariable=prev_text,
            command=lambda:self.prev_img(),height=2,width=15)
        #prev_btn.grid(column=0,row=4)
        prev_btn.place(x=100,y=850)

        next_text = tk.StringVar()
        next_text.set("Next")
        next_btn = tk.Button(self.root,textvariable=next_text,
            command=lambda:self.next_img(),height=2)
        next_btn.place(x=575,y=850,width=125)
        #next_btn.grid(column=2,row=4)
    

    #save image modifications
    def save(self): 
        self.update_gmm_colors()
        for (i,j) in self.unknown:
            if (i,j) in self.foreground:
                self.final_img.putpixel((i,j), self.gp(self.pix_val_orig, 600, i, j))
        self.save_dir = askdirectory(parent=self.root,title="choose a dir")
        if self.save_dir:
            print(f"Save directory: {self.save_dir}")
            #self.save_path = os.path.join(self.dir, self.images[self.i])
            self.save_path = self.save_dir + "/" + self.images[self.i]
            print(f"Save path: {self.save_path}")

            #image_path = os.path.join(self.dir, self.images[self.i])
            temp_img = Image.open(self.image_path)
            width,height = temp_img.size
            pix_val = temp_img.getdata()

            new_img = Image.new("RGB", (600,800),(255,255,255))

            #fix this to the flood steps when undo is fully implemented
            for pixel in self.flood:
                #print(pixel)
                new_img.putpixel((pixel[1],pixel[0]), self.gp(pix_val, width,pixel[1],pixel[0]))
            
            # self.final_img.save(self.save_path)
            cv2.imwrite(self.save_path, cv2.cvtColor(np.asarray(self.final_img), cv2.COLOR_RGB2BGR))
            fg_save_path = self.save_path.split('.')[0] + "_fg." + self.save_path.split('.')[1]
            cv2.imwrite(fg_save_path, cv2.cvtColor(np.asarray(self.final_img_fg), cv2.COLOR_RGB2BGR))
            mask_save_path = self.save_path.split('.')[0] + "_mask." + self.save_path.split('.')[1]
            cv2.imwrite(mask_save_path, np.asarray(self.mask)) 
            mask_fg_save_path = self.save_path.split('.')[0] + "_mask_fg." + self.save_path.split('.')[1]
            cv2.imwrite(mask_fg_save_path, np.asarray(self.mask_fg))
            
    
    # fill the bounding box when the user right clicks
    def right_click_fill_bound(self, event):
        self.foreground = set()
        print(f"Event: fill bound x: {event.x}, y: {event.y}")
        self.foreground = set(self.algo.flood_fill_bound(event.x,event.y))
        print(f"foreground size: {len(self.foreground)}")
        for pixel in self.foreground:
            rgb = self.gp(self.img.getdata(),self.img.size[0],pixel[0],pixel[1])
            red = rgb[0]
            red += 100
            if red > 255:
                red = 255
            new_rgb = (red,rgb[1],rgb[2])
            self.img.putpixel(pixel,new_rgb)
        self.disp_image_bounding()

        self.img_two = Image.open(self.image_path)
        pv = self.img_two.getdata()
        '''colors of the foreground'''
        self.fg_rgb = []
        
        for i in range(600):
            for j in range(800):
                if (i,j) not in self.foreground:
                    rgb = self.gp(pv,600,i,j)
                    new_rgb = (int(0.3*rgb[0]),int(0.3*rgb[1]),int(0.3*rgb[2]))
                    self.img_two.putpixel((i,j),new_rgb)
                else:
                    p = self.gp(pv,600,i,j)
                    self.fg_rgb.append(p)
        self.algo.pixels = self.fg_rgb
        self.disp_image_two(self.img_two)
        self.algo.foreground = self.foreground
        fg_np = np.array(self.fg_rgb)
        M = np.mean(fg_np,axis=0)
        self.algo.M = M
        print(f"Mean: {M}")
        self.cov = np.cov(fg_np,rowvar=0)
        print("covariance")
        print(self.cov)
        self.cov_inv = np.linalg.inv(self.cov)
        print("covariance inverse")
        print(self.cov_inv)
        self.algo.cov_inv = self.cov_inv
        
        temp = fg_np[1] - fg_np[0]
        ssd_m = SSD.mahalanobis(temp, M, self.cov_inv)
        return

    def confirm_bounding(self):
        self.drawn_bounding = False
        return


def main():
    root = tk.Tk()
    panel = Panel(root)
    algo = panel.algo
    algo.panel = panel
    root.mainloop()

if __name__ == "__main__":
    main()