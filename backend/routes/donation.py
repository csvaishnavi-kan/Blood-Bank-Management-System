from flask import Blueprint, request, jsonify, session, make_response
from datetime import datetime, date
import uuid

from io import BytesIO

from reportlab.lib.pagesizes import A4
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet

from extensions import db
from models.donation import Donation
from models.donor import Donor
from models.blood_stock import BloodStock
from models.blood_bag import BloodBag
from models.blood_drive import BloodDrive
from models.drive_registration import DriveRegistration


donation_bp = Blueprint(
    "donation",
    __name__,
    url_prefix="/api/donations"
)



def get_logged_in_donor():
    """
    Get the donor profile belonging to
    the currently logged-in user.
    """

    if "user_id" not in session:
        return None

    donor = Donor.query.filter_by(
        user_id=session["user_id"]
    ).first()

    return donor


def can_access_donor(donor_id):
    """
    Check whether the logged-in user can
    access the specified donor.
    """

    # Not logged in
    if "user_id" not in session:
        return False

    # Admin can access any donor
    if session.get("role") == "admin":
        return True

    # Donor can access only their own donor profile
    donor = get_logged_in_donor()

    if donor and donor.id == donor_id:
        return True

    return False


@donation_bp.route("/", methods=["POST"])
def create_donation():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # -----------------------------------------------------
    # Check request body
    # -----------------------------------------------------

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    donor_id = data.get("donor_id")
    blood_group = data.get("blood_group")
    quantity = data.get("quantity")
    donation_date = data.get("donation_date")

    donation_type = data.get("donation_type")
    location_type = data.get("location_type")
    location_name = data.get("location_name")
    blood_bag_id = data.get("blood_bag_id")
    blood_drive_id = data.get("blood_drive_id")

    # -----------------------------------------------------
    # Check donor ownership
    # -----------------------------------------------------

    if not can_access_donor(donor_id):
        return jsonify({
            "message": (
                "You can only create a donation "
                "for your own donor account"
            )
        }), 403

    data = request.get_json()

    donor_id = data.get("donor_id")
    blood_group = data.get("blood_group")
    quantity = data.get("quantity")
    donation_date = data.get("donation_date")

    donation_type = data.get("donation_type")
    location_type = data.get("location_type")
    location_name = data.get("location_name")
    blood_bag_id = data.get("blood_bag_id")

    if not donor_id or quantity is None or not donation_date:
        return jsonify({
            "message": "Donor ID, quantity and donation date are required"
        }), 400

    # Phase 3 fields
    if donation_type not in ["Whole Blood", "Plasma", "Platelets"]:
        return jsonify({
            "message": "Donation type must be Whole Blood, Plasma or Platelets"
        }), 400

    if location_type not in ["blood_bank_branch", "mobile_blood_drive"]:
        return jsonify({
            "message": "Location type must be blood_bank_branch or mobile_blood_drive"
        }), 400

    if not location_name:
        return jsonify({
            "message": "Location name is required"
        }), 400

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    if blood_group and blood_group != donor.blood_group:
        return jsonify({
            "message": "Blood group does not match donor's registered blood group"
        }), 400

    if quantity <= 0:
        return jsonify({
            "message": "Quantity must be greater than 0"
        }), 400

    try:
        donation_date = datetime.strptime(
            donation_date,
            "%Y-%m-%d"
        ).date()
    except ValueError:
        return jsonify({
            "message": "Date must be in YYYY-MM-DD format"
        }), 400

        # Validate campus blood drive when provided
    blood_drive = None

    if blood_drive_id is not None:
        try:
            blood_drive_id = int(blood_drive_id)
        except (TypeError, ValueError):
            return jsonify({
                "message": "Invalid blood drive ID"
            }), 400

        blood_drive = BloodDrive.query.get(blood_drive_id)

        if not blood_drive:
            return jsonify({
                "message": "Blood drive not found"
            }), 404

        if location_type != "mobile_blood_drive":
            return jsonify({
                "message": "Campus drive donations must use mobile_blood_drive location type"
            }), 400

        if not (
            blood_drive.start_date
            <= donation_date
            <= blood_drive.end_date
        ):
            return jsonify({
                "message": "Donation date must be within the blood drive dates"
            }), 400

        registration = DriveRegistration.query.filter_by(
            drive_id=blood_drive_id,
            donor_id=donor_id,
            status="attended"
        ).first()

        if not registration:
            return jsonify({
                "message": "Donor must be registered and marked as attended for this drive"
            }), 403

    # Check blood bag
    blood_bag = None

    if blood_bag_id is not None:

        blood_bag = BloodBag.query.get(blood_bag_id)

        if not blood_bag:
            return jsonify({
                "message": "Blood bag not found"
            }), 404

        if blood_bag.blood_group != donor.blood_group:
            return jsonify({
                "message": "Blood bag blood group does not match donor's blood group"
            }), 400

    donation = Donation(
        donor_id=donor_id,
        blood_group=donor.blood_group,
        quantity=quantity,
        donation_date=donation_date,
        donation_type=donation_type,
        location_type=location_type,
        location_name=location_name,
        blood_bag_id=blood_bag_id,
        blood_drive_id=blood_drive_id,
        status="pending"
    )

    db.session.add(donation)

    db.session.commit()

    return jsonify({
        "message": "Donation submitted successfully. Awaiting admin approval",
        "donation_id": donation.id,
        "donor_id": donor.id,
        "blood_group": donor.blood_group,
       # "quantity_added": quantity,
        "donation_type": donation.donation_type,
        "location_type": donation.location_type,
        "location_name": donation.location_name,
        "blood_bag_id": donation.blood_bag_id,
        "blood_bag_barcode": (
            blood_bag.barcode if blood_bag else None
        ),
       # "current_stock": stock.quantity
    }), 201


