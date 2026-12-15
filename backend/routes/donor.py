
from flask import Blueprint, request, jsonify,session,send_file, current_app
from datetime import datetime

from extensions import db
from models.donor import Donor
from models.user import User
from models.donation import Donation
from models.donation_screening import DonationScreening

from io import BytesIO
import os

from reportlab.pdfgen import canvas
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm



# ==========================================
# REPORT ASSETS PATH
# ==========================================

BASE_DIR = os.path.dirname(
    os.path.dirname(
        os.path.dirname(
            os.path.abspath(__file__)
        )
    )
)

REPORT_ASSETS = os.path.join(
    BASE_DIR,
    "frontend",
    "vite-project",
    "public",
    "report-assests"
)

def report_asset(filename):
    return os.path.join(REPORT_ASSETS, filename)

# ==========================================
# BLUEPRINT
# ==========================================

donor_bp = Blueprint(
    "donor",
    __name__,
    url_prefix="/api/donors"
)

def get_logged_in_donor():
    if "user_id" not in session:
        return None

    donor = Donor.query.filter_by(
        user_id=session["user_id"]
    ).first()

    return donor


def can_access_donor(donor_id):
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


@donor_bp.route("/", methods=["POST"])
def create_donor():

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
        date_of_birth = datetime.strptime(date_of_birth, "%Y-%m-%d").date()

    emergency_contact = data.get("emergency_contact")
    communication_preferences = data.get("communication_preferences")

    if not user_id or not name or not age or not gender or not blood_group or not phone or not address:
        return jsonify({
            "message": "All fields are required"
        }), 400

    # Donor can create only their own profile
    if session.get("role") != "admin" and user_id != session.get("user_id"):
        return jsonify({
            "message": "You can only create your own donor profile"
        }), 403

    user = User.query.get(user_id)

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    if user.role != "donor":
        return jsonify({
            "message": "User is not a donor"
        }), 400

    existing_donor = Donor.query.filter_by(
        user_id=user_id
    ).first()

    if existing_donor:
        return jsonify({
            "message": "Donor profile already exists"
        }), 409

    donor = Donor(
        user_id=user_id,
        name=name,
        age=age,
        gender=gender,
        blood_group=blood_group,
        phone=phone,
        address=address,
        date_of_birth=date_of_birth,
        emergency_contact=emergency_contact,
        communication_preferences=communication_preferences
    )

    db.session.add(donor)
    db.session.commit()

    return jsonify({
        "message": "Donor profile created successfully",
        "donor_id": donor.id
    }), 201

@donor_bp.route("/me", methods=["GET"])
def get_my_donor_profile():

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    donor = Donor.query.filter_by(
        user_id=session["user_id"]
    ).first()

    if not donor:
        return jsonify({
            "message": "Donor profile not found"
        }), 404

    return jsonify({
        "id": donor.id,
        "user_id": donor.user_id,
        "name": donor.name,
        "age": donor.age,
        "gender": donor.gender,
        "blood_group": donor.blood_group,
        "phone": donor.phone,
        "address": donor.address,
        "date_of_birth": (
            donor.date_of_birth.strftime("%Y-%m-%d")
            if donor.date_of_birth else None
        ),
        "emergency_contact": donor.emergency_contact,
        "communication_preferences": donor.communication_preferences
    }), 200


@donor_bp.route("/", methods=["GET"])
def get_all_donors():

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access required"
        }), 403

    donors = Donor.query.all()

    donor_list = []

    for donor in donors:

        user = User.query.get(donor.user_id)

        donor_list.append({
            "id": donor.id,
            "user_id": donor.user_id,
            "name": donor.name,
            "age": donor.age,
            "gender": donor.gender,
            "blood_group": donor.blood_group,
            "phone": donor.phone,
            "address": donor.address,

            "date_of_birth": (
                donor.date_of_birth.strftime("%Y-%m-%d")
                if donor.date_of_birth
                else None
            ),

            "emergency_contact": donor.emergency_contact,
            "communication_preferences": donor.communication_preferences,

            # Active / Inactive status
            "status": (
                "Active"
                if user and user.is_active
                else "Inactive"
            )
        })

    return jsonify(donor_list), 200


