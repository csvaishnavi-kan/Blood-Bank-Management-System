from extensions import db


class BloodBag(db.Model):
    __tablename__ = "blood_bags"

    id = db.Column(db.Integer, primary_key=True)

    barcode = db.Column(
        db.String(100),
        nullable=False,
        unique=True
    )

    blood_group = db.Column(
        db.String(5),
        nullable=False
    )

    quantity = db.Column(
        db.Integer,
        nullable=False
    )

    collection_date = db.Column(
        db.Date,
        nullable=False
    )

    expiry_date = db.Column(
        db.Date,
        nullable=False
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="available"
    )

    def __repr__(self):
        return f"<BloodBag {self.barcode} - {self.blood_group}>"