@donation_bp.route("/donor/<int:donor_id>", methods=["GET"])
def get_donor_donations(donor_id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # -----------------------------------------------------
    # Check ownership
    # -----------------------------------------------------

    if not can_access_donor(donor_id):
        return jsonify({
            "message": "You can only view your own donations"
        }), 403

    # -----------------------------------------------------
    # Check donor
    # -----------------------------------------------------

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    # -----------------------------------------------------
    # Get donation history
    # -----------------------------------------------------

    donations = Donation.query.filter_by(
        donor_id=donor_id
    ).order_by(
        Donation.donation_date.desc()
    ).all()

    # -----------------------------------------------------
    # Prepare response
    # -----------------------------------------------------

    result = []

    for donation in donations:

        result.append({
            "id": donation.id,
            "donor_id": donation.donor_id,
            "blood_group": donation.blood_group,
            "quantity": donation.quantity,
            "donation_date": (
                donation.donation_date.strftime("%Y-%m-%d")
                if donation.donation_date
                else None
            ),
            "status": donation.status
        })

    return jsonify(result), 200


@donation_bp.route("/donor/<int:donor_id>/report", methods=["GET"])
def donor_report(donor_id):


    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # -----------------------------------------------------
    # Check ownership
    # -----------------------------------------------------

    if not can_access_donor(donor_id):
        return jsonify({
            "message": "You can only view your own report"
        }), 403

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    donations = Donation.query.filter_by(
        donor_id=donor_id
    ).order_by(
        Donation.donation_date.desc()
    ).all()

    # -----------------------------
    # Donation Summary
    # -----------------------------

    total_donations = len(donations)

    total_units_donated = sum(
        donation.quantity for donation in donations
    )

    first_donation_date = None
    last_donation_date = None
    average_quantity = 0

    if donations:
        dates = [
            donation.donation_date
            for donation in donations
            if donation.donation_date
        ]

        if dates:
            first_donation_date = min(dates).isoformat()
            last_donation_date = max(dates).isoformat()

        average_quantity = round(
            total_units_donated / total_donations,
            2
        )

    # -----------------------------
    # Donation History
    # -----------------------------

    donation_history = []

    for donation in donations:

        screening = donation.screening

        blood_bag = donation.blood_bag

        donation_data = {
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
            "status": donation.status,

            # Blood bag details
            "blood_bag": {
                "blood_bag_id": blood_bag.id if blood_bag else None,
                "barcode": blood_bag.barcode if blood_bag else None,
                "collection_date": (
                    blood_bag.collection_date.isoformat()
                    if blood_bag and blood_bag.collection_date
                    else None
                ),
                "expiry_date": (
                    blood_bag.expiry_date.isoformat()
                    if blood_bag and blood_bag.expiry_date
                    else None
                ),
                "quantity": (
                    blood_bag.quantity
                    if blood_bag
                    else None
                ),
                "status": (
                    blood_bag.status
                    if blood_bag
                    else None
                )
            },

            # Screening details
            "screening": {
                "weight": (
                    screening.weight
                    if screening
                    else None
                ),
                "blood_pressure": (
                    screening.blood_pressure
                    if screening
                    else None
                ),
                "pulse_rate": (
                    screening.pulse_rate
                    if screening
                    else None
                ),
                "hemoglobin": (
                    screening.hemoglobin
                    if screening
                    else None
                ),
                "temperature": (
                    screening.temperature
                    if screening
                    else None
                ),
                "eligibility_status": (
                    screening.eligibility_status
                    if screening
                    else None
                ),
                "deferral_status": (
                    screening.deferral_status
                    if screening
                    else None
                ),
                "deferral_reason": (
                    screening.deferral_reason
                    if screening
                    else None
                ),

                # Laboratory results
                "hbsag_result": (
                    screening.hbsag_result
                    if screening
                    else None
                ),
                "hiv_result": (
                    screening.hiv_result
                    if screening
                    else None
                ),
                "hcv_result": (
                    screening.hcv_result
                    if screening
                    else None
                ),
                "syphilis_result": (
                    screening.syphilis_result
                    if screening
                    else None
                ),
                "malaria_result": (
                    screening.malaria_result
                    if screening
                    else None
                ),
                "antibody_screen_result": (
                    screening.antibody_screen_result
                    if screening
                    else None
                )
            }
        }

        donation_history.append(donation_data)

    # -----------------------------
    # Final Report
    # -----------------------------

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
            "total_units_donated": total_units_donated,
            "first_donation_date": first_donation_date,
            "last_donation_date": last_donation_date,
            "average_quantity_per_donation": average_quantity
        },

        "donation_history": donation_history
    }), 200

