
from flask import Blueprint, request, jsonify, session
from datetime import datetime, date

from extensions import db
from models.blood_drive import BloodDrive
from models.drive_registration import DriveRegistration
from models.donor import Donor
from models.donation import Donation


blood_drive_bp = Blueprint(
    "blood_drive",
    __name__,
    url_prefix="/api/blood-drives"
)


def admin_required():
    return (
        "user_id" in session and
        session.get("role") == "admin"
    )


def serialize_drive(drive):
    today = date.today()

    # Cancelled remains cancelled. Other statuses are date-based.
    if drive.status == "cancelled":
        current_status = "cancelled"
    elif today < drive.start_date:
        current_status = "upcoming"
    elif today <= drive.end_date:
        current_status = "ongoing"
    else:
        current_status = "completed"

    registrations_count = DriveRegistration.query.filter_by(
        drive_id=drive.id,
        status="registered"
    ).count()

    units_collected = db.session.query(
        db.func.coalesce(db.func.sum(Donation.quantity), 0)
    ).filter(
        Donation.blood_drive_id == drive.id,
        Donation.status == "completed"
    ).scalar()

    return {
        "drive_id": drive.id,
        "drive_name": drive.drive_name,
        "description": drive.description,
        "venue": drive.venue,
        "start_date": drive.start_date.isoformat(),
        "end_date": drive.end_date.isoformat(),
        "status": current_status,
        "registrations_count": registrations_count,
        "units_collected": int(units_collected or 0),
        "created_at": (
            drive.created_at.isoformat()
            if drive.created_at else None
        )
    }


def parse_drive_dates(data):
    try:
        start_date = datetime.strptime(
            data.get("start_date", ""), "%Y-%m-%d"
        ).date()

        end_date = datetime.strptime(
            data.get("end_date", ""), "%Y-%m-%d"
        ).date()

        if end_date < start_date:
            return None, None, "End date cannot be before start date."

        return start_date, end_date, None

    except (ValueError, TypeError):
        return None, None, "Dates must use YYYY-MM-DD format."


# --------------------------------------------------
# GET ALL BLOOD DRIVES
# Admin and logged-in donors can view drives.
# --------------------------------------------------

@blood_drive_bp.route("/all", methods=["GET"])
def get_all_blood_drives():

    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Login required"
        }), 401

    drives = BloodDrive.query.order_by(
        BloodDrive.start_date.desc(),
        BloodDrive.id.desc()
    ).all()

    return jsonify({
        "success": True,
        "total_drives": len(drives),
        "drives": [serialize_drive(drive) for drive in drives]
    }), 200


# --------------------------------------------------
# CREATE BLOOD DRIVE
# Admin only
# --------------------------------------------------

@blood_drive_bp.route("/admin/create", methods=["POST"])
def create_blood_drive():

    if not admin_required():
        return jsonify({
            "success": False,
            "message": "Admin access required"
        }), 403

    data = request.get_json(silent=True) or {}

    drive_name = (data.get("drive_name") or "").strip()
    venue = (data.get("venue") or "").strip()
    description = (data.get("description") or "").strip()

    if not drive_name or not venue:
        return jsonify({
            "success": False,
            "message": "Drive name and venue are required"
        }), 400

    start_date, end_date, error = parse_drive_dates(data)

    if error:
        return jsonify({
            "success": False,
            "message": error
        }), 400

    try:
        drive = BloodDrive(
            drive_name=drive_name,
            description=description or None,
            venue=venue,
            start_date=start_date,
            end_date=end_date,
            status="upcoming"
        )

        db.session.add(drive)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Blood drive created successfully",
            "drive": serialize_drive(drive)
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Unable to create blood drive",
            "error": str(e)
        }), 500


# --------------------------------------------------
# UPDATE BLOOD DRIVE
# Admin only
# --------------------------------------------------

@blood_drive_bp.route("/admin/<int:drive_id>", methods=["PUT"])
def update_blood_drive(drive_id):

    if not admin_required():
        return jsonify({
            "success": False,
            "message": "Admin access required"
        }), 403

    drive = db.session.get(BloodDrive, drive_id)

    if not drive:
        return jsonify({
            "success": False,
            "message": "Blood drive not found"
        }), 404

    data = request.get_json(silent=True) or {}

    drive_name = (data.get("drive_name") or "").strip()
    venue = (data.get("venue") or "").strip()

    if not drive_name or not venue:
        return jsonify({
            "success": False,
            "message": "Drive name and venue are required"
        }), 400

    start_date, end_date, error = parse_drive_dates(data)

    if error:
        return jsonify({
            "success": False,
            "message": error
        }), 400

    requested_status = data.get("status", drive.status)
    allowed_statuses = ["upcoming", "ongoing", "completed", "cancelled"]

    if requested_status not in allowed_statuses:
        return jsonify({
            "success": False,
            "message": "Invalid drive status"
        }), 400

    try:
        drive.drive_name = drive_name
        drive.description = (data.get("description") or "").strip() or None
        drive.venue = venue
        drive.start_date = start_date
        drive.end_date = end_date
        drive.status = requested_status

        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Blood drive updated successfully",
            "drive": serialize_drive(drive)
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Unable to update blood drive",
            "error": str(e)
        }), 500


