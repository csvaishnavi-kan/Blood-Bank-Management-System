
from extensions import db
from datetime import datetime


class DriveRegistration(db.Model):
    __tablename__ = "drive_registrations"

    id = db.Column(db.Integer, primary_key=True)

    drive_id = db.Column(
        db.Integer,
        db.ForeignKey("blood_drives.id"),
        nullable=False
    )

    donor_id = db.Column(
        db.Integer,
        db.ForeignKey("donors.id"),
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="registered"
    )

    registered_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    blood_drive = db.relationship(
        "BloodDrive",
        back_populates="registrations"
    )

    donor = db.relationship(
        "Donor",
        backref="drive_registrations"
    )

    __table_args__ = (
        db.UniqueConstraint(
            "drive_id",
            "donor_id",
            name="uq_drive_donor"
        ),
    )

    def __repr__(self):
        return f"<DriveRegistration {self.id}>"