@donation_bp.route("/my-report/download", methods=["GET"])
def download_my_report():

    # -----------------------------
    # Check login
    # -----------------------------
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if session.get("role") != "donor":
        return jsonify({
            "message": "Donor access required"
        }), 403

    # -----------------------------
    # Find donor
    # -----------------------------
    donor = Donor.query.filter_by(
        user_id=session["user_id"]
    ).first()

    if not donor:
        return jsonify({
            "message": "Donor profile not found"
        }), 404

    # -----------------------------
    # Get donations
    # -----------------------------
    donations = Donation.query.filter_by(
        donor_id=donor.id
    ).order_by(
        Donation.donation_date.desc()
    ).all()

    total_donations = len(donations)

    total_units = sum(
        donation.quantity for donation in donations
    )

    average_quantity = (
        round(total_units / total_donations, 2)
        if total_donations > 0
        else 0
    )

    dates = [
        donation.donation_date
        for donation in donations
        if donation.donation_date
    ]

    first_donation = (
        min(dates).strftime("%d-%b-%Y")
        if dates else "Not Recorded"
    )

    last_donation = (
        max(dates).strftime("%d-%b-%Y")
        if dates else "Not Recorded"
    )

    # -----------------------------
    # Create PDF
    # -----------------------------
    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=35,
        bottomMargin=35
    )

    styles = getSampleStyleSheet()

    title_style = styles["Title"]
    heading_style = styles["Heading2"]
    normal_style = styles["BodyText"]

    story = []

    # -----------------------------
    # Header
    # -----------------------------
    story.append(
        Paragraph(
            "BLOOD BANK MANAGEMENT SYSTEM",
            title_style
        )
    )

    story.append(
        Paragraph(
            "DONOR DETAILED PROFILE & HISTORICAL REPORT",
            heading_style
        )
    )

    story.append(Spacer(1, 15))

    # -----------------------------
    # 1. DONOR IDENTIFICATION
    # -----------------------------
    story.append(
        Paragraph(
            "1. DONOR IDENTIFICATION",
            heading_style
        )
    )

    dob = (
        donor.date_of_birth.strftime("%d-%b-%Y")
        if donor.date_of_birth
        else "Not Recorded"
    )

    donor_details = [
        ["Donor ID", str(donor.id)],
        ["Full Name", donor.name],
        ["Date of Birth", dob],
        ["Age", str(donor.age)],
        ["Gender", donor.gender],
        ["Blood Group", donor.blood_group],
        ["Contact", donor.phone],
        ["Address", donor.address],
        [
            "Emergency Contact",
            donor.emergency_contact or "Not Recorded"
        ],
        [
            "Communication Preferences",
            donor.communication_preferences or "Not Recorded"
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
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(donor_table)
    story.append(Spacer(1, 15))

    # -----------------------------
    # 2. DONATION SUMMARY
    # -----------------------------
    story.append(
        Paragraph(
            "2. DONATION SUMMARY",
            heading_style
        )
    )

    summary_table = Table(
        [
            ["Total Donations", str(total_donations)],
            ["Total Units Donated", str(total_units)],
            ["First Donation Date", first_donation],
            ["Last Donation Date", last_donation],
            [
                "Average Quantity Per Donation",
                str(average_quantity)
            ]
        ],
        colWidths=[250, 250]
    )

    summary_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(summary_table)
    story.append(Spacer(1, 15))

    # -----------------------------
    # 3. DONATION HISTORY
    # -----------------------------
    story.append(
        Paragraph(
            "3. DONATION HISTORY",
            heading_style
        )
    )

    for donation in donations:

        story.append(
            Paragraph(
                f"Donation ID: {donation.id}",
                normal_style
            )
        )

        donation_date = (
            donation.donation_date.strftime("%d-%b-%Y")
            if donation.donation_date
            else "Not Recorded"
        )

        donation_data = [
            ["Donation Date", donation_date],
            ["Blood Group", donation.blood_group],
            ["Quantity", str(donation.quantity)],
            [
                "Donation Type",
                donation.donation_type or "Not Recorded"
            ],
            [
                "Location Type",
                donation.location_type or "Not Recorded"
            ],
            [
                "Location Name",
                donation.location_name or "Not Recorded"
            ],
            ["Status", donation.status]
        ]

        # -----------------------------
        # Blood Bag
        # -----------------------------
        blood_bag = donation.blood_bag

        if blood_bag:

            collection_date = (
                blood_bag.collection_date.strftime("%d-%b-%Y")
                if blood_bag.collection_date
                else "Not Recorded"
            )

            expiry_date = (
                blood_bag.expiry_date.strftime("%d-%b-%Y")
                if blood_bag.expiry_date
                else "Not Recorded"
            )

            donation_data.extend([
                ["Blood Bag ID", str(blood_bag.id)],
                ["Barcode", blood_bag.barcode],
                ["Collection Date", collection_date],
                ["Expiry Date", expiry_date],
                ["Blood Bag Quantity", str(blood_bag.quantity)],
                ["Blood Bag Status", blood_bag.status]
            ])

        else:

            donation_data.extend([
                ["Blood Bag ID", "Not Recorded"],
                ["Barcode", "Not Recorded"],
                ["Collection Date", "Not Recorded"],
                ["Expiry Date", "Not Recorded"],
                ["Blood Bag Quantity", "Not Recorded"],
                ["Blood Bag Status", "Not Recorded"]
            ])

        # -----------------------------
        # Screening
        # -----------------------------
        screening = donation.screening

        if screening:

            donation_data.extend([
                [
                    "Weight",
                    f"{screening.weight} kg"
                    if screening.weight is not None
                    else "Not Recorded"
                ],
                [
                    "Blood Pressure",
                    screening.blood_pressure or "Not Recorded"
                ],
                [
                    "Pulse Rate",
                    str(screening.pulse_rate)
                    if screening.pulse_rate is not None
                    else "Not Recorded"
                ],
                [
                    "Hemoglobin",
                    f"{screening.hemoglobin} g/dL"
                    if screening.hemoglobin is not None
                    else "Not Recorded"
                ],
                [
                    "Temperature",
                    f"{screening.temperature} °C"
                    if screening.temperature is not None
                    else "Not Recorded"
                ],
                [
                    "Eligibility",
                    screening.eligibility_status
                ],
                [
                    "Deferral Status",
                    screening.deferral_status
                ],
                [
                    "Deferral Reason",
                    screening.deferral_reason or "None"
                ],
                [
                    "HBsAg Result",
                    screening.hbsag_result or "Not Recorded"
                ],
                [
                    "HIV Result",
                    screening.hiv_result or "Not Recorded"
                ],
                [
                    "HCV Result",
                    screening.hcv_result or "Not Recorded"
                ],
                [
                    "Syphilis Result",
                    screening.syphilis_result or "Not Recorded"
                ],
                [
                    "Malaria Result",
                    screening.malaria_result or "Not Recorded"
                ],
                [
                    "Antibody Screen",
                    screening.antibody_screen_result or "Not Recorded"
                ]
            ])

        else:

            donation_data.append(
                ["Screening", "Not Recorded"]
            )

        donation_table = Table(
            donation_data,
            colWidths=[180, 320],
            repeatRows=0
        )

        donation_table.setStyle(
            TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5)
            ])
        )

        story.append(donation_table)
        story.append(Spacer(1, 15))

    # -----------------------------
    # Footer note
    # -----------------------------
    story.append(
        Paragraph(
            "Note: Laboratory results and screening information "
            "are shown only when recorded in the system.",
            normal_style
        )
    )

    # -----------------------------
    # Build PDF
    # -----------------------------
    document.build(story)

    buffer.seek(0)

    response = make_response(buffer.getvalue())

    response.headers["Content-Type"] = "application/pdf"
    response.headers[
        "Content-Disposition"
    ] = "attachment; filename=donor_report.pdf"

    return response


