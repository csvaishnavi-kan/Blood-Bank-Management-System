from flask import Blueprint, request, jsonify,session,make_response
from datetime import datetime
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
from models.transfusion import Transfusion
from models.recipient import Recipient
from models.blood_bag import BloodBag
from models.blood_stock import BloodStock
from models.hospital_charge import HospitalCharge


transfusion_bp = Blueprint(
    "transfusion",
    __name__,
    url_prefix="/api/transfusions"
)


def get_logged_in_recipient():
    if "user_id" not in session:
        return None

    recipient = Recipient.query.filter_by(
        user_id=session["user_id"]
    ).first()

    return recipient


def can_access_recipient(recipient_id):
    if "user_id" not in session:
        return False

    # Admin can access any recipient
    if session.get("role") == "admin":
        return True

    recipient = get_logged_in_recipient()

    if recipient and recipient.id == recipient_id:
        return True

    return False


@transfusion_bp.route("/", methods=["POST"])
def create_transfusion():

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    recipient_id = data.get("recipient_id")
    blood_bag_id = data.get("blood_bag_id")
    quantity = data.get("quantity")
    transfusion_date = data.get("transfusion_date")
    hospital_name = data.get("hospital_name")
    physician_name = data.get("physician_name")
    compatibility_status = data.get(
        "compatibility_status",
        "compatible"
    )

    # New Recipient / Clinical fields
    clinical_diagnosis = data.get("clinical_diagnosis")
    indications_for_transfusion = data.get(
        "indications_for_transfusion"
    )

    crossmatch_status = data.get("crossmatch_status")
    antibody_screening_result = data.get(
        "antibody_screening_result"
    )

    issued_by = data.get("issued_by")
    received_by = data.get("received_by")
    adverse_reaction_notes = data.get(
        "adverse_reaction_notes"
    )

    # Required fields
    if not recipient_id or not blood_bag_id or not quantity \
            or not transfusion_date or not hospital_name \
            or not physician_name:

        return jsonify({
            "message": "All required fields must be provided"
        }), 400

    # Recipient can create a transfusion only for their own account
    if not can_access_recipient(recipient_id):
        return jsonify({
            "message": "You can only create a transfusion for your own account"
        }), 403

    # Check recipient
    recipient = Recipient.query.get(recipient_id)

    if not recipient:
        return jsonify({
            "message": "Recipient not found"
        }), 404

    # Check blood bag
    blood_bag = BloodBag.query.get(blood_bag_id)

    if not blood_bag:
        return jsonify({
            "message": "Blood bag not found"
        }), 404

    # Blood bag must be available
    if blood_bag.status != "available":
        return jsonify({
            "message": f"Blood bag is {blood_bag.status}"
        }), 400

    # Validate quantity
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        return jsonify({
            "message": "Quantity must be a valid whole number"
        }), 400

    if quantity <= 0:
        return jsonify({
            "message": "Quantity must be greater than 0"
        }), 400

    if quantity > blood_bag.quantity:
        return jsonify({
            "message": "Transfusion quantity exceeds available blood bag quantity"
        }), 400

    # Prevent issuing expired blood
    if blood_bag.expiry_date < datetime.today().date():
        return jsonify({
            "message": "This blood bag has expired and cannot be issued"
        }), 400

    # Check overall stock before issuing
    blood_stock = BloodStock.query.filter_by(
        blood_group=blood_bag.blood_group
    ).with_for_update().first()

    if not blood_stock or blood_stock.quantity < quantity:
        return jsonify({
            "message": "Insufficient overall blood stock for this blood group"
        }), 400

    # Validate blood group
    if blood_bag.blood_group != recipient.blood_group:
        return jsonify({
            "message": "Blood group does not match recipient's registered blood group"
        }), 400

    # Validate date
    try:
        transfusion_date = datetime.strptime(
            transfusion_date,
            "%Y-%m-%d"
        ).date()

    except ValueError:
        return jsonify({
            "message": "Date must be YYYY-MM-DD"
        }), 400

    # Validate compatibility status
    valid_compatibility_statuses = [
        "compatible",
        "incompatible"
    ]

    if compatibility_status not in valid_compatibility_statuses:
        return jsonify({
            "message": "Invalid compatibility status"
        }), 400

    if compatibility_status == "incompatible":
        return jsonify({
            "message": "Incompatible blood cannot be transfused"
        }), 400

    # Create transfusion
    transfusion = Transfusion(
        recipient_id=recipient.id,
        blood_bag_id=blood_bag.id,
        blood_group=blood_bag.blood_group,
        quantity=quantity,
        transfusion_date=transfusion_date,
        hospital_name=hospital_name,
        physician_name=physician_name,
        compatibility_status=compatibility_status,

        clinical_diagnosis=clinical_diagnosis,
        indications_for_transfusion=indications_for_transfusion,
        crossmatch_status=crossmatch_status,
        antibody_screening_result=antibody_screening_result,
        issued_by=issued_by,
        received_by=received_by,
        adverse_reaction_notes=adverse_reaction_notes,

        status="completed"
    )

    db.session.add(transfusion)
    db.session.flush()

    # Standard hospital charges
    processing_fee = 100.0
    screening_fee = 50.0
    distribution_fee = 50.0

    total_fee = (
        processing_fee
        + screening_fee
        + distribution_fee
    )

    hospital_charge = HospitalCharge(
        transfusion_id=transfusion.id,
        processing_fee=processing_fee,
        screening_fee=screening_fee,
        distribution_fee=distribution_fee,
        total_fee=total_fee
    )

    db.session.add(hospital_charge)

    # Reduce both the selected blood bag and overall blood stock
    blood_bag.quantity -= quantity
    blood_stock.quantity -= quantity

    if blood_bag.quantity == 0:
        blood_bag.status = "transfused"

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "message": "Unable to record transfusion. No stock changes were saved."
        }), 500

    return jsonify({
        "message": "Transfusion recorded successfully",
        "transfusion_id": transfusion.id,
        "recipient_id": transfusion.recipient_id,
        "blood_bag_id": transfusion.blood_bag_id,
        "blood_group": transfusion.blood_group,
        "quantity": transfusion.quantity,
        "transfusion_date": transfusion.transfusion_date.strftime(
            "%Y-%m-%d"
        ),
        "hospital_name": transfusion.hospital_name,
        "physician_name": transfusion.physician_name,
        "compatibility_status": transfusion.compatibility_status,

        "clinical_diagnosis": transfusion.clinical_diagnosis,
        "indications_for_transfusion": (
            transfusion.indications_for_transfusion
        ),

        "crossmatch_status": transfusion.crossmatch_status,
        "antibody_screening_result": (
            transfusion.antibody_screening_result
        ),

        "issued_by": transfusion.issued_by,
        "received_by": transfusion.received_by,
        "adverse_reaction_notes": (
            transfusion.adverse_reaction_notes
        ),

        "status": transfusion.status,

        "processing_fee": hospital_charge.processing_fee,
        "screening_fee": hospital_charge.screening_fee,
        "distribution_fee": hospital_charge.distribution_fee,
        "total_fee": hospital_charge.total_fee
    }), 201

