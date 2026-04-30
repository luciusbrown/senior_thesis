import cv2
import numpy as np
from shapely.geometry import Polygon
import os

class ImageProcessor:
    @staticmethod
    def get_polygon_from_image(image_path):
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")
            
        # Load image with alpha channel
        img = cv2.imread(image_path, cv2.IMREAD_UNCHANGED)
        if img is None:
            raise ValueError(f"Could not open or parse image at {image_path}")
            
        # Mask out transparent parts and white background parts
        mask = None
        if img.shape[2] == 4:
            _, alpha_mask = cv2.threshold(img[:, :, 3], 10, 255, cv2.THRESH_BINARY)
            gray = cv2.cvtColor(img[:, :, :3], cv2.COLOR_BGR2GRAY)
            _, color_mask = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)
            mask = cv2.bitwise_and(alpha_mask, color_mask)
        else:
            # If no alpha channel, assume shape is non-white (or just grayscale thresholding)
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            _, mask = cv2.threshold(gray, 240, 255, cv2.THRESH_BINARY_INV)
            
        # Find contours - use NONE approximation to preserve all boundary detail
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        if not contours:
            # Fallback to an empty/dummy polygon if no shape found
            return Polygon([[0,0], [0,1], [1,1], [1,0]])
            
        # Find the largest contour by area
        largest_contour = max(contours, key=cv2.contourArea)
        
        # Squeeze down to 2D array of coordinates
        points = largest_contour.squeeze()
        
        # Check if we have enough points
        if len(points) < 3:
            return Polygon([[0,0], [0,1], [1,1], [1,0]])
            
        return Polygon(points)
