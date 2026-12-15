from flask import Blueprint, jsonify , request,session,make_response
from utils.decorators import admin_required
from extensions import db
from datetime import date,datetime

from io import BytesIO

from reportlab.platypus import PageBreak
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    KeepTogether

)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from models.user import User
from models.appointment import Appointment
from models.donor import Donor
from models.recipient import Recipient
from models.donation import Donation
from models.blood_request import BloodRequest
from models.blood_stock import BloodStock
from models.blood_bag import BloodBag
from models.transfusion import Transfusion
from models.donation_screening import DonationScreening



admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/api/admin"
)


@admin_bp.route("/dashboard", methods=["GET"])
@admin_required
def admin_dashboard():


    total_donors = Donor.query.count()

    total_recipients = Recipient.query.count()

    total_requests = BloodRequest.query.count()

    blood_groups = [
        "A+",
        "A-",
        "B+",
        "B-",
        "AB+",
        "AB-",
        "O+",
        "O-"
    ]

    blood_stock = []

    for blood_group in blood_groups:

        stock = BloodStock.query.filter_by(
            blood_group=blood_group
        ).first()

        blood_stock.append({
            "blood_group": blood_group,
            "quantity": stock.quantity if stock else 0
        })

    return jsonify({
        "total_donors": total_donors,
        "total_recipients": total_recipients,
        "total_requests": total_requests,
        "blood_stock": blood_stock
    }), 200

@admin_bp.route("/donors", methods=["GET"])
@admin_required
def get_all_donors():

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access required"
        }), 403

    donors = Donor.query.all()

    result = []

    for donor in donors:
        result.append({
            "id": donor.id,
            "user_id": donor.user_id,
            "name": donor.name,
            "age": donor.age,
            "gender": donor.gender,
            "blood_group": donor.blood_group,
            "phone": donor.phone,
            "address": donor.address
        })

    return jsonify(result), 200

@admin_bp.route("/recipients", methods=["GET"])
@admin_required
def get_all_recipients():

    recipients = Recipient.query.all()

    result = []

    for recipient in recipients:
        result.append({
            "id": recipient.id,
            "user_id": recipient.user_id,
            "name": recipient.name,
            "age": recipient.age,
            "gender": recipient.gender,
            "blood_group": recipient.blood_group,
            "phone": recipient.phone,
            "address": recipient.address
        })

    return jsonify(result), 200


@admin_bp.route("/blood-requests", methods=["GET"])
@admin_required
def get_all_blood_requests():

    requests = BloodRequest.query.all()

    result = []

    for blood_request in requests:
        result.append({
            "id": blood_request.id,
            "recipient_id": blood_request.recipient_id,
            "blood_group": blood_request.blood_group,
            "quantity": blood_request.quantity,
            "status": blood_request.status
        })

    return jsonify(result), 200

@admin_bp.route("/blood-requests/<int:request_id>/status", methods=["PUT"])
@admin_required
def update_blood_request_status(request_id):

    blood_request = BloodRequest.query.get(request_id)

    if not blood_request:
        return jsonify({
            "message": "Blood request not found"
        }), 404

    data = request.get_json()
    new_status = data.get("status")

    allowed_statuses = [
        "pending",
        "approved",
        "rejected",
        "completed"
    ]

    if new_status not in allowed_statuses:
        return jsonify({
            "message": "Invalid status",
            "allowed_statuses": allowed_statuses
        }), 400

    # Only pending requests can be changed
    if blood_request.status != "pending":
        return jsonify({
            "message": f"Request is already {blood_request.status}"
        }), 400

    # Check blood stock before approving
    if new_status == "approved":

        blood_stock = BloodStock.query.filter_by(
            blood_group=blood_request.blood_group
        ).first()

        if not blood_stock:
            return jsonify({
                "message": "Blood stock not available"
            }), 400

        if blood_stock.quantity < blood_request.quantity:
            return jsonify({
                "message": "Not enough blood available",
                "available": blood_stock.quantity,
                "required": blood_request.quantity
            }), 400

        # Deduct blood only after checking sufficient stock
        blood_stock.quantity -= blood_request.quantity

    blood_request.status = new_status

    db.session.commit()

    return jsonify({
        "message": "Blood request status updated successfully",
        "request_id": blood_request.id,
        "status": blood_request.status
    }), 200

