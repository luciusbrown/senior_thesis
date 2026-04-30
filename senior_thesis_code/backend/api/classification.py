
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os
import uuid
import config
from services import ClassificationService, GeometryService
from services.image_processor import ImageProcessor

bp = Blueprint('classification', __name__, url_prefix='/api')

# Services are initialised once at import time (model weights loaded once).
classifier = ClassificationService()
geometry   = GeometryService()
processor  = ImageProcessor()


def allowed_file(filename: str) -> bool:
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in config.ALLOWED_EXTENSIONS


@bp.route('/classify', methods=['POST'])
def classify_district():
    if 'image' not in request.files:
        return jsonify({'error': 'No image file provided'}), 400

    file = request.files['image']

    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not allowed_file(file.filename):
        return jsonify({'error': 'Invalid file type. PNG and JPEG only.'}), 400

    # Save the uploaded file
    os.makedirs(config.UPLOAD_FOLDER, exist_ok=True)
    filename = secure_filename(f"{uuid.uuid4()}_{file.filename}")
    filepath = os.path.join(config.UPLOAD_FOLDER, filename)
    file.save(filepath)

    try:
        cnn_result = classifier.classify_image(filepath)
        geometric_metrics = {}
        try:
            polygon = processor.get_polygon_from_image(filepath)
            if polygon is not None and not polygon.is_empty:
                raw_metrics = geometry.compute_all_metrics(polygon)
                # Round for clean JSON output
                geometric_metrics = {k: round(v, 4) for k, v in raw_metrics.items()}
        except Exception as geo_err:
            # Geometric metric failure should never block the CNN prediction
            geometric_metrics = {'error': str(geo_err)}

        return jsonify({
            'status':            'success',
            'prediction':        cnn_result['prediction'],
            'confidence':        cnn_result['confidence'],
            'probabilities':     cnn_result['probabilities'],
            'inference_time_ms': cnn_result['inference_time_ms'],
            'metrics':           geometric_metrics,
            'image_id':          filename,
        })

    except FileNotFoundError as e:
        # Model weights not found — training hasn't been run yet
        return jsonify({'error': str(e)}), 503

    except Exception as e:
        return jsonify({'error': f'Classification failed: {str(e)}'}), 500

    finally:
        if os.path.exists(filepath):
            os.remove(filepath)
