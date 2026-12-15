from flask import Blueprint, request, jsonify, session
from datetime import datetime

from extensions import db
from models.appointment import Appointment
from models.donor import Donor


appointment_bp = Blueprint(
    "appointment",
    __name__,
    url_prefix="/api/appointments"
)


# ---------------------------------------------------------
# VALID OPTIONS
# ---------------------------------------------------------

VALID_DONATION_TYPES = [
    "Whole Blood",
    "Plasma",
    "Platelets"
]

VALID_APPOINTMENT_TYPES = [
    "scheduled",
    "walk-in",
    "apheresis"
]

VALID_LOCATION_TYPES = [
    "blood_bank_branch",
    "mobile_blood_drive"
]


# ---------------------------------------------------------
# HELPER FUNCTIONS
# ---------------------------------------------------------

def get_logged_in_donor():
    """
    Get the donor profile belonging to the currently
    logged-in user.
    """

    if "user_id" not in session:
        return None

    donor = Donor.query.filter_by(
        user_id=session["user_id"]
    ).first()

    return donor


def is_admin():
    """
    Check whether the currently logged-in user is admin.
    """

    return (
        "user_id" in session
        and session.get("role") == "admin"
    )


def can_access_donor(donor_id):
    """
    Check whether the logged-in user can access
    the specified donor.

    Admin -> can access any donor
    Donor -> can access only their own donor profile
    Others -> cannot access
    """

    # User must be logged in
    if "user_id" not in session:
        return False

    # Admin can access any donor
    if session.get("role") == "admin":
        return True

    # Donor can access only their own profile
    donor = get_logged_in_donor()

    if donor and donor.id == donor_id:
        return True

    return False


def appointment_response(appointment):
    """
    Convert appointment object into JSON response.
    """

    return {
        "appointment_id": appointment.id,
        "donor_id": appointment.donor_id,
        "donation_type": appointment.donation_type,
        "appointment_type": appointment.appointment_type,
        "location_type": appointment.location_type,
        "location_name": appointment.location_name,
        "appointment_date": (
            appointment.appointment_date.strftime("%Y-%m-%d")
            if appointment.appointment_date
            else None
        ),
        "appointment_time": (
            appointment.appointment_time.strftime("%H:%M")
            if appointment.appointment_time
            else None
        ),
        "status": appointment.status
    }


# ---------------------------------------------------------
# CREATE APPOINTMENT
# ---------------------------------------------------------