# =========================================================
# ADMIN - GET ALL DONATIONS
# =========================================================


@donation_bp.route("/admin/all", methods=["GET"])
def get_all_donations():

    # Check login
    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Login required"
        }), 401

    # Check admin access
    if session.get("role") != "admin":
        return jsonify({
            "success": False,
            "message": "Admin access required"
        }), 403

    # Fetch all donations
    donations = Donation.query.order_by(
        Donation.donation_date.desc(),
        Donation.id.desc()
    ).all()

    result = []

    for donation in donations:

        donor = donation.donor
        screening = donation.screening
        blood_bag = donation.blood_bag

        result.append({

            # Donation details
            "donation_id": donation.id,
            "donor_id": donation.donor_id,
            "blood_group": donation.blood_group,
            "quantity": donation.quantity,

            "donation_date": (
                donation.donation_date.strftime("%Y-%m-%d")
                if donation.donation_date else None
            ),

            "donation_type": donation.donation_type,
            "location_type": donation.location_type,
            "location_name": donation.location_name,
            "status": donation.status,

            # Rejection details
            "rejection_reason": donation.rejection_reason,

            # Donor details
            "donor_name": donor.name if donor else "Unknown",
            "donor_phone": donor.phone if donor else "Not available",
            "donor_age": donor.age if donor else None,
            "donor_gender": donor.gender if donor else None,
            "donor_address": donor.address if donor else None,

            # Blood bag details
            "blood_bag_id": donation.blood_bag_id,
            "barcode": (
                blood_bag.barcode if blood_bag else None
            ),

            # Screening details
            "screening": {

                "screening_id": screening.id,
                "weight": screening.weight,
                "blood_pressure": screening.blood_pressure,
                "pulse_rate": screening.pulse_rate,
                "hemoglobin": screening.hemoglobin,
                "temperature": screening.temperature,

                "eligibility_status": screening.eligibility_status,
                "deferral_status": screening.deferral_status,
                "deferral_reason": screening.deferral_reason,

                "hbsag_result": screening.hbsag_result,
                "hiv_result": screening.hiv_result,
                "hcv_result": screening.hcv_result,
                "syphilis_result": screening.syphilis_result,
                "malaria_result": screening.malaria_result,
                "antibody_screen_result": screening.antibody_screen_result

            } if screening else None

        })

    return jsonify({
        "success": True,
        "total_donations": len(result),
        "donations": result
    }), 200



