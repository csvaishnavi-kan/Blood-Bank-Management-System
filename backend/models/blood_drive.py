
from extensions import db
from datetime import datetime


class BloodDrive(db.Model):
    __tablename__ = "blood_drives"

    id = db.Column(db.Integer, primary_key=True)

    drive_name = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=True
    )

    venue = db.Column(
        db.String(255),
        nullable=False
    )

    start_date = db.Column(
        db.Date,
        nullable=False
    )

    end_date = db.Column(
        db.Date,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="upcoming"
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    registrations = db.relationship(
        "DriveRegistration",
        back_populates="blood_drive",
        cascade="all, delete-orphan"
    )

    donations = db.relationship(
        "Donation",
        back_populates="blood_drive"
    )

    def __repr__(self):
        return f"<BloodDrive {self.drive_name}>"
