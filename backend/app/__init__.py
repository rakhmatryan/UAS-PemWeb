from flask import Flask
from flask_migrate import Migrate
from .config import Config
from .models import db, User, Homestay, PaketWisata, Booking
from .routes.catalog import catalog_bp
from .routes.bookings import bookings_bp

migrate = Migrate()


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    migrate.init_app(app, db)

    app.register_blueprint(catalog_bp)
    app.register_blueprint(bookings_bp)

    return app