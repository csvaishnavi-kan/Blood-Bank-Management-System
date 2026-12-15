from extensions import db


class Transfusion(db.Model):
    __tablename__ = "transfusions"

    id = db.Column(db.Integer, primary_key=True)

    recipient_id = db.Column(
        db.Integer,
        db.ForeignKey("recipients.id"),
        nullable=False
    )

    blood_bag_id = db.Column(
        db.Integer,
        db.ForeignKey("blood_bags.id"),
        nullable=False
    )

    blood_group = db.Column(
        db.String(5),
        nullable=False
    )

    quantity = db.Column(
        db.Integer,
        nullable=False
    )

    transfusion_date = db.Column(
        db.Date,
        nullable=False
    )

    hospital_name = db.Column(
        db.String(150),
        nullable=False
    )

    physician_name = db.Column(
        db.String(150),
        nullable=False
    )

    compatibility_status = db.Column(
    db.String(30),
    nullable=False,
    default="compatible"
    )

    # Clinical Context
    clinical_diagnosis = db.Column(
        db.String(255),
        nullable=True
    )

    indications_for_transfusion = db.Column(
        db.String(255),
        nullable=True
    )

    # Blood Grouping & Testing
    crossmatch_status = db.Column(
        db.String(50),
        nullable=True
    )

    antibody_screening_result = db.Column(
        db.String(50),
        nullable=True
    )

    # Administrative & Safety
    issued_by = db.Column(
        db.String(150),
        nullable=True
    )

    received_by = db.Column(
        db.String(150),
        nullable=True
    )

    adverse_reaction_notes = db.Column(
        db.String(500),
        nullable=True
    )

    status = db.Column(
            db.String(20),
            nullable=False,
            default="completed"
        )

    recipient = db.relationship(
            "Recipient",
            backref="transfusions"
        )

    blood_bag = db.relationship(
            "BloodBag",
            backref="transfusions"
        )