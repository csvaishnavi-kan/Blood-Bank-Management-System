from app.models import Donor, DonationSchedule, User,Donation, BloodRequest, BloodStock, Appointment, ActivityLog
from flask import redirect, url_for, session, flash
from functools import wraps
from app.models import BloodStockTransaction
from datetime import datetime
from sqlalchemy import func
from app import db
import os
from datetime import date
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas



# ----------------------------
# Eligibility Function
# ----------------------------

def is_eligible(recipient_id, blood_group):
    recent_requests = BloodRequest.query.filter_by(recipient_id=recipient_id).order_by(BloodRequest.request_date.desc()).first()
    if recent_requests and (datetime.utcnow() - recent_requests.request_date).days < 30:
        return False
    stock = BloodStock.query.filter_by(blood_group=blood_group).first()
    return stock and stock.units > 0

# ----------------------------
# Get current user from session
# ----------------------------

def get_current_user():
    return session.get('user')

# ----------------------------
# Get donor by user ID
# ----------------------------

def get_donor_by_user_id(user_id):
    return Donor.query.filter_by(user_id=user_id).first()

# ----------------------------
# Certificate generation
# ----------------------------

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def generate_donation_certificate(donation, donor, output_path):
    file_path = os.path.join(output_path, f"donation_certificate_{donation.id}.pdf")

    c = canvas.Canvas(file_path, pagesize=A4)
    width, height = A4

    c.setFont("Helvetica-Bold", 20)
    c.drawCentredString(width / 2, height - 100, "Donation Certificate")

    c.setFont("Helvetica", 12)
    c.drawString(100, height - 150, f"Donor Name: {donor.name}")
    c.drawString(100, height - 170, f"Donation ID: {donation.id}")
    c.drawString(100, height - 190, f"Date: {donation.date.strftime('%Y-%m-%d')}")
    c.drawString(100, height - 210, f"Donation Center: {donation.location}")
    c.drawString(100, height - 230, f"Status: Completed")

    c.drawString(100, height - 270, "We appreciate your life-saving contribution.")
    c.showPage()
    c.save()

    return file_path

# ----------------------------
# Admin-only route decorator
# ----------------------------

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get('user_role') not in ['admin', 'superadmin', 'moderator']:
            flash("Access denied. Admins only.", "error")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


# ----------------------------
# Reporting Functions
# ----------------------------
from datetime import datetime
from sqlalchemy import func
from app.models import Donor, DonationSchedule

def calculate_donation_frequency():
    total_donations = db.session.query(DonationSchedule).count()
    total_donors = db.session.query(Donor).count()
    if total_donors == 0:
        return 0
    return round(total_donations / total_donors, 2)

def get_donor_report():
    now = datetime.utcnow()
    month_start = now.replace(day=1)
    year_start = now.replace(month=1, day=1)

    frequency = calculate_donation_frequency()

    return {
        'monthly_count': Donor.query.filter(Donor.last_donation_date >= month_start).count(),
        'yearly_count': Donor.query.filter(Donor.last_donation_date >= year_start).count(),
        'active': Donor.query.filter(Donor.status == 'active').count(),
        'inactive': Donor.query.filter(Donor.status == 'inactive').count(),
        'frequency': frequency,
        'top_donors': Donor.query
            .join(DonationSchedule, DonationSchedule.donor_id == Donor.id)
            .group_by(Donor.id)
            .order_by(func.count(DonationSchedule.id).desc())
            .limit(5)
            .all(),
        'last_donations': {
            d.name: d.last_donation_date.strftime('%Y-%m-%d') if d.last_donation_date else 'N/A'
            for d in Donor.query.all()
        },
        'total': Donor.query.count(),
        'by_city': dict(
            db.session.query(Donor.city, func.count(Donor.id))
            .group_by(Donor.city)
            .all()
        )
    }


