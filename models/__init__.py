from flask import Flask
from models import db # Make sure this path matches your folder structure
from .db import db
from app.models import BloodInventoryLog

def create_app():
    app = Flask(__name__)

    # Database configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:root@localhost/flask_project'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    return app