# --------------------------------------------------
# DONOR REGISTERS FOR A BLOOD DRIVE
# --------------------------------------------------

@blood_drive_bp.route("/<int:drive_id>/register", methods=["POST"])
def register_for_blood_drive(drive_id):

    if "user_id" not in session:
        return jsonify({
            "success": False,
            "message": "Login required"
        }), 401

    if session.get("role") != "donor":
        return jsonify({
            "success": False,
            "message": "Only donors can register for a blood drive"
        }), 403

    drive = db.session.get(BloodDrive, drive_id)

    if not drive:
        return jsonify({
            "success": False,
            "message": "Blood drive not found"
        }), 404

    if drive.status == "cancelled":
        return jsonify({
            "success": False,
            "message": "This blood drive has been cancelled"
        }), 400

    if drive.end_date < date.today():
        return jsonify({
            "success": False,
            "message": "Registration for this blood drive has closed"
        }), 400

    donor = Donor.query.filter_by(
        user_id=session["user_id"]
    ).first()

    if not donor:
        return jsonify({
            "success": False,
            "message": "Donor profile not found"
        }), 404

    existing = DriveRegistration.query.filter_by(
        drive_id=drive_id,
        donor_id=donor.id
    ).first()

    if existing:
        return jsonify({
            "success": False,
            "message": "You have already registered for this drive"
        }), 409

    try:
        registration = DriveRegistration(
            drive_id=drive_id,
            donor_id=donor.id,
            status="registered"
        )

        db.session.add(registration)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Blood drive registration successful",
            "registration_id": registration.id
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Unable to register for blood drive",
            "error": str(e)
        }), 500


# --------------------------------------------------
# VIEW REGISTRATIONS FOR A DRIVE
# Admin only
# --------------------------------------------------

@blood_drive_bp.route(
    "/admin/<int:drive_id>/registrations",
    methods=["GET"]
)
def get_drive_registrations(drive_id):

    if not admin_required():
        return jsonify({
            "success": False,
            "message": "Admin access required"
        }), 403

    drive = db.session.get(BloodDrive, drive_id)

    if not drive:
        return jsonify({
            "success": False,
            "message": "Blood drive not found"
        }), 404

    registrations = DriveRegistration.query.filter_by(
        drive_id=drive_id
    ).order_by(
        DriveRegistration.registered_at.desc()
    ).all()

    result = []

    for registration in registrations:
        donor = registration.donor

        result.append({
            "registration_id": registration.id,
            "donor_id": registration.donor_id,
            "donor_name": donor.name if donor else "Unknown",
            "phone": donor.phone if donor else None,
            "blood_group": donor.blood_group if donor else None,
            "status": registration.status,
            "registered_at": (
                registration.registered_at.isoformat()
                if registration.registered_at else None
            )
        })

    return jsonify({
        "success": True,
        "drive_id": drive.id,
        "total_registrations": len(result),
        "registrations": result
    }), 200


# --------------------------------------------------
# UPDATE REGISTRATION STATUS
# Admin only
# --------------------------------------------------

@blood_drive_bp.route(
    "/admin/registrations/<int:registration_id>",
    methods=["PUT"]
)
def update_registration_status(registration_id):

    if not admin_required():
        return jsonify({
            "success": False,
            "message": "Admin access required"
        }), 403

    registration = db.session.get(
        DriveRegistration,
        registration_id
    )

    if not registration:
        return jsonify({
            "success": False,
            "message": "Registration not found"
        }), 404

    data = request.get_json(silent=True) or {}
    new_status = data.get("status")

    allowed_statuses = ["registered", "attended", "cancelled"]

    if new_status not in allowed_statuses:
        return jsonify({
            "success": False,
            "message": "Invalid registration status"
        }), 400

    try:
        registration.status = new_status
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Registration status updated successfully",
            "registration_id": registration.id,
            "status": registration.status
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "success": False,
            "message": "Unable to update registration",
            "error": str(e)
        }), 500