# =========================================================
# ADMIN - DONATION SUMMARY
# =========================================================

@donation_bp.route("/admin/summary", methods=["GET"])
def get_donation_summary():

    # Check login
    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Login required"
        }), 401

    # Check admin access
    if session.get("role") != "admin":
        return jsonify({
            "success": False,
            "message": "Admin access required"
        }), 403

    # Fetch donation records
    donations = Donation.query.all()

    total_donations = len(donations)

    completed_donations = [
        d for d in donations if d.status == "completed"
    ]

    pending_donations = [
        d for d in donations if d.status == "pending"
    ]

    rejected_donations = [
        d for d in donations if d.status == "rejected"
    ]

    # Calculate collected units from completed donations only
    units_collected = sum(
        d.quantity for d in completed_donations
    )

    # Screening statistics
    screened_donations = [
        d for d in donations if d.screening
    ]

    eligible_donations = sum(
        1 for d in screened_donations
        if d.screening.eligibility_status == "eligible"
    )

    ineligible_donations = sum(
        1 for d in screened_donations
        if d.screening.eligibility_status == "ineligible"
    )

    deferred_donations = sum(
        1 for d in screened_donations
        if d.screening.deferral_status == "deferred"
    )

    return jsonify({

        "success": True,

        "summary": {
            "total_donations": total_donations,
            "completed_donations": len(completed_donations),
            "pending_donations": len(pending_donations),
            "rejected_donations": len(rejected_donations),
            "units_collected": units_collected,

            "screened_donations": len(screened_donations),
            "eligible_donations": eligible_donations,
            "ineligible_donations": ineligible_donations,
            "deferred_donations": deferred_donations
        }

    }), 200


