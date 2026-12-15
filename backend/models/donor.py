from extensions import db


class Donor(db.Model):
    __tablename__ = "donors"

    id = db.Column(db.Integer, primary_key=True)

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=False,
        unique=True
    )

    name = db.Column(db.String(100), nullable=False)

    age = db.Column(db.Integer, nullable=False)

    gender = db.Column(db.String(20), nullable=False)

    blood_group = db.Column(db.String(5), nullable=False)

    phone = db.Column(db.String(15), nullable=False)

    address = db.Column(db.String(255), nullable=False)

    date_of_birth = db.Column(db.Date, nullable=True)

    emergency_contact = db.Column(db.String(15), nullable=True)

    communication_preferences = db.Column(db.String(100),nullable=True)

    user = db.relationship("User", backref="donor", uselist=False)

    def __repr__(self):
        return f"<Donor {self.name}>"