from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import Donor, Recipient, Donation, DonationSchedule, DonationCenter
from app.extensions import db
from app.utils import get_current_user, generate_donation_certificate
from datetime import datetime, timedelta
import json
import os
from flask_login import login_required, current_user



donor_bp = Blueprint('donor', __name__)

def check_eligibility(last_donation_date):
    if not last_donation_date:
        return True, None
    next_eligible = last_donation_date + timedelta(days=90)
    return datetime.today().date() >= next_eligible, next_eligible


@donor_bp.route('/dashboard')
def dashboard():
    user = get_current_user()
    if not user or user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    donor = Donor.query.filter_by(user_id=user['id']).first()
    requests = []
    donation_history = []
    eligible = True
    next_eligible_date = None

    if donor:
        requests = Recipient.query.filter_by(blood_group=donor.blood_group).all()
        donation_history = Donation.query.filter_by(donor_id=donor.id).order_by(Donation.date.desc()).all()
        eligible, next_eligible_date = check_eligibility(donor.last_donation_date)

    return render_template('donor/dashboard.html',
                           user=user,
                           donor=donor,
                           requests=requests,
                           donation_history=donation_history,
                           eligible=eligible,
                           next_eligible_date=next_eligible_date)


@donor_bp.route('/donation_history')
def donation_history():
    user = get_current_user()
    if not user or user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    donor = Donor.query.filter_by(user_id=user['id']).first()
    if not donor:
        flash("Donor not found", "error")
        return redirect(url_for('donor.dashboard'))

    donations = Donation.query.filter_by(donor_id=donor.id).order_by(Donation.date.desc()).all()

    donation_data = []
    for donation in donations:
        next_eligible_date = donation.date.date() + timedelta(days=90)
        donation_data.append({
            "id": donation.id,
            "date": donation.date.strftime("%Y-%m-%d"),
            "center": donation.location,
            "type": "Whole Blood",
            "units": "350ml",
            "status": "Completed",
            "next_eligible": next_eligible_date.strftime("%Y-%m-%d"),
            "certificate_link": f"/static/certificates/certificate_{donation.id}.pdf",
            "notes": "N/A"
        })

    return render_template('donor/donation_history.html', donor=donor, donations=donation_data)


@donor_bp.route('/edit_profile', methods=['GET'])
def edit_profile():
    # Get the currently logged-in user
    user = get_current_user()

    # Check whether the user is logged in and is a donor
    if not user or user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    # Fetch the donor details using the logged-in user's ID
    donor = Donor.query.filter_by(user_id=user['id']).first()

    # If donor record is not found
    if not donor:
        flash("Donor not found.", "error")
        return redirect(url_for('donor.dashboard'))

    # Calculate donor eligibility
    if donor.last_donation_date:
        next_eligible_date = donor.last_donation_date + timedelta(days=90)
        eligible = datetime.today().date() >= next_eligible_date
    else:
        next_eligible_date = None
        eligible = True

    # Labels for medical history section
    field_labels = {
        'hiv': 'Have you had HIV/AIDS?',
        'hepatitis': 'Do you have Hepatitis B or C?',
        'cancer': 'Have you ever had Cancer?',
        'tb': 'Have you had Tuberculosis (TB)?',
        'medication': 'Are you currently on any antibiotics or medication?',
        'surgery': 'Any recent surgery (past 6 months)?',
        'diabetes_bp': 'Do you have Diabetes or High Blood Pressure?',
        'heart': 'Do you have Heart problems?',
        'pregnant': 'Are you currently pregnant or breastfeeding?',
        'alcohol': 'Do you consume alcohol or drugs regularly?',
        'tattoo': 'Do you have tattoos or piercings in the last 6 months?',
        'infection': 'Have you recently had fever, cold, or infection?'
    }

    # Existing values (defaults to "No" if attribute doesn't exist)
    field_values = {
        key: getattr(donor, key, "No")
        for key in field_labels
    }

    # Display the edit profile page
    return render_template(
        'donor/edit_profile.html',
        donor=donor,
        user=user,
        eligible=eligible,
        next_eligible_date=next_eligible_date,
        field_labels=field_labels,
        field_values=field_values
    )


