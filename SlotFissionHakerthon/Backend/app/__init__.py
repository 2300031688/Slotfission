from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS
import threading

db = SQLAlchemy()
migrate = Migrate()

def initial_functions(app):
    # return
    with app.app_context():  # Make sure app context is set for the thread
        from app.utils import initialDatabaseContent
        result = initialDatabaseContent()
        print("Initialize Database: ", result)

def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # Enable CORS for all routes
    CORS(app, resources={r"/*": {"origins": "*"}})

    # Load configurations
    app.config.from_object('config.Config')
    app.config.from_pyfile('config.py', silent=True)  # optional instance config

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Import models so migrations can detect them
    from . import models

    # Register blueprints
    from .routes import main as main_blueprint
    from app.Admin import admin as admin_blueprint
    from app.Student import student as student_blueprint
    app.register_blueprint(main_blueprint, url_prefix='/')
    app.register_blueprint(admin_blueprint, url_prefix='/admin')
    app.register_blueprint(student_blueprint, url_prefix='/student')

    # Run initial database setup in a separate thread
    threading.Thread(target=initial_functions, args=(app,), daemon=True).start()

    return app