@donor_bp.route("/report", methods=["GET"])
def generate_donor_report():

    # ------------------------------------------
    # ADMIN LOGIN CHECK
    # ------------------------------------------

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access required"
        }), 403


    # ------------------------------------------
    # GET ALL DONORS
    # ------------------------------------------

    donors = Donor.query.all()

    total_donors = len(donors)

    active_donors = 0
    inactive_donors = 0

    for donor in donors:

        user = User.query.get(donor.user_id)

        if user and user.is_active:
            active_donors += 1
        else:
            inactive_donors += 1


    # ------------------------------------------
    # CREATE PDF IN MEMORY
    # ------------------------------------------

    pdf_buffer = BytesIO()

    pdf = canvas.Canvas(
        pdf_buffer,
        pagesize=landscape(A4)
    )

    page_width, page_height = landscape(A4)


    # ------------------------------------------
    # COLORS
    # ------------------------------------------

    RED = colors.HexColor("#B91C1C")
    DARK = colors.HexColor("#1E293B")
    GRAY = colors.HexColor("#64748B")
    LIGHT_GRAY = colors.HexColor("#F8FAFC")
    WHITE = colors.white


    # ------------------------------------------
    # HEADER
    # ------------------------------------------

    pdf.setFillColor(RED)

    pdf.setFont(
        "Helvetica-Bold",
        24
    )

    pdf.drawString(
        20 * mm,
        page_height - 20 * mm,
        "REIVA"
    )


    pdf.setFillColor(DARK)

    pdf.setFont(
        "Helvetica-Bold",
        11
    )

    pdf.drawString(
        20 * mm,
        page_height - 27 * mm,
        "BLOOD BANK MANAGEMENT"
    )


    pdf.setFillColor(RED)

    pdf.setFont(
        "Helvetica-Bold",
        18
    )

    pdf.drawRightString(
        page_width - 20 * mm,
        page_height - 22 * mm,
        "DONOR MANAGEMENT REPORT"
    )


    # Header line

    pdf.setStrokeColor(RED)
    pdf.setLineWidth(1)

    pdf.line(
        20 * mm,
        page_height - 32 * mm,
        page_width - 20 * mm,
        page_height - 32 * mm
    )


    # ------------------------------------------
    # SUMMARY CARDS
    # ------------------------------------------

    card_y = page_height - 55 * mm

    card_width = 75 * mm
    card_height = 22 * mm

    card_positions = [
        20 * mm,
        105 * mm,
        190 * mm
    ]


    summary = [
        ("TOTAL DONORS", total_donors),
        ("ACTIVE DONORS", active_donors),
        ("INACTIVE DONORS", inactive_donors)
    ]


    for index, (title, value) in enumerate(summary):

        x = card_positions[index]

        # Card background

        pdf.setFillColor(LIGHT_GRAY)

        pdf.roundRect(
            x,
            card_y,
            card_width,
            card_height,
            3 * mm,
            fill=1,
            stroke=0
        )

        # Red top section

        pdf.setFillColor(RED)

        pdf.roundRect(
            x,
            card_y + card_height - 7 * mm,
            card_width,
            7 * mm,
            3 * mm,
            fill=1,
            stroke=0
        )

        # Cover bottom corners of red section

        pdf.rect(
            x,
            card_y + card_height - 7 * mm,
            card_width,
            4 * mm,
            fill=1,
            stroke=0
        )

        # Title

        pdf.setFillColor(WHITE)

        pdf.setFont(
            "Helvetica-Bold",
            7
        )

        pdf.drawCentredString(
            x + card_width / 2,
            card_y + card_height - 5 * mm,
            title
        )

        # Number

        pdf.setFillColor(DARK)

        pdf.setFont(
            "Helvetica-Bold",
            16
        )

        pdf.drawCentredString(
            x + card_width / 2,
            card_y + 5 * mm,
            str(value)
        )


    # ------------------------------------------
    # DONOR TABLE TITLE
    # ------------------------------------------

    table_y = card_y - 12 * mm

    pdf.setFillColor(DARK)

    pdf.setFont(
        "Helvetica-Bold",
        11
    )

    pdf.drawString(
        20 * mm,
        table_y,
        "DONOR DETAILS"
    )


    # ------------------------------------------
    # TABLE
    # ------------------------------------------

    table_top = table_y - 6 * mm

    column_x = [
        20,
        32,
        48,
        83,
        97,
        118,
        142,
        175,
        215,
        248
    ]

    column_widths = [
        12,
        16,
        35,
        14,
        21,
        24,
        33,
        40,
        33,
        25
    ]


    headers = [
        "ID",
        "USER ID",
        "NAME",
        "AGE",
        "GENDER",
        "BLOOD",
        "PHONE",
        "ADDRESS",
        "DOB",
        "STATUS"
    ]


    # Header background

    pdf.setFillColor(DARK)

    pdf.roundRect(
        20 * mm,
        table_top - 8 * mm,
        253 * mm,
        8 * mm,
        1.5 * mm,
        fill=1,
        stroke=0
    )


    # Header text

    pdf.setFillColor(WHITE)

    pdf.setFont(
        "Helvetica-Bold",
        6.5
    )


    for i, header in enumerate(headers):

        pdf.drawString(
            column_x[i] * mm,
            table_top - 5.5 * mm,
            header
        )


    # ------------------------------------------
    # DONOR ROWS
    # ------------------------------------------

    row_y = table_top - 8 * mm

    row_height = 7 * mm

    pdf.setFont(
        "Helvetica",
        6.5
    )


    for index, donor in enumerate(donors):

        # Start a new page if required

        if row_y < 20 * mm:

            pdf.showPage()

            pdf.setFont(
                "Helvetica-Bold",
                14
            )

            pdf.setFillColor(RED)

            pdf.drawString(
                20 * mm,
                page_height - 20 * mm,
                "REIVA - DONOR MANAGEMENT REPORT"
            )

            row_y = page_height - 35 * mm


        user = User.query.get(
            donor.user_id
        )


        status = (
            "Active"
            if user and user.is_active
            else "Inactive"
        )


        dob = (
            donor.date_of_birth.strftime("%d-%m-%Y")
            if donor.date_of_birth
            else ""
        )


        values = [
            str(donor.id),
            str(donor.user_id),
            donor.name or "",
            str(donor.age or ""),
            donor.gender or "",
            donor.blood_group or "",
            donor.phone or "",
            donor.address or "",
            dob,
            status
        ]


        # Alternating row background

        if index % 2 == 0:

            pdf.setFillColor(
                colors.HexColor("#F8FAFC")
            )

            pdf.rect(
                20 * mm,
                row_y - row_height,
                253 * mm,
                row_height,
                fill=1,
                stroke=0
            )


        # Row border

        pdf.setStrokeColor(
            colors.HexColor("#CBD5E1")
        )

        pdf.setLineWidth(0.3)

        pdf.line(
            20 * mm,
            row_y - row_height,
            273 * mm,
            row_y - row_height
        )


        # Row values

        pdf.setFillColor(DARK)

        for i, value in enumerate(values):

            # Limit long text

            text_value = str(value)

            max_length = 22

            if i == 2:
                max_length = 20

            elif i == 7:
                max_length = 25

            if len(text_value) > max_length:

                text_value = (
                    text_value[:max_length - 3]
                    + "..."
                )


            pdf.drawString(
                column_x[i] * mm,
                row_y - 5 * mm,
                text_value
            )


        # Status styling

        if status == "Active":

            pdf.setFillColor(
                colors.HexColor("#15803D")
            )

        else:

            pdf.setFillColor(
                colors.HexColor("#DC2626")
            )


        pdf.setFont(
            "Helvetica-Bold",
            6.5
        )

        pdf.drawString(
            column_x[9] * mm,
            row_y - 5 * mm,
            status
        )


        pdf.setFont(
            "Helvetica",
            6.5
        )


        row_y -= row_height


    # ------------------------------------------
    # FOOTER
    # ------------------------------------------

    generated_on = datetime.now().strftime(
        "%d-%m-%Y %H:%M"
    )


    pdf.setStrokeColor(RED)

    pdf.setLineWidth(0.8)

    pdf.line(
        20 * mm,
        12 * mm,
        page_width - 20 * mm,
        12 * mm
    )


    pdf.setFillColor(GRAY)

    pdf.setFont(
        "Helvetica",
        6.5
    )


    pdf.drawString(
        20 * mm,
        7 * mm,
        "Generated by Revia Blood Bank Administration"
    )


    pdf.drawRightString(
        page_width - 20 * mm,
        7 * mm,
        f"Generated On: {generated_on}"
    )


    # ------------------------------------------
    # SAVE PDF
    # ------------------------------------------

    pdf.showPage()

    pdf.save()


    # ------------------------------------------
    # SEND PDF
    # ------------------------------------------

    pdf_buffer.seek(0)


    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name="Revia_Donor_Management_Report.pdf"
    )

