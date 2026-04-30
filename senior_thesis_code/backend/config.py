"""
Configuration settings for the gerrymandering backend.
"""

import os

# Flask
DEBUG = os.getenv('DEBUG', 'True') == 'True'
HOST = os.getenv('HOST', '0.0.0.0')
PORT = int(os.getenv('PORT', 5001))

# File Upload
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# ML Models
MODEL_PATH = os.path.join(os.path.dirname(__file__), 'models', 'weights')
CNN_MODEL_NAME = 'cnn_best.pt'
CNN_TIMEOUT = 10  # seconds
CNN_TEMPERATURE = 2.0  # softmax temperature scaling — raise to soften overconfident predictions

# Database (future)
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///gerrymandering.db')
