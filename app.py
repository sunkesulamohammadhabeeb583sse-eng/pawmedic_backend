"""
PawMedic Flask API Backend
===========================
Main application entry point.

Run with: python app.py
API Base URL: http://localhost:5000/api
"""

import os
from flask import Flask, jsonify
from flask_cors import CORS
from config import DevelopmentConfig
from models.db import mysql

# Import route blueprints
from routes.auth import auth_bp
from routes.users import users_bp
from routes.pets import pets_bp
from routes.weights import weights_bp
from routes.vaccinations import vaccinations_bp
from routes.records import records_bp
from routes.scans import scans_bp


def create_app(config_class=DevelopmentConfig):
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(config_class)

    # MySQL Configuration
    app.config['MYSQL_HOST'] = config_class.MYSQL_HOST
    app.config['MYSQL_PORT'] = config_class.MYSQL_PORT
    app.config['MYSQL_USER'] = config_class.MYSQL_USER
    app.config['MYSQL_PASSWORD'] = config_class.MYSQL_PASSWORD
    app.config['MYSQL_DB'] = config_class.MYSQL_DB

    # Initialize extensions
    mysql.init_app(app)
    CORS(app, resources={r"/api/*": {"origins": "*", "allow_headers": ["Content-Type", "Authorization"]}}, supports_credentials=True)

    # Create uploads directory
    os.makedirs(app.config.get('UPLOAD_FOLDER', 'uploads'), exist_ok=True)

    # ─── Register Blueprints ───
    app.register_blueprint(auth_bp)
    app.register_blueprint(users_bp)
    app.register_blueprint(pets_bp)
    app.register_blueprint(weights_bp)
    app.register_blueprint(vaccinations_bp)
    app.register_blueprint(records_bp)
    app.register_blueprint(scans_bp)

    # ─── Health Check ───
    @app.route('/')
    def index():
        return jsonify({
            'status': 'success',
            'message': 'PawMedic API is running!',
            'version': '1.0.0',
            'endpoints': {
                'auth': '/api/auth',
                'users': '/api/users',
                'pets': '/api/pets',
                'weights': '/api/pets/<pet_id>/weights',
                'vaccinations': '/api/pets/<pet_id>/vaccinations',
                'records': '/api/records',
                'scans': '/api/scans',
                'stats': '/api/stats'
            }
        })

    @app.route('/api/stats')
    def get_public_stats():
        cursor = mysql.connection.cursor()
        
        # Safe queries using fetchone
        cursor.execute("SELECT COUNT(*) FROM users")
        user_res = cursor.fetchone()
        users_count = user_res[0] if user_res else 0
        
        cursor.execute("SELECT COUNT(*) FROM pets")
        pet_res = cursor.fetchone()
        pets_count = pet_res[0] if pet_res else 0
        
        cursor.execute("SELECT COUNT(*) FROM scan_reports")
        scan_res = cursor.fetchone()
        scans_count = scan_res[0] if scan_res else 0
        
        cursor.close()
        
        return jsonify({
            'status': 'success',
            'data': {
                'users': users_count,
                'pets': pets_count,
                'scans': scans_count,
                'accuracy': 96.5  # Fixed high accuracy per requirement
            }
        })

    # ─── Error Handlers ───
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'status': 'error',
            'message': 'Resource not found'
        }), 404

    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'status': 'error',
            'message': 'Internal server error'
        }), 500

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            'status': 'error',
            'message': 'Method not allowed'
        }), 405

    return app


# ─── Run Application ───
if __name__ == '__main__':
    app = create_app()
    print("\n" + "=" * 50)
    print("PawMedic API Server Starting...")
    print("=" * 50)
    print(f"  URL: http://localhost:5000")
    print(f"  Debug: {app.config['DEBUG']}")
    print(f"  Database: {app.config['MYSQL_DB']}")
    print("=" * 50 + "\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
