
from extensions import db
from datetime import datetime


class StockTransaction(db.Model):
    __tablename__ = "stock_transactions"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    blood_bag_id = db.Column(
        db.Integer,
        db.ForeignKey("blood_bags.id"),
        nullable=False
    )

    barcode = db.Column(
        db.String(100),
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

    transaction_type = db.Column(
        db.String(30),
        nullable=False
    )

    reason = db.Column(
        db.String(255),
        nullable=False
    )

    recipient_name = db.Column(
        db.String(150),
        nullable=True
    )

    health_condition = db.Column(
        db.String(255),
        nullable=True
    )

    performed_by = db.Column(
        db.String(150),
        nullable=False
    )

    transaction_date = db.Column(
        db.DateTime,
        nullable=False,
        default=datetime.utcnow
    )

    blood_bag = db.relationship(
        "BloodBag",
        backref="stock_transactions"
    )

    def __repr__(self):
        return (
            f"<StockTransaction {self.transaction_type} "
            f"- {self.barcode}>"
        )
