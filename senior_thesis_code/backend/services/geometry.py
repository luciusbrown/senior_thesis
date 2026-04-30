import numpy as np
from scipy.spatial import ConvexHull
import math
from shapely.geometry import Polygon
from shapely import minimum_bounding_circle


class GeometryService:
    @staticmethod
    def _get_polygon(district_polygon):
        if isinstance(district_polygon, Polygon):
            return district_polygon
        return Polygon(district_polygon)
    
    @staticmethod
    def reock_score(district_polygon):
        poly = GeometryService._get_polygon(district_polygon)
        if poly.area == 0:
            return 0.0
        mbc = minimum_bounding_circle(poly)
        if mbc.area == 0:
            return 0.0
        score = poly.area / mbc.area
        return min(max(float(score), 0.0), 1.0)
    
    @staticmethod
    def convex_hull_ratio(district_polygon):
        poly = GeometryService._get_polygon(district_polygon)
        if poly.area == 0:
            return 0.0
        hull = poly.convex_hull
        if hull.area == 0:
            return 0.0
        score = poly.area / hull.area
        return min(max(float(score), 0.0), 1.0)
    
    @staticmethod
    def polsby_popper_score(district_polygon):
        poly = GeometryService._get_polygon(district_polygon)
        if poly.length == 0:
            return 0.0
        score = (4 * math.pi * poly.area) / (poly.length ** 2)
        return min(max(float(score), 0.0), 1.0)
    
    @staticmethod
    def schwartzberg_score(district_polygon):
        poly = GeometryService._get_polygon(district_polygon)
        if poly.area == 0:
            return 0.0
        score = poly.length / (2 * math.sqrt(math.pi * poly.area))
        return float(score)
    
    @staticmethod
    def compute_all_metrics(district_polygon):
        return {
            'reock_score': GeometryService.reock_score(district_polygon),
            'convex_hull_ratio': GeometryService.convex_hull_ratio(district_polygon),
            'polsby_popper': GeometryService.polsby_popper_score(district_polygon),
            'schwartzberg': GeometryService.schwartzberg_score(district_polygon),
        }