@donor_bp.route("/<int:donor_id>/status", methods=["PUT"])
def update_donor_status(donor_id):

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access required"
        }), 403

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    data = request.get_json()

    if not data or "is_active" not in data:
        return jsonify({
            "message": "is_active is required"
        }), 400

    is_active = data.get("is_active")

    if not isinstance(is_active, bool):
        return jsonify({
            "message": "is_active must be true or false"
        }), 400

    user = User.query.get(donor.user_id)

    if not user:
        return jsonify({
            "message": "User not found"
        }), 404

    user.is_active = is_active

    db.session.commit()

    return jsonify({
        "message": (
            "Donor activated successfully"
            if is_active
            else "Donor deactivated successfully"
        ),
        "donor_id": donor.id,
        "status": "Active" if is_active else "Inactive"
    }), 200


@donor_bp.route("/<int:donor_id>/report", methods=["GET"])
def generate_individual_donor_report(donor_id):    

    # ==========================================
    # ADMIN LOGIN CHECK
    # ==========================================

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if session.get("role") != "admin":
        return jsonify({
            "message": "Admin access required"
        }), 403


    # ==========================================
    # GET DONOR
    # ==========================================

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404


    # ==========================================
    # GET USER STATUS
    # ==========================================

    user = User.query.get(donor.user_id)

    status = (
        "Active"
        if user and user.is_active
        else "Inactive"
    )


    # ==========================================
    # GET DONOR'S LATEST DONATION
    # ==========================================

    donation = (
        Donation.query
        .filter_by(donor_id=donor.id)
        .order_by(Donation.donation_date.desc())
        .first()
    )


    # ==========================================
    # GET SCREENING
    # ==========================================

    screening = None

    if donation:
        screening = DonationScreening.query.filter_by(
            donation_id=donation.id
        ).first()


    # ==========================================
    # CREATE PDF
    # ==========================================

    pdf_buffer = BytesIO()

    pdf = canvas.Canvas(
        pdf_buffer,
        pagesize=A4
    )

    page_width, page_height = A4


    # ==========================================
    # COLORS
    # ==========================================

    RED = colors.HexColor("#B51218")
    DARK_RED = colors.HexColor("#970F14")
    TEAL = colors.HexColor("#087F89")
    DARK = colors.HexColor("#17263A")
    GRAY = colors.HexColor("#526174")
    LIGHT_BLUE = colors.HexColor("#F1F7F9")
    VERY_LIGHT = colors.HexColor("#F8FBFC")
    WHITE = colors.white
    GREEN = colors.HexColor("#18A957")
    GREEN_LIGHT = colors.HexColor("#E8F8EE")
    BORDER_RED = colors.HexColor("#D51D24")
    BORDER_GRAY = colors.HexColor("#D5E0E5")

    # ==========================================
    # HELPER - HANDLE EMPTY VALUES
    # ==========================================

    def display_value(value, default="Not provided"):
        if value is None or str(value).strip() == "":
            return default
        return str(value)


    # ==========================================
    # HELPER - DRAW IMAGE
    # ==========================================

    def draw_icon(
        filename,
        x,
        y,
        width=5 * mm,
        height=5 * mm
    ):
        image_path = report_asset(filename)

        if os.path.exists(image_path):
            pdf.drawImage(
                image_path,
                x,
                y,
                width=width,
                height=height,
                preserveAspectRatio=True,
                mask="auto"
            )


    # ==========================================
    # HELPER - ROUNDED BOX
    # ==========================================

    def draw_box(x, y, width, height, fill=WHITE, stroke=BORDER_RED, radius=2):
        pdf.setFillColor(fill)
        pdf.setStrokeColor(stroke)
        pdf.setLineWidth(0.6)

        pdf.roundRect(
            x,
            y,
            width,
            height,
            radius,
            fill=1,
            stroke=1
        )


    # ==========================================
    # HELPER - SECTION HEADER
    # ==========================================

    def draw_section_header(title, y, icon_file=None, header_width=78 * mm):

        x = 6 * mm
        h = 8 * mm

        # White background
        pdf.setFillColor(WHITE)
        pdf.roundRect(
            x,
            y,
            198 * mm,
            h,
            2 * mm,
            fill=1,
            stroke=0
        )

        # Main red header
        pdf.setFillColor(RED)

        pdf.roundRect(
            x,
            y,
            header_width,
            h,
            2 * mm,
            fill=1,
            stroke=0
        )

        # Red triangular extension
        path = pdf.beginPath()
        path.moveTo(x + header_width - 4 * mm, y)
        path.lineTo(x + header_width + 3 * mm, y)
        path.lineTo(x + header_width - 1 * mm, y + h)
        path.lineTo(x + header_width - 7 * mm, y + h)
        path.close()

        pdf.setFillColor(RED)
        pdf.drawPath(path, fill=1, stroke=0)

        # Icon
        if icon_file:
            draw_icon(
                icon_file,
                x + 4 * mm,
                y + 1.6 * mm,
                5 * mm,
                5 * mm
            )

            text_x = x + 12 * mm
        else:
            text_x = x + 5 * mm

        # Title
        pdf.setFillColor(WHITE)
        pdf.setFont("Helvetica-Bold", 9)

        pdf.drawString(
            text_x,
            y + 2.3 * mm,
            title
        )


    # ==========================================
    # HELPER - LABEL / VALUE
    # ==========================================

    def draw_field(
        label,
        value,
        x,
        y,
        label_width=29 * mm,
        value_width=65 * mm,
        icon_file=None,
        icon_size=5 * mm
    ):

        if icon_file:
            draw_icon(
                icon_file,
                x,
                y - 1.2 * mm,
                icon_size,
                icon_size
            )

            text_x = x + 8 * mm
        else:
            text_x = x

        # Light field background
        pdf.setFillColor(LIGHT_BLUE)
        pdf.roundRect(
            text_x - 2 * mm,
            y - 3 * mm,
            value_width,
            7 * mm,
            1.2 * mm,
            fill=1,
            stroke=0
        )

        # Label
        pdf.setFillColor(DARK)
        pdf.setFont("Helvetica-Bold", 7)

        pdf.drawString(
            text_x,
            y,
            label
        )

        # Colon
        pdf.drawString(
            text_x + label_width,
            y,
            ":"
        )

        # Value
        pdf.setFont("Helvetica", 7)

        value_x = text_x + label_width + 5 * mm

        pdf.drawString(
            value_x,
            y,
            str(value or "")
        )


    # ==========================================
    # HELPER - VITAL CARD
    # ==========================================

    def draw_vital_card(
        x,
        y,
        width,
        title,
        value,
        unit,
        icon_file
    ):

        pdf.setFillColor(VERY_LIGHT)
        pdf.setStrokeColor(BORDER_GRAY)
        pdf.setLineWidth(0.4)

        pdf.roundRect(
            x,
            y,
            width,
            18 * mm,
            2 * mm,
            fill=1,
            stroke=1
        )

        # Icon
        draw_icon(
            icon_file,
            x + 3 * mm,
            y + 7 * mm,
            7 * mm,
            7 * mm
        )

        # Title
        pdf.setFillColor(DARK)
        pdf.setFont("Helvetica-Bold", 6.5)

        pdf.drawString(
            x + 14 * mm,
            y + 11 * mm,
            title
        )

        # Value
        pdf.setFont("Helvetica-Bold", 6.5)

        pdf.drawString(
            x + 14 * mm,
            y + 5.5 * mm,
            f": {value or ''}"
        )

        # Unit
        if unit:
            pdf.setFont("Helvetica-Oblique", 5.5)

            pdf.drawString(
                x + 14 * mm,
                y + 2 * mm,
                unit
            )


    # ==========================================
    # HEADER
    # ==========================================

    # Outer page border
    pdf.setStrokeColor(colors.HexColor("#AAB4BA"))
    pdf.setLineWidth(0.5)

    pdf.rect(
        4 * mm,
        4 * mm,
        page_width - 8 * mm,
        page_height - 8 * mm,
        stroke=1,
        fill=0
    )

    # --------------------------------------------------
    # REIVA LOGO
    # --------------------------------------------------

    logo_path = os.path.join(
        BASE_DIR,
        "frontend",
        "vite-project",
        "public",
        "logo.png"
    )

    if os.path.exists(logo_path):
     pdf.drawImage(
        logo_path,
        2 * mm,
        page_height - 36 * mm,
        width=53 * mm,
        height=30 * mm,
        preserveAspectRatio=True,
        anchor="c",
        mask="auto"
    )
    else:
        # Fallback using supplied report asset
        draw_icon(
            "Blood Drop and hemoglobin Icon.png",
            17 * mm,
            page_height - 29 * mm,
            16 * mm,
            20 * mm
        )

    # Vertical divider
    pdf.setStrokeColor(colors.HexColor("#B91C1C"))
    pdf.setLineWidth(0.5)

    pdf.line(
        53 * mm,
        page_height - 10 * mm,
        53 * mm,
        page_height - 34 * mm
    )

    # --------------------------------------------------
    # CENTER HEADER
    # --------------------------------------------------

    pdf.setFillColor(RED)
    pdf.setFont("Helvetica-Bold", 27)

    pdf.drawString(
        65 * mm,
        page_height - 19 * mm,
        "REIVA"
    )

    pdf.setFillColor(TEAL)
    pdf.setFont("Helvetica-Bold", 13)

    pdf.drawString(
        65 * mm,
        page_height - 26 * mm,
        "BLOOD BANK MANAGEMENT"
    )

    # Donor report title
    pdf.setFillColor(DARK_RED)

    pdf.roundRect(
        64 * mm,
        page_height - 34 * mm,
        82 * mm,
        7 * mm,
        2 * mm,
        fill=1,
        stroke=0
    )

    pdf.setFillColor(WHITE)
    pdf.setFont("Helvetica-Bold", 10)

    pdf.drawCentredString(
        105 * mm,
        page_height - 31.5 * mm,
        "DONOR DONATION REPORT"
    )

    # --------------------------------------------------
    # DECORATIVE BLOOD DROP
    # --------------------------------------------------

    # Decorative blood drop and heartbeat image
    # HEADER DECORATIVE IMAGE
    header_image_path = report_asset("header_blood_drop.png")

    print("HEADER IMAGE PATH:", header_image_path)
    print("IMAGE EXISTS:", os.path.exists(header_image_path))

    if os.path.exists(header_image_path):
        pdf.drawImage(
            header_image_path,
            153 * mm,
            page_height - 38 * mm,
            width=55 * mm,
            height=33 * mm,
            preserveAspectRatio=True,
            anchor="c",
            mask="auto"
        )


    # ==========================================
    # DONOR INFORMATION
    # ==========================================
   