@appointment_bp.route("/", methods=["POST"])
def create_appointment():

    # Login required
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    donor_id = data.get("donor_id")
    donation_type = data.get("donation_type")
    appointment_type = data.get(
        "appointment_type",
        "scheduled"
    )
    location_type = data.get("location_type")
    location_name = data.get("location_name")
    appointment_date = data.get("appointment_date")
    appointment_time = data.get("appointment_time")

    # -----------------------------------------------------
    # Required fields
    # -----------------------------------------------------

    if (
        not donor_id
        or not donation_type
        or not location_type
        or not location_name
        or not appointment_date
        or not appointment_time
    ):
        return jsonify({
            "message": (
                "Donor ID, donation type, location, "
                "date and time are required"
            )
        }), 400

    # -----------------------------------------------------
    # Check donor access
    # -----------------------------------------------------

    if not can_access_donor(donor_id):
        return jsonify({
            "message": (
                "You can only book an appointment "
                "for your own donor account"
            )
        }), 403

    # -----------------------------------------------------
    # Check donor exists
    # -----------------------------------------------------

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    # -----------------------------------------------------
    # Validate donation type
    # -----------------------------------------------------

    if donation_type not in VALID_DONATION_TYPES:
        return jsonify({
            "message": "Invalid donation type",
            "allowed_types": VALID_DONATION_TYPES
        }), 400

    # -----------------------------------------------------
    # Validate appointment type
    # -----------------------------------------------------

    if appointment_type not in VALID_APPOINTMENT_TYPES:
        return jsonify({
            "message": "Invalid appointment type",
            "allowed_types": VALID_APPOINTMENT_TYPES
        }), 400

    # -----------------------------------------------------
    # Validate location type
    # -----------------------------------------------------

    if location_type not in VALID_LOCATION_TYPES:
        return jsonify({
            "message": "Invalid location type",
            "allowed_types": VALID_LOCATION_TYPES
        }), 400

    # -----------------------------------------------------
    # Validate date
    # -----------------------------------------------------

    try:
        appointment_date = datetime.strptime(
            appointment_date,
            "%Y-%m-%d"
        ).date()

    except ValueError:
        return jsonify({
            "message": (
                "Appointment date must be in "
                "YYYY-MM-DD format"
            )
        }), 400

    # -----------------------------------------------------
    # Validate time
    # -----------------------------------------------------

    try:
        appointment_time = datetime.strptime(
            appointment_time,
            "%H:%M"
        ).time()

    except ValueError:
        return jsonify({
            "message": (
                "Appointment time must be in "
                "HH:MM format"
            )
        }), 400

    # -----------------------------------------------------
    # Prevent duplicate appointment
    # -----------------------------------------------------

    existing_appointment = Appointment.query.filter_by(
        donor_id=donor_id,
        appointment_date=appointment_date,
        appointment_time=appointment_time
    ).first()

    if existing_appointment:
        return jsonify({
            "message": (
                "You already have an appointment "
                "at this date and time"
            )
        }), 409

    # -----------------------------------------------------
    # Create appointment
    # -----------------------------------------------------

    appointment = Appointment(
        donor_id=donor_id,
        donation_type=donation_type,
        appointment_type=appointment_type,
        location_type=location_type,
        location_name=location_name,
        appointment_date=appointment_date,
        appointment_time=appointment_time,
        status="scheduled"
    )

    db.session.add(appointment)
    db.session.commit()

    return jsonify({
        "message": "Donation appointment booked successfully",
        **appointment_response(appointment)
    }), 201


# ---------------------------------------------------------
# GET DONOR APPOINTMENTS
# ---------------------------------------------------------

@appointment_bp.route(
    "/donor/<int:donor_id>",
    methods=["GET"]
)
def get_donor_appointments(donor_id):

    # Login required
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # Check ownership/admin access
    if not can_access_donor(donor_id):
        return jsonify({
            "message": (
                "You can only view your own appointments"
            )
        }), 403

    # Check donor
    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    # Get appointments
    appointments = Appointment.query.filter_by(
        donor_id=donor_id
    ).order_by(
        Appointment.appointment_date.asc(),
        Appointment.appointment_time.asc()
    ).all()

    result = []

    for appointment in appointments:
        result.append(
            appointment_response(appointment)
        )

    return jsonify(result), 200


# ---------------------------------------------------------
# RESCHEDULE APPOINTMENT
# ---------------------------------------------------------