@transfusion_bp.route("/recipient/<int:recipient_id>", methods=["GET"])
def get_recipient_transfusions(recipient_id):

    # Check login
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # Check recipient ownership
    if not can_access_recipient(recipient_id):
        return jsonify({
            "message": "You can only view your own transfusions"
        }), 403

    recipient = Recipient.query.get(recipient_id)

    if not recipient:
        return jsonify({
            "message": "Recipient not found"
        }), 404

    transfusions = Transfusion.query.filter_by(
        recipient_id=recipient_id
    ).order_by(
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


@transfusion_bp.route("/<int:transfusion_id>/charges", methods=["GET"])
def get_transfusion_charges(transfusion_id):

    # Check login
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # Find the transfusion
    transfusion = Transfusion.query.get(transfusion_id)

    if not transfusion:
        return jsonify({
            "message": "Transfusion not found"
        }), 404

    # Check recipient ownership
    if not can_access_recipient(transfusion.recipient_id):
        return jsonify({
            "message": "You can only view charges for your own transfusions"
        }), 403

    # Find charges
    charge = HospitalCharge.query.filter_by(
        transfusion_id=transfusion_id
    ).first()

    if not charge:
        return jsonify({
            "message": "Charges not found for this transfusion"
        }), 404

    return jsonify({
        "transfusion_id": transfusion_id,
        "processing_fee": charge.processing_fee,
        "screening_fee": charge.screening_fee,
        "distribution_fee": charge.distribution_fee,
        "total_fee": charge.total_fee
    }), 200

@transfusion_bp.route("/<int:transfusion_id>/add-charges", methods=["POST"])
def add_transfusion_charges(transfusion_id):

    # Check login
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # Find transfusion
    transfusion = Transfusion.query.get(transfusion_id)

    if not transfusion:
        return jsonify({
            "message": "Transfusion not found"
        }), 404

    # Check recipient ownership
    if not can_access_recipient(transfusion.recipient_id):
        return jsonify({
            "message": "You can only add charges for your own transfusions"
        }), 403

    # Check whether charges already exist
    existing_charge = HospitalCharge.query.filter_by(
        transfusion_id=transfusion_id
    ).first()

    if existing_charge:
        return jsonify({
            "message": "Charges already exist for this transfusion"
        }), 400

    # Standard charges
    processing_fee = 100.0
    screening_fee = 50.0
    distribution_fee = 50.0

    # Calculate total
    total_fee = (
        processing_fee
        + screening_fee
        + distribution_fee
    )

    # Create hospital charge
    hospital_charge = HospitalCharge(
        transfusion_id=transfusion.id,
        processing_fee=processing_fee,
        screening_fee=screening_fee,
        distribution_fee=distribution_fee,
        total_fee=total_fee
    )

    db.session.add(hospital_charge)
    db.session.commit()

    return jsonify({
        "message": "Transfusion charges added successfully",
        "transfusion_id": transfusion.id,
        "processing_fee": processing_fee,
        "screening_fee": screening_fee,
        "distribution_fee": distribution_fee,
        "total_fee": total_fee
    }), 201

@transfusion_bp.route("/recipient/<int:recipient_id>/summary", methods=["GET"])
def get_recipient_transfusion_summary(recipient_id):

    # Check login
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # Check recipient ownership
    # Admin is also allowed by can_access_recipient()
    if not can_access_recipient(recipient_id):
        return jsonify({
            "message": "You can only view your own transfusion summary"
        }), 403

    # Find recipient
    recipient = Recipient.query.get(recipient_id)

    if not recipient:
        return jsonify({
            "message": "Recipient not found"
        }), 404

    # Get all transfusions for this recipient
    transfusions = Transfusion.query.filter_by(
        recipient_id=recipient_id
    ).all()

    # Calculate total units received
    total_units_received = sum(
        transfusion.quantity
        for transfusion in transfusions
    )

    # Return summary
    return jsonify({
        "patient_id": recipient.id,
        "blood_group": recipient.blood_group,
        "total_units_received": total_units_received,
        "total_transfusions": len(transfusions)
    }), 200

@transfusion_bp.route("/my-report/download", methods=["GET"])
def download_my_recipient_report():

    # Check login
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # Only recipients can download this report
    if session.get("role") != "recipient":
        return jsonify({
            "message": "Recipient access required"
        }), 403

    # Find the logged-in recipient
    recipient = Recipient.query.filter_by(
        user_id=session["user_id"]
    ).first()

    if not recipient:
        return jsonify({
            "message": "Recipient profile not found"
        }), 404

    # Get only this recipient's transfusions
    transfusions = Transfusion.query.filter_by(
        recipient_id=recipient.id
    ).order_by(
        Transfusion.transfusion_date.desc()
    ).all()

    total_transfusions = len(transfusions)

    total_units_received = sum(
        transfusion.quantity
        for transfusion in transfusions
    )

    dates = [
        transfusion.transfusion_date
        for transfusion in transfusions
        if transfusion.transfusion_date
    ]

    first_transfusion = (
        min(dates).strftime("%d-%b-%Y")
        if dates
        else "Not Recorded"
    )

    last_transfusion = (
        max(dates).strftime("%d-%b-%Y")
        if dates
        else "Not Recorded"
    )

    # Create PDF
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

    # Header
    story.append(
        Paragraph(
            "BLOOD BANK MANAGEMENT SYSTEM",
            title_style
        )
    )

    story.append(
        Paragraph(
            "RECIPIENT TRANSFUSION REPORT",
            heading_style
        )
    )

    story.append(Spacer(1, 15))

    # 1. Recipient Details
    story.append(
        Paragraph(
            "1. RECIPIENT DETAILS",
            heading_style
        )
    )

    recipient_details = [
        ["Recipient ID", str(recipient.id)],
        ["Full Name", recipient.name],
        [
            "Date of Birth",
            recipient.date_of_birth.strftime("%d-%b-%Y")
            if recipient.date_of_birth
            else "Not Recorded"
        ],
        ["Age", str(recipient.age)],
        ["Gender", recipient.gender],
        ["Blood Group", recipient.blood_group],
        ["Contact", recipient.phone],
        ["Address", recipient.address]
    ]

    recipient_table = Table(
        recipient_details,
        colWidths=[170, 330]
    )

    recipient_table.setStyle(
        TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 6)
        ])
    )

    story.append(recipient_table)
    story.append(Spacer(1, 15))

    # 2. Transfusion Summary
    story.append(
        Paragraph(
            "2. TRANSFUSION SUMMARY",
            heading_style
        )
    )

    summary_table = Table(
        [
            ["Total Transfusions", str(total_transfusions)],
            ["Total Units Received", str(total_units_received)],
            ["First Transfusion Date", first_transfusion],
            ["Last Transfusion Date", last_transfusion]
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

    # 3. Transfusion History
    story.append(
        Paragraph(
            "3. TRANSFUSION HISTORY",
            heading_style
        )
    )

    for transfusion in transfusions:

        story.append(
            Paragraph(
                f"Transfusion ID: {transfusion.id}",
                normal_style
            )
        )

        transfusion_date = (
            transfusion.transfusion_date.strftime("%d-%b-%Y")
            if transfusion.transfusion_date
            else "Not Recorded"
        )

        transfusion_data = [
            ["Transfusion Date", transfusion_date],
            ["Blood Group", transfusion.blood_group],
            ["Quantity Received", str(transfusion.quantity)],
            ["Hospital", transfusion.hospital_name],
            ["Physician", transfusion.physician_name],
            ["Compatibility", transfusion.compatibility_status],

            ["Clinical Diagnosis",
             transfusion.clinical_diagnosis or "Not Recorded"],

            ["Indications for Transfusion",
             transfusion.indications_for_transfusion or "Not Recorded"],

            ["Cross-Matching Status",
             transfusion.crossmatch_status or "Not Recorded"],

            ["Antibody Screening Result",
             transfusion.antibody_screening_result or "Not Recorded"],

            ["Issued By",
             transfusion.issued_by or "Not Recorded"],

            ["Received By",
             transfusion.received_by or "Not Recorded"],

            ["Adverse Reaction Notes",
             transfusion.adverse_reaction_notes or "Not Recorded"],

            ["Status", transfusion.status]
        ]

        # Blood Bag Details
        blood_bag = transfusion.blood_bag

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

            transfusion_data.extend([
                ["Blood Bag ID", str(blood_bag.id)],
                ["Barcode", blood_bag.barcode],
                ["Collection Date", collection_date],
                ["Expiry Date", expiry_date],
                ["Blood Bag Status", blood_bag.status]
            ])

        else:

            transfusion_data.extend([
                ["Blood Bag ID", "Not Recorded"],
                ["Barcode", "Not Recorded"],
                ["Collection Date", "Not Recorded"],
                ["Expiry Date", "Not Recorded"],
                ["Blood Bag Status", "Not Recorded"]
            ])

        # Hospital Charges
        charge = transfusion.hospital_charge

        if charge:

            transfusion_data.extend([
                [
                    "Processing Fee",
                    f"₹{charge.processing_fee:.2f}"
                ],
                [
                    "Screening Fee",
                    f"₹{charge.screening_fee:.2f}"
                ],
                [
                    "Distribution Fee",
                    f"₹{charge.distribution_fee:.2f}"
                ],
                [
                    "Total Hospital Charges",
                    f"₹{charge.total_fee:.2f}"
                ]
            ])

        else:

            transfusion_data.append(
                ["Hospital Charges", "Not Recorded"]
            )

        transfusion_table = Table(
            transfusion_data,
            colWidths=[200, 300]
        )

        transfusion_table.setStyle(
            TableStyle([
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("TOPPADDING", (0, 0), (-1, -1), 5)
            ])
        )

        story.append(transfusion_table)
        story.append(Spacer(1, 15))

    # Footer note
    story.append(
        Paragraph(
            "Note: This report contains the transfusion records "
            "available in the Blood Bank Management System.",
            normal_style
        )
    )

    # Build PDF
    document.build(story)

    buffer.seek(0)

    response = make_response(buffer.getvalue())

    response.headers["Content-Type"] = "application/pdf"

    response.headers[
        "Content-Disposition"
    ] = "attachment; filename=recipient_report.pdf"

    return response


# =========================================================
# ADMIN - GET ALL TRANSFUSION HISTORY
# =========================================================

@transfusion_bp.route("/admin/history", methods=["GET"])
def get_all_transfusion_history():

    if "user_id" not in session:
        return jsonify({"message": "Login required"}), 401

    if session.get("role") != "admin":
        return jsonify({"message": "Admin access required"}), 403

    transfusions = Transfusion.query.order_by(
        Transfusion.transfusion_date.desc()
    ).all()

    result = []

    for item in transfusions:

        recipient = item.recipient
        blood_bag = item.blood_bag

        result.append({
            "transfusion_id": item.id,
            "recipient_id": item.recipient_id,
            "recipient_name": recipient.name if recipient else "Unknown",
            "blood_bag_id": item.blood_bag_id,
            "barcode": blood_bag.barcode if blood_bag else "Not recorded",
            "blood_group": item.blood_group,
            "quantity": item.quantity,
            "transfusion_date": (
                item.transfusion_date.strftime("%Y-%m-%d")
                if item.transfusion_date else None
            ),
            "hospital_name": item.hospital_name,
            "physician_name": item.physician_name,
            "status": item.status
        })

    return jsonify({
        "success": True,
        "total_transfusions": len(result),
        "transfusions": result
    }), 200