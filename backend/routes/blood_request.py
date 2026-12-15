from flask import Blueprint, request, jsonify, session
from datetime import datetime

from extensions import db
from models.blood_request import BloodRequest
from models.recipient import Recipient


blood_request_bp = Blueprint(
    "blood_request",
    __name__,
    url_prefix="/api/blood-requests"
)

VALID_BLOOD_GROUPS = [
    "A+", "A-", "B+", "B-",
    "AB+", "AB-", "O+", "O-"
]

ALLOWED_URGENCY = ["Normal", "Urgent", "Emergency"]


def get_logged_in_recipient():
    if "user_id" not in session:
        return None

    return Recipient.query.filter_by(
        user_id=session["user_id"]
    ).first()


def can_access_recipient(recipient_id):
    if "user_id" not in session:
        return False

    if session.get("role") == "admin":
        return True

    recipient = get_logged_in_recipient()
    return bool(recipient and recipient.id == recipient_id)


@blood_request_bp.route("/", methods=["POST"])
def create_blood_request():
    if "user_id" not in session:
        return jsonify({"message": "Login required"}), 401


    data = request.get_json()
    if not data:
        return jsonify({"message": "Request body is required"}), 400

    recipient_id = data.get("recipient_id")
    blood_group = data.get("blood_group")
    quantity_value = data.get("quantity")
    required_date_value = data.get("required_date")
    hospital_name = data.get("hospital_name")
    medical_reason = data.get("medical_reason")
    urgency = data.get("urgency", "Normal")

    if (
        not recipient_id
        or not blood_group
        or quantity_value is None
        or not required_date_value
        or not hospital_name
        or not medical_reason
    ):
        return jsonify({"message": "All fields are required"}), 400

    if not can_access_recipient(recipient_id):
        return jsonify({
            "message": "You can only create a blood request for your own account"
        }), 403

    recipient = db.session.get(Recipient, recipient_id)
    if not recipient:
        return jsonify({"message": "Recipient not found"}), 404

    if blood_group not in VALID_BLOOD_GROUPS:
        return jsonify({"message": "Invalid blood group"}), 400

    try:
        quantity = int(quantity_value)
        if isinstance(quantity_value, bool) or quantity <= 0:
            raise ValueError
    except (TypeError, ValueError):
        return jsonify({"message": "Quantity must be a positive whole number"}), 400

    if urgency not in ALLOWED_URGENCY:
        return jsonify({"message": "Invalid urgency level"}), 400

    try:
        required_date = datetime.strptime(
            required_date_value, "%Y-%m-%d"
        ).date()
    except (TypeError, ValueError):
        return jsonify({
            "message": "Date must be in YYYY-MM-DD format"
        }), 400

    blood_request = BloodRequest(
        recipient_id=recipient.id,
        blood_group=blood_group,
        quantity=quantity,
        required_date=required_date,
        hospital_name=hospital_name,
        medical_reason=medical_reason,
        urgency=urgency
    )

    try:
        db.session.add(blood_request)
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({"message": "Unable to create blood request"}), 500

    return jsonify({
        "message": "Blood request created successfully",
        "request_id": blood_request.id,
        "urgency": blood_request.urgency,
        "status": blood_request.status
    }), 201



