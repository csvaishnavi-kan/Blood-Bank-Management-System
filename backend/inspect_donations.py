
from app import app
from extensions import db
from models.donation import Donation
from models.donation_screening import DonationScreening
from models.blood_bag import BloodBag
from models.transfusion import Transfusion

with app.app_context():
    donations = Donation.query.order_by(Donation.id).all()

    for donation in donations:
        screening = DonationScreening.query.filter_by(
            donation_id=donation.id
        ).first()

        bag = (
            db.session.get(BloodBag, donation.blood_bag_id)
            if donation.blood_bag_id else None
        )

        transfusions = (
            Transfusion.query.filter_by(
                blood_bag_id=bag.id
            ).all()
            if bag else []
        )

        print({
            "donation_id": donation.id,
            "donor_id": donation.donor_id,
            "status": donation.status,
            "quantity": donation.quantity,
            "blood_group": donation.blood_group,
            "screening_id": screening.id if screening else None,
            "blood_bag_id": bag.id if bag else None,
            "barcode": bag.barcode if bag else None,
            "bag_status": bag.status if bag else None,
            "bag_quantity": bag.quantity if bag else None,
            "transfusion_count": len(transfusions)
        })
