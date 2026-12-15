
from flask import Blueprint, request, jsonify, session
from datetime import datetime, date

from extensions import db
from models.blood_bag import BloodBag
from models.blood_stock import BloodStock
from models.stock_transaction import StockTransaction


stock_transaction_bp = Blueprint(
    "stock_transaction",
    __name__,
    url_prefix="/api/stock-transactions"
)


# =========================================================
# ADMIN AUTHENTICATION
# =========================================================

def check_admin():

    if "user_id" not in session:
        return jsonify({"message": "Login required"}), 401

    if session.get("role") != "admin":
        return jsonify({"message": "Admin access required"}), 403

    return None


# =========================================================
# DISCARD OR MARK A BLOOD BAG AS DAMAGED
# =========================================================

@stock_transaction_bp.route("/discard", methods=["POST"])
def discard_blood_bag():

    auth_error = check_admin()

    if auth_error:
        return auth_error

    data = request.get_json(silent=True) or {}

    barcode = data.get("barcode")
    reason = data.get("reason")
    transaction_type = data.get("transaction_type", "discarded")

    if not barcode or not reason:
        return jsonify({
            "message": "Barcode and reason are required"
        }), 400

    if transaction_type not in ["discarded", "damaged"]:
        return jsonify({
            "message": "Invalid transaction type"
        }), 400

    try:
        bag = BloodBag.query.filter_by(barcode=barcode).with_for_update().first()

        if not bag:
            return jsonify({
                "message": "Blood bag not found"
            }), 404

        if bag.status != "available" or bag.quantity <= 0:
            return jsonify({
                "message": "This blood bag is not available"
            }), 400

        stock = BloodStock.query.filter_by(
            blood_group=bag.blood_group
        ).first()

        if not stock or stock.quantity < bag.quantity:
            return jsonify({
                "message": "Insufficient recorded blood stock"
            }), 400

        transaction = StockTransaction(
            blood_bag_id=bag.id,
            barcode=bag.barcode,
            blood_group=bag.blood_group,
            quantity=bag.quantity,
            transaction_type=transaction_type,
            reason=reason.strip(),
            performed_by=str(session.get("user_id"))
        )

        bag.status = transaction_type
        bag.quantity = 0
        stock.quantity -= transaction.quantity

        db.session.add(transaction)
        db.session.commit()

        return jsonify({
            "message": "Blood bag updated successfully",
            "barcode": bag.barcode,
            "blood_group": bag.blood_group,
            "transaction_type": transaction_type,
            "quantity_removed": transaction.quantity,
            "remaining_stock": stock.quantity
        }), 200

    except Exception as error:
        db.session.rollback()
        print("Stock transaction error:", error)

        return jsonify({
            "message": "Unable to process stock transaction"
        }), 500


# =========================================================
# GET STOCK TRANSACTION HISTORY
# =========================================================

@stock_transaction_bp.route("/", methods=["GET"])
def get_stock_transactions():

    auth_error = check_admin()

    if auth_error:
        return auth_error

    transactions = StockTransaction.query.order_by(
        StockTransaction.transaction_date.desc()
    ).all()

    result = []

    for transaction in transactions:

        result.append({
            "id": transaction.id,
            "blood_bag_id": transaction.blood_bag_id,
            "barcode": transaction.barcode,
            "blood_group": transaction.blood_group,
            "quantity": transaction.quantity,
            "transaction_type": transaction.transaction_type,
            "reason": transaction.reason,
            "recipient_name": transaction.recipient_name,
            "health_condition": transaction.health_condition,
            "performed_by": transaction.performed_by,
            "transaction_date": (
                transaction.transaction_date.strftime("%Y-%m-%d %H:%M:%S")
            )
        })

    return jsonify({
        "success": True,
        "total_transactions": len(result),
        "transactions": result
    }), 200
