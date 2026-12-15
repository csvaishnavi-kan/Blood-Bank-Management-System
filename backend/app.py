from flask import Flask
from routes.auth import auth_bp
from config import Config
from extensions import db
from flask_cors import CORS
from flask_migrate import Migrate

from dotenv import load_dotenv
import os

from models.user import User
from models.donor import Donor
from models.recipient import Recipient
from models.donation import Donation
from models.blood_drive import BloodDrive
from models.drive_registration import DriveRegistration
from models.blood_stock import BloodStock
from models.blood_request import BloodRequest
from models.blood_bag import BloodBag
from models.appointment import Appointment
from models.transfusion import Transfusion
from models.hospital_charge import HospitalCharge
from models.donation_screening import DonationScreening
from models.stock_transaction import StockTransaction

from routes.blood_stock import blood_stock_bp
from routes.blood_request import blood_request_bp
from routes.recipient import recipient_bp
from routes.donor import donor_bp
from routes.donation import donation_bp
from routes.admin import admin_bp
from routes.blood_bag import blood_bag_bp
from routes.appointment import appointment_bp
from routes.transfusion import transfusion_bp
from routes.donation_screening import donation_screening_bp
from routes.stock_transaction import stock_transaction_bp
from routes.blood_drive import blood_drive_bp


app = Flask(__name__)

load_dotenv()


app.config.from_object(Config)


app.config['SECRET_KEY'] = os.getenv('SECRET_KEY')


CORS(
    app,
    resources={
        r"/api/*": {
            "origins": [
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                "http://localhost:5174",
                "http://127.0.0.1:5174"
            ]
        }
    },
    supports_credentials=True
)


db.init_app(app)
migrate = Migrate(app, db)


app.register_blueprint(auth_bp)
app.register_blueprint(blood_stock_bp)
app.register_blueprint(blood_request_bp)
app.register_blueprint(recipient_bp)
app.register_blueprint(donor_bp)
app.register_blueprint(donation_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(blood_bag_bp)
app.register_blueprint(appointment_bp)
app.register_blueprint(transfusion_bp)
app.register_blueprint(donation_screening_bp)
app.register_blueprint(stock_transaction_bp)
app.register_blueprint(blood_drive_bp)


@app.route("/")
def home():
    return "Blood Bank Management System API"

with app.app_context():
    db.create_all()



if __name__ == "__main__":
    app.run(debug=True)