def generate_donor_report_pdf(donor):
    file_path = os.path.join(os.getcwd(), 'app', f'temp_donor_report_{donor.id}.pdf')
    c = canvas.Canvas(file_path, pagesize=A4)

    width, height = A4
    y = height - 50

    # Header
    c.setFont("Helvetica-Bold", 16)
    c.drawString(180, y, "🩸 Donor Medical & Donation Report")
    y -= 40

    # Donor Demographics
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Donor Demographics and Contact Information:")
    c.setFont("Helvetica", 11)
    y -= 20
    c.drawString(50, y, f"Unique Donor ID: {donor.id}")
    y -= 20
    c.drawString(50, y, f"Name: {donor.name}")
    y -= 20
    c.drawString(50, y, f"Date of Birth: {donor.dob}")
    y -= 20
    c.drawString(50, y, f"Gender: {donor.gender}")
    y -= 20
    c.drawString(50, y, f"Address: {donor.address}")
    y -= 20
    c.drawString(50, y, f"Phone Number: {donor.phone_number}")
    y -= 20
    c.drawString(50, y, f"Email: {donor.email}")
    y -= 30

    # Donation History Section
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Blood Donation History:")
    y -= 20
    c.setFont("Helvetica", 11)
    c.drawString(50, y, f"Blood Type: {donor.blood_group}")
    y -= 20
    c.drawString(50, y, f"Last Donation Date: {donor.last_donation_date}")
    y -= 20
    c.drawString(50, y, f"Donation Frequency: {donor.donation_frequency} times/year")
    y -= 20
    c.drawString(50, y, f"Total Volume Donated: {donor.total_volume_donated} ml")
    y -= 30

    # Eligibility & Testing
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Donor Eligibility and Testing Results:")
    y -= 20
    c.setFont("Helvetica", 11)
    c.drawString(50, y, f"Age: {donor.age}")
    y -= 20
    c.drawString(50, y, f"Weight: {donor.weight} kg")
    y -= 20
    c.drawString(50, y, f"Hemoglobin Level: {donor.hemoglobin_level} g/dL")
    y -= 20
    c.drawString(50, y, f"Pulse Rate: {donor.pulse_rate} bpm")
    y -= 20
    c.drawString(50, y, f"Infectious Disease Results: {donor.infectious_disease_results}")
    y -= 30

    # Other Info
    c.setFont("Helvetica-Bold", 12)
    c.drawString(50, y, "Other Information:")
    y -= 20
    c.setFont("Helvetica", 11)
    c.drawString(50, y, f"Donor Type: {donor.donor_type}")
    y -= 20
    c.drawString(50, y, f"Blood Camp Info: {donor.blood_camp_info}")
    y -= 20
    c.drawString(50, y, f"Donation Location: {donor.donation_location}")
    y -= 40

    c.setFont("Helvetica-Oblique", 10)
    c.drawString(50, y, f"Generated on {date.today().strftime('%d-%m-%Y')}")

    c.save()
    return file_path

# app/utils.py

def get_recipient_report():
    total = BloodRequest.query.count()
    return {
        'total_requests': total,
        'approved': BloodRequest.query.filter_by(status='Approved').count(),
        'pending': BloodRequest.query.filter_by(status='Pending').count(),
        'rejected': BloodRequest.query.filter_by(status='Rejected').count()
    }


def get_inventory_report():
    return {
        'stock_levels': db.session.query(BloodStock.blood_group, BloodStock.units).all(),
        'low_stock': db.session.query(BloodStock.blood_group, BloodStock.units).filter(BloodStock.units < 5).all(),  # Assuming 5 is threshold
        'inflow_outflow': [],  # You can compute donation vs issued stats
        'monthly_trend': [],   # Add monthly tracking logic
        'issued_units': []     # Add issued units by date/location if you track that
    }