@donation_bp.route("/admin/<int:donation_id>/approve", methods=["PUT"])
def approve_donation(donation_id):
    if "user_id" not in session:
        return jsonify({"success": False, "message": "Login required"}), 401

    if session.get("role") != "admin":
        return jsonify({"success": False, "message": "Admin access required"}), 403

    donation = Donation.query.get(donation_id)

    if not donation:
        return jsonify({"success": False, "message": "Donation not found"}), 404

    if donation.status != "pending":
        return jsonify({
            "success": False,
            "message": "Only pending donations can be approved"
        }), 409

    if donation.quantity != 1:
        return jsonify({
            "success": False,
            "message": "Each donation must contain exactly 1 unit"
        }), 400

    if donation.blood_bag_id is not None:
        return jsonify({
            "success": False,
            "message": "A blood bag is already linked to this donation"
        }), 409

    screening = donation.screening

    if not screening:
        return jsonify({
            "success": False,
            "message": "Donation screening is required before approval"
        }), 400

    if screening.eligibility_status != "eligible":
        return jsonify({
            "success": False,
            "message": "Donation is not marked eligible"
        }), 400

    if screening.deferral_status != "none":
        return jsonify({
            "success": False,
            "message": "Deferred donations cannot be approved"
        }), 400

    infection_results = [
        screening.hbsag_result,
        screening.hiv_result,
        screening.hcv_result,
        screening.syphilis_result,
        screening.malaria_result
    ]

    if any(result != "non-reactive" for result in infection_results):
        return jsonify({
            "success": False,
            "message": "All infection screening results must be non-reactive"
        }), 400

    if screening.antibody_screen_result != "negative":
        return jsonify({
            "success": False,
            "message": "Antibody screening result must be negative"
        }), 400

    data = request.get_json(silent=True) or {}
    expiry_date_text = data.get("expiry_date")

    if not expiry_date_text:
        return jsonify({
            "success": False,
            "message": "Expiry date is required"
        }), 400

    try:
        expiry_date = datetime.strptime(
            expiry_date_text, "%Y-%m-%d"
        ).date()
    except ValueError:
        return jsonify({
            "success": False,
            "message": "Expiry date must use YYYY-MM-DD format"
        }), 400

    today = date.today()

    if donation.donation_date > today:
        return jsonify({
            "success": False,
            "message": "Donation date cannot be in the future"
        }), 400

    if expiry_date <= donation.donation_date:
        return jsonify({
            "success": False,
            "message": "Expiry date must be after the donation date"
        }), 400

    if expiry_date < today:
        return jsonify({
            "success": False,
            "message": "Expiry date cannot be in the past"
        }), 400

    try:
        # Generate a unique barcode
        while True:
            barcode = "BB-" + uuid.uuid4().hex[:12].upper()
            if not BloodBag.query.filter_by(barcode=barcode).first():
                break

        # Create one blood bag for this donation
        blood_bag = BloodBag(
            barcode=barcode,
            blood_group=donation.blood_group,
            quantity=1,
            collection_date=donation.donation_date,
            expiry_date=expiry_date,
            status="available"
        )

        db.session.add(blood_bag)
        db.session.flush()

        # Find or create the corresponding blood stock row
        stock = BloodStock.query.filter_by(
            blood_group=donation.blood_group
        ).first()

        if not stock:
            stock = BloodStock(
                blood_group=donation.blood_group,
                quantity=0
            )
            db.session.add(stock)
            db.session.flush()

        # Link the bag and update donation status
        donation.blood_bag_id = blood_bag.id
        donation.status = "completed"

        # Increase stock by exactly one unit
        stock.quantity += 1
        print("STOCK AFTER APPROVAL:", stock.blood_group, stock.quantity)

        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Donation approved successfully",
            "donation": {
                "id": donation.id,
                "status": donation.status
            },
            "blood_bag": {
                "id": blood_bag.id,
                "barcode": blood_bag.barcode,
                "blood_group": blood_bag.blood_group,
                "quantity": blood_bag.quantity,
                "collection_date": blood_bag.collection_date.isoformat(),
                "expiry_date": blood_bag.expiry_date.isoformat()
            },
            "blood_stock": {
                "blood_group": stock.blood_group,
                "quantity": stock.quantity
            }
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Donation approval failed",
            "error": str(e)
        }), 500


