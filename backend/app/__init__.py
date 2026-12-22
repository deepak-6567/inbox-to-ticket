import os
from flask import Flask, jsonify
from flask_cors import CORS
from .extensions import db
from .routes.api import api
from .seed import seed_database

def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL', 'sqlite:///inbox_to_ticket.db'),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JSON_SORT_KEYS=False,
    )
    if test_config: app.config.update(test_config)
    CORS(app, resources={r"/api/*": {"origins": "*"}})
    db.init_app(app)
    app.register_blueprint(api, url_prefix='/api')
    @app.get('/api/health')
    def health(): return jsonify({'status':'ok','service':'Inbox to Ticket API'})
    @app.errorhandler(404)
    def not_found(_): return jsonify({'error':'Resource not found'}), 404
    @app.errorhandler(400)
    def bad_request(e): return jsonify({'error':str(e.description)}), 400
    with app.app_context():
        from . import models  # noqa
        db.create_all()
        if app.config.get('SEED_DATABASE', True): seed_database()
    return app
