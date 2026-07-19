from flask import Blueprint, render_template, request, Response, redirect, url_for, flash, abort,make_response,send_file,session, after_this_request
from app.models import Donor, Recipient, BloodRequest, BloodTest, BloodInventory,BloodStockTransaction, Appointment, Donation, User, BloodStock,BloodInventoryLog
from app.utils import (admin_required,
    get_donor_report,
    get_recipient_report,
    get_inventory_report,
    get_appointment_report,
    get_request_handling_report,
    create_pdf_for_recipient,
    get_blood_stock_transaction_data,
    get_activity_logs)
from app.models import ActivityLog
from datetime import date
import pdfkit
from flask_login import login_required,current_user
from app import db # ✅ Correct
from app.utils import is_eligible
from sqlalchemy import func
from datetime import datetime
from fpdf import FPDF
from app.utils import (get_request_status_stats,get_recipient_blood_group_stats )
import io,os
import csv
from flask_mail import Message
import pandas as pd
from app.utils import generate_donor_report_pdf  # You'll create this
from collections import Counter
from datetime import timedelta
from collections import defaultdict
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

LOW_STOCK_THRESHOLD = 5

# Admin Dashboard
@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    total_donors = Donor.query.count()
    total_recipients = Recipient.query.count()
    total_requests = BloodRequest.query.count()
    pending_requests = BloodRequest.query.filter_by(status='Pending').count()
    completed_requests = BloodRequest.query.filter_by(status='Completed').count()

    # Get all inventory records once
    inventory_data = BloodInventory.query.all()

    labels = [stock.blood_group for stock in inventory_data]
    values = [stock.quantity for stock in inventory_data]

    today = date.today()
    appointments_today = Appointment.query.filter_by(date=today).count()

    low_inventory = [stock for stock in inventory_data if int(stock.quantity) < 5]
    low_blood_groups = [s.blood_group for s in low_inventory]

    return render_template('admin/admin_dashboard.html',
                           stock_levels=inventory_data,
                           total_donors=total_donors,
                           total_recipients=total_recipients,
                           total_requests=total_requests,
                           pending_requests=pending_requests,
                           completed_requests=completed_requests,
                           appointments_today=appointments_today,
                           chart_labels=labels,
                           chart_values=values,
                           low_inventory=low_inventory,
                           low_blood_groups=low_blood_groups,
                           inventory_data=inventory_data)


# Manage Donors
@admin_bp.route('/donors')
@admin_required
def view_donors():
    blood_group = request.args.get('blood_group')
    city = request.args.get('city')
    status = request.args.get('status')
    query = Donor.query

    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    if city:
        query = query.filter_by(city=city)
    if status:
        query = query.filter_by(status=status)

    donors = query.all()
    return render_template('admin/view_donors.html', donors=donors)