@admin_bp.route("/expired-blood", methods=["GET"])
@admin_required
def get_expired_blood():

    today = date.today()

    expired_bags = BloodBag.query.filter(
        BloodBag.expiry_date < today,
        BloodBag.status == "available"
    ).all()

    result = []

    for bag in expired_bags:
        result.append({
            "id": bag.id,
            "barcode": bag.barcode,
            "blood_group": bag.blood_group,
            "quantity": bag.quantity,
            "collection_date": bag.collection_date.strftime("%Y-%m-%d"),
            "expiry_date": bag.expiry_date.strftime("%Y-%m-%d"),
            "status": bag.status
        })

    return jsonify(result), 200


@admin_bp.route("/expired-blood/<int:blood_bag_id>/discard", methods=["PUT"])
@admin_required
def discard_expired_blood(blood_bag_id):

    blood_bag = BloodBag.query.get(blood_bag_id)

    if not blood_bag:
        return jsonify({
            "message": "Blood bag not found"
        }), 404

    today = date.today()

    if blood_bag.expiry_date >= today:
        return jsonify({
            "message": "Blood bag has not expired yet"
        }), 400

    if blood_bag.status != "available":
        return jsonify({
            "message": f"Blood bag is already {blood_bag.status}"
        }), 400

    stock = BloodStock.query.filter_by(
        blood_group=blood_bag.blood_group
    ).first()

    if stock:
        stock.quantity -= blood_bag.quantity

        if stock.quantity < 0:
            stock.quantity = 0

    blood_bag.status = "discarded"

    db.session.commit()

    return jsonify({
        "message": "Expired blood bag discarded successfully",
        "blood_bag_id": blood_bag.id,
        "barcode": blood_bag.barcode,
        "blood_group": blood_bag.blood_group,
        "quantity_discarded": blood_bag.quantity,
        "status": blood_bag.status
    }), 200


@admin_bp.route("/appointments", methods=["GET"])
@admin_required
def get_admin_appointments():
    appointment_date = request.args.get("date")

    query = Appointment.query

    # Filter by date if provided
    if appointment_date:
        try:
            selected_date = datetime.strptime(
                appointment_date, "%Y-%m-%d"
            ).date()
        except ValueError:
            return jsonify({
                "message": "Date must be YYYY-MM-DD"
            }), 400

        query = query.filter(
            Appointment.appointment_date == selected_date
        )

    appointments = query.order_by(
        Appointment.appointment_time.asc()
    ).all()

    result = []

    for appointment in appointments:
        result.append({
            "appointment_id": appointment.id,
            "donor_id": appointment.donor_id,
            "donation_type": appointment.donation_type,
            "appointment_type": appointment.appointment_type,
            "location_type": appointment.location_type,
            "location_name": appointment.location_name,
            "appointment_date": appointment.appointment_date.strftime("%Y-%m-%d"),
            "appointment_time": appointment.appointment_time.strftime("%H:%M"),
            "status": appointment.status
        })

    return jsonify(result), 200

