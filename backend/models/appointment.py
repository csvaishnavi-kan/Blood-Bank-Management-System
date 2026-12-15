from extensions import db


class Appointment(db.Model):
    __tablename__ = "appointments"

    id = db.Column(db.Integer, primary_key=True)

    donor_id = db.Column(
        db.Integer,
        db.ForeignKey("donors.id"),
        nullable=False
    )

    donation_type = db.Column(
        db.String(20),
        nullable=False
    )

    appointment_type = db.Column(
        db.String(20),
        nullable=False,
        default="scheduled"
    )

    location_type = db.Column(
        db.String(20),
        nullable=False
    )

    location_name = db.Column(
        db.String(150),
        nullable=False
    )

    appointment_date = db.Column(
        db.Date,
        nullable=False
    )

    appointment_time = db.Column(
        db.Time,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="scheduled"
    )

    donor = db.relationship(
        "Donor",
        backref="appointments"
    )

    def __repr__(self):
        return f"<Appointment {self.id} - Donor {self.donor_id}>"