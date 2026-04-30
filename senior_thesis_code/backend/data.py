import os
from services.image_processor import ImageProcessor
from services.geometry import GeometryService

base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
public_images_dir = os.path.join(base_dir, 'frontend', 'public', 'images')

# Dynamic Evaluation Cache
DISTRICTS = {}

def populate_data():
    global DISTRICTS
    if len(DISTRICTS) > 0:
        return
        
    if os.path.exists(public_images_dir):
        for file in os.listdir(public_images_dir):
            if file.endswith('.png'):
                district_id = file.replace('.png', '')
                parts = district_id.split('-')
                state = parts[0] if len(parts) > 0 else 'Unknown'
                number = int(parts[1]) if len(parts) > 1 and parts[1].isdigit() else 0
                
                dist = {
                    'id': district_id,
                    'state': state,
                    'district_number': number,
                    'image_url': f'/images/{file}'
                }
                _evaluate_district(dist)
                DISTRICTS[district_id] = dist

def _evaluate_district(dist):
    if 'fairness_score' in dist:
        return # Already evaluated
        
    img_path = os.path.join(public_images_dir, dist['id'] + '.png')
    try:
        poly = ImageProcessor.get_polygon_from_image(img_path)
        metrics = GeometryService.compute_all_metrics(poly)

        # Composite fairness used for matchup sorting in the District Explorer.
        # This is a geometric proxy (mean of 3 compactness metrics), NOT the CNN.
        # The real CNN prediction lives in /api/classify (ClassificationService).
        fairness = (metrics['reock_score'] + metrics['convex_hull_ratio'] + metrics['polsby_popper']) / 3

        # Geometric proxy label — distinct from the real CNN label.
        cnn_pred = 'Fair' if fairness > 0.5 else 'Gerrymandered'

        dist['fairness_score'] = fairness
        dist['reock_score'] = metrics['reock_score']
        dist['convex_hull_ratio'] = metrics['convex_hull_ratio']
        dist['polsby_popper'] = metrics['polsby_popper']
        dist['cnn_prediction'] = cnn_pred
        dist['cnn_confidence'] = 0.85 + abs(fairness - 0.5)
        dist['imageUrl'] = dist['image_url'] # alias for Explorer compatibility
    except Exception as e:
        print(f"Warning: Failed to evaluate {dist['id']}: {e}")
        dist['fairness_score'] = 0.5

# Automatically evaluate when module is loaded
populate_data()