# ==========================================
# DONOR INFORMATION
# ==========================================

    section_y = page_height - 43 * mm

    draw_box(
        6 * mm,
        section_y - 47 * mm,
        198 * mm,
        47 * mm,
        fill=WHITE,
        stroke=BORDER_RED,
        radius=2
    )

    draw_section_header(
        "DONOR INFORMATION",
        section_y,
        "Profile information icon.png",
        76 * mm
    )

    # Vertical divider
    pdf.setStrokeColor(colors.HexColor("#CBD5DA"))
    pdf.setLineWidth(0.5)

    pdf.line(
        101 * mm,
        section_y - 10 * mm,
        101 * mm,
        section_y - 42 * mm
    )

    dob = (
        donor.date_of_birth.strftime("%d-%m-%Y")
        if donor.date_of_birth
        else "Not provided"
    )

    # LEFT COLUMN

    draw_field(
        "Donor ID",
        display_value(donor.id),
        13 * mm,
        section_y - 14 * mm,
        25 * mm,
        82 * mm
    )

    draw_field(
        "Name",
        display_value(donor.name),
        13 * mm,
        section_y - 21 * mm,
        25 * mm,
        82 * mm
    )

    draw_field(    
    "Age",
    display_value(donor.age),
    13 * mm,
    section_y - 28 * mm,
    25 * mm,
    82 * mm
)

    draw_field(    
    "Gender",
    display_value(donor.gender),
    13 * mm,
    section_y - 35 * mm,
    25 * mm,
    82 * mm
)

    draw_field(
        "Date of Birth",
        dob,
        13 * mm,
        section_y - 41 * mm,
        25 * mm,
        82 * mm
    )

    # RIGHT COLUMN

    # Blood group special box
    pdf.setFillColor(colors.HexColor("#FFF0F1"))
    pdf.setStrokeColor(colors.HexColor("#F2B7BA"))

    pdf.roundRect(
    107 * mm,
    section_y - 20 * mm,
    91 * mm,
    10 * mm,
    2 * mm,
    fill=1,
    stroke=1
)

    draw_icon(    
    "Blood Drop and hemoglobin Icon.png",
    110 * mm,
    section_y - 17.5 * mm,
    5 * mm,
    7 * mm
)

    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold", 7)

    pdf.drawString(    
    118 * mm,
    section_y - 14.5 * mm,
    "Blood Group"
)

    pdf.drawString(    
    143 * mm,
    section_y - 14.5 * mm,
    ":"
)

    pdf.setFillColor(RED)
    pdf.setFont("Helvetica-Bold", 9)

    pdf.drawString(
        150 * mm,
        section_y - 14.5 * mm,
        display_value(donor.blood_group)
    )

    # Phone
    draw_field(
    "Phone Number",
    display_value(donor.phone),
    107 * mm,
    section_y - 27 * mm,
    28 * mm,
    91 * mm
)

    # Address
    draw_field(
        "Address",
        display_value(donor.address),
        107 * mm,
        section_y - 35 * mm,
        28 * mm,
        91 * mm
    )

    
    # ==========================================
    # DONATION DETAILS
    # ==========================================

    donation_section_y = section_y - 59 * mm

    draw_box(
    6 * mm,
    donation_section_y - 38 * mm,
    198 * mm,
    38 * mm,
    fill=WHITE,
    stroke=BORDER_RED,
    radius=2
)

    draw_section_header(    
    "DONATION DETAILS",
    donation_section_y,
    "Donation details icon.png",
    76 * mm
)

    # Middle divider
    pdf.setStrokeColor(colors.HexColor("#CBD5DA"))
    pdf.setLineWidth(0.5)

    pdf.line(
    101 * mm,
    donation_section_y - 9 * mm,
    101 * mm,
    donation_section_y - 35 * mm
)

    # Donation values
    donation_date = (
        donation.donation_date.strftime("%d-%m-%Y")
        if donation and donation.donation_date
        else "No donation recorded"
    )

    quantity = (
        f"{donation.quantity} units"
        if donation and donation.quantity is not None
        else "Not recorded"
    )

    donation_type = (
        display_value(donation.donation_type, "Not recorded")
        if donation else "No donation recorded"
    )

    location_name = (
        display_value(donation.location_name, "Not recorded")
        if donation else "No donation recorded"
    )

    location_type = (
        display_value(donation.location_type, "Not recorded")
        if donation else "No donation recorded"
    )

    blood_bag_id = (
        display_value(donation.blood_bag_id, "Not assigned")
        if donation else "No donation recorded"
    )

    # LEFT SIDE

    draw_field(    
    "Donation Date",
    donation_date,
    13 * mm,
    donation_section_y - 14 * mm,
    29 * mm,
    82 * mm,
    "Donation Date Icon.png"
)

    draw_field(    
    "Quantity",
    quantity,
    13 * mm,
    donation_section_y - 22 * mm,
    25 * mm,
    82 * mm,
    "Quantity Icon.png"
)

    draw_field(
        "Donation Type",
        donation_type,
        13 * mm,
        donation_section_y - 30 * mm,
        29 * mm,
        82 * mm,
        "Blood Drop and hemoglobin Icon.png",
        icon_size=7 * mm
    )

    # RIGHT SIDE

    draw_field(
    "Location Name",
    location_name,
    107 * mm,
    donation_section_y - 14 * mm,
    31 * mm,
    91 * mm,
    "Location Name Icon.png"
)

    draw_field(
    "Location Type",
    location_type,
    107 * mm,
    donation_section_y - 22 * mm,
    31 * mm,
    91 * mm,
    "Location type Icon.png"
)

    draw_field(
    "Blood Bag ID",
    blood_bag_id,
    107 * mm,
    donation_section_y - 30 * mm,
    31 * mm,
    91 * mm,
    "Blood Bag id icon.png"
)



    # ==========================================
    # VITAL SIGNS & HEALTH ASSESSMENT
    # ==========================================

    vital_section_y = donation_section_y - 48 * mm

    draw_box(
        6 * mm,
        vital_section_y - 28 * mm,
        198 * mm,
        28 * mm,
        fill=WHITE,
        stroke=BORDER_RED,
        radius=2
    )

    draw_section_header(
        "VITAL SIGNS & HEALTH ASSESSMENT",
        vital_section_y,
        "Vital Sign and Health Assessment icon.png",
        102 * mm
    )

    # Get vital sign values
    if screening:

        weight_value = display_value(
            screening.weight,
            "Not recorded"
        )

        blood_pressure_value = display_value(
            screening.blood_pressure,
            "Not recorded"
        )

        pulse_value = display_value(
            screening.pulse_rate,
            "Not recorded"
        )

        hemoglobin_value = display_value(
            screening.hemoglobin,
            "Not recorded"
        )

        temperature_value = display_value(
            screening.temperature,
            "Not recorded"
        )

        weight_unit = "kg" if screening.weight is not None else ""
        bp_unit = "mmHg" if screening.blood_pressure else ""
        pulse_unit = "bpm" if screening.pulse_rate is not None else ""
        hemoglobin_unit = "g/dL" if screening.hemoglobin is not None else ""
        temperature_unit = "°C" if screening.temperature is not None else ""

    else:

        weight_value = "Not recorded"
        blood_pressure_value = "Not recorded"
        pulse_value = "Not recorded"
        hemoglobin_value = "Not recorded"
        temperature_value = "Not recorded"

        weight_unit = ""
        bp_unit = ""
        pulse_unit = ""
        hemoglobin_unit = ""
        temperature_unit = ""

    # Five equal cards
    card_y = vital_section_y - 25 * mm
    card_gap = 2 * mm
    card_width = 36.8 * mm
    card_height = 18 * mm

    draw_vital_card(
        8 * mm,
        card_y,
        card_width,
        "Weight",
        weight_value,
        weight_unit,
        "Weight Icon.png"
    )

    draw_vital_card(
        8 * mm + (card_width + card_gap),
        card_y,
        card_width,
        "Blood Pressure",
        blood_pressure_value,
        bp_unit,
        "Blood Pressure Icon.png"
    )

    draw_vital_card(
        8 * mm + 2 * (card_width + card_gap),
        card_y,
        card_width,
        "Pulse Rate",
        pulse_value,
        pulse_unit,
        "Pulse rate icon.png"
    )

    draw_vital_card(
        8 * mm + 3 * (card_width + card_gap),
        card_y,
        card_width,
        "Hemoglobin",
        hemoglobin_value,
        hemoglobin_unit,
        "Blood Drop and hemoglobin Icon.png"
    )

    draw_vital_card(
        8 * mm + 4 * (card_width + card_gap),
        card_y,
        card_width,
        "Temperature",
        temperature_value,
        temperature_unit,
        "Temperature Icon.png"
    )


    # ==========================================
    # DONOR ELIGIBILITY
    # ==========================================

    eligibility_section_y = vital_section_y - 38 * mm

    draw_box(
    6 * mm,
    eligibility_section_y - 50 * mm,
    198 * mm,
    50 * mm,
    fill=WHITE,
    stroke=BORDER_RED,
    radius=2
)

    draw_section_header(
        "DONOR ELIGIBILITY",
        eligibility_section_y,
        "Eligibilty status.png",
        76 * mm
    )

    # Eligibility values
    eligibility_value = (
        display_value(
            screening.eligibility_status,
            "Not assessed"
        )
        if screening else "Not assessed"
    )

    deferral_value = (
        display_value(
            screening.deferral_status,
            "Not recorded"
        )
        if screening else "Not recorded"
    )

    deferral_reason_value = (
        display_value(
            screening.deferral_reason,
            "Not provided"
        )
        if screening else "Not provided"
    )

    # --------------------------------------------------
    # ELIGIBILITY STATUS
    # --------------------------------------------------

    draw_icon(
        "Eligibilty status.png",
        11 * mm,
        eligibility_section_y - 17 * mm,
        6 * mm,
        6 * mm
    )

    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold", 7.5)

    pdf.drawString(
        20 * mm,
        eligibility_section_y - 15 * mm,
        "Eligibility Status"
    )

    pdf.drawString(
        51 * mm,
        eligibility_section_y - 15 * mm,
        ":"
    )

    # Eligibility badge
    pdf.setFillColor(GREEN_LIGHT)
    pdf.setStrokeColor(GREEN)

    pdf.roundRect(
        56 * mm,
        eligibility_section_y - 19 * mm,
        48 * mm,
        9 * mm,
        2 * mm,
        fill=1,
        stroke=1
    )

    draw_icon(
        "Eligibilty status.png",
        59 * mm,
        eligibility_section_y - 17 * mm,
        5 * mm,
        5 * mm
    )

    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold", 7)

    pdf.drawString(
        67 * mm,
        eligibility_section_y - 15 * mm,
        eligibility_value
    )


    # --------------------------------------------------
    # DEFERRAL STATUS
    # --------------------------------------------------

    draw_icon(
        "Defferal status and reason Icon.png",
        11 * mm,
        eligibility_section_y - 26 * mm,
        6 * mm,
        6 * mm
    )

    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold", 7.5)

    pdf.drawString(
        20 * mm,
        eligibility_section_y - 24 * mm,
        "Deferral Status"
    )

    pdf.drawString(
        51 * mm,
        eligibility_section_y - 24 * mm,
        ":"
    )

    pdf.setFont("Helvetica", 7)

    pdf.drawString(
        56 * mm,
        eligibility_section_y - 24 * mm,
        deferral_value
    )


    # --------------------------------------------------
    # DEFERRAL REASON
    # --------------------------------------------------

    draw_icon(
        "Defferal status and reason Icon.png",
        11 * mm,
        eligibility_section_y - 33 * mm,
        6 * mm,
        6 * mm
    )

    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold", 7.5)

    pdf.drawString(
        20 * mm,
        eligibility_section_y - 31 * mm,
        "Deferral Reason"
    )

    pdf.drawString(
        51 * mm,
        eligibility_section_y - 31 * mm,
        ":"
    )

    pdf.setFont("Helvetica", 7)

    pdf.drawString(
        56 * mm,
        eligibility_section_y - 31 * mm,
        deferral_reason_value
    )


    # --------------------------------------------------
    # DECORATIVE BLOOD DROP
    # --------------------------------------------------

    draw_icon(
        "droplet2.png",
        135 * mm,
        eligibility_section_y - 48 * mm,
        65 * mm,
        50 * mm
    )


    # ==========================================
    # BLOOD SCREENING & LABORATORY RESULTS
    # ==========================================

    screening_section_y = eligibility_section_y - 46 * mm

    draw_box(
        6 * mm,
        screening_section_y - 35 * mm,
        198 * mm,
        35 * mm,
        fill=WHITE,
        stroke=BORDER_RED,
        radius=2
    )

    draw_section_header(
        "BLOOD SCREENING & LABORATORY RESULTS",
        screening_section_y,
        "Blood Screening and Laboratory result icon.png",
        118 * mm
    )


    # --------------------------------------------------
    # TABLE SETTINGS
    # --------------------------------------------------

    table_x = 8 * mm
    table_y = screening_section_y - 34 * mm
    table_width = 194 * mm
    row_height = 4 * mm
    header_height = 7 * mm

    total_rows = 6
    rows_height = total_rows * row_height

    # Header background
    pdf.setFillColor(colors.HexColor("#B9DDE1"))
    pdf.setStrokeColor(BORDER_GRAY)
    pdf.setLineWidth(0.5)

    pdf.roundRect(
        table_x,
        table_y + rows_height,
        table_width,
        header_height,
        1.5 * mm,
        fill=1,
        stroke=1
    )

    # Header text
    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold", 7)

    pdf.drawCentredString(
        table_x + table_width / 4,
        table_y + rows_height + 2.5 * mm,
        "Test"
    )

    pdf.drawCentredString(
        table_x + (table_width * 3 / 4),
        table_y + rows_height + 2.5 * mm,
        "Result"
    )

    # Vertical divider
    pdf.setStrokeColor(colors.HexColor("#AAB8BE"))
    pdf.setLineWidth(0.4)

    pdf.line(
        table_x + table_width / 2,
        table_y,
        table_x + table_width / 2,
        table_y + rows_height + header_height
    )


    # --------------------------------------------------
    # LABORATORY TEST VALUES
    # --------------------------------------------------

    tests = [
        (
            "HBsAg",
            display_value(
                screening.hbsag_result,
                "Not recorded"
            ) if screening else "Not recorded"
        ),
        (
            "HIV",
            display_value(
                screening.hiv_result,
                "Not recorded"
            ) if screening else "Not recorded"
        ),
        (
            "HCV",
            display_value(
                screening.hcv_result,
                "Not recorded"
            ) if screening else "Not recorded"
        ),
        (
            "Syphilis",
            display_value(
                screening.syphilis_result,
                "Not recorded"
            ) if screening else "Not recorded"
        ),
        (
            "Malaria",
            display_value(
                screening.malaria_result,
                "Not recorded"
            ) if screening else "Not recorded"
        ),
        (
            "Antibody Screen",
            display_value(
                screening.antibody_screen_result,
                "Not recorded"
            ) if screening else "Not recorded"
        )
    ]


    # --------------------------------------------------
    # DRAW TABLE ROWS
    # --------------------------------------------------

    for index, (test_name, result) in enumerate(tests):

        row_y = table_y + (total_rows - 1 - index) * row_height

        # Alternating row background
        if index % 2 == 0:
            pdf.setFillColor(colors.HexColor("#F3F8FA"))
        else:
            pdf.setFillColor(WHITE)

        pdf.rect(
            table_x,
            row_y,
            table_width,
            row_height,
            fill=1,
            stroke=0
        )

        # Row border
        pdf.setStrokeColor(BORDER_GRAY)
        pdf.setLineWidth(0.3)

        pdf.line(
            table_x,
            row_y,
            table_x + table_width,
            row_y
        )

        # Test name
        pdf.setFillColor(DARK)
        pdf.setFont("Helvetica-Bold", 7)

        pdf.drawString(
            table_x + 4 * mm,
            row_y + 1.5 * mm,
            test_name
        )

        # Test result
        pdf.setFont("Helvetica", 7)

        pdf.drawString(
            table_x + table_width / 2 + 4 * mm,
            row_y + 1.5 * mm,
            result
        )


    # ==========================================
    # FOOTER INFORMATION
    # ==========================================

    footer_top = 17 * mm

    pdf.setStrokeColor(RED)
    pdf.setLineWidth(0.6)

    pdf.line(
        8 * mm,
        footer_top + 8 * mm,
        202 * mm,
        footer_top + 8 * mm
    )

    generated_on = datetime.now().strftime(
        "%d-%m-%Y %H:%M"
    )

    report_id = f"REIVA-DONOR-{donor.id}"


    # --------------------------------------------------
    # THREE FOOTER COLUMNS
    # --------------------------------------------------

    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica-Bold", 6.5)

    pdf.drawString(
        8 * mm,
        footer_top + 3 * mm,
        "Authorized Personnel Signature:"
    )

    pdf.drawString(
        78 * mm,
        footer_top + 3 * mm,
        "Report Generated On:"
    )

    pdf.drawString(
        145 * mm,
        footer_top + 3 * mm,
        "Report ID:"
    )


    # --------------------------------------------------
    # SIGNATURE LINE
    # --------------------------------------------------

    pdf.setStrokeColor(colors.HexColor("#64748B"))
    pdf.setLineWidth(0.5)

    pdf.line(
        8 * mm,
        footer_top - 1 * mm,
        65 * mm,
        footer_top - 1 * mm
    )


    # --------------------------------------------------
    # GENERATED DATE
    # --------------------------------------------------

    pdf.line(
        78 * mm,
        footer_top - 1 * mm,
        132 * mm,
        footer_top - 1 * mm
    )

    pdf.setFillColor(DARK)
    pdf.setFont("Helvetica", 6.5)

    pdf.drawString(
        80 * mm,
        footer_top + 0.5 * mm,
        generated_on
    )


    # --------------------------------------------------
    # REPORT ID
    # --------------------------------------------------

    pdf.line(
        145 * mm,
        footer_top - 1 * mm,
        198 * mm,
        footer_top - 1 * mm
    )

    pdf.drawString(
        147 * mm,
        footer_top + 0.5 * mm,
        report_id
    )


    # ==========================================
    # BOTTOM REIVA FOOTER BAR
    # ==========================================

    footer_y = 5 * mm
    footer_h = 10 * mm

    # Red left section
    pdf.setFillColor(DARK_RED)

    pdf.rect(
        5 * mm,
        footer_y,
        100 * mm,
        footer_h,
        fill=1,
        stroke=0
    )

    # Teal right section
    pdf.setFillColor(TEAL)

    pdf.rect(
        105 * mm,
        footer_y,
        99 * mm,
        footer_h,
        fill=1,
        stroke=0
    )

    # Angled center accent
    path = pdf.beginPath()

    path.moveTo(
        99 * mm,
        footer_y
    )

    path.lineTo(
        105 * mm,
        footer_y
    )

    path.lineTo(
        99 * mm,
        footer_y + footer_h
    )

    path.lineTo(
        93 * mm,
        footer_y + footer_h
    )

    path.close()

    pdf.setFillColor(RED)

    pdf.drawPath(
        path,
        fill=1,
        stroke=0
    )


    # --------------------------------------------------
    # LEFT FOOTER TEXT
    # --------------------------------------------------

    pdf.setFillColor(WHITE)
    pdf.setFont("Helvetica-Bold", 7.5)

    pdf.drawString(
        10 * mm,
        footer_y + 3.2 * mm,
        "REIVA Blood Bank Management"
    )


    # --------------------------------------------------
    # RIGHT FOOTER TEXT
    # --------------------------------------------------

    pdf.drawRightString(
        199 * mm,
        footer_y + 3.2 * mm,
        "Donor Donation Report"
    )


    # ==========================================
    # SAVE PDF
    # ==========================================

    pdf.showPage()
    pdf.save()

    pdf_buffer.seek(0)


    # ==========================================
    # SEND PDF
    # ==========================================

    return send_file(
        pdf_buffer,
        mimetype="application/pdf",
        as_attachment=True,
        download_name=f"Revia_Donor_{donor.id}_Report.pdf"
    )


