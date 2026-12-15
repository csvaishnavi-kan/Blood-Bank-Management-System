
from flask import Blueprint, jsonify, session

from extensions import db
from models.blood_stock import BloodStock


blood_stock_bp = Blueprint(
    "blood_stock",
    __name__,
    url_prefix="/api/blood-stock"
)


VALID_BLOOD_GROUPS = [
    "A+", "A-",
    "B+", "B-",
    "AB+", "AB-",
    "O+", "O-"
]


def is_logged_in():
    return bool(session.get("user_id"))


# ----------------------------------
# GET ALL BLOOD STOCK
# ----------------------------------

@blood_stock_bp.route("/", methods=["GET"])
def get_blood_stock():

    if not is_logged_in():
        return jsonify({
            "error": "Please log in first"
        }), 401

    try:
        stock_records = BloodStock.query.all()

        stock_data = {
            record.blood_group: record.quantity
            for record in stock_records
        }

        result = []

        for group in VALID_BLOOD_GROUPS:
            result.append({
                "blood_group": group,
                "quantity": stock_data.get(group, 0)
            })

        total_stock = sum(
            item["quantity"] for item in result
        )

        out_of_stock = sum(
            1 for item in result
            if item["quantity"] == 0
        )

        return jsonify({
            "success": True,
            "blood_stock": result,
            "total_stock": total_stock,
            "total_blood_groups": len(VALID_BLOOD_GROUPS),
            "out_of_stock_groups": out_of_stock
        }), 200

    except Exception as e:
        return jsonify({
            "error": "Unable to fetch blood stock",
            "details": str(e)
        }), 500
