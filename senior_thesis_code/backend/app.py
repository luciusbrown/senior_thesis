
from flask import Flask
from flask_cors import CORS
import config
from api import create_blueprints


def create_app(config_obj=None):
    app = Flask(__name__)
    
    CORS(app)
    app.config['MAX_CONTENT_LENGTH'] = config.MAX_FILE_SIZE
    
    blueprints = create_blueprints()
    for bp in blueprints:
        app.register_blueprint(bp)
        
    @app.errorhandler(413)
    def request_entity_too_large(error):
        from flask import jsonify
        return jsonify({
            'error': 'File too large. Maximum size is 5MB.'
        }), 413
    
    @app.errorhandler(500)
    def internal_error(error):
        from flask import jsonify
        return jsonify({
            'error': 'An unexpected error occurred. Please try again later.'
        }), 500
    
    return app


# Create the Flask app instance
app = create_app()


if __name__ == '__main__':
    app.run(debug=config.DEBUG, host=config.HOST, port=config.PORT)