@admin_bp.route("/users/<int:user_id>/deactivate", methods=["PUT"])
@admin_required
def deactivate_user(user_id):

    user = User.query.get(user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    if user.role == "admin":
        return jsonify({
            "message": "Admin account cannot be deactivated"
        }), 400

    if not user.is_active:
        return jsonify({
            "message": "User is already deactivated"
        }), 400

    user.is_active = False
    db.session.commit()

    return jsonify({
        "message": "User deactivated successfully",
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "is_active": user.is_active
    }), 200

@admin_bp.route("/users/<int:user_id>/activate", methods=["PUT"])
@admin_required
def activate_user(user_id):

    user = User.query.get(user_id)

    if not user:
        return jsonify({"message": "User not found"}), 404

    if user.is_active:
        return jsonify({
            "message": "User is already active"
        }), 400

    user.is_active = True
    db.session.commit()

    return jsonify({
        "message": "User activated successfully",
        "user_id": user.id,
        "username": user.username,
        "role": user.role,
        "is_active": user.is_active
    }), 200

@admin_bp.route("/blood-shortage", methods=["GET"])
@admin_required
def get_blood_shortage():

    critical_threshold = 5

    valid_blood_groups = [
        "A+", "A-",
        "B+", "B-",
        "AB+", "AB-",
        "O+", "O-"
    ]

    result = []

    for blood_group in valid_blood_groups:

        stock = BloodStock.query.filter_by(
            blood_group=blood_group
        ).first()

        quantity = stock.quantity if stock else 0

        if quantity < critical_threshold:
            status = "critical"
        else:
            status = "sufficient"

        result.append({
            "blood_group": blood_group,
            "available_quantity": quantity,
            "critical_threshold": critical_threshold,
            "status": status
        })

    return jsonify(result), 200

@admin_bp.route("/donations", methods=["GET"])
@admin_required
def get_all_donations():

    donations = Donation.query.order_by(
        Donation.donation_date.desc()
    ).all()

    result = []

    for donation in donations:
        result.append({
            "donation_id": donation.id,
            "donor_id": donation.donor_id,
            "blood_group": donation.blood_group,
            "quantity": donation.quantity,
            "donation_date": donation.donation_date.strftime("%Y-%m-%d"),
            "status": donation.status
        })

    return jsonify(result), 200

@admin_bp.route("/donors/<int:donor_id>/contribution", methods=["GET"])
@admin_required
def get_donor_contribution(donor_id):

    donations = Donation.query.filter_by(
        donor_id=donor_id,
        status="completed"
    ).order_by(
        Donation.donation_date.asc()
    ).all()

    if not donations:
        return jsonify({
            "message": "No completed donations found for this donor"
        }), 404

    total_donations = len(donations)
    total_units = sum(
        donation.quantity for donation in donations
    )

    first_donation_date = donations[0].donation_date
    last_donation_date = donations[-1].donation_date

    average_units = total_units / total_donations

    return jsonify({
        "donor_id": donor_id,
        "total_donations": total_donations,
        "total_units_donated": total_units,
        "first_donation_date": first_donation_date.strftime("%Y-%m-%d"),
        "last_donation_date": last_donation_date.strftime("%Y-%m-%d"),
        "average_units_per_donation": round(average_units, 2),
        "lifetime_contribution": total_units
    }), 200

@admin_bp.route("/transfusions", methods=["GET"])
@admin_required
def get_all_transfusions():

    transfusions = Transfusion.query.order_by(
        Transfusion.transfusion_date.desc()
    ).all()

    result = []

    for transfusion in transfusions:
        result.append({
            "transfusion_id": transfusion.id,
            "recipient_id": transfusion.recipient_id,
            "blood_bag_id": transfusion.blood_bag_id,
            "blood_group": transfusion.blood_group,
            "quantity": transfusion.quantity,
            "transfusion_date": transfusion.transfusion_date.strftime("%Y-%m-%d"),
            "hospital_name": transfusion.hospital_name,
            "physician_name": transfusion.physician_name,
            "compatibility_status": transfusion.compatibility_status,
            "status": transfusion.status
        })

    return jsonify(result), 200

# ============================================================
# ADMIN DONOR REPORT - JSON + PDF
# ============================================================


@admin_bp.route("/donors/<int:donor_id>/report", methods=["GET"])
@admin_required
def admin_donor_report(donor_id):
    """Return donor report data as JSON for admin."""

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    donations = (
        Donation.query
        .filter_by(donor_id=donor_id)
        .order_by(Donation.donation_date.desc())
        .all()
    )

    total_donations = len(donations)
    total_units_donated = sum(
        donation.quantity for donation in donations
    )

    donation_history = []

    for donation in donations:
        donation_history.append({
            "donation_id": donation.id,
            "blood_group": donation.blood_group,
            "quantity": donation.quantity,
            "donation_date": (
                donation.donation_date.isoformat()
                if donation.donation_date
                else None
            ),
            "donation_type": donation.donation_type,
            "location_type": donation.location_type,
            "location_name": donation.location_name,
            "status": donation.status
        })

    return jsonify({
        "donor_details": {
            "donor_id": donor.id,
            "name": donor.name,
            "date_of_birth": (
                donor.date_of_birth.isoformat()
                if donor.date_of_birth
                else None
            ),
            "age": donor.age,
            "gender": donor.gender,
            "blood_group": donor.blood_group,
            "phone": donor.phone,
            "address": donor.address,
            "emergency_contact": donor.emergency_contact,
            "communication_preferences": donor.communication_preferences
        },
        "donation_summary": {
            "total_donations": total_donations,
            "total_units_donated": total_units_donated
        },
        "donation_history": donation_history
    }), 200


# ============================================================
# ADMIN DONOR REPORT - PDF DOWNLOAD
# ============================================================


@admin_bp.route("/donors/<int:donor_id>/report/download", methods=["GET"])
@admin_required
def admin_donor_report_pdf(donor_id):
    """Generate and download a donor report PDF for admin."""

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    donations = (
        Donation.query
        .filter_by(donor_id=donor_id)
        .order_by(Donation.donation_date.desc())
        .all()
    )

    total_donations = len(donations)
    total_units_donated = sum(
        donation.quantity for donation in donations
    )

    # --------------------------------------------------------
    # Create PDF in memory
    # --------------------------------------------------------

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    title_style = styles["Title"]
    heading_style = styles["Heading2"]

    elements = []

    # --------------------------------------------------------
    # 1. Title
    # --------------------------------------------------------

    elements.append(
        Paragraph(
            "Blood Bank Management System",
            title_style
        )
    )

    elements.append(
        Paragraph(
            "Donor Report",
            heading_style
        )
    )

    elements.append(Spacer(1, 20))

    # --------------------------------------------------------
    # 2. Donor Details
    # --------------------------------------------------------

    elements.append(
        Paragraph(
            "Donor Details",
            heading_style
        )
    )

    donor_details = [
        ["Donor ID", str(donor.id)],
        ["Full Name", donor.name],
        [
            "Date of Birth",
            donor.date_of_birth.strftime("%d-%b-%Y")
            if donor.date_of_birth
            else "Not Recorded"
        ],
        ["Age", str(donor.age)],
        ["Gender", donor.gender],
        ["Blood Group", donor.blood_group],
        ["Phone", donor.phone],
        ["Address", donor.address],
        [
            "Emergency Contact",
            donor.emergency_contact
            if donor.emergency_contact
            else "Not Recorded"
        ],
        [
            "Communication Preferences",
            donor.communication_preferences
            if donor.communication_preferences
            else "Not Recorded"
        ]
    ]

    donor_table = Table(
        donor_details,
        colWidths=[170, 330]
    )

    donor_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 6)
        ])
    )

    elements.append(donor_table)
    elements.append(Spacer(1, 20))

    # --------------------------------------------------------
    # 3. Donation Summary
    # --------------------------------------------------------

    elements.append(
        Paragraph(
            "Donation Summary",
            heading_style
        )
    )

    summary_data = [
        ["Total Donations", str(total_donations)],
        ["Total Units Donated", str(total_units_donated)]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[250, 250]
    )

    summary_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("PADDING", (0, 0), (-1, -1), 6)
        ])
    )

    elements.append(summary_table)
    elements.append(Spacer(1, 20))

    # --------------------------------------------------------
    # 4. Prepare Donation, Blood Bag and Screening Data
    # --------------------------------------------------------

    donation_data = [[
        "ID",
        "Date",
        "Blood Group",
        "Qty",
        "Type",
        "Location",
        "Status"
    ]]

    blood_bag_data = [[
        "Donation ID",
        "Bag ID",
        "Barcode",
        "Blood Group",
        "Quantity",
        "Collection Date",
        "Expiry Date",
        "Status"
    ]]

    screening_data = [[
        "Donation ID",
        "Weight",
        "Blood Pressure",
        "Pulse",
        "Hemoglobin",
        "Temperature",
        "Eligibility",
        "Deferral",
        "Deferral Reason",
        "HBsAg",
        "HIV",
        "HCV",
        "Syphilis",
        "Malaria",
        "Antibody Screening"
    ]]

    for donation in donations:
        # ----------------------------------------------------
        # Blood Bag
        # ----------------------------------------------------

        blood_bag = (
            BloodBag.query.get(donation.blood_bag_id)
            if donation.blood_bag_id is not None
            else None
        )

        if blood_bag:
            blood_bag_data.append([
                str(donation.id),
                str(blood_bag.id),
                blood_bag.barcode,
                blood_bag.blood_group,
                str(blood_bag.quantity),
                (
                    blood_bag.collection_date.strftime("%d-%b-%Y")
                    if blood_bag.collection_date
                    else "Not Recorded"
                ),
                (
                    blood_bag.expiry_date.strftime("%d-%b-%Y")
                    if blood_bag.expiry_date
                    else "Not Recorded"
                ),
                blood_bag.status
            ])

        # ----------------------------------------------------
        # Donation Screening
        # ----------------------------------------------------

        screening = (
            DonationScreening.query
            .filter_by(donation_id=donation.id)
            .first()
        )

        if screening:
            screening_data.append([
            str(donation.id),

        str(screening.weight)
        if screening.weight is not None
        else "Not Recorded",

        screening.blood_pressure
        if screening.blood_pressure
        else "Not Recorded",

        str(screening.pulse_rate)
        if screening.pulse_rate is not None
        else "Not Recorded",

        str(screening.hemoglobin)
        if screening.hemoglobin is not None
        else "Not Recorded",

        str(screening.temperature)
        if screening.temperature is not None
        else "Not Recorded",

        screening.eligibility_status
        if screening.eligibility_status
        else "Not Recorded",

        screening.deferral_status
        if screening.deferral_status
        else "Not Recorded",

        screening.deferral_reason
        if screening.deferral_reason
        else "Not Recorded",

        screening.hbsag_result
        if screening.hbsag_result
        else "Not Recorded",

        screening.hiv_result
        if screening.hiv_result
        else "Not Recorded",

        screening.hcv_result
        if screening.hcv_result
        else "Not Recorded",

        screening.syphilis_result
        if screening.syphilis_result
        else "Not Recorded",

        screening.malaria_result
        if screening.malaria_result
        else "Not Recorded",

        screening.antibody_screen_result
        if screening.antibody_screen_result
        else "Not Recorded"
            ])

        # ----------------------------------------------------
        # Donation History
        # ----------------------------------------------------

        donation_data.append([
            str(donation.id),
            (
                donation.donation_date.strftime("%d-%b-%Y")
                if donation.donation_date
                else "Not Recorded"
            ),
            donation.blood_group,
            str(donation.quantity),
            donation.donation_type or "Not Recorded",
            donation.location_name or "Not Recorded",
            donation.status
        ])

    # --------------------------------------------------------
    # 5. Donation History Table
    # --------------------------------------------------------

    elements.append(
        Paragraph(
            "Donation History",
            heading_style
        )
    )

    donation_table = Table(
        donation_data,
        colWidths=[
            30,
            65,
            65,
            35,
            75,
            110,
            60
        ],
        repeatRows=1
    )

    donation_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("PADDING", (0, 0), (-1, -1), 4)
        ])
    )

    elements.append(donation_table)
    elements.append(Spacer(1, 20))

    # --------------------------------------------------------
    # 6. Blood Bag Details
    # --------------------------------------------------------

    elements.append(
        Paragraph(
            "Blood Bag Details",
            heading_style
        )
    )

    if len(blood_bag_data) > 1:
        blood_bag_table = Table(
            blood_bag_data,
            colWidths=[
                50,
                45,
                90,
                55,
                50,
                75,
                75,
                60
            ],
            repeatRows=1
        )

        blood_bag_table.setStyle(
            TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 4)
            ])
        )

        elements.append(blood_bag_table)
    else:
        elements.append(
            Paragraph(
                "No blood bag record available.",
                styles["Normal"]
            )
        )

    # --------------------------------------------------------
    # 7. Donation Screening Details
    # --------------------------------------------------------

    if len(screening_data) > 1:
        screening_table = Table(
            screening_data,
            colWidths=[
                        35,   # Donation ID
                        40,   # Weight
                        55,   # Blood Pressure
                        35,   # Pulse
                        50,   # Hemoglobin
                        50,   # Temperature
                        50,   # Eligibility
                        45,   # Deferral
                        70,   # Deferral Reason
                        45,   # HBsAg
                        40,   # HIV
                        40,   # HCV
                        50,   # Syphilis
                        45,   # Malaria
                        60    # Antibody Screening
            ],
            repeatRows=1
        )

        screening_table.setStyle(
            TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 7),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("PADDING", (0, 0), (-1, -1), 4)
            ])
        )

        # Keep the heading and table together so the heading does
        # not get left alone at the bottom of a page.
        screening_section = KeepTogether([
            Spacer(1, 20),
            Paragraph(
                "Donation Screening Details",
                heading_style
            ),
            screening_table
        ])

        elements.append(screening_section)
    else:
        elements.append(Spacer(1, 20))
        elements.append(
            Paragraph(
                "Donation Screening Details",
                heading_style
            )
        )
        elements.append(
            Paragraph(
                "No screening record available.",
                styles["Normal"]
            )
        )

    # --------------------------------------------------------
    # 8. Build PDF
    # --------------------------------------------------------

    doc.build(elements)

    buffer.seek(0)

    response = make_response(buffer.getvalue())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = (
        f"attachment; filename=donor_{donor.id}_report.pdf"
    )

    return response