@donor_bp.route("/<int:donor_id>", methods=["GET"])
def get_donor(donor_id):

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if not can_access_donor(donor_id):
        return jsonify({
            "message": "You can only view your own donor profile"
        }), 403

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    return jsonify({
        "id": donor.id,
        "user_id": donor.user_id,
        "name": donor.name,
        "age": donor.age,
        "gender": donor.gender,
        "blood_group": donor.blood_group,
        "phone": donor.phone,
        "address": donor.address,
        "date_of_birth": (
            donor.date_of_birth.strftime("%Y-%m-%d")
            if donor.date_of_birth else None
        ),
        "emergency_contact": donor.emergency_contact,
        "communication_preferences": donor.communication_preferences
    }), 200


@donor_bp.route("/<int:donor_id>", methods=["PUT"])
def update_donor(donor_id):

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if not can_access_donor(donor_id):
        return jsonify({
            "message": "You can only update your own donor profile"
        }), 403

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    data = request.get_json()

    if not data:
        return jsonify({
            "message": "Request body is required"
        }), 400

    donor.name = data.get("name", donor.name)
    donor.age = data.get("age", donor.age)
    donor.gender = data.get("gender", donor.gender)
    donor.blood_group = data.get("blood_group", donor.blood_group)
    donor.phone = data.get("phone", donor.phone)
    donor.address = data.get("address", donor.address)

    if data.get("date_of_birth"):
        try:
            donor.date_of_birth = datetime.strptime(
                data.get("date_of_birth"),
                "%Y-%m-%d"
            ).date()
        except ValueError:
            return jsonify({
                "message": "Date of birth must be in YYYY-MM-DD format"
            }), 400

    donor.emergency_contact = data.get(
        "emergency_contact",
        donor.emergency_contact
    )

    donor.communication_preferences = data.get(
        "communication_preferences",
        donor.communication_preferences
    )

    db.session.commit()

    return jsonify({
        "message": "Donor profile updated successfully",
        "donor": {
            "id": donor.id,
            "user_id": donor.user_id,
            "name": donor.name,
            "age": donor.age,
            "gender": donor.gender,
            "blood_group": donor.blood_group,
            "phone": donor.phone,
            "address": donor.address,
            "date_of_birth": (
                donor.date_of_birth.strftime("%Y-%m-%d")
                if donor.date_of_birth else None
            ),
            "emergency_contact": donor.emergency_contact,
            "communication_preferences": donor.communication_preferences
        }
    }), 200


@donor_bp.route("/<int:donor_id>", methods=["DELETE"])
def delete_donor(donor_id):

    if "user_id" not in session:
        return jsonify({
            "message": "Login required"
        }), 401

    if not can_access_donor(donor_id):
        return jsonify({
            "message": "You can only delete your own donor profile"
        }), 403

    donor = Donor.query.get(donor_id)

    if not donor:
        return jsonify({
            "message": "Donor not found"
        }), 404

    db.session.delete(donor)
    db.session.commit()

    return jsonify({
        "message": "Donor profile deleted successfully"
    }), 200