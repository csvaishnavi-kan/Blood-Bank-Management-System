from datetime import datetime

from app import app
from extensions import db
from models.user import User
from models.donor import Donor


with app.app_context():

    # Get all users whose role is donor
    donor_users = User.query.filter_by(role="donor").all()

    if not donor_users:
        print("No donor users found.")
        exit()

    print(f"\nFound {len(donor_users)} donor users.\n")

    for user in donor_users:

        # Check whether donor profile already exists
        existing_donor = Donor.query.filter_by(
            user_id=user.id
        ).first()

        if existing_donor:
            print(
                f"SKIPPED: {user.username} "
                f"(user_id={user.id}) - donor profile already exists."
            )
            continue

        print("\n--------------------------------")
        print(f"Creating donor profile for:")
        print(f"Username : {user.username}")
        print(f"Email    : {user.email}")
        print(f"User ID  : {user.id}")
        print("--------------------------------")

        name = input("Full name: ").strip()

        while True:
            try:
                age = int(input("Age: "))
                break
            except ValueError:
                print("Please enter a valid number for age.")

        gender = input("Gender: ").strip()
        blood_group = input("Blood group: ").strip()
        phone = input("Phone: ").strip()
        address = input("Address: ").strip()

        while True:
            date_of_birth_input = input(
                "Date of birth (YYYY-MM-DD): "
            ).strip()

            try:
                date_of_birth = datetime.strptime(
                    date_of_birth_input,
                    "%Y-%m-%d"
                ).date()
                break
            except ValueError:
                print(
                    "Invalid date. Please use YYYY-MM-DD."
                )

        emergency_contact = input(
            "Emergency contact: "
        ).strip()

        communication_preferences = input(
            "Communication preference: "
        ).strip()

        donor = Donor(
            user_id=user.id,
            name=name,
            age=age,
            gender=gender,
            blood_group=blood_group,
            phone=phone,
            address=address,
            date_of_birth=date_of_birth,
            emergency_contact=emergency_contact,
            communication_preferences=communication_preferences
        )

        db.session.add(donor)
        db.session.commit()

        print(
            f"SUCCESS: Donor profile created for "
            f"{user.username}"
        )

    print("\nMigration completed.")