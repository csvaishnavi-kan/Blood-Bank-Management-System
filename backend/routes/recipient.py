from flask import Blueprint, request, jsonify,session
from datetime import datetime

from extensions import db
from models.recipient import Recipient
from models.user import User


recipient_bp = Blueprint(
    "recipient",
    __name__,
    url_prefix="/api/recipients"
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

    # Recipient can access only their own profile
    recipient = get_logged_in_recipient()

    if recipient and recipient.id == recipient_id:
        return True

    return False


@recipient_bp.route("/", methods=["POST"])
def create_recipient():

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    user_id = data.get("user_id")
    name = data.get("name")
    age = data.get("age")
    gender = data.get("gender")
    blood_group = data.get("blood_group")
    phone = data.get("phone")
    address = data.get("address")
    date_of_birth = data.get("date_of_birth")

    if date_of_birth:
        try:
            date_of_birth = datetime.strptime(
            date_of_birth, "%Y-%m-%d").date()

        except ValueError:
          return jsonify({
            "message": "Invalid date format. Use YYYY-MM-DD"
        }), 400

    if not user_id or not name or not age or not gender or not blood_group or not phone or not address:
        return jsonify({
            "message": "All fields are required"
        }), 400

    # Recipient can create only their own profile
    if session.get("role") != "admin" and user_id != session.get("user_id"):
        return jsonify({
            "message": "You can only create your own recipient profile"
        }), 403

    user = User.query.get(user_id)

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    if user.role != "recipient":
        return jsonify({
            "message": "User is not a recipient"
        }), 400

    existing_recipient = Recipient.query.filter_by(
        user_id=user_id
    ).first()

    if existing_recipient:
        return jsonify({
            "message": "Recipient profile already exists"
        }), 409

    recipient = Recipient(
        user_id=user_id,
        name=name,
        age=age,
        gender=gender,
        blood_group=blood_group,
        phone=phone,
        address=address,
        date_of_birth=date_of_birth
    )

    db.session.add(recipient)
    db.session.commit()

    return jsonify({
        "message": "Recipient profile created successfully",
        "recipient_id": recipient.id
    }), 201

@recipient_bp.route("/<int:recipient_id>", methods=["GET"])

@recipient_bp.route("/me", methods=["GET"])
def get_my_recipient_profile():

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    recipient = Recipient.query.filter_by(
        user_id=session["user_id"]
    ).first()

    if not recipient:
        return jsonify({
            "message": "Recipient profile not found"
        }), 404

    return jsonify({
        "id": recipient.id,
        "user_id": recipient.user_id,
        "name": recipient.name,
        "age": recipient.age,
        "gender": recipient.gender,
        "blood_group": recipient.blood_group,
        "phone": recipient.phone,
        "address": recipient.address,
        "date_of_birth": (
            recipient.date_of_birth.isoformat()
            if recipient.date_of_birth
            else None
        )
    }), 200


@recipient_bp.route("/<int:recipient_id>", methods=["GET"])
def get_recipient(recipient_id):

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if not can_access_recipient(recipient_id):
        return jsonify({
            "message": "You can only view your own recipient profile"
        }), 403

    recipient = Recipient.query.get(recipient_id)

    if not recipient:
        return jsonify({
            "message": "Recipient not found"
        }), 404

    return jsonify({
        "id": recipient.id,
        "user_id": recipient.user_id,
        "name": recipient.name,
        "age": recipient.age,
        "gender": recipient.gender,
        "blood_group": recipient.blood_group,
        "phone": recipient.phone,
        "address": recipient.address,
        "date_of_birth": (
            recipient.date_of_birth.isoformat()
            if recipient.date_of_birth else None
        )
    }), 200


@recipient_bp.route("/<int:recipient_id>", methods=["PUT"])
def update_recipient(recipient_id):

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if not can_access_recipient(recipient_id):
        return jsonify({
            "message": "You can only update your own recipient profile"
        }), 403

    recipient = Recipient.query.get(recipient_id)

    if not recipient:
        return jsonify({
            "message": "Recipient not found"
        }), 404

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    recipient.name = data.get("name", recipient.name)
    recipient.age = data.get("age", recipient.age)
    recipient.gender = data.get("gender", recipient.gender)
    recipient.blood_group = data.get("blood_group", recipient.blood_group)
    recipient.phone = data.get("phone", recipient.phone)
    recipient.address = data.get("address", recipient.address)

    if data.get("date_of_birth"):
        from datetime import datetime

        try:
            recipient.date_of_birth = datetime.strptime(
                data.get("date_of_birth"),
                "%Y-%m-%d"
            ).date()
        except ValueError:
            return jsonify({
                "message": "Invalid date_of_birth format. Use YYYY-MM-DD"
            }), 400

    db.session.commit()

    return jsonify({
        "message": "Recipient profile updated successfully",
        "recipient": {
            "id": recipient.id,
            "user_id": recipient.user_id,
            "name": recipient.name,
            "age": recipient.age,
            "gender": recipient.gender,
            "blood_group": recipient.blood_group,
            "phone": recipient.phone,
            "address": recipient.address,
            "date_of_birth": (
                recipient.date_of_birth.isoformat()
                if recipient.date_of_birth else None
            )
        }
    }), 200



@recipient_bp.route("/<int:recipient_id>", methods=["DELETE"])
def delete_recipient(recipient_id):

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access required"
        }), 403

    recipient = Recipient.query.get(recipient_id)

    if not recipient:
        return jsonify({
            "message": "Recipient not found"
        }), 404

    user = User.query.get(recipient.user_id)

    if not user:
        return jsonify({
            "message": "Associated user account not found"
        }), 404

    try:
        db.session.delete(recipient)
        db.session.delete(user)
        db.session.commit()

        return jsonify({
            "message": "Recipient account deleted successfully"
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({
            "message": "Failed to delete recipient account",
            "error": str(e)
        }), 500



@recipient_bp.route("/<int:recipient_id>/safety-compliance", methods=["GET"])
def get_safety_compliance(recipient_id):

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if not can_access_recipient(recipient_id):
        return jsonify({
            "message": "You can only view your own safety compliance"
        }), 403

    recipient = Recipient.query.get(recipient_id)

    if not recipient:
        return jsonify({
            "message": "Recipient not found"
        }), 404

    required_fields = {
        "name": recipient.name,
        "age": recipient.age,
        "gender": recipient.gender,
        "blood_group": recipient.blood_group,
        "phone": recipient.phone,
        "address": recipient.address
    }

    missing_fields = [
        field for field, value in required_fields.items()
        if value is None or value == ""
    ]

    if missing_fields:
        return jsonify({
            "recipient_id": recipient.id,
            "safety_status": "not_compliant",
            "badge": "Not Compliant",
            "missing_fields": missing_fields
        }), 200

    return jsonify({
        "recipient_id": recipient.id,
        "safety_status": "compliant",
        "badge": "Safety Compliant",
        "missing_fields": []
    }), 200

@recipient_bp.route("/", methods=["GET"])
def get_all_recipients():

    if "user_id" not in session:
        return jsonify({"message": "Login required"}), 401

    if session.get("role") != "admin":
        return jsonify({"message": "Admin access required"}), 403

    search = request.args.get("search", "").strip()

    query = Recipient.query.join(
        User,
        Recipient.user_id == User.id
    )

    if search:
        search_term = f"%{search}%"

        query = query.filter(
            db.or_(
                Recipient.name.ilike(search_term),
                User.username.ilike(search_term)
            )
        )

    recipients = query.order_by(Recipient.id.asc()).all()

    return jsonify([
        {
            "id": recipient.id,
            "user_id": recipient.user_id,
            "name": recipient.name,
            "username": recipient.user.username,
            "email": recipient.user.email,
            "age": recipient.age,
            "gender": recipient.gender,
            "blood_group": recipient.blood_group,
            "phone": recipient.phone,
            "address": recipient.address,
            "date_of_birth": (
                recipient.date_of_birth.isoformat()
                if recipient.date_of_birth else None
            ),
            "is_active": recipient.user.is_active
        }
        for recipient in recipients
    ]), 200

@recipient_bp.route("/<int:recipient_id>/status", methods=["PUT"])
def update_recipient_status(recipient_id):

    if "user_id" not in session:
        return jsonify({"message": "Login required"}), 401

    if session.get("role") != "admin":
        return jsonify({"message": "Admin access required"}), 403

    recipient = Recipient.query.get(recipient_id)

    if not recipient:
        return jsonify({"message": "Recipient not found"}), 404

    data = request.get_json()

    if not data or not isinstance(data.get("is_active"), bool):
        return jsonify({
            "message": "is_active must be true or false"
        }), 400

    recipient.user.is_active = data["is_active"]

    db.session.commit()

    return jsonify({
        "message": "Recipient account status updated successfully",
        "recipient_id": recipient.id,
        "is_active": recipient.user.is_active,
        "status": "Active" if recipient.user.is_active else "Inactive"
    }), 200
