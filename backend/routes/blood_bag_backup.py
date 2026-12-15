from flask import Blueprint, request, jsonify, session
from datetime import datetime
import uuid #! Universally Unique Identifier

from extensions import db
from models.blood_bag import BloodBag


blood_bag_bp = Blueprint(
    "blood_bag",
    __name__,
    url_prefix="/api/blood-bags"
)


VALID_BLOOD_GROUPS = [
    "A+",
    "A-",
    "B+",
    "B-",
    "AB+",
    "AB-",
    "O+",
    "O-"
]


# =========================================================
# CREATE BLOOD BAG
# =========================================================
@blood_bag_bp.route("/", methods=["POST"])
def create_blood_bag():

    # -----------------------------------------------------
    # Check login
    # -----------------------------------------------------
    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    # -----------------------------------------------------
    # Admin only
    # -----------------------------------------------------
    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access required"
        }), 403

    # -----------------------------------------------------
    # Get request body
    # -----------------------------------------------------
    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    blood_group = data.get("blood_group")
    quantity = data.get("quantity")
    collection_date = data.get("collection_date")
    expiry_date = data.get("expiry_date")

    # -----------------------------------------------------
    # Required fields
    # -----------------------------------------------------
    if (
        not blood_group
        or quantity is None
        or not collection_date
        or not expiry_date
    ):
        return jsonify({
            "message": (
                "Blood group, quantity, collection date "
                "and expiry date are required"
            )
        }), 400

    # -----------------------------------------------------
    # Validate blood group
    # -----------------------------------------------------
    if blood_group not in VALID_BLOOD_GROUPS:
        return jsonify({
            "message": "Invalid blood group"
        }), 400

    # -----------------------------------------------------
    # Validate quantity
    # -----------------------------------------------------
    if quantity <= 0:
        return jsonify({
            "message": "Quantity must be greater than 0"
        }), 400

    # -----------------------------------------------------
    # Validate collection date
    # -----------------------------------------------------
    try:
        collection_date = datetime.strptime(
            collection_date,
            "%Y-%m-%d"
        ).date()

    except ValueError:
        return jsonify({
            "message": "Collection date must be in YYYY-MM-DD format"
        }), 400

    # -----------------------------------------------------
    # Validate expiry date
    # -----------------------------------------------------
    try:
        expiry_date = datetime.strptime(
            expiry_date,
            "%Y-%m-%d"
        ).date()

    except ValueError:
        return jsonify({
            "message": "Expiry date must be in YYYY-MM-DD format"
        }), 400

    # -----------------------------------------------------
    # Expiry must be after collection date
    # -----------------------------------------------------
    if expiry_date <= collection_date:
        return jsonify({
            "message": "Expiry date must be after collection date"
        }), 400

    # -----------------------------------------------------
    # Generate anonymous barcode
    # -----------------------------------------------------
    barcode = "BB-" + uuid.uuid4().hex[:12].upper()

    # -----------------------------------------------------
    # Create blood bag
    # -----------------------------------------------------
    blood_bag = BloodBag(
        barcode=barcode,
        blood_group=blood_group,
        quantity=quantity,
        collection_date=collection_date,
        expiry_date=expiry_date,
        status="available"
    )

    db.session.add(blood_bag)
    db.session.commit()

    # -----------------------------------------------------
    # Response
    # -----------------------------------------------------
    return jsonify({
        "message": "Blood bag created successfully",
        "blood_bag_id": blood_bag.id,
        "barcode": blood_bag.barcode,
        "blood_group": blood_bag.blood_group,
        "quantity": blood_bag.quantity,
        "collection_date": blood_bag.collection_date.strftime("%Y-%m-%d"),
        "expiry_date": blood_bag.expiry_date.strftime("%Y-%m-%d"),
        "status": blood_bag.status
    }), 201