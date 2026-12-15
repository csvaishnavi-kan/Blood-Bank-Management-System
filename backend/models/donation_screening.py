from extensions import db


class DonationScreening(db.Model):
    __tablename__ = "donation_screenings"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    donation_id = db.Column(
        db.Integer,
        db.ForeignKey("donations.id"),
        nullable=False,
        unique=True
    )

    weight = db.Column(
        db.Float,
        nullable=True
    )

    blood_pressure = db.Column(
        db.String(20),
        nullable=True
    )

    pulse_rate = db.Column(
        db.Integer,
        nullable=True
    )

    hemoglobin = db.Column(
        db.Float,
        nullable=True
    )

    temperature = db.Column(
        db.Float,
        nullable=True
    )

    eligibility_status = db.Column(
        db.String(30),
        nullable=False,
        default="eligible"
    )

    deferral_status = db.Column(
        db.String(30),
        nullable=False,
        default="none"
    )

    deferral_reason = db.Column(
        db.String(255),
        nullable=True
    )

    hbsag_result = db.Column(
        db.String(30),
        nullable=True
    )

    hiv_result = db.Column(
        db.String(30),
        nullable=True
    )

    hcv_result = db.Column(
        db.String(30),
        nullable=True
    )

    syphilis_result = db.Column(
        db.String(30),
        nullable=True
    )

    malaria_result = db.Column(
        db.String(30),
        nullable=True
    )

    antibody_screen_result = db.Column(
        db.String(30),
        nullable=True
    )

    donation = db.relationship(
        "Donation",
        backref=db.backref(
            "screening",
            uselist=False
        )
    )

    def __repr__(self):
        return f"<DonationScreening {self.id}>"