@donation_bp.route("/admin/<int:donation_id>/reject", methods=["PUT"])
def reject_donation(donation_id):

    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Login required"
        }), 401

    if session.get("role") != "admin":
        return jsonify({
            "success": False,
            "message": "Admin access required"
        }), 403

    donation = Donation.query.get(donation_id)

    if not donation:
        return jsonify({
            "success": False,
            "message": "Donation not found"
        }), 404

    if donation.status != "pending":
        return jsonify({
            "success": False,
            "message": "Only pending donations can be rejected"
        }), 409

    if donation.blood_bag_id is not None:
        return jsonify({
            "success": False,
            "message": "A blood bag is already linked to this donation"
        }), 409

    data = request.get_json(silent=True) or {}
    rejection_reason = (data.get("rejection_reason") or "").strip()

    if not rejection_reason:
        return jsonify({
            "success": False,
            "message": "Rejection reason is required"
        }), 400

    try:
        donation.status = "rejected"
        donation.rejection_reason = rejection_reason

        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Donation rejected successfully",
            "donation": {
                "id": donation.id,
                "status": donation.status,
                "rejection_reason": donation.rejection_reason
            }
        }), 200

    except Exception as e:
        db.session.rollback()

        return jsonify({
            "success": False,
            "message": "Unable to reject donation",
            "error": str(e)
        }), 500
