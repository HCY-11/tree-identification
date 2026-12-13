import os
from PIL import Image
import cv2 as cv
import numpy as np
import random
import math
import scipy.spatial.distance as SSD
import colorsys
import matplotlib.pyplot as plt  
from sklearn.mixture import GaussianMixture as GMM
from sklearn.mixture import BayesianGaussianMixture as BGM


class Algorithm: 
    def __init__(self):
        self.kmeans = []
        self.panel = None
        self.cov_inv = None
        self.pixels = None
        self.M = None

    def distance(self, p1, p2):
        return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2 + (p1[2]-p2[2])**2)

    def mahalanobis_dist(self, p1, p2):
        return SSD.mahalanobis(np.subtract(p2,p1), self.M, self.cov_inv)
    
    def rgb_to_hsv(self, p1):
        return colorsys.rgb_to_hsv(p1[0]/255,p1[1]/255,p1[2]/255)

    def hsv_dist(self, p1, p2):
        p1_h = self.rgb_to_hsv(p1)
        p2_h = self.rgb_to_hsv(p2)
        return self.distance(p1_h,p2_h)

    def set_img(self, img_path):
        self.img = cv.imread(img_path)
        self.img_pil = Image.open(img_path)
        #self.img_gray = cv.imread(img_path, 0)
        self.blurred = cv.GaussianBlur(self.img,(5,5),0)
        
    
    def apply_kmeans(self):
        k = 5 
        Z = self.img.reshape((-1,3))
        Z = np.float32(Z)
        criteria = (cv.TERM_CRITERIA_EPS + cv.TERM_CRITERIA_MAX_ITER, 10, 1.0)
        ret,label,center = cv.kmeans(Z,k,None,criteria,10,cv.KMEANS_RANDOM_CENTERS)

        center = np.uint8(center)
        res = center[label.flatten()]
        self.kmeans_img = res.reshape((self.img.shape))

        self.panel.upload_kmeans(self.kmeans_img)

    def average_pixel(self, bucket):
        r = g = b = 0
        for pixel in bucket:
            r = r + pixel[0]
            g = g + pixel[1]
            b = b + pixel[2]
        if len(bucket) > 0:
            r = int(r / len(bucket))
            g = int(g / len(bucket))
            b = int(b / len(bucket))
            return (r,g,b)
        else:
            return (-1,-1,-1)

    def apply_kmeans_pixels(self):
        # if len(self.kmeans) < 5:
        #     return
        self.kmeans = []
        self.kmeans_unchanged = self.kmeans
        self.kmeans_changed = []

        '''make 5 random centers'''
        for i in range(5):
            temp = (random.randint(0,255),random.randint(0,255),random.randint(0,255))
            if temp not in self.kmeans_unchanged:
                self.kmeans_changed.append(temp)

        #get all the unique pixels from the image
        # data = set(self.img_pil.getdata())
        data = self.pixels
        kmean_dict = {}

        #unchanged represents pixels closest to the kmeans that will not be changing
        #changed represents pixels that belong to the kmeans that are changing
        unchanged_pixel_count = 0
        changed_pixels = []

        #unchanged_buckets = [[] for i in range(5)]
        #contains pixels for each changed kmean
        buckets = [[] for i in range(5)]
        
        for pixel in data:
            i = 0
            max = 1000000
            index = 0
            # for kmean in self.kmeans_unchanged:
            #     dist = self.hsv_dist(pixel, kmean)
            #     if dist < max:
            #         index = i
            #         max = dist
            #         kmean_dict[pixel] = index
            #     i = i + 1
            for kmean in self.kmeans_changed:
                dist = self.hsv_dist(pixel, kmean)
                if dist < max:
                    index = i
                    max = dist
                    kmean_dict[pixel] = index
                i = i + 1
            # if index < 5:
            #     unchanged_pixel_count = unchanged_pixel_count + 1
            #     unchanged_buckets[index].append(pixel)
            #else:
            buckets[index].append(pixel)
            changed_pixels.append(pixel)
        print(f"Unchanged pixel count: {unchanged_pixel_count}")
        
        for i in range(len(buckets)):
            self.kmeans_changed[i] = self.average_pixel(buckets[i])
        print(self.kmeans_changed)

        changes = 1
        while(changes > 0):
            changes = 0
            for pixel in changed_pixels:
                dist = 100000
                for kmean in self.kmeans_changed:
                    dist = self.hsv_dist(pixel, kmean)
                    if dist < max:
                        index = i + 5
                        max = dist
                if index != kmean_dict[pixel]:
                    changes = changes + 1
                    buckets[kmean_dict[pixel]-5].remove(pixel)
                    buckets[index-5].append(pixel)
                    kmean_dict[pixel] = index

            for i in range(len(buckets)):
                self.kmeans_changed[i] = self.average_pixel(buckets[i])
            print(self.kmeans_changed)
        
        print("unchanged")
        clusters = []
        # t = 0
        # for bucket in unchanged_buckets:
        #     if len(bucket) > 0:
        #         print(f"{self.average_pixel(bucket)}: {len(bucket)}")
        #     clusters.append(self.average_pixel(bucket))
        #     t = t + 1
        print("changed")
        for bucket in buckets:
            if len(bucket) > 0:
                print(f"{self.average_pixel(bucket)}: {len(bucket)}")
            clusters.append(self.average_pixel(bucket))
            t = t + 1
        
        print(clusters)

        self.img_kmeans = self.panel.img_two.copy()
        width,height = self.img_kmeans.size
        pix_val = self.img_kmeans.getdata()
        for (i,j) in self.foreground:
            pixel = self.panel.gp(pix_val,width,i,j)
            index = kmean_dict[pixel]
            self.img_kmeans.putpixel((i,j), clusters[index])
        
        self.img_kmeans.show()
        self.img_kmeans.save("temp_kmeans.jpg")
        self.panel.disp_image_two(self.img_kmeans)

    def gmm(self):
        data = np.asarray(self.pixels)
        fig = plt.figure(figsize=(15,15))
        ax = fig.add_subplot(111,projection='3d')
        d = data/255
        ax.scatter(data[:,0],data[:,1],data[:,2],c=d)
        #plt.show()
        # gmm on the bounding pixels
        bounding_data = np.asarray(list(self.panel.bounding_pixels))
        bounding_data = bounding_data.reshape((-1,3))
        gmm_bounding = GMM(n_components=15,covariance_type='tied').fit(bounding_data)
        init_centers = gmm_bounding.means_
        print(init_centers)

        # gmm on the image
        data_gmm = data.reshape((-1,3))
        gmm_model = BGM(n_components=len(init_centers),covariance_type='tied').fit(data_gmm)
        gmm_labels = gmm_model.predict(data_gmm)
        M = gmm_model.means_.astype(int)
        print(f"clusters: \n{M}")

        data_gmm = M[gmm_labels] 

        # create bins for the gmm
        self.img_kmeans = self.panel.img_two.copy()
        width,height = self.img_kmeans.size
        pix_val = self.img_kmeans.getdata()
        gmm_dict = {}
        d = data.tolist()
        l = gmm_labels.tolist()
        m = M.tolist()
        self.clusters = m
        for i in range(len(data)):
            gmm_dict[tuple(d[i])] = tuple(m[l[i]])

        for (i,j) in self.foreground:
            pixel = self.panel.gp(pix_val,width,i,j)
            self.img_kmeans.putpixel((i,j),gmm_dict[pixel])
        
        #self.img_kmeans.show()
        self.img_kmeans.save("temp_kmeans.jpg")
        self.panel.disp_image_two(self.img_kmeans)
        self.gmm_img = self.img_kmeans.copy()

        self.panel.gmm_done = True
        self.panel.gmm_fg_bg()
        print('\a')

    def canny_edge(self):
        self.wide = cv.Canny(self.blurred, 10,200)
        #self.mid = cv.Canny(self.blurred,30,150)
        #tight = cv.Canny(self.blurred,240,250)
        #('wide', self.wide)

        kernel = np.ones((2,2))
        self.wide = cv.morphologyEx(self.wide, cv.MORPH_CLOSE,kernel)
        self.panel.upload_canny(self.wide)
  
    def apply_canny_edge(self):
        self.canny_edge()

    def hough_lines(self):
        self.wide = cv.Canny(self.blurred,50,150)
        #cv.imshow('wide', self.wide)
        self.lines = cv.HoughLines(self.wide, 1,np.pi/180,300)
        img = self.img.copy()
        for line in self.lines:
            for rho,theta in line:
                a = np.cos(theta)
                b = np.sin(theta)
                x0 = a*rho
                y0 = b*rho
                x1 = int(x0 + 1000*(-b))
                y1 = int(y0 + 1000*(a))
                x2 = int(x0 - 1000*(-b))
                y2 = int(y0 - 1000*(a))

                cv.line(img, (x1,y1),(x2,y2),(0,0,255),2)
     
        # All the changes made in the input image are finally
        # written on a new image houghlines.jpg
        cv.imwrite('linesDetected.jpg', img)
        #cv.imshow('linesDetected', img)

    #flood fills in a 25x25 box around the point clicked
    def flood_fill(self, y_t, x_t):
        orig_x = x_t
        orig_y = y_t
        flood = []

        self.width = self.img.shape[0]
        self.height = self.img.shape[1]

        max_dist = 50

        visited = set()
        queue = [(orig_x,orig_y)]
        while len(queue) > 0:
            pixel = queue.pop(0)
            if self.wide[pixel[0], pixel[1]] == 0 and pixel not in visited:
                visited.add(pixel)
                x = pixel[0]
                y = pixel[1]
                #if abs(x - orig_x) < max_dist and abs(y - orig_y) < max_dist:
                if len(flood) < 10000:
                    flood.append(pixel)
                    #print(f"x: {abs(x - orig_x)} y: {abs(y-orig_y)}")
                    if x > 0:
                        temp_x = x - 1
                        temp_y = y
                        if (temp_x, temp_y) not in visited:
                            queue.append((temp_x,temp_y))
                    if x < self.width-1:
                        temp_x = x + 1
                        temp_y = y
                        if (temp_x,temp_y) not in visited:
                            queue.append((temp_x, temp_y))
                    if y > 0:
                        temp_x = x
                        temp_y = y - 1
                        if (temp_x, temp_y) not in visited:
                            queue.append((temp_x, temp_y))
                    if y < self.height - 1:
                        temp_x = x
                        temp_y = y + 1
                        if (temp_x, temp_y) not in visited:
                            queue.append((temp_x, temp_y))
            elif self.wide[pixel[0],pixel[1]] == 255  and pixel not in visited:
                visited.add(pixel)
                flood.append(pixel)

        return flood
    
    def flood_fill_bound(self, x_t, y_t):
        pix_val = self.panel.img.getdata()
        pixels = []

        orig_x = x_t
        orig_y = y_t

        self.width = self.img.shape[1]
        self.height = self.img.shape[0]
        queue = [(orig_x, orig_y)]
        visited = set()
        
        while len(queue) > 0:
            #print(len(pixels))
            pixel = queue.pop(0)
            x = pixel[0]
            y = pixel[1]
            pixels.append(pixel)
            red = (255,0,0)
            
            if x > 0:
                temp_x = x - 1
                temp_y = y
                b = (temp_x,temp_y) in self.panel.bounding
                px = self.panel.gp(pix_val,600,temp_x,temp_y)
                if (temp_x, temp_y) not in visited and px != red:
                    visited.add((temp_x,temp_y))
                    queue.append((temp_x,temp_y))
            if x < 599:
                temp_x = x + 1
                temp_y = y
                b = (temp_x,temp_y) in self.panel.bounding
                px = self.panel.gp(pix_val,600,temp_x,temp_y)
                if (temp_x, temp_y) not in visited and px != red:
                    visited.add((temp_x,temp_y))
                    queue.append((temp_x, temp_y))
            if y > 0:
                temp_x = x
                temp_y = y - 1
                b = (temp_x,temp_y) in self.panel.bounding
                px = self.panel.gp(pix_val,600,temp_x,temp_y)
                if (temp_x, temp_y) not in visited and px != red:
                    visited.add((temp_x,temp_y))
                    queue.append((temp_x, temp_y))
            if y < 799:
                temp_x = x
                temp_y = y + 1
                b = (temp_x,temp_y) in self.panel.bounding
                px = self.panel.gp(pix_val,600,temp_x,temp_y)
                if (temp_x, temp_y) not in visited and px != red:
                    visited.add((temp_x,temp_y))
                    queue.append((temp_x, temp_y))
        return pixels

    
    def kmean_fill(self, y_t, x_t, kmean_pixel):
        orig_x = x_t
        orig_y = y_t
        
        dist = 20

        lower_x = orig_x - dist
        lower_y = orig_y - dist
        upper_x = orig_x + dist
        upper_y = orig_y + dist
        if lower_x < 0: lower_x = 0
        if upper_x > 599: upper_x = 599
        if lower_y < 0: lower_y = 0
        if lower_y > 799: lower_y = 799

        kmean_pixels = []

        if kmean_pixel in self.kmeans:
            for i in range(lower_x, upper_x):
                for j in range(lower_y, upper_y):
                    t = tuple(self.kmeans_img[i,j])
                    if t in self.kmeans:
                        kmean_pixels.append((i,j))
        return kmean_pixels

    def kmeans_rect(self, x_1, y_1, x_2, y_2):
        lower_x = min(y_1, y_2)
        upper_x = max(y_1, y_2)
        lower_y = min(x_1, x_2)
        upper_y = max(x_1, x_2)

        rect_pixels = []

        for i in range(lower_x, upper_x):
            for j in range(lower_y, upper_y):
                t = tuple(self.kmeans_img[i,j])
                if t in self.kmeans:
                    rect_pixels.append((i,j))
        return rect_pixels
        
    def convolve(self):
        return

    def edge_debug(self):
        #debugging class 22 image 1 (0-index)
        temp_matrix = []
        for j in range(440,520):
            temp_str = ""
            row = []
            for i in range(190,270):
                p = self.panel.get_pixel(600, i, j)
                temp_str = temp_str + str(p) + " "
                row.append(p)
            temp_matrix.append(row)
        np_arr = np.asarray(temp_matrix)
        temp_img = Image.fromarray(np_arr.astype('uint8'), 'RGB')
        temp_img.save("temp_img.jpg")
        #temp_img.show()

        temp = cv.cvtColor(cv.imread("temp_img.jpg",1), cv.COLOR_BGR2RGB)
        temp_gray = cv.imread("temp_img.jpg", 0)
        R = temp.copy()
        G = temp.copy()
        B = temp.copy()
        R = R[:,:,0]
        G = G[:,:,1]
        B = B[:,:,2]
        # kernel = np.array([[-1,0,1],
        #                    [-2,0,2],
        #                    [-1,0,1]])
        kernel = np.array([[-1,-2,-1],
                           [0,0,0],
                           [1,2,1]])


        identity = cv.filter2D(src=temp, ddepth=-1,kernel=kernel)
        #cv.imshow("identity", identity)
        # cv.imshow("Red Scale", R)
        # cv.imshow("Blue Scale", B)
        # cv.imshow("Green Scale", G)

        #cv.imshow('gray', temp_gray)
        temp_blurred = cv.GaussianBlur(temp,(5,5),0)
        #cv.imshow('gaussian blur', temp_blurred)
        temp_canny = cv.Canny(temp_blurred, 10,200)
        #cv.imshow('Green', temp_canny)

    def xiaoline(self, x0,y0,x1,y1):
        x=[]
        y=[]
        dx = x1-x0
        dy = y1-y0
        slope = None
        if dx != 0:
            slope = dy/dx
        #n = dy**2 #proof on notebook
        n = 3
        dist = ((x1-x0)**2 + (y1-y0)**2)**.5

        x_t = x0
        y_t = y0
        coords = set()
        coords.add((x_t,y_t))

        m = max(abs(dx),abs(dy)) * 10

        while(abs(x_t - x1) > 1 and abs(y_t -y1) > 1):
            if slope == None:
                x_t += 0
                y_t += 0.25
                coords.add((int(x_t),int(y_t)))
            else:
                x_t += dx/m
                y_t += dy/m
                coords.add((int(x_t),int(y_t)))
        # print(f"len coords: {len(coords)}")

        return coords
    