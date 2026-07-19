from flask import Blueprint, render_template, request, redirect, url_for, flash,session
from app.models import Recipient, Donor
from app.extensions import db
from app.utils import get_current_user
import os


recipient_bp = Blueprint('recipient', __name__, url_prefix='/recipient')

@recipient_bp.route('/dashboard')
def dashboard():
    user = get_current_user()
    if not user or user.get('role') != 'recipient':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    recipient = Recipient.query.filter_by(id=user['id']).first()
    return render_template('recipient/dashboard.html', user=user, recipient=recipient)


@recipient_bp.route('/edit_profile', methods=['GET', 'POST'])
def edit_profile():
    user = get_current_user()
    if not user or user.get('role') != 'recipient':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    recipient = Recipient.query.filter_by(id=user['id']).first()

    if request.method == 'POST':
        recipient.email = request.form.get('email')
        recipient.phone_number = request.form.get('phone_number')
        recipient.units_needed = request.form.get('units_needed')
        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for('recipient.dashboard'))

    return render_template('recipient/edit_profile.html', recipient=recipient, user=user)


@recipient_bp.route('/view_donors')
def view_donors():
    user = get_current_user()
    if not user or user.get('role') != 'recipient':
        flash("Unauthorized", "error")
        return redirect(url_for('auth.login'))

    donors = Donor.query.all()  # You can later add filters like blood_group or location
    return render_template('recipient/view_donors.html', user=user, donors=donors)


@recipient_bp.route('/new_request')
def new_request():
    return render_template('recipient/new_request.html')

@recipient_bp.route('/request_history')
def request_history():
    user = get_current_user()
    if not user or user.get('role') != 'recipient':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    recipient = Recipient.query.filter_by(id=user['id']).first()
    # Add logic to fetch recipient-specific history
    return render_template('recipient/request_history.html', recipient=recipient, user=user)

@recipient_bp.route('/request_blood', methods=['GET', 'POST'])
def request_blood():
    from app.models import BloodRequest  # Create this model if not already created
    user = get_current_user()
    if not user or user.get('role') != 'recipient':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    recipient = Recipient.query.filter_by(id=user['id']).first()

    if request.method == 'POST':
        blood_group = request.form.get('blood_group')
        quantity = request.form.get('quantity')
        reason = request.form.get('reason')
        hospital = request.form.get('hospital')
        required_datetime = request.form.get('required_datetime')

        new_request = BloodRequest(
            recipient_id=recipient.id,
            blood_group=blood_group,
            quantity=quantity,
            reason=reason,
            hospital=hospital,
            required_datetime=required_datetime
        )
        db.session.add(new_request)
        db.session.commit()

        flash("Blood request submitted successfully.", "success")
        return redirect(url_for('recipient.dashboard'))

    return render_template('recipient/request_blood.html', user=user, recipient=recipient)

@recipient_bp.route('/upload_profile_pic', methods=['POST'])
def upload_profile_pic():
    user = session.get('user')
    if not user or user.get('role') != 'recipient':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    file = request.files.get('profile_pic')
    if file:
        upload_folder = os.path.join('static', 'uploads', 'profile_pics')
        os.makedirs(upload_folder, exist_ok=True)

        filename = f"profile_{user['id']}.png"
        file_path = os.path.join(upload_folder, filename)
        file.save(file_path)
        flash("Profile photo uploaded successfully.", "success")
    else:
        flash("No file selected.", "error")

    return redirect(url_for('recipient.dashboard'))


@recipient_bp.route('/view_donor/<int:donor_id>')
def view_donor(donor_id):
    user = get_current_user()
    if not user or user.get('role') != 'recipient':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    donor = Donor.query.get_or_404(donor_id)
    return render_template('recipient/donor_profile.html', donor=donor, user=user)

