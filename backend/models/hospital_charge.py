from extensions import db


class HospitalCharge(db.Model):
    __tablename__ = "hospital_charges"

    id = db.Column(db.Integer, primary_key=True)

    transfusion_id = db.Column(
        db.Integer,
        db.ForeignKey("transfusions.id"),
        nullable=False,
        unique=True
    )

    processing_fee = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    screening_fee = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    distribution_fee = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    total_fee = db.Column(
        db.Float,
        nullable=False,
        default=0
    )

    transfusion = db.relationship(
        "Transfusion",
        backref=db.backref(
            "hospital_charge",
            uselist=False
        )
    )