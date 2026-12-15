from flask import Blueprint, request, jsonify, session

from extensions import db
from models.donation_screening import DonationScreening
from models.donation import Donation
from models.donor import Donor


donation_screening_bp = Blueprint(
    "donation_screening",
    __name__,
    url_prefix="/api/donation-screenings"
)


LAB_TEST_VALUES = [
    "pending",
    "non-reactive",
    "reactive",
    "inconclusive"
]

ANTIBODY_TEST_VALUES = [
    "pending",
    "negative",
    "positive",
    "inconclusive"
]


# ---------------------------------------------------------
# Get logged-in donor
# ---------------------------------------------------------
def get_logged_in_donor():

    if "user_id" not in session:
        return None

    donor = Donor.query.filter_by(
        user_id=session["user_id"]
    ).first()

    return donor


# ---------------------------------------------------------
# Check whether user can access a donation
# ---------------------------------------------------------
def can_access_donation(donation_id):

    # Not logged in
    if "user_id" not in session:
        return False

    # Admin can access any donation
    if session.get("role") == "admin":
        return True

    # Get logged-in donor
    donor = get_logged_in_donor()

    if not donor:
        return False

    # Find donation
    donation = Donation.query.get(donation_id)

    if not donation:
        return False

    # Donor can access only their own donation
    if donation.donor_id == donor.id:
        return True

    return False


# =========================================================
# CREATE DONATION SCREENING
# =========================================================
@donation_screening_bp.route("/", methods=["POST"])
def create_screening():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    donation_id = data.get("donation_id")

    if not donation_id:
        return jsonify({
            "message": "Donation ID is required"
        }), 400

    # -----------------------------------------------------
    # Find donation
    # -----------------------------------------------------
    donation = Donation.query.get(donation_id)

    if not donation:
        return jsonify({
            "message": "Donation not found"
        }), 404

    # -----------------------------------------------------
    # Check donation ownership
    # Admin is allowed
    # Donor can access only their own donation
    # -----------------------------------------------------
    if not can_access_donation(donation_id):
        return jsonify({
            "message": "You can only create screening for your own donation"
        }), 403

    # -----------------------------------------------------
    # Check existing screening
    # -----------------------------------------------------
    existing_screening = DonationScreening.query.filter_by(
        donation_id=donation_id
    ).first()

    if existing_screening:
        return jsonify({
            "message": "Screening already exists for this donation"
        }), 409

    # -----------------------------------------------------
    # Validate numeric screening values
    # -----------------------------------------------------
    weight = data.get("weight")
    pulse_rate = data.get("pulse_rate")
    hemoglobin = data.get("hemoglobin")
    temperature = data.get("temperature")

    if weight is not None and weight <= 0:
        return jsonify({
            "message": "Weight must be greater than 0"
        }), 400

    if pulse_rate is not None and pulse_rate <= 0:
        return jsonify({
            "message": "Pulse rate must be greater than 0"
        }), 400

    if hemoglobin is not None and hemoglobin <= 0:
        return jsonify({
            "message": "Hemoglobin must be greater than 0"
        }), 400

    if temperature is not None and temperature <= 0:
        return jsonify({
            "message": "Temperature must be greater than 0"
        }), 400

    # -----------------------------------------------------
    # Validate eligibility
    # -----------------------------------------------------
    eligibility_status = data.get(
        "eligibility_status",
        "eligible"
    )

    if eligibility_status not in [
        "eligible",
        "ineligible"
    ]:
        return jsonify({
            "message": "Eligibility status must be eligible or ineligible"
        }), 400

    # -----------------------------------------------------
    # Validate deferral
    # -----------------------------------------------------
    deferral_status = data.get(
        "deferral_status",
        "none"
    )

    if deferral_status not in [
        "none",
        "deferred"
    ]:
        return jsonify({
            "message": "Deferral status must be none or deferred"
        }), 400

    deferral_reason = data.get("deferral_reason")

    if deferral_status == "deferred" and not deferral_reason:
        return jsonify({
            "message": "Deferral reason is required when donor is deferred"
        }), 400


    # -----------------------------------------------------
    # Validate laboratory results
    # -----------------------------------------------------
    lab_results = {}

    for field in [
        "hbsag_result",
        "hiv_result",
        "hcv_result",
        "syphilis_result",
        "malaria_result"
    ]:
        value = data.get(field, "pending")

        if value not in LAB_TEST_VALUES:
            return jsonify({
                "message": f"Invalid value for {field}"
            }), 400

        lab_results[field] = value

    antibody_result = data.get(
        "antibody_screen_result",
        "pending"
    )

    if antibody_result not in ANTIBODY_TEST_VALUES:
        return jsonify({
            "message": "Invalid antibody screening result"
        }), 400

    # -----------------------------------------------------
    # Create screening
    # -----------------------------------------------------
    screening = DonationScreening(
        donation_id=donation_id,
        weight=weight,
        blood_pressure=data.get("blood_pressure"),
        pulse_rate=pulse_rate,
        hemoglobin=hemoglobin,
        temperature=temperature,
        eligibility_status=eligibility_status,
        deferral_status=deferral_status,
        deferral_reason=deferral_reason,
        hbsag_result=lab_results["hbsag_result"],
        hiv_result=lab_results["hiv_result"],
        hcv_result=lab_results["hcv_result"],
        syphilis_result=lab_results["syphilis_result"],
        malaria_result=lab_results["malaria_result"],
        antibody_screen_result=antibody_result
    )

    db.session.add(screening)
    db.session.commit()

    return jsonify({
        "message": "Donation screening recorded successfully",
        "screening_id": screening.id,
        "donation_id": screening.donation_id,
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
    }), 201


