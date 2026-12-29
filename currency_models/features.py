"""Hand-made features for the SVM baseline."""
import cv2
import numpy as np
from skimage.feature import hog


def features(rgb):
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    colour = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 8], [0, 180, 0, 256, 0, 256])
    colour = cv2.normalize(colour, colour).flatten()
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    shape = hog(gray, orientations=9, pixels_per_cell=(16, 16), cells_per_block=(2, 2))
    return np.concatenate([colour, shape]).astype("float32")
