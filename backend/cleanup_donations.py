
from app import app
from extensions import db
from models.donation import Donation
from models.donation_screening import DonationScreening

DELETE_IDS = [8, 9, 10, 11, 12]

with app.app_context():
    try:
        donations = Donation.query.filter(
            Donation.id.in_(DELETE_IDS)
        ).all()

        found_ids = {d.id for d in donations}

        if found_ids != set(DELETE_IDS):
            raise Exception("Some donation IDs are missing. Cleanup cancelled.")

        # Safety check: these donations must not have blood bags.
        for donation in donations:
            if donation.blood_bag_id is not None:
                raise Exception(
                    f"Donation {donation.id} has a blood bag. Cleanup cancelled."
                )

        # Delete related screening records first.
        DonationScreening.query.filter(
            DonationScreening.donation_id.in_(DELETE_IDS)
        ).delete(synchronize_session=False)

        # Delete selected donations.
        Donation.query.filter(
            Donation.id.in_(DELETE_IDS)
        ).delete(synchronize_session=False)

        db.session.commit()

        print("Cleanup completed successfully!")
        print("Deleted donations:", DELETE_IDS)

    except Exception as e:
        db.session.rollback()
        print("Cleanup cancelled:", e)