@admin_bp.route('/donor/<int:donor_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit_donor(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    if request.method == 'POST':
        donor.name = request.form['name']
        donor.city = request.form.get('city')
        donor.phone_number = request.form['phone']
        donor.blood_group = request.form['blood_group']
        donor.health_history = request.form['health_history']
        donor.status = request.form['status']
        db.session.commit()
        flash('Donor updated successfully.')
        return redirect(url_for('admin.view_donors'))
    return render_template('admin/edit_donor.html', donor=donor)

def log_activity(admin_id, action, details=None):
    from app import db
    log = ActivityLog(admin_id=admin_id, action=action, details=details)
    db.session.add(log)
    db.session.commit()

@admin_bp.route('/activity-logs')
@login_required
@admin_required
def activity_logs():
    logs = ActivityLog.query.order_by(ActivityLog.timestamp.desc()).all()
    return render_template('admin/activity_logs.html', logs=logs)


@admin_bp.route('/donor/<int:donor_id>/toggle_status')
@admin_required
def toggle_donor_status(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    donor.status = 'blocked' if donor.status == 'active' else 'active'
    db.session.commit()
    flash(f'Donor status changed to {donor.status}.')
    return redirect(url_for('admin.view_donors'))

@admin_bp.route('/donor/<int:donor_id>/history')
@admin_required
def view_donation_history(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    donations = Donation.query.filter_by(donor_id=donor.id).all()
    return render_template('admin/donation_history.html', donor=donor, donations=donations)

@admin_bp.route('/donor/<int:donor_id>/schedule', methods=['GET', 'POST'])
@admin_required
def schedule_appointment(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    if request.method == 'POST':
        appt_date = request.form['date']
        new_appt = Appointment(donor_id=donor.id, date=appt_date)
        db.session.add(new_appt)
        db.session.commit()
        flash('Appointment scheduled successfully.')
        return redirect(url_for('admin.view_donors'))
    return render_template('admin/schedule_appointment.html', donor=donor)

@admin_bp.route('/donor/<int:donor_id>/generate_certificate/<int:donation_id>')
@admin_required
def generate_certificate(donor_id, donation_id):
    donor = Donor.query.get_or_404(donor_id)
    donation = Donation.query.get_or_404(donation_id)
    rendered = render_template('admin/certificate_template.html', donor=donor, donation=donation)

    path_wkhtmltopdf = r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe'
    config = pdfkit.configuration(wkhtmltopdf=path_wkhtmltopdf)

    pdf = pdfkit.from_string(rendered, False, configuration=config)
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=certificate_{donor.name}.pdf'
    return response

# Manage Recipients
@admin_bp.route('/manage_recipients')
@admin_required
def manage_recipients():
    recipients = Recipient.query.all()

    # Attach latest request ID to each recipient (if available)
    for recipient in recipients:
        latest_request = (
            BloodRequest.query
            .filter_by(recipient_id=recipient.id)
            .order_by(BloodRequest.required_datetime.desc())
            .first()
        )
        recipient.latest_request_id = latest_request.id if latest_request else None
        recipient.latest_request_status = latest_request.status if latest_request else None

    return render_template('admin/manage_recipients.html', recipients=recipients)


@admin_bp.route('/admin/recipients')
def view_recipients():
    recipients = Recipient.query.all()
    return render_template('admin/view_recipients.html', recipients=recipients)

@admin_bp.route('/requests')
@admin_required
def manage_requests():
    status = request.args.get('status')

    # Step 1: Filter by status first
    if status:

        filtered_requests = BloodRequest.query.filter(
            func.upper(BloodRequest.status) == status.upper()
        ).order_by(BloodRequest.request_date.desc()).all()
    else:
        filtered_requests = BloodRequest.query.order_by(BloodRequest.request_date.desc()).all()

    # Step 2: Remove duplicate recipients
    seen_recipient_ids = set()
    unique_requests = []
    for req in filtered_requests:
        if req.recipient_id not in seen_recipient_ids:
            unique_requests.append(req)
            seen_recipient_ids.add(req.recipient_id)

    # Step 3: Prepare eligible donors per request
    donor_map = {}
    for req in unique_requests:
        if req.recipient:
            eligible_donors = Donor.query.filter_by(blood_group=req.recipient.blood_group, status='active').all()
            donor_map[req.id] = eligible_donors
        else:
            donor_map[req.id] = []

    return render_template(
        'admin/manage_requests.html',
        requests=unique_requests,
        donor_map=donor_map,
        filter_status=status
    )


@admin_bp.route('/admin/update_request_status/<int:request_id>', methods=['POST'])
@admin_required
def update_request_status(request_id):
    request_obj = BloodRequest.query.get_or_404(request_id)
    new_status = request.form.get('status')

    if new_status:
        request_obj.status = new_status
        db.session.commit()
        flash("Request status updated.", "success")
    else:
        flash("No status selected.", "error")

    return redirect(url_for('admin.manage_requests'))


@admin_bp.route('/recipient/<int:recipient_id>/requests')
def view_recipient_requests(recipient_id):
    recipient = Recipient.query.get_or_404(recipient_id)
    requests = BloodRequest.query.filter_by(recipient_id=recipient_id).all()
    return render_template('admin/recipient_request_history.html', recipient=recipient, requests=requests)



@admin_bp.route('/blood_stock')
@admin_required
def view_stock():
    stock = BloodStock.query.all()
    return render_template('admin/blood_stock.html', stock=stock)

@admin_bp.route('/blood_stock/update/<int:stock_id>', methods=['POST'])
@admin_required
def handle_stock(stock_id):
    stock_item = BloodStock.query.get_or_404(stock_id)
    stock_item.units = int(request.form['units'])
    db.session.commit()
    flash("Stock updated successfully.")
    return redirect(url_for('admin.view_stock'))

@admin_bp.route('/admin/request/<int:request_id>/complete')
def complete_request(request_id):
    request = BloodRequest.query.get_or_404(request_id)
    request.status = 'completed'
    db.session.commit()
    flash("Request marked as completed.")
    return redirect(url_for('admin.manage_requests'))

@admin_bp.route('/admin/assign_donor/<int:request_id>', methods=['POST'])
@admin_required
def assign_donor_to_request(request_id):
    request_obj = BloodRequest.query.get_or_404(request_id)
    donor_id = request.form.get('donor_id')

    if donor_id:
        request_obj.assigned_donor_id = int(donor_id)
        request_obj.status = 'approved'
        db.session.commit()
        flash("Donor assigned and request approved.", "success")
    else:
        flash("No donor selected.", "error")

    return redirect(url_for('admin.manage_requests'))


@admin_bp.route('/admin/assign_donor/<int:request_id>/confirm/<int:donor_id>')
def confirm_donor_assignment(request_id, donor_id):
    request = BloodRequest.query.get_or_404(request_id)
    request.assigned_donor_id = donor_id
    request.status = 'approved'
    db.session.commit()
    flash("Donor assigned and request approved.")
    return redirect(url_for('admin.manage_requests'))

@admin_bp.route('/admin/request/<int:request_id>/approve')
def approve_request(request_id):
    request = BloodRequest.query.get_or_404(request_id)

    if not is_eligible(request.recipient_id, request.blood_group):
        flash("Recipient is not eligible or blood not available.", "error")
        return redirect(url_for('admin.manage_requests'))

    request.status = 'approved'
    db.session.commit()
    flash("Request approved successfully.", "success")
    return redirect(url_for('admin.manage_requests'))

@admin_bp.route('/recipients/<int:recipient_id>/delete', methods=['POST'])
def delete_recipient(recipient_id):
    recipient = Recipient.query.get_or_404(recipient_id)
    db.session.delete(recipient)
    db.session.commit()
    flash('Recipient account deleted successfully.', 'success')
    return redirect(url_for('admin.manage_recipients'))


@admin_bp.route('/recipient/<int:recipient_id>/profile')
@admin_required
def view_recipient_profile(recipient_id):
    recipient = Recipient.query.get_or_404(recipient_id)
    return render_template('admin/view_recipient_profile.html', recipient=recipient)

@admin_bp.route('/admin/recipient/<int:recipient_id>/deactivate', methods=['POST'])
@admin_required
def deactivate_recipient(recipient_id):
    recipient = Recipient.query.get_or_404(recipient_id)
    recipient.status = 'inactive'
    db.session.commit()
    flash('Recipient account deactivated successfully.', 'success')
    return redirect(url_for('admin.manage_recipients'))

@admin_bp.route('/recipient/<int:recipient_id>/toggle_status', methods=['POST'])
@admin_required
def toggle_recipient_status(recipient_id):
    recipient = Recipient.query.get_or_404(recipient_id)
    recipient.status = 'approved' if recipient.status == 'inactive' else 'inactive'
    db.session.commit()
    flash(f"Recipient status changed to {recipient.status}.")
    return redirect(url_for('admin.manage_recipients'))

@admin_bp.route('/manage_all_requests')
@admin_required
def manage_all_requests():
    requests = BloodRequest.query.all()
    return render_template('admin/manage_requests.html', requests=requests)

@admin_bp.route('/request/<int:request_id>')
@admin_required
def request_details(request_id):
    request_data = BloodRequest.query.get_or_404(request_id)
    eligible_donors = Donor.query.filter_by(blood_group=request_data.recipient.blood_group, status='active').all()
    return render_template('admin/request_detail.html', request=request_data, eligible_donors=eligible_donors)


@admin_bp.route('/appointments/<int:appointment_id>')
@admin_required
def view_appointment_details(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    return render_template('admin/appointment_details.html', appointment=appointment)


@admin_bp.route('/appointments')
@admin_required
def view_appointments():
    role = request.args.get('role')
    blood_group = request.args.get('blood_group')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    status = request.args.get('status')

    query = Appointment.query

    if role:
        query = query.filter_by(role=role)
    if blood_group:
        query = query.filter_by(blood_group=blood_group)
    if status:
        query = query.filter_by(status=status)
    if start_date and end_date:
        query = query.filter(Appointment.date.between(start_date, end_date))

    appointments = query.order_by(Appointment.date.desc()).all()
    return render_template('admin/view_appointments.html', appointments=appointments)

# admin_routes.py
@admin_bp.route('/appointments/edit/<int:appointment_id>', methods=['GET', 'POST'])
@admin_required
def edit_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)

    if request.method == 'POST':
        appointment.role = request.form['role']
        appointment.blood_group = request.form['blood_group']
        appointment.date = request.form['date']
        appointment.time = request.form['time']
        appointment.status = request.form['status']
        appointment.purpose = request.form['purpose']
        appointment.location = request.form['location']
        appointment.assigned_doctor = request.form['assigned_doctor']
        db.session.commit()
        flash('Appointment updated successfully!', 'success')
        return redirect(url_for('admin.view_appointments'))

    return render_template('admin/edit_appointment.html', appointment=appointment)


@admin_bp.route('/appointments/complete/<int:appointment_id>', methods=['POST'])
@admin_required
def mark_appointment_completed(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    appointment.status = 'Completed'
    db.session.commit()
    flash('Marked as completed.')
    return redirect(url_for('admin.view_appointment_details', appointment_id=appointment.id))

@admin_bp.route('/appointments/cancel/<int:appointment_id>', methods=['POST'])
@admin_required
def cancel_appointment(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    appointment.status = 'Cancelled'
    appointment.cancel_reason = request.form['reason']
    db.session.commit()
    flash('Appointment cancelled with reason.')
    return redirect(url_for('admin.view_appointment_details', appointment_id=appointment.id))

@admin_bp.route('/appointments/assign_staff/<int:appointment_id>', methods=['POST'])
@admin_required
def assign_staff(appointment_id):
    appointment = Appointment.query.get_or_404(appointment_id)
    staff_id = request.form['staff_id']
    appointment.assigned_staff_id = staff_id
    db.session.commit()
    flash('Staff assigned successfully.')
    return redirect(url_for('admin.view_appointment_details', appointment_id=appointment.id))

@admin_bp.route('/appointments/create', methods=['POST'])
@admin_required
def create_appointment():
    from app import db

    role = request.form.get('role')
    user_name = request.form.get('user_name')
    blood_group = request.form.get('blood_group')
    date_str = request.form.get('date')
    time_str = request.form.get('time')
    status = request.form.get('status')
    purpose = request.form.get('purpose')
    location = request.form.get('location')
    assigned_doctor = request.form.get('assigned_doctor')

    try:
        # Parse date and time
        appointment_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        appointment_time = datetime.strptime(time_str, '%H:%M').time()

        # Get user by role and name
        if role == 'donor':
            user = Donor.query.filter_by(name=user_name).first()
        else:
            user = Recipient.query.filter_by(name=user_name).first()

        # If user not found, abort with message
        if not user:
            flash(f"{role.capitalize()} '{user_name}' not found.", 'danger')
            return redirect(url_for('admin.view_appointments'))

        # Create appointment
        new_appt = Appointment(
            user_id=user.id,
            user_name=user_name,
            role=role,
            blood_group=blood_group,
            date=appointment_date,
            time=appointment_time,
            status=status,
            purpose=purpose,
            location=location,
            assigned_doctor=assigned_doctor
        )

        db.session.add(new_appt)
        db.session.commit()
        flash('Appointment created successfully!', 'success')

    except Exception as e:
        db.session.rollback()
        import traceback
        print(">>> ERROR during appointment creation:")
        print(traceback.format_exc())
        flash(f'Error: {str(e)}', 'danger')

    return redirect(url_for('admin.view_appointments'))


@admin_bp.route('/admin/reports')
@admin_required
def reports_dashboard():
    donor_data = get_donor_report()
    request_status_stats = get_recipient_report()
    inventory_data = get_inventory_report()
    appointment_data = get_appointment_report()
    request_handling_data = get_request_handling_report()
    login_logs = get_activity_logs()

    # If you're using this separately
    recipient_blood_group_stats = dict(
        db.session.query(BloodRequest.blood_group, func.count())
        .group_by(BloodRequest.blood_group)
        .all()
    )

    # You can also add dummy or real values for the following:
    repeat_recipients = []  # ← Add logic if needed
    top_hospitals = []  # ← Add logic if needed

    return render_template(
        'admin/reports_dashboard.html',
        donor_stats=donor_data,
        donor_monthly_count=donor_data['monthly_count'],
        donor_yearly_count=donor_data['yearly_count'],
        active_donors=donor_data['active'],
        inactive_donors=donor_data['inactive'],
        avg_donation_frequency=3,  # example
        top_donors=donor_data['top_donors'],
        recent_donors=[{'name': name, 'last_donation': date} for name, date in donor_data['last_donations'].items()],

        request_status_stats=request_status_stats,
        total_recipients=request_status_stats['total_requests'],
        recipient_blood_group_stats=recipient_blood_group_stats,
        repeat_recipients=repeat_recipients,
        top_hospitals=top_hospitals,

        blood_stock=dict(inventory_data['stock_levels']),
        low_stock=dict(inventory_data['low_stock']),

        total_appointments=appointment_data['total'],
        completed_appointments=appointment_data['completed'],
        missed_appointments=appointment_data['missed'],
        rescheduled_count=appointment_data['rescheduled'],
        cancelled_count=appointment_data['cancelled'],

        admin_request_counts=dict(request_handling_data.get('requests_by_admin', {})),
        avg_response_time=request_handling_data.get('average_response_time', 'N/A'),
        urgency_counts={
            'normal': dict(request_handling_data.get('urgency_types', {})).get('Normal', 0),
            'emergency': dict(request_handling_data.get('urgency_types', {})).get('Emergency', 0)
        },

        login_logs=login_logs
    )

@admin_bp.route('/admin/reports/donors')
@admin_required
def donor_reports():
    donor_data = get_donor_report()
    donors = Donor.query.all()
    donor_total = Donor.query.count()

    def extract_district(address):
        if not address:
            return "Unknown"
        if ',' in address:
            return address.split(',')[-1].strip()
        return address.strip()

    location_distribution = Counter([extract_district(d.address) for d in donors])

    return render_template(
        'admin/donor_reports.html',
        donor_monthly_count=donor_data['monthly_count'],
        donor_yearly_count=donor_data['yearly_count'],
        active_donors=donor_data['active'],
        inactive_donors=donor_data['inactive'],
        donor_total=donor_total,
        donation_frequency=donor_data['frequency'],
        top_donors=Donor.query.filter_by(status='active')
            .order_by(Donor.donation_frequency.desc())
            .limit(5).all(),
        donors=donors,
        location_distribution=location_distribution,
        last_donations=donor_data['last_donations']
    )

@admin_bp.route('/admin/reports/donors/pdf')
@admin_required
def export_donor_report_pdf():
    # You can generate PDF here (even a placeholder for now)
    return "PDF export functionality not implemented yet."


@admin_bp.route('/admin/donor/report/<int:donor_id>')
@admin_required
def download_donor_report(donor_id):
    donor = Donor.query.get_or_404(donor_id)
    pdf_path = generate_donor_report_pdf(donor)  # This should return a valid file path

    @after_this_request
    def remove_file(response):
        try:
            os.remove(pdf_path)
        except Exception as e:
            print(f"Error deleting file: {e}")
        return response

    return send_file(pdf_path, as_attachment=True)

@admin_bp.route('/admin/donor/report/excel')
@admin_required
def export_donor_report_excel():
    donors = Donor.query.all()

    output = io.StringIO()
    writer = csv.writer(output)

    # Column headers
    writer.writerow([
        'ID', 'Name', 'Email', 'DOB', 'Age', 'Blood Group', 'Gender',
        'Phone Number', 'Weight', 'Status', 'Address', 'City',
        'Last Donation Date', 'Active', 'Donation Frequency',
        'Total Volume Donated', 'Hemoglobin Level', 'Pulse Rate',
        'Infectious Disease Results', 'Donor Type', 'Blood Camp Info', 'Donation Location'
    ])

    for donor in donors:
        writer.writerow([
            donor.id, donor.name, donor.email,
            donor.dob.strftime('%Y-%m-%d') if donor.dob else '',
            donor.age,
            donor.blood_group,
            donor.gender,
            donor.phone_number,
            donor.weight,
            donor.status,
            donor.address,
            donor.city,
            donor.last_donation_date.strftime('%Y-%m-%d') if donor.last_donation_date else '',
            donor.is_active,
            donor.donation_frequency,
            donor.total_volume_donated,
            donor.hemoglobin_level,
            donor.pulse_rate,
            donor.infectious_disease_results,
            donor.donor_type,
            donor.blood_camp_info,
            donor.donation_location
        ])

    output.seek(0)
    return send_file(
        io.BytesIO(output.getvalue().encode()),
        mimetype='text/csv',
        as_attachment=True,
        download_name='donor_report_full.csv'
    )


@admin_bp.route('/admin/export-reports', methods=['POST'])
@admin_required
def export_reports():
    # Collect same data as reports_dashboard
    report_data = {
        "Donors": Donor.query.count(),
        "Recipients": Recipient.query.count(),
        # Add more as needed...
    }

    from fpdf import FPDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    for key, value in report_data.items():
        pdf.cell(200, 10, txt=f"{key}: {value}", ln=True)

    path = "app/static/reports/report_summary.pdf"
    pdf.output(path)
    return send_file(path, as_attachment=True)

@admin_bp.route('/admin/reports/recipients')
@admin_required
def recipient_reports():
    total_recipients = Recipient.query.count()

    status_dist = {
        'Active': Recipient.query.filter_by(is_active=True).count(),
        'Inactive': Recipient.query.filter_by(is_active=False).count()
    }

    blood_group_dist = dict(db.session.query(Recipient.blood_group, func.count()).group_by(Recipient.blood_group).all())
    age_dist = dict(db.session.query(Recipient.age, func.count()).group_by(Recipient.age).all())
    gender_dist = dict(db.session.query(Recipient.gender, func.count()).group_by(Recipient.gender).all())
    urgency_dist = dict(db.session.query(BloodRequest.urgency, func.count()).group_by(BloodRequest.urgency).all())
    status_counts = dict(db.session.query(BloodRequest.status, func.count()).group_by(BloodRequest.status).all())

    request_time = dict(
        db.session.query(
            func.date_format(BloodRequest.request_date, '%Y-%m'),
            func.count()
        ).group_by(func.date_format(BloodRequest.request_date, '%Y-%m')).all()
    )

    assigned_count = BloodRequest.query.filter(BloodRequest.assigned_donor_id.isnot(None)).count()
    unassigned_count = BloodRequest.query.filter(BloodRequest.assigned_donor_id.is_(None)).count()

    total_requests = assigned_count + unassigned_count

    if total_requests > 0:
        assigned_ratio = round((assigned_count / total_requests) * 100, 2)
        unassigned_ratio = round((unassigned_count / total_requests) * 100, 2)
    else:
        assigned_ratio = 0
        unassigned_ratio = 0

    donor_assign_ratio = {
        'Assigned': assigned_count,
        'Unassigned': unassigned_count
    }

    # ⏱️ Average time to assign donor (in minutes)
    from sqlalchemy import literal_column
    time_deltas = db.session.query(
        func.timestampdiff(literal_column("MINUTE"), BloodRequest.request_date, BloodRequest.donor_assigned_at)
    ).filter(
        BloodRequest.assigned_donor_id.isnot(None),
        BloodRequest.donor_assigned_at.isnot(None)
    ).all()

    time_values = [val[0] for val in time_deltas if val[0] is not None]
    avg_assignment_time = round(sum(time_values) / len(time_values), 2) if time_values else 0

    # 📊 Donor response stats
    donor_response = {
        'Accepted': BloodRequest.query.filter_by(response_status='Accepted').count(),
        'Rejected': BloodRequest.query.filter_by(response_status='Rejected').count(),
        'No Response': BloodRequest.query.filter(
            (BloodRequest.response_status.is_(None)) | (BloodRequest.response_status == '')
        ).count()
    }

    # 🔁 Repeat Requests
    repeat_requests = dict(
        db.session.query(Recipient.name, func.count(BloodRequest.id))
        .join(BloodRequest)
        .group_by(Recipient.id)
        .having(func.count(BloodRequest.id) > 1)
        .all()
    )

    # ⚠️ Eligibility Flags
    eligibility_flags = {
        'Frequent Requests': Recipient.query.filter(Recipient.eligibility_flag == True).count(),
        'Normal': Recipient.query.filter(
            (Recipient.eligibility_flag == False) | (Recipient.eligibility_flag == None)
        ).count()
    }

    # 📍 Location Distribution
    location_dist = dict(db.session.query(Recipient.city, func.count()).group_by(Recipient.city).all())

    # 📜 Request History Logs
    request_history = db.session.query(
        BloodRequest.id,
        Recipient.name.label('recipient_name'),
        BloodRequest.blood_group,
        BloodRequest.units,
        BloodRequest.submission_date,
        BloodRequest.status,
        BloodRequest.status_updated_at,
        Donor.name.label('donor_name'),
        BloodRequest.hospital_name,
        BloodRequest.hospital_address,
        BloodRequest.remarks
    ).join(Recipient, BloodRequest.recipient_id == Recipient.id) \
     .outerjoin(Donor, BloodRequest.assigned_donor_id == Donor.id) \
     .order_by(BloodRequest.submission_date.desc()).all()

    recipients = Recipient.query.all()

    return render_template('admin/recipient_reports.html',
                           recipients=recipients,
                           total_recipients=total_recipients,
                           status_dist=status_dist,
                           blood_group_dist=blood_group_dist,
                           age_dist=age_dist,
                           gender_dist=gender_dist,
                           urgency_dist=urgency_dist,
                           status_counts=status_counts,
                           request_time=request_time,
                           total_requests=total_requests,
                           assigned_count=assigned_count,
                           assigned_ratio=assigned_ratio,
                           unassigned_ratio=unassigned_ratio,
                           donor_response=donor_response,
                           repeat_requests=repeat_requests,
                           eligibility_flags=eligibility_flags,
                           location_dist=location_dist,
                           avg_assignment_time=avg_assignment_time,
                           request_history=request_history)



@admin_bp.route('/admin/reports/recipients/<int:recipient_id>/export/pdf')
@admin_required
def export_recipient_report_pdf(recipient_id):
    recipient = Recipient.query.get_or_404(recipient_id)

    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Heading
    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawCentredString(width / 2, height - 50, "🩸 Blood Bank Management")
    pdf.setFont("Helvetica", 14)
    pdf.drawCentredString(width / 2, height - 70, f"Recipient Report - {recipient.name}")

    y = height - 110
    pdf.setFont("Helvetica", 11)

    def write_line(label, value):
        nonlocal y
        pdf.drawString(50, y, f"{label}: {value}")
        y -= 18
        if y < 70:
            pdf.showPage()
            y = height - 50

    # Add personal details
    write_line("Recipient ID", recipient.id)
    write_line("Name", recipient.name)
    write_line("Age", recipient.age)
    write_line("Gender", recipient.gender)
    write_line("Blood Group", recipient.blood_group)
    write_line("Email", recipient.email)
    write_line("Phone", recipient.phone_number)
    write_line("City", recipient.city)
    write_line("Status", "Active" if recipient.is_active else "Inactive")

    # Add blood request history
    if recipient.blood_requests:
        pdf.setFont("Helvetica-Bold", 13)
        pdf.drawString(50, y - 10, "Blood Request History:")
        y -= 30
        pdf.setFont("Helvetica", 11)

        for req in recipient.blood_requests:
            write_line("Request ID", req.id)
            write_line("Blood Group", req.blood_group)
            write_line("Units", req.units)
            write_line("Status", req.status)
            write_line("Request Date", req.request_date)
            write_line("Required On", req.required_datetime)
            write_line("Urgency", req.urgency)
            write_line("Hospital", req.hospital_name)
            write_line("Hospital Address", req.hospital_address)
            write_line("Contact Person", req.contact_person)
            write_line("Phone", req.phone_number)
            write_line("Handled By", req.handled_by)
            write_line("Doctor Name", req.doctor_name)
            write_line("Submission Date", req.submission_date)
            write_line("Approved On", req.approved_on)
            write_line("Donor Assigned At", req.donor_assigned_at)
            write_line("Response Status", req.response_status)
            write_line("Remarks", req.remarks)
            write_line("Note", req.note)
            y -= 15  # spacing between entries
    else:
        write_line("Note", "No blood requests available for this recipient.")

    pdf.save()
    buffer.seek(0)
    return send_file(buffer,
                     as_attachment=True,
                     download_name=f'recipient_{recipient.name}_report.pdf',
                     mimetype='application/pdf')



@admin_bp.route('/admin/reports/recipients/export/excel')
@admin_required
def export_recipient_report_excel():
    from io import BytesIO
    import pandas as pd

    requests = BloodRequest.query.all()
    data = []
    for r in requests:
        data.append({
            'Recipient Name': r.recipient.name,
            'Blood Group': r.blood_group,
            'Units': r.units,
            'Status': r.status,
            'Request Date': r.request_date,
            'Required Datetime': r.required_datetime,
            'Urgency': r.urgency,
            'Hospital Name': r.hospital_name,
            'Hospital Address': r.hospital_address,
            'Phone Number': r.phone_number,
            'Contact Person': r.contact_person,
            'Handled By': r.handled_by,
            'Doctor Name': r.doctor_name,
            'Assigned Donor': r.donor.name if r.donor else 'N/A',
            'Note': r.note,
            'Response Status': r.response_status,
            'Approved On': r.approved_on,
            'Donor Assigned At': r.donor_assigned_at,
            'Submission Date': r.submission_date,
            'Status Updated At': r.status_updated_at,
            'Remarks': r.remarks
        })

    df = pd.DataFrame(data)
    output = BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, sheet_name='Recipient Requests', index=False)
        workbook = writer.book
        worksheet = writer.sheets['Recipient Requests']

        # Header + font formatting
        header_format = workbook.add_format({'bold': True, 'font_size': 14, 'bg_color': '#eee'})
        content_format = workbook.add_format({'font_size': 13})

        for col_num, value in enumerate(df.columns.values):
            worksheet.write(0, col_num, value, header_format)
            max_len = max(df[value].astype(str).map(len).max(), len(value)) + 2
            worksheet.set_column(col_num, col_num, max_len, content_format)

    output.seek(0)
    return send_file(output, as_attachment=True, download_name='recipient_detailed_report.xlsx',
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

@admin_bp.route('/blood-inventory')
@admin_required
def blood_inventory():
    inventory_data = BloodStock.query.order_by(BloodStock.expiry_date.asc()).all()

    # Low stock filter
    low_stock = db.session.query(
        BloodStock.blood_group,
        BloodStock.component,
        func.sum(BloodStock.quantity).label("quantity")
    ).group_by(BloodStock.blood_group, BloodStock.component
    ).having(func.sum(BloodStock.quantity) < LOW_STOCK_THRESHOLD).all()

    # Expiry tracker (units expiring in next 7 days)
    upcoming = datetime.today() + timedelta(days=7)
    expiring_units = BloodStock.query.filter(BloodStock.expiry_date <= upcoming).all()

    # Inventory logs
    inventory_logs = BloodInventoryLog.query.order_by(BloodInventoryLog.timestamp.desc()).limit(50).all()

    # Chart Data
    chart_data_query = db.session.query(
        BloodStock.blood_group,
        func.sum(BloodStock.quantity)
    ).group_by(BloodStock.blood_group).all()

    chart_labels = [row[0] for row in chart_data_query]
    chart_data = [row[1] for row in chart_data_query]

    return render_template('admin/blood_inventory.html',
                           inventory_data=inventory_data,
                           low_stock=low_stock,
                           expiring_units=expiring_units,
                           inventory_logs=inventory_logs,
                           chart_labels=chart_labels,
                           chart_data=chart_data)

# ----------------------------
# ADD NEW BLOOD UNITS
# ----------------------------
@admin_bp.route('/add-blood-unit', methods=['POST'])
@admin_required
def add_blood_unit():
    blood_group = request.form['blood_group']
    component = request.form['component']
    quantity = int(request.form['quantity'])
    collection_date = datetime.strptime(request.form['collection_date'], "%Y-%m-%d")
    expiry_date = datetime.strptime(request.form['expiry_date'], "%Y-%m-%d")
    source = request.form['source']
    admin_name = session['user']['username']

    new_unit = BloodStock(
        blood_group=blood_group,
        component=component,
        quantity=quantity,
        collection_date=collection_date,
        expiry_date=expiry_date,
        source=source
    )
    db.session.add(new_unit)

    # Log the addition
    log = BloodInventoryLog(
        action="Add",
        blood_group=blood_group,
        component=component,
        quantity=quantity,
        admin_name=admin_name
    )
    db.session.add(log)
    db.session.commit()

    flash("✅ New blood units added successfully.", "success")
    return redirect(url_for('admin.blood_inventory'))


# ----------------------------
# ISSUE BLOOD TO RECIPIENT
# ----------------------------
@admin_bp.route('/issue-blood', methods=['POST'])
@admin_required
def issue_blood():
    recipient_id = request.form['recipient_id']
    blood_group = request.form['blood_group']
    quantity = int(request.form['quantity'])
    issue_date = datetime.strptime(request.form['issue_date'], "%Y-%m-%dT%H:%M")
    admin_name = session['user']['username']

    available_units = BloodStock.query.filter_by(blood_group=blood_group).order_by(BloodStock.expiry_date).all()
    issued = 0

    for unit in available_units:
        if issued >= quantity:
            break
        if unit.quantity <= (quantity - issued):
            issued += unit.quantity
            db.session.delete(unit)
        else:
            unit.quantity -= (quantity - issued)
            issued = quantity

    if issued < quantity:
        flash(f"⚠️ Only {issued} units issued due to insufficient stock.", "warning")
    else:
        flash(f"✅ Issued {quantity} units of {blood_group} to recipient ID {recipient_id}.", "info")

    # Log the issuance
    log = BloodInventoryLog(
        action="Issue",
        blood_group=blood_group,
        component="Mixed/Various",
        quantity=issued,
        admin_name=admin_name
    )
    db.session.add(log)
    db.session.commit()

    return redirect(url_for('admin.blood_inventory'))


# ----------------------------
# DISPOSE EXPIRED UNITS
# ----------------------------
@admin_bp.route('/dispose/<int:unit_id>', methods=['POST'])
@admin_required
def dispose_unit(unit_id):
    unit = BloodStock.query.get_or_404(unit_id)
    admin_name = session['user']['username']

    log = BloodInventoryLog(
        action="Dispose",
        blood_group=unit.blood_group,
        component=unit.component,
        quantity=unit.quantity,
        admin_name=admin_name
    )

    db.session.add(log)
    db.session.delete(unit)
    db.session.commit()

    flash(f"🗑️ Disposed expired unit: {unit.blood_group} - {unit.component}.", "warning")
    return redirect(url_for('admin.blood_inventory'))

@admin_bp.route('/update-stock', methods=['POST'])
@admin_required
def update_stock():
    blood_group = request.form.get('blood_group')
    component = request.form.get('component')
    quantity_change = int(request.form.get('quantity'))

    # Get the most recent stock unit for this group/component
    unit = BloodStock.query.filter_by(
        blood_group=blood_group,
        component=component
    ).order_by(BloodStock.expiry_date.asc()).first()

    if unit:
        unit.quantity += quantity_change

        # Don't allow negative stock
        if unit.quantity < 0:
            unit.quantity = 0

        db.session.commit()

        # Log the update
        log = BloodInventoryLog(
            action="Update",
            blood_group=blood_group,
            component=component,
            quantity=unit.quantity,
            admin_name=current_user.username
        )
        db.session.add(log)
        db.session.commit()

        flash(f"Updated {blood_group} ({component}) stock to {unit.quantity} units.", "success")
    else:
        flash("Matching blood stock entry not found.", "danger")

    return redirect(url_for('admin.blood_inventory'))

@admin_bp.route('/blood-inventory-report')
@admin_required
def blood_inventory_report():
    # 1. Blood Stock Transactions (Inflow and Outflow)
    inflow_data = BloodStockTransaction.query.filter_by(transaction_type='inflow').order_by(
        BloodStockTransaction.timestamp.desc()).all()
    outflow_data = BloodStockTransaction.query.filter_by(transaction_type='outflow').order_by(
        BloodStockTransaction.timestamp.desc()).all()

    # 2. Expiry Tracking
    today = datetime.today()
    soon_expire = today + timedelta(days=7)
    expiring_soon = BloodStock.query.filter(
        BloodStock.expiry_date <= soon_expire,
        BloodStock.expiry_date >= today
    ).all()
    expired_units = BloodStock.query.filter(
        BloodStock.expiry_date < today
    ).all()

    # 3. Blood Collection Trends (last 6 months)
    monthly_donations = db.session.query(
        func.date_format(BloodStockTransaction.timestamp, "%Y-%m"),
        func.count()
    ).filter(BloodStockTransaction.transaction_type == 'inflow').group_by(
        func.date_format(BloodStockTransaction.timestamp, "%Y-%m")
    ).all()

    monthly_donations = [
        ("Jan", 12),
        ("Feb", 15),
        ("Mar", 9),
        ("Apr", 18),
        # ...
    ]

    # 4. Detailed Issuance History
    issuance_history = BloodRequest.query.filter(
        BloodRequest.status == 'Completed',
        BloodRequest.updated_at.isnot(None)
    ).order_by(BloodRequest.updated_at.desc()).all()

    # 5. Blood Source Report (now from transactions)
    source_data = db.session.query(
        BloodStockTransaction.source, func.count()
    ).filter(BloodStockTransaction.transaction_type == 'inflow'
             ).group_by(BloodStockTransaction.source).all()

    # 6. Test Results Summary
    test_summary = db.session.query(
        BloodTest.status, func.count()
    ).group_by(BloodTest.status).all()

    return render_template('admin/blood_inventory_report.html',
                           inflow_data=inflow_data,
                           outflow_data=outflow_data,
                           expiring_soon=expiring_soon,
                           expired_units=expired_units,
                           monthly_donations=monthly_donations,
                           issuance_history=issuance_history,
                           source_data=source_data,
                           test_summary=test_summary)

from flask import Response
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

@admin_bp.route('/download-recipient-blood-pdf')
def download_recipient_blood_pdf():
    # Query data
    data = db.session.query(
        Recipient.name,
        BloodRequest.units,
        BloodRequest.updated_at
    ).join(BloodRequest, Recipient.id == BloodRequest.recipient_id).filter(
        BloodRequest.status == 'Completed'
    ).all()

    # Create a PDF buffer in memory
    buffer = io.BytesIO()

    # Create a canvas for the PDF
    pdf = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Title
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(200, height - 50, "Recipient Blood Inventory Report")

    # Table header
    pdf.setFont("Helvetica-Bold", 12)
    y = height - 80
    pdf.drawString(50, y, "Recipient Name")
    pdf.drawString(250, y, "Units Received")
    pdf.drawString(400, y, "Date Issued")

    # Table content
    pdf.setFont("Helvetica", 12)
    y -= 20
    for name, units, date_issued in data:
        if y < 50:  # New page if too low
            pdf.showPage()
            y = height - 50

        pdf.drawString(50, y, name)
        pdf.drawString(250, y, str(units))
        pdf.drawString(400, y, date_issued.strftime('%Y-%m-%d') if date_issued else 'N/A')
        y -= 20

    pdf.save()
    buffer.seek(0)

    return Response(buffer, mimetype='application/pdf',
                    headers={"Content-Disposition": "attachment;filename=recipient_blood_report.pdf"})


@admin_bp.route('/download-recipient-report/<int:recipient_id>')
def download_recipient_report(recipient_id):
    recipient = Recipient.query.get(recipient_id)
    if not recipient:
        abort(404)

    pdf_bytes = create_pdf_for_recipient(recipient)

    return send_file(
        io.BytesIO(pdf_bytes),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"recipient_{recipient.name}_blood_report.pdf"
    )