@blood_request_bp.route("/", methods=["GET"])
def get_blood_requests():

    # DEBUG: Check login session
    print("\n========== BLOOD REQUEST DEBUG ==========")
    print("SESSION USER ID:", session.get("user_id"))
    print("SESSION ROLE:", repr(session.get("role")))
    print("TOTAL DB REQUESTS:", BloodRequest.query.count())

    if "user_id" not in session:
        return jsonify({"message": "Login required"}), 401

    if session.get("role") == "admin":

        print("ACCESS TYPE: ADMIN")
        
        requests_list = BloodRequest.query.order_by(
            BloodRequest.created_at.desc()
        ).all()

    else:

        print("ACCESS TYPE: RECIPIENT")

        recipient = get_logged_in_recipient()

        if not recipient:
            return jsonify({"message": "Recipient profile not found"}), 404

        requests_list = BloodRequest.query.filter_by(
            recipient_id=recipient.id
        ).order_by(BloodRequest.created_at.desc()).all()

    print("REQUESTS RETURNED:", len(requests_list))

    result = []

    for blood_request in requests_list:
        result.append({
            "id": blood_request.id,
            "recipient_id": blood_request.recipient_id,
            "recipient_name": blood_request.recipient.name,
            "recipient_phone": blood_request.recipient.phone,
            "recipient_address": blood_request.recipient.address,
            "blood_group": blood_request.blood_group,
            "quantity": blood_request.quantity,
            "hospital_name": blood_request.hospital_name,
            "medical_reason": blood_request.medical_reason,
            "urgency": blood_request.urgency,
            "required_date": blood_request.required_date.strftime("%Y-%m-%d"),
            "created_at": blood_request.created_at.strftime("%Y-%m-%d %H:%M:%S"),
            "status": blood_request.status
        })

    return jsonify(result), 200



@blood_request_bp.route("/<int:request_id>/status", methods=["PUT"])
def update_request_status(request_id):
    if "user_id" not in session:
        return jsonify({"message": "Login required"}), 401

    if session.get("role") != "admin":
        return jsonify({
            "message": "Only admin can update blood request status"
        }), 403

    blood_request = db.session.get(BloodRequest, request_id)
    if not blood_request:
        return jsonify({"message": "Blood request not found"}), 404

    data = request.get_json()
    if not data:
        return jsonify({"message": "Request body is required"}), 400

    new_status = data.get("status")
    if new_status not in ["pending", "approved", "rejected", "completed"]:
        return jsonify({"message": "Invalid status"}), 400

    # Allowed workflow:
    # pending -> approved or rejected
    # approved -> completed
    # Blood is deducted only when a barcode is actually issued
    # through the transfusion endpoint, not when a request is approved.
    allowed_transitions = {
        "pending": ["approved", "rejected"],
        "approved": ["completed"],
        "rejected": [],
        "completed": []
    }

    if new_status not in allowed_transitions.get(blood_request.status, []):
        return jsonify({
            "message": (
                f"Cannot change request status from "
                f"{blood_request.status} to {new_status}"
            )
        }), 400

    blood_request.status = new_status

    try:
        db.session.commit()
    except Exception:
        db.session.rollback()
        return jsonify({
            "message": "Unable to update blood request status"
        }), 500

    return jsonify({
        "message": "Blood request status updated successfully",
        "request_id": blood_request.id,
        "status": blood_request.status,
        "stock_deducted": False,
        "note": (
            "Stock is deducted when an actual barcode-based transfusion "
            "is recorded."
        )
    }), 200


@blood_request_bp.route(
    "/recipient/<int:recipient_id>/active",
    methods=["GET"]
)
def get_active_blood_request(recipient_id):
    if "user_id" not in session:
        return jsonify({"message": "Login required"}), 401

    if not can_access_recipient(recipient_id):
        return jsonify({
            "message": "You can only view your own active blood request"
        }), 403

    recipient = db.session.get(Recipient, recipient_id)
    if not recipient:
        return jsonify({"message": "Recipient not found"}), 404

    request_record = BloodRequest.query.filter(
        BloodRequest.recipient_id == recipient_id,
        BloodRequest.status.in_(["pending", "approved"])
    ).order_by(BloodRequest.id.desc()).first()

    if not request_record:
        return jsonify({"message": "No active blood request found"}), 404

    return jsonify({
        "request_id": request_record.id,
        "recipient_id": request_record.recipient_id,
        "blood_group": request_record.blood_group,
        "quantity": request_record.quantity,
        "status": request_record.status
    }), 200
