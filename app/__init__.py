import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_socketio import SocketIO
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()
migrate = Migrate()
socketio = SocketIO(cors_allowed_origins='*', async_mode='eventlet')


def create_app():
    app = Flask(__name__, instance_relative_config=True)
    os.makedirs(app.instance_path, exist_ok=True)

    max_mb = int(os.getenv('MAX_CONTENT_LENGTH_MB', '50'))
    app.config.update(
        SECRET_KEY=os.getenv('SECRET_KEY', 'dev-secret-key'),
        SQLALCHEMY_DATABASE_URI=os.getenv('DATABASE_URL', 'sqlite:///instance/app.db'),
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        ADMIN_PASSWORD=os.getenv('ADMIN_PASSWORD', 'admin1234'),
        BASE_URL=os.getenv('BASE_URL', 'http://127.0.0.1:5000').rstrip('/'),
        UPLOAD_FOLDER=os.path.abspath(os.path.join(app.root_path, '..', 'uploads')),
        MAX_CONTENT_LENGTH=max_mb * 1024 * 1024,
    )

    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    socketio.init_app(app)

    from .routes import bp
    app.register_blueprint(bp)

    return app
