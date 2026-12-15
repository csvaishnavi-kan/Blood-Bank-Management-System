
from flask import Blueprint, request, jsonify, session
from datetime import datetime, date
import uuid

from extensions import db
from models.blood_bag import BloodBag
from models.blood_stock import BloodStock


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
# ADMIN AUTHENTICATION
# =========================================================

def check_admin():

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access required"
        }), 403

    return None


# =========================================================
# GENERATE UNIQUE BARCODE
# =========================================================

def generate_barcode():

    while True:

        barcode = "BB-" + uuid.uuid4().hex[:12].upper()

        existing_bag = BloodBag.query.filter_by(
            barcode=barcode
        ).first()

        if not existing_bag:
            return barcode


# =========================================================
# GET ALL BLOOD BAG RECORDS
# =========================================================

@blood_bag_bp.route("/", methods=["GET"])
def get_blood_bags():

    auth_error = check_admin()

    if auth_error:
        return auth_error

    blood_bags = BloodBag.query.order_by(
        BloodBag.id.desc()
    ).all()

    result = []

    for bag in blood_bags:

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


@blood_bag_bp.route("/barcode/<string:barcode>", methods=["GET"])
def get_blood_bag_by_barcode(barcode):

    auth_error = check_admin()
    if auth_error:
        return auth_error

    bag = BloodBag.query.filter_by(barcode=barcode).first()

    if not bag:
        return jsonify({
            "message": "Blood bag not found"
        }), 404

    return jsonify({
        "id": bag.id,
        "barcode": bag.barcode,
        "blood_group": bag.blood_group,
        "quantity": bag.quantity,
        "collection_date": bag.collection_date.strftime("%Y-%m-%d"),
        "expiry_date": bag.expiry_date.strftime("%Y-%m-%d"),
        "status": bag.status
    }), 200

# =========================================================
# CREATE BLOOD BAGS
# One record = One physical blood bag
# =========================================================

@blood_bag_bp.route("/", methods=["POST"])
def create_blood_bags():

    auth_error = check_admin()

    if auth_error:
        return auth_error

    data = request.get_json(silent=True)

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

    if (
        isinstance(quantity, bool)
        or not isinstance(quantity, int)
        or quantity <= 0
    ):

        return jsonify({
            "message": "Quantity must be a positive whole number"
        }), 400

    # -----------------------------------------------------
    # Validate collection date
    # -----------------------------------------------------

    try:

        collection_date = datetime.strptime(
            collection_date,
            "%Y-%m-%d"
        ).date()

    except (ValueError, TypeError):

        return jsonify({
            "message": "Collection date must be YYYY-MM-DD"
        }), 400

    # -----------------------------------------------------
    # Validate expiry date
    # -----------------------------------------------------

    try:

        expiry_date = datetime.strptime(
            expiry_date,
            "%Y-%m-%d"
        ).date()

    except (ValueError, TypeError):

        return jsonify({
            "message": "Expiry date must be YYYY-MM-DD"
        }), 400

    # -----------------------------------------------------
    # Validate date sequence
    # -----------------------------------------------------

    if collection_date > date.today():

        return jsonify({
            "message": "Collection date cannot be in the future"
        }), 400

    if expiry_date <= collection_date:

        return jsonify({
            "message": "Expiry date must be after collection date"
        }), 400

    if expiry_date < date.today():

        return jsonify({
            "message": "Cannot register an expired blood bag as available"
        }), 400

    # -----------------------------------------------------
    # Create one record per physical blood bag
    # -----------------------------------------------------

    created_bags = []

    try:

        # Find existing stock
        stock = BloodStock.query.filter_by(
            blood_group=blood_group
        ).first()

        # Create stock group if it does not exist
        if not stock:

            stock = BloodStock(
                blood_group=blood_group,
                quantity=0
            )

            db.session.add(stock)
            db.session.flush()

        # Create individual blood bag records
        for _ in range(quantity):

            barcode = generate_barcode()

            blood_bag = BloodBag(
                barcode=barcode,
                blood_group=blood_group,
                quantity=1,
                collection_date=collection_date,
                expiry_date=expiry_date,
                status="available"
            )

            db.session.add(blood_bag)
            db.session.flush()

            created_bags.append({
                "id": blood_bag.id,
                "barcode": blood_bag.barcode,
                "blood_group": blood_bag.blood_group,
                "quantity": blood_bag.quantity,
                "collection_date": blood_bag.collection_date.strftime("%Y-%m-%d"),
                "expiry_date": blood_bag.expiry_date.strftime("%Y-%m-%d"),
                "status": blood_bag.status
            })

        # Update overall blood stock
        stock.quantity += quantity

        db.session.commit()

        return jsonify({
            "message": "Blood bags registered successfully",
            "created_count": len(created_bags),
            "blood_group": blood_group,
            "total_stock": stock.quantity,
            "blood_bags": created_bags
        }), 201

    except Exception as error:

        db.session.rollback()

        print("Blood bag creation error:", error)

        return jsonify({
            "message": "Unable to create blood bags"
        }), 500

@blood_bag_bp.route("/<int:bag_id>/status", methods=["PUT"])
def update_blood_bag_status(bag_id):

    auth_error = check_admin()
    if auth_error:
        return auth_error

    data = request.get_json(silent=True)

    if not data or not data.get("status"):
        return jsonify({"message": "Status is required"}), 400

    new_status = data.get("status").lower()

    valid_statuses = ["available", "transfused", "damaged", "discarded"]

    if new_status not in valid_statuses:
        return jsonify({"message": "Invalid blood bag status"}), 400

    bag = BloodBag.query.get(bag_id)

    if not bag:
        return jsonify({"message": "Blood bag not found"}), 404

    if (
        bag.status == "available"
        and new_status in ["transfused", "damaged", "discarded"]
    ):
        stock = BloodStock.query.filter_by(
            blood_group=bag.blood_group
        ).first()

        if stock:
            stock.quantity = max(0, stock.quantity - bag.quantity)

        bag.quantity = 0

    bag.status = new_status

    db.session.commit()

    return jsonify({
        "message": "Blood bag status updated successfully",
        "id": bag.id,
        "barcode": bag.barcode,
        "status": bag.status,
        "quantity": bag.quantity
    }), 200