def get_appointment_report():
    return {
        'total': Appointment.query.count(),
        'completed': Appointment.query.filter_by(status='Completed').count(),
        'missed': Appointment.query.filter_by(status='Missed').count(),
        'by_location': db.session.query(Appointment.location, func.count()).group_by(Appointment.location).all(),
        'rescheduled': Appointment.query.filter_by(status='Rescheduled').count(),
        'cancelled': Appointment.query.filter_by(status='Cancelled').count()
    }

def get_request_handling_report():
    return {
        # Remove the faulty line below
        # 'requests_by_admin': db.session.query(BloodRequest.handled_by, func.count()).group_by(BloodRequest.handled_by).all(),

        'average_response_time': "N/A",
        'load_by_day': [],
        'urgency_types': db.session.query(BloodRequest.urgency, func.count()).group_by(BloodRequest.urgency).all()
    }

def get_request_status_stats():
    return dict(
        db.session.query(BloodRequest.status, func.count(BloodRequest.id))
        .group_by(BloodRequest.status)
        .all()
    )

def get_recipient_blood_group_stats():
    return dict(
        db.session.query(BloodRequest.blood_group, func.count(BloodRequest.id))
        .group_by(BloodRequest.blood_group)
        .all()
    )


def get_activity_logs():
    return ActivityLog.query.order_by(ActivityLog.timestamp.desc()).limit(50).all()

def get_blood_stock_transaction_data():
    inflow_data = BloodStockTransaction.query.filter_by(transaction_type='inflow').all()
    outflow_data = BloodStockTransaction.query.filter_by(transaction_type='outflow').all()
    return inflow_data, outflow_data
# utils.py

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import io

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch

def create_pdf_for_recipient(recipient):
    """
    Generate a PDF report for a Recipient including their info and blood requests.
    Returns PDF file as bytes.
    """
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter

    # Title
    c.setFont("Helvetica-Bold", 16)
    c.drawCentredString(width / 2, height - inch, f"Blood Inventory Report for {recipient.name}")

    # Recipient Info
    c.setFont("Helvetica", 12)
    text_y = height - inch * 1.5
    line_height = 16

    info_lines = [
        f"Recipient ID: {recipient.id}",
        f"Name: {recipient.name}",
        f"Blood Group: {recipient.blood_group}",
        f"Age: {recipient.age or 'N/A'}",
        f"Gender: {recipient.gender or 'N/A'}",
        f"City: {recipient.city or 'N/A'}",
        f"Phone: {recipient.phone_number or 'N/A'}",
        f"Hospital: {recipient.hospital_name or 'N/A'}",
        f"Urgency: {recipient.urgency or 'N/A'}",
        f"Request Date: {recipient.request_date.strftime('%Y-%m-%d') if recipient.request_date else 'N/A'}",
        f"Status: {recipient.status or 'N/A'}",
    ]

    for line in info_lines:
        c.drawString(inch, text_y, line)
        text_y -= line_height

    # Separator
    text_y -= line_height
    c.setFont("Helvetica-Bold", 14)
    c.drawString(inch, text_y, "Blood Requests:")
    text_y -= line_height

    # Blood Requests List
    c.setFont("Helvetica", 12)
    requests = recipient.requests  # related blood requests

    if not requests:
        c.drawString(inch, text_y, "No blood issuance records found.")
        text_y -= line_height
    else:
        for req in requests:
            if text_y < inch:  # add page break if near bottom
                c.showPage()
                c.setFont("Helvetica", 12)
                text_y = height - inch
            date_str = req.updated_at.strftime('%Y-%m-%d') if getattr(req, 'updated_at', None) else (
                req.request_date.strftime('%Y-%m-%d') if req.request_date else 'N/A')
            units = getattr(req, 'units_needed', 'N/A')
            c.drawString(inch, text_y, f"Request ID: {req.id} | Date: {date_str} | Units: {units}")
            text_y -= line_height

    c.showPage()
    c.save()

    pdf = buffer.getvalue()
    buffer.close()
    return pdf



