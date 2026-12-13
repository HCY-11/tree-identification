import os
import numpy as np
import cv2 as cv
import math
import matplotlib.pyplot as plt  
import matplotlib.image as img
from sklearn.cluster import KMeans

class PB_lite:
    def __init__(self):
        pass
    
    #gaussian kernels from https://homepages.inf.ed.ac.uk/rbf/HIPR2/gsmooth.htm
    #return a 1d gaussian kernel
    def gaussian_1d_kernel(self, size: int, sigma: int, order: int): 
        if size % 2 != 1:
            print("gaussian 1d kernel size must be odd")
            return None
        kernel = np.zeros(size)
        center = (size - 1) / 2
        #based on gaussian distribution formula
        #order denotes which order derivative, 0 being original , 2 being scnd deriv
        arr = np.linspace(-center, center, size)
        if order == 0: 
            kernel = (1 / (math.sqrt(2*math.pi) * sigma)) * \
                math.e ** ((-1 * np.square(arr)) / (2 * sigma ** 2))
        elif order == 1:
            kernel = (-1 * arr / (math.sqrt(2*math.pi) * sigma ** 3)) * \
                math.e ** ((-1 * np.square(arr)) / (2 * sigma ** 2))
        else: #order 2
            kernel = ((np.square(arr) - (sigma**2)) / (math.sqrt(2*math.pi) * sigma ** 5)) * \
                math.e ** ((-1 * np.square(arr)) / (2 * sigma ** 2))
        
        return kernel

    def gaussian_2d_kernel(self, size: int, sigma: int):
        if size % 2 != 1:
            print("guassian 2d kernel size must be odd")
            return None
        kernel = np.zeros((size,size))
        center = ((size-1)/2, (size-1)/2)
        #based on gaussian distribution formula
        len_y, len_x = np.shape(kernel)
        for i in range(len_x):
            for j in range(len_y):
                kernel[i][j] = (1 / (2 * math.pi * sigma ** 2)) * \
                    math.e ** ((((abs(center[0]-i))**2) + ((abs(center[1]-j))**2)) / (-2 * sigma**2))
        return kernel

    def rotate_matrix(self, matrix: np.array, angle: int):
        center = (matrix.shape[0]-1)/2
        rotation_matrix = cv.getRotationMatrix2D(center=(center,center),angle=angle,scale=1)
        rotated_image = cv.warpAffine(src=matrix,M=rotation_matrix,dsize=matrix.shape)
        self.disp_gray_image(rotated_image, f"{angle}")
        return rotated_image

    def gauss_first_deriv(self, size, sigma, factor):
        gauss_x1 = self.gaussian_1d_kernel(size, sigma, 1)
        gauss_y0 = self.gaussian_1d_kernel(size, factor*sigma, 0)
        gauss_x0 = self.gaussian_1d_kernel(size, sigma, 0)
        gauss_y1 = self.gaussian_1d_kernel(size, factor*sigma, 1)

        sobel_x = np.array([[-1, 0, 1],
                            [-2, 0, 2],
                            [-1, 0, 1]])
        sobel_y = np.array([[ 1, 2, 1],
                            [ 0, 0, 0],
                            [-1,-2,-1]])
        gauss = self.gaussian_2d_kernel(size, sigma)
        d_x = cv.filter2D(src=gauss,ddepth=-1,kernel=sobel_x)
        d_y = cv.filter2D(src=gauss,ddepth=-1,kernel=sobel_y)
        #add the derivatives to get sobel filtering
        #deriv = d_x + d_y
        #deriv = np.outer(gauss_x1, gauss_y0)
        deriv = np.outer(gauss_x1,gauss_y0) + np.outer(gauss_x0,gauss_y1)
        #self.disp_gray_image(deriv, "DoG")
        return deriv

    def gauss_second_deriv(self, size:int, sigma: int, factor:int):
        gauss_x0 = self.gaussian_1d_kernel(size, sigma, 0)
        gauss_x1 = self.gaussian_1d_kernel(size, sigma, 1)
        gauss_x2 = self.gaussian_1d_kernel(size, sigma, 2)
        gauss_y0 = self.gaussian_1d_kernel(size, factor*sigma, 0)
        gauss_y1 = self.gaussian_1d_kernel(size, factor*sigma, 1)
        gauss_y2 = self.gaussian_1d_kernel(size, factor*sigma, 2)
        
        kernel = np.outer(gauss_x2, gauss_y0) + np.outer(gauss_x1,gauss_y1) + \
            np.outer(gauss_x1 ,gauss_y1) + np.outer(gauss_x0, gauss_y2)
        
        return kernel

    def derivative_of_gaussian(self, size:int, sigma: int):
        gauss_x = self.gaussian_1d_kernel(size, sigma, 0)
        return np.outer(gauss_x, gauss_x)

    def laplacian_of_gaussian(self, size:int, sigma:int):
        center = (size-1)/2
        x = np.linspace(-center, center, size)
        y = np.linspace(-center, -center, size)
        x2 = np.array([x for i in range(size)])
        y2 = np.array([y+i for i in range(size)])
        temp = np.square(x2) + np.square(y2)
        kernel = (1/(2*np.pi*sigma**4))*((temp/(sigma**2)) - 2) * \
            (np.exp(-1*temp/(2*sigma**2)))
        return kernel
    
    # https://www.robots.ox.ac.uk/~vgg/research/texclass/filters.html
    # leung malik filter bank
    def leung_malik(self, size:int):
        # leung malik small and large
        lms = np.array([1,math.sqrt(2),2,2*math.sqrt(2)])
        lml = np.array([math.sqrt(2),2,2*math.sqrt(2),4])
        #get 6 orientations
        lm_filters = [[None]*12 for i in range(4)]
        o = 6
        for scale in range(3):
            deriv = self.gauss_first_deriv(size,lms[scale], 3)
            log = self.gauss_second_deriv(size, lms[scale], 3)
            for rot in range(o):
                rot_deriv = self.rotate_matrix(deriv, rot*360/o)
                log_deriv = self.rotate_matrix(log, rot*360/o)
                lm_filters[scale][rot] = rot_deriv
                lm_filters[scale][rot + 6] = log_deriv
        for scale in range(4):
            log = self.laplacian_of_gaussian(size, lms[scale])
            lm_filters[3][scale] = log
        for scale in range(4):
            log = self.laplacian_of_gaussian(size, 3*lms[scale])
            lm_filters[3][scale+4] = log
        for scale in range(4):
            dog = self.derivative_of_gaussian(size, lms[scale])
            lm_filters[3][scale+8] = dog
        return lm_filters

    def texton_map(self, filter_bank, image):
        filters = []
        for f in filter_bank:
            for ff in f:
                filters.append(ff)
        res = np.zeros((image.shape[0], image.shape[1], len(filters), 3))

        for i in range(len(filters)):
            filter = filters[i]
            temp = cv.filter2D(src=image,ddepth=-1,kernel=filter)
            res[:,:,i,:] = temp
        #kmeans vector quanitization
        #need to change res to be a dimension 2, r[x,y] where x is the pixel from the 800x600 pixels and y represents which filter
        kmeans = KMeans(n_clusters=len(filters), n_init = 4)
        kmeans.fit(res)
        labels = kmeans.labels_
        texton = np.reshape(labels, (img.shape))
        return res

    #typically gray image is matrix with values from -1 to 1
    def disp_gray_image(self, gray_img, name):
        min = np.amin(gray_img)
        max = np.amax(gray_img)
        temp_img = gray_img + abs(min)
        temp_img = temp_img * 255 / (max + abs(min))
        temp_img = temp_img.astype(np.uint8)
        #kron to blow up the image
        #kron = np.kron(gray_img, np.ones((5,5),dtype=np.uint8))
        #cv.imshow(name, kron)
        return gray_img

def main():
    pb = PB_lite()

    LMFilters = pb.leung_malik(size=13)
    img = cv.imread("temp_kmeans.jpg")
    pb.texton_map(LMFilters, img)
    # col = 12
    # row = 4
    # fig = plt.figure(figsize=(8,8))  
    # for i in range(row):
    #     for j in range(col):
    #         index = i*col + j + 1
    #         gray = pb.disp_gray_image(LMFilters[i][j], f"i:{i},j:{j}")
    #         fig.add_subplot(row,col,index)
    #         plt.xticks([])
    #         plt.yticks([])
    #         plt.imshow(gray,cmap="gray")
    
    cv.waitKey(0)

if __name__ == "__main__":
    main()