@donor_bp.route('/update_profile', methods=['POST'])
def update_profile():
    user = get_current_user()

    if not user or user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    donor = Donor.query.filter_by(user_id=user['id']).first()

    if not donor:
        flash("Donor not found.", "error")
        return redirect(url_for('donor.dashboard'))

    donor.name = request.form.get('name')
    donor.email = request.form.get('email')
    donor.phone_number = request.form.get('phone_number')
    donor.dob = request.form.get('dob')
    donor.gender = request.form.get('gender')
    donor.address = request.form.get('address')
    donor.city = request.form.get('city')
    donor.blood_group = request.form.get('blood_group')
    donor.last_donation_date = request.form.get('last_donation_date')

    db.session.commit()

    flash("Profile updated successfully!", "success")
    return redirect(url_for('donor.dashboard'))


@donor_bp.route('/schedule', methods=['GET', 'POST'])
def schedule_donation():
    user = session.get('user')

    if not user or user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    user = session.get('user')

    if not user or user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    print("✔ Route accessed:", user['username'])
    donor = Donor.query.filter_by(user_id=user['id']).first()
    if not donor:
        flash("Donor not found.", "error")
        return redirect(url_for('donor.dashboard'))

    min_date = (donor.last_donation_date + timedelta(days=90)) if donor.last_donation_date else datetime.today()
    min_date_str = min_date.strftime('%Y-%m-%d')

    centers = DonationCenter.query.all()
    centers_json = json.dumps([
        {
            "id": c.id,
            "name": c.name,
            "address": c.address,
            "city": c.city,
            "state": c.state
        } for c in centers
    ])

    if request.method == 'POST':
        preferred_date = request.form['preferred_date']
        preferred_time = request.form['preferred_time']
        alternate_date = request.form.get('alternate_date')
        center_id = request.form['center_id']
        address = request.form.get('center_address')
        city_state = request.form.get('center_city')
        notes = request.form.get('notes')

        schedule = DonationSchedule(
            donor_id=donor.id,
            preferred_date=datetime.strptime(preferred_date, '%Y-%m-%d'),
            preferred_time=preferred_time,
            alternate_date=datetime.strptime(alternate_date, '%Y-%m-%d') if alternate_date else None,
            donation_center=center_id,
            center_address=address,
            city_state=city_state,
            notes=notes,
            status='scheduled'
        )
        db.session.add(schedule)
        db.session.commit()
        flash("Donation appointment scheduled successfully.")
        return redirect(url_for('donor.dashboard'))

    return render_template('donor/schedule.html',
                           donor=donor,
                           min_date=min_date_str,
                           centers=centers,
                           centers_json=centers_json)


@donor_bp.route('/find_request_page')
def find_request_page():
    user = get_current_user()
    if not user or user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    donor = Donor.query.filter_by(user_id=user['id']).first()

    if not donor:
        flash("Donor profile not found.", "error")
        return redirect(url_for('donor.dashboard'))

    requests = Recipient.query.filter_by(blood_group=donor.blood_group).order_by(Recipient.required_date.asc()).all()

    return render_template('donor/find_request.html',
                           user=user, donor=donor,
                           requests=requests,
                           hide_logout=True
)


@donor_bp.route('/my_appointments')
def my_appointments():
    user = get_current_user()
    if not user or user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    donor = Donor.query.filter_by(user_id=user['id']).first()

    if not donor:
        flash("Donor not found", "error")
        return redirect(url_for('donor.dashboard'))

    appointments = DonationSchedule.query.filter_by(donor_id=donor.id).order_by(DonationSchedule.preferred_date.desc()).all()

    return render_template('donor/donor_appointments.html', donor=donor, appointments=appointments)
