
from extensions import db


class Donation(db.Model):
    __tablename__ = "donations"

    id = db.Column(db.Integer, primary_key=True)

    donor_id = db.Column(
        db.Integer,
        db.ForeignKey("donors.id"),
        nullable=False
    )

    blood_drive_id = db.Column(
    db.Integer,
    db.ForeignKey("blood_drives.id"),
    nullable=True
  )
    blood_drive = db.relationship(
    "BloodDrive",
    back_populates="donations"
    )

    blood_group = db.Column(
        db.String(5),
        nullable=False
    )

    quantity = db.Column(
        db.Integer,
        nullable=False
    )

    donation_date = db.Column(
        db.Date,
        nullable=False
    )

    donation_type = db.Column(
        db.String(20),
        nullable=True
    )

    location_type = db.Column(
        db.String(30),
        nullable=True
    )

    location_name = db.Column(
        db.String(150),
        nullable=True
    )

    blood_bag_id = db.Column(
        db.Integer,
        db.ForeignKey("blood_bags.id"),
        nullable=True
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="pending"
    )

    rejection_reason = db.Column(
        db.Text,
        nullable=True
    )

    donor = db.relationship(
        "Donor",
        backref="donations"
    )

    blood_bag = db.relationship(
        "BloodBag",
        backref="donation",
        uselist=False
    )

    def __repr__(self):
        return f"<Donation {self.id}>"
