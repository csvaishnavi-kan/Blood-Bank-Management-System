from extensions import db


class Recipient(db.Model):
    __tablename__ = "recipients"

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

    user = db.relationship("User", backref="recipient", uselist=False)

    def __repr__(self):
        return f"<Recipient {self.name}>"