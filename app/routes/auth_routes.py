from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import Donor, Recipient, User, Admin,DonationSchedule
from datetime import timedelta


from app import db

auth_bp = Blueprint('auth', __name__)
admin_bp = Blueprint('admin', __name__)
donor_bp = Blueprint('donor', __name__)

# ---------------- AUTH ROUTES ---------------- #

@auth_bp.route('/')
def root():
    return render_template('welcome.html')

@auth_bp.route('/home')
def home():
    current_user = session.get('user')
    user_role = session.get('user_role')

    if not current_user:
        flash("Please log in first.", category="error")
        return redirect(url_for('auth.login'))

    return render_template('welcome.html', user=current_user, user_role=user_role)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        # Look for user in all role-specific tables
        admin = Admin.query.filter_by(username=username).first()
        donor = Donor.query.filter_by(username=username).first()
        recipient = Recipient.query.filter_by(username=username).first()

        user = admin or donor or recipient

        if not user:
            flash("Invalid username.", category="error")
            return render_template('login.html')

        if user.password != password:
            flash("Incorrect password.", category="error")
            return render_template('login.html')



        # ✅ Admin Login
        if admin:
            session['user'] = {
                'id': admin.admin_id,
                'username': admin.username,
                'email': admin.email,
                'role': admin.role.lower()
            }
            session['user_role'] = 'admin'
            flash("Admin login successful!", category="success")
            return redirect(url_for('admin.dashboard'))

        # ✅ Donor Login
        elif donor:
            session['user'] = {
                'id': donor.user_id,
                'username': donor.username,
                'role': 'donor'
            }
            session['user_role'] = 'donor'
            print("SESSION AFTER DONOR LOGIN:", dict(session))

            # ✅ Compute next eligible date (90 days after last donation)
            if donor.last_donation_date:
                next_eligible_date = donor.last_donation_date + timedelta(days=90)
            else:
                next_eligible_date = "Not yet donated"

            flash("Donor login successful!", category="success")
            return redirect(url_for('donor.dashboard'))

        # ✅ Recipient Login with Deactivation Check
        elif recipient:
            if recipient.status.lower() == 'inactive':
                flash("Your recipient account has been deactivated. Please contact Blood bank management.", category="error")
                return render_template('login.html')

            session['user'] = {
                'id': recipient.id,
                'username': recipient.username,
                'email': recipient.email,
                'role': 'recipient'
            }
            session['user_role'] = 'recipient'
            flash("Recipient login successful!", category="success")
            return redirect(url_for('recipient.dashboard'))

    # GET request fallback
    return render_template('login.html')



@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    flash("You have been logged out.", category="success")
    return redirect(url_for('auth.login'))

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        form_data = request.form

        role = form_data.get('role')
        username = form_data.get('username')
        password = form_data.get('password')
        confirm_password = form_data.get('confirm_password')
        email = form_data.get('email')
        phone_number = form_data.get('phone_number')

        if not password or not confirm_password:
            flash('Password fields cannot be empty.', 'error')
            return redirect(url_for('auth.register'))

        if password != confirm_password:
            flash('Passwords do not match. Please try again.', 'error')
            return redirect(url_for('auth.register'))

        if phone_number and (not phone_number.isdigit() or len(phone_number) != 10):
            flash('Phone number must be exactly 10 digits.', 'error')
            return redirect(url_for('auth.register'))

        donor_exists = Donor.query.filter_by(username=username).first()
        recipient_exists = Recipient.query.filter_by(username=username).first()
        if donor_exists or recipient_exists:
            flash('Username already exists.', 'error')
            return redirect(url_for('auth.register'))

        new_user = User(username=username, password=password, email=email)
        db.session.add(new_user)
        db.session.commit()

        if role == 'donor':
            new_donor = Donor(
                username=username,
                password=password,
                name=form_data.get('first_name') + " " + form_data.get('second_name'),
                age=form_data.get('age'),
                blood_group=form_data.get('blood_group'),
                last_donation_date=form_data.get('last_donation_date'),
                user_id=new_user.id
            )
            db.session.add(new_donor)
            db.session.commit()
            flash('Registration successful! You are registered as Donor.', 'success')
            session['user'] = {'username': username, 'role': 'donor'}
            return redirect(url_for('auth.home'))

        elif role == 'recipient':
            new_recipient = Recipient(
                username=username,
                password=password,
                name=form_data.get('first_name') + " " + form_data.get('second_name'),
                blood_group=form_data.get('blood_group'),
                units_needed=form_data.get('units_needed')
            )
            db.session.add(new_recipient)
            db.session.commit()
            flash('Registration successful! You are registered as Recipient.', 'success')
            session['user'] = {'username': username, 'role': 'recipient'}
            return redirect(url_for('auth.home'))

        else:
            flash('Invalid role selected.', 'error')
            return redirect(url_for('auth.register'))

    return render_template('register.html')

# ---------------- ADMIN ROUTES ---------------- #

@admin_bp.route('/dashboard')
def admin_dashboard():
    current_user = session.get('user')
    if not current_user or session.get('user_role') != 'admin':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    role = current_user.get('role')
    if role == 'super_admin':
        return render_template('admin/super_admin_home.html', user=current_user)
    elif role == 'admin':
        return render_template('admin/admin_dashboard.html', user=current_user)
    elif role == 'staff':
        return render_template('admin/staff_home.html', user=current_user)
    elif role == 'manager':
        return render_template('admin/manager_home.html', user=current_user)
    else:
        flash("Unknown admin role.", "error")
        return redirect(url_for('auth.login'))

# ---------------- DONOR ROUTES ---------------- #

@donor_bp.route('/dashboard')
def dashboard():
    current_user = session.get('user')
    if not current_user or current_user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    donor = Donor.query.filter_by(username=current_user['username']).first()
    return render_template('donor/dashboard.html', user=current_user, donor=donor)


@donor_bp.route('/update_profile', methods=['POST'])
def update_profile():
    current_user = session.get('user')
    if not current_user or current_user.get('role') != 'donor':
        flash("Unauthorized access", "error")
        return redirect(url_for('auth.login'))

    donor = Donor.query.filter_by(username=current_user['username']).first()
    if donor:
        donor.phone_number = request.form.get('phone_number')
        donor.last_donation_date = request.form.get('last_donation_date')
        db.session.commit()
        flash("Profile updated successfully.", "success")
    else:
        flash("Donor not found.", "error")

    return redirect(url_for('donor.donor.dashboard'))

@donor_bp.route('/find_blood', methods=['GET'])
def find_blood():
    blood_group = request.args.get('blood_group')
    requests = []
    if blood_group:
        requests = Recipient.query.filter_by(blood_group=blood_group).all()

    current_user = session.get('user')
    donor = Donor.query.filter_by(username=current_user['username']).first()
    return render_template('donor/dashboard.html', user=current_user, donor=donor, requests=requests)
