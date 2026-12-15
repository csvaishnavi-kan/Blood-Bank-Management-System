
from datetime import datetime
from extensions import db


class BloodRequest(db.Model):
    __tablename__ = "blood_requests"

    id = db.Column(db.Integer, primary_key=True)

    recipient_id = db.Column(
        db.Integer,
        db.ForeignKey("recipients.id"),
        nullable=False
    )

    blood_group = db.Column(db.String(5), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    required_date = db.Column(db.Date, nullable=False)
    hospital_name = db.Column(db.String(150), nullable=False)
    medical_reason = db.Column(db.Text, nullable=False)

    urgency = db.Column(
        db.String(20),
        nullable=False,
        default="Normal"
    )

    status = db.Column(
        db.String(20),
        nullable=False,
        default="pending"
    )

    created_at = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    recipient = db.relationship(
        "Recipient",
        backref="blood_requests"
    )

    def __repr__(self):
        return f"<BloodRequest {self.id}>"