# =========================================================
# GET DONATION SCREENING
# =========================================================
@donation_screening_bp.route(
    "/donation/<int:donation_id>",
    methods=["GET"]
)
def get_donation_screening(donation_id):

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # -----------------------------------------------------
    # Find donation
    # -----------------------------------------------------
    donation = Donation.query.get(donation_id)

    if not donation:
        return jsonify({
            "message": "Donation not found"
        }), 404

    # -----------------------------------------------------
    # Check donation ownership
    # Admin is allowed
    # Donor can access only their own donation
    # -----------------------------------------------------
    if not can_access_donation(donation_id):
        return jsonify({
            "message": "You can only view screening for your own donation"
        }), 403

    # -----------------------------------------------------
    # Find screening
    # -----------------------------------------------------
    screening = DonationScreening.query.filter_by(
        donation_id=donation_id
    ).first()

    if not screening:
        return jsonify({
            "message": "Screening not found for this donation"
        }), 404

    # -----------------------------------------------------
    # Return screening
    # -----------------------------------------------------
    return jsonify({
        "screening_id": screening.id,
        "donation_id": screening.donation_id,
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
    }), 200

# =========================================================
# UPDATE LABORATORY RESULTS (ADMIN ONLY)
# =========================================================
@donation_screening_bp.route(
    "/donation/<int:donation_id>/lab-results",
    methods=["PUT"]
)
def update_lab_results(donation_id):

    # Check login
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # Admin access only
    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access required"
        }), 403

    # Find donation
    donation = Donation.query.get(donation_id)

    if not donation:
        return jsonify({
            "message": "Donation not found"
        }), 404

    # Find screening
    screening = DonationScreening.query.filter_by(
        donation_id=donation_id
    ).first()

    if not screening:
        return jsonify({
            "message": "Screening not found"
        }), 404

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    # Validate and update laboratory results
    lab_fields = [
        "hbsag_result",
        "hiv_result",
        "hcv_result",
        "syphilis_result",
        "malaria_result"
    ]

    updated_fields = []

    for field in lab_fields:
        if field in data:
            value = data[field]

            if value not in LAB_TEST_VALUES:
                return jsonify({
                    "message": f"Invalid value for {field}"
                }), 400

            setattr(screening, field, value)
            updated_fields.append(field)

    # Validate and update antibody screening
    if "antibody_screen_result" in data:
        value = data["antibody_screen_result"]

        if value not in ANTIBODY_TEST_VALUES:
            return jsonify({
                "message": "Invalid antibody screening result"
            }), 400

        screening.antibody_screen_result = value
        updated_fields.append("antibody_screen_result")

    if not updated_fields:
        return jsonify({
            "message": "No laboratory results provided"
        }), 400

    try:
        db.session.commit()

        return jsonify({
            "success": True,
            "message": "Laboratory results updated successfully",
            "donation_id": donation_id,
            "updated_fields": updated_fields
        }), 200

    except Exception:
        db.session.rollback()

        return jsonify({
            "message": "Failed to update laboratory results"
        }), 500