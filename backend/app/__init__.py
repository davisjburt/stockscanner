from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from dotenv import load_dotenv
import os

load_dotenv()

_MIGRATIONS_DIR = os.path.join(os.path.dirname(__file__), '..', 'migrations')

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app(config_name='development'):
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'postgresql://localhost/stockscanner')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'jwt-secret-string')
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db, directory=_MIGRATIONS_DIR)
    jwt.init_app(app)
    CORS(app)

    @app.route('/')
    def _root():
        return jsonify(status='ok', service='stockscanner-api')

    # Register blueprints
    from .api.auth import auth_bp
    from .api.symbols import symbols_bp
    from .api.watchlists import watchlists_bp
    from .api.scans import scans_bp
    from .api.alerts import alerts_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(symbols_bp, url_prefix='/api/symbols')
    app.register_blueprint(watchlists_bp, url_prefix='/api/watchlists')
    app.register_blueprint(scans_bp, url_prefix='/api/scans')
    app.register_blueprint(alerts_bp, url_prefix='/api/alerts')
    
    return app