@appointment_bp.route(
    "/<int:appointment_id>/reschedule",
    methods=["PUT"]
)
def reschedule_appointment(appointment_id):

    # Login required
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    # Find appointment
    appointment = Appointment.query.get(
        appointment_id
    )

    if not appointment:
        return jsonify({
            "message": "Appointment not found"
        }), 404

    # -----------------------------------------------------
    # Check ownership
    # -----------------------------------------------------

    if not can_access_donor(appointment.donor_id):
        return jsonify({
            "message": (
                "You can only reschedule "
                "your own appointment"
            )
        }), 403

    # -----------------------------------------------------
    # Don't reschedule cancelled appointment
    # -----------------------------------------------------

    if appointment.status == "cancelled":
        return jsonify({
            "message": (
                "Cancelled appointment "
                "cannot be rescheduled"
            )
        }), 400

    new_date = data.get("appointment_date")
    new_time = data.get("appointment_time")

    if not new_date or not new_time:
        return jsonify({
            "message": (
                "appointment_date and "
                "appointment_time are required"
            )
        }), 400

    # -----------------------------------------------------
    # Validate date
    # -----------------------------------------------------

    try:
        appointment_date = datetime.strptime(
            new_date,
            "%Y-%m-%d"
        ).date()

    except ValueError:
        return jsonify({
            "message": "Date must be YYYY-MM-DD"
        }), 400

    # -----------------------------------------------------
    # Validate time
    # -----------------------------------------------------

    try:
        appointment_time = datetime.strptime(
            new_time,
            "%H:%M"
        ).time()

    except ValueError:
        return jsonify({
            "message": "Time must be HH:MM"
        }), 400

    # -----------------------------------------------------
    # Check duplicate appointment
    # -----------------------------------------------------

    existing = Appointment.query.filter(
        Appointment.donor_id == appointment.donor_id,
        Appointment.appointment_date == appointment_date,
        Appointment.appointment_time == appointment_time,
        Appointment.id != appointment_id
    ).first()

    if existing:
        return jsonify({
            "message": (
                "Donor already has an appointment "
                "at this date and time"
            )
        }), 409

    # -----------------------------------------------------
    # Update appointment
    # -----------------------------------------------------

    appointment.appointment_date = appointment_date
    appointment.appointment_time = appointment_time
    appointment.status = "scheduled"

    db.session.commit()

    return jsonify({
        "message": "Appointment rescheduled successfully",
        **appointment_response(appointment)
    }), 200


# ---------------------------------------------------------
# CANCEL APPOINTMENT
# ---------------------------------------------------------

@appointment_bp.route(
    "/<int:appointment_id>/cancel",
    methods=["PUT"]
)
def cancel_appointment(appointment_id):

    # Login required
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # Find appointment
    appointment = Appointment.query.get(
        appointment_id
    )

    if not appointment:
        return jsonify({
            "message": "Appointment not found"
        }), 404

    # -----------------------------------------------------
    # Check ownership
    # -----------------------------------------------------

    if not can_access_donor(appointment.donor_id):
        return jsonify({
            "message": (
                "You can only cancel "
                "your own appointment"
            )
        }), 403

    # -----------------------------------------------------
    # Check already cancelled
    # -----------------------------------------------------

    if appointment.status == "cancelled":
        return jsonify({
            "message": "Appointment is already cancelled"
        }), 400

    # -----------------------------------------------------
    # Cancel appointment
    # -----------------------------------------------------

    appointment.status = "cancelled"

    db.session.commit()

    return jsonify({
        "message": "Appointment cancelled successfully",
        **appointment_response(appointment)
    }), 200


# =========================================================
# ADMIN - GET ALL APPOINTMENTS
# =========================================================

@appointment_bp.route("/admin/all", methods=["GET"])
def get_all_appointments():

    # Check admin login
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

    # Fetch all appointments
    appointments = Appointment.query.order_by(
        Appointment.appointment_date.desc(),
        Appointment.appointment_time.desc()
    ).all()

    result = []

    for appointment in appointments:

        donor = appointment.donor

        result.append({
            "appointment_id": appointment.id,
            "donor_id": appointment.donor_id,

            "donor_name": donor.name if donor else "Unknown",
            "donor_phone": donor.phone if donor else "Not available",
            "blood_group": donor.blood_group if donor else "Unknown",

            "donation_type": appointment.donation_type,
            "appointment_type": appointment.appointment_type,

            "location_type": appointment.location_type,
            "location_name": appointment.location_name,

            "appointment_date": (
                appointment.appointment_date.strftime("%Y-%m-%d")
                if appointment.appointment_date else None
            ),

            "appointment_time": (
                appointment.appointment_time.strftime("%H:%M")
                if appointment.appointment_time else None
            ),

            "status": appointment.status
        })

    return jsonify({
        "success": True,
        "total_appointments": len(result),
        "appointments": result
    }), 200
