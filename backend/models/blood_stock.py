from extensions import db


class BloodStock(db.Model):
    __tablename__ = "blood_stock"

    id = db.Column(db.Integer, primary_key=True)

    blood_group = db.Column(db.String(5), nullable=False, unique=True)

    quantity = db.Column(db.Integer, nullable=False, default=0)

    def __repr__(self):
        return f"<BloodStock {self.blood_group}: {self.quantity}>"