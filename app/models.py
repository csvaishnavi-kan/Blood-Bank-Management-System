from app.extensions import db
from datetime import datetime, timezone
from app import db
from flask_login import UserMixin


class User(db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(120), nullable=False)  # donor or recipient
    first_name = db.Column(db.String(120), nullable=False)
    birth_date = db.Column(db.Date, nullable=False)
    gender = db.Column(db.String(10), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    phone_number = db.Column(db.String(15), nullable=False)
    donors = db.relationship('Donor', backref='user', lazy=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey('recipients.id'))
    recipient = db.relationship('Recipient', backref='user', lazy=True)

    def __repr__(self):
        return f'<User {self.username}>'

class Admin(UserMixin, db.Model):
    __tablename__ = 'admins'

    admin_id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(100), nullable=False)
    full_name = db.Column(db.String(100))
    email = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    role = db.Column(db.String(50), nullable=False)
    created_at = db.Column(db.DateTime)
    last_login = db.Column(db.DateTime)
    status = db.Column(db.String(50))

    @property
    def id(self): return self.admin_id

class Donor(db.Model,UserMixin):
    __tablename__ = 'donor'

    id = db.Column(db.Integer, primary_key=True)
    #donor_id = db.Column(db.Integer, db.ForeignKey('donor.id'), nullable=False)  # ✅ THIS LINE IS REQUIRED
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    username = db.Column(db.String(255), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    dob = db.Column(db.Date, nullable=True)
    age = db.Column(db.Integer, nullable=True)
    blood_group = db.Column(db.String(5), nullable=True)
    gender = db.Column(db.String(10))
    phone_number = db.Column(db.String(20))
    weight = db.Column(db.Float)
    status = db.Column(db.String(10), default='active')
    address = db.Column(db.String(255))
    city = db.Column(db.String(50))
    last_donation_date = db.Column(db.Date, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    donations = db.relationship('Donation', backref='donor', lazy=True)
    assigned_requests = db.relationship(
        "BloodRequest",
        primaryjoin="Donor.id == foreign(BloodRequest.assigned_donor_id)",
        viewonly=True
    )
    donation_frequency = db.Column(db.Integer)
    total_volume_donated = db.Column(db.Integer)
    hemoglobin_level = db.Column(db.Float)
    pulse_rate = db.Column(db.Integer)
    infectious_disease_results = db.Column(db.String(255))
    donor_type = db.Column(db.String(50))
    blood_camp_info = db.Column(db.String(255))
    donation_location = db.Column(db.String(255))

    def __repr__(self):
        return f'<Donor {self.name}>'

class Donation(db.Model):
    __tablename__ = 'donations'

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('donor.id'), nullable=False)
    date = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    location = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f'<Donation {self.id} - Donor {self.donor_id}>'

class DonationSchedule(db.Model):
    __tablename__ = 'donation_schedule'

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('donor.id'))
    preferred_date = db.Column(db.Date, nullable=False)
    preferred_time = db.Column(db.String(50), nullable=False)
    alternate_date = db.Column(db.Date, nullable=True)
    donation_center = db.Column(db.String(255), nullable=False)
    center_address = db.Column(db.Text, nullable=False)
    city_state = db.Column(db.String(100), nullable=False)
    notes = db.Column(db.Text)
    status = db.Column(db.String(50), default='scheduled')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<DonationSchedule {self.id} for Donor {self.donor_id}>"

class Recipient(db.Model, UserMixin):
    __tablename__ = 'recipients'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    username = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(255), nullable=False)
    email = db.Column(db.String(255))
    blood_group = db.Column(db.String(5), nullable=False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(10))
    address = db.Column(db.String(255))
    city = db.Column(db.String(100))
    units_needed = db.Column(db.Integer)
    required_date = db.Column(db.Date, nullable=False)
    urgency = db.Column(db.String(50))
    hospital_name = db.Column(db.String(200))
    hospital_address = db.Column(db.Text)
    contact_person = db.Column(db.String(100))
    phone_number = db.Column(db.String(20))
    request_date = db.Column(db.DateTime, default=datetime.utcnow)
    eligibility_flag = db.Column(db.Boolean, default=True)
    approved_on = db.Column(db.DateTime)
    requests = db.relationship('BloodRequest', backref='recipient', lazy=True)
    status = db.Column(db.String(20), nullable=False, default='Pending')
    is_active = db.Column(db.Boolean, default=True)
    notes = db.Column(db.Text)

    def __repr__(self):
        return f'<Recipient {self.id} - {self.name}>'

class BloodRequest(db.Model):
    __tablename__ = 'blood_requests'

    id = db.Column(db.Integer, primary_key=True)
    recipient_id = db.Column(db.Integer, db.ForeignKey('recipients.id'))
    blood_group = db.Column(db.String(5))
    units = db.Column(db.Integer)
    status = db.Column(db.String(20))
    request_date = db.Column(db.Date)
    required_datetime = db.Column(db.Date)
    urgency = db.Column(db.String(20))
    hospital_name = db.Column(db.String(100))
    hospital_address = db.Column(db.String(255))
    phone_number = db.Column(db.String(15))
    contact_person = db.Column(db.String(100))
    handled_by = db.Column(db.String(100))
    doctor_name = db.Column(db.String(100))
    assigned_donor_id = db.Column(db.Integer, db.ForeignKey('donors.id'))
    note = db.Column(db.Text)
    response_status = db.Column(db.String(50))
    approved_on = db.Column(db.DateTime)
    donor_assigned_at = db.Column(db.DateTime, nullable=True)
    submission_date = db.Column(db.DateTime, default=datetime.utcnow)
    status_updated_at = db.Column(db.DateTime, onupdate=datetime.utcnow)
    remarks = db.Column(db.Text)
    donor = db.relationship(
        'Donor',
        primaryjoin='foreign(BloodRequest.assigned_donor_id) == Donor.id',
        viewonly=True
    )
    updated_by = db.Column(db.String(100))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

class DonationCenter(db.Model):
    __tablename__ = 'donation_centers'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200), nullable=False)
    city = db.Column(db.String(100), nullable=False)
    state = db.Column(db.String(100), nullable=False)

    def __repr__(self):
        return f"<DonationCenter {self.name}>"

class BloodInventory(db.Model):
    __tablename__ = 'blood_inventory'

    id = db.Column(db.Integer, primary_key=True)
    blood_group = db.Column(db.String(5), nullable=False)
    component = db.Column(db.String(20), nullable=True)
    quantity = db.Column(db.Integer, nullable=False, default=0)
    collection_date = db.Column(db.Date, nullable=True)
    expiry_date = db.Column(db.Date, nullable=True)
    source = db.Column(db.String(100), nullable=True)
    last_updated = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<BloodInventory {self.blood_group}: {self.quantity} units>"

class Appointment(db.Model):
    __tablename__ = 'appointments'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=False)
    user_name = db.Column(db.String(100))
    role = db.Column(db.String(20))  # 'donor' or 'recipient'
    blood_group = db.Column(db.String(5))
    date = db.Column(db.Date)
    time = db.Column(db.Time)
    status = db.Column(db.String(20))  # Scheduled / Completed / Cancelled
    purpose = db.Column(db.String(255))
    location = db.Column(db.String(255))
    assigned_doctor = db.Column(db.String(100))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<Appointment on {self.date} for {self.user_name}>"

class ActivityLog(db.Model):
    __tablename__ = 'activity_logs'

    id = db.Column(db.Integer, primary_key=True)
    admin_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    admin = db.relationship('User', backref='activity_logs')
    action = db.Column(db.String(255), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    details = db.Column(db.Text)

    def __repr__(self):
        return f"<ActivityLog {self.id} - {self.action}>"

class BloodStock(db.Model):
    __tablename__ = 'blood_stock'

    id = db.Column(db.Integer, primary_key=True)
    blood_group = db.Column(db.String(5), nullable=False)
    units = db.Column(db.Integer, nullable=False)
    entry_date = db.Column(db.DateTime, default=datetime.utcnow)
    component = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    collection_date = db.Column(db.Date, nullable=False)
    expiry_date = db.Column(db.Date, nullable=False)
    source = db.Column(db.String(100), nullable=True)
    type = db.Column(db.String(10), nullable=False)

    donor_id = db.Column(db.Integer, db.ForeignKey('donor.id'), nullable=True)
    issued_to = db.Column(db.String(100))
    purpose = db.Column(db.String(100))


class BloodStockTransaction(db.Model):
    __tablename__ = 'blood_stock_transactions'

    id = db.Column(db.Integer, primary_key=True)
    blood_group = db.Column(db.String(10), nullable=False)
    units = db.Column(db.Integer, nullable=False)
    transaction_type = db.Column(db.String(10), nullable=False)  # 'inflow' or 'outflow'
    transaction_date = db.Column(db.DateTime, default=datetime.utcnow)
    source = db.Column(db.String(255))
    issued_to = db.Column(db.String(255))  # for outflow
    purpose = db.Column(db.String(255))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class BloodTest(db.Model):
    __tablename__ = 'blood_tests'

    id = db.Column(db.Integer, primary_key=True)
    blood_group = db.Column(db.String(5), nullable=False)
    test_type = db.Column(db.String(100), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # Passed / Failed / Pending
    result_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    tested_by = db.Column(db.String(100))


class BloodInventoryLog(db.Model):
    __tablename__ = 'blood_inventory_logs'

    id = db.Column(db.Integer, primary_key=True)
    action = db.Column(db.String(20), nullable=False)
    blood_group = db.Column(db.String(3), nullable=False)
    component = db.Column(db.String(20), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    admin_name = db.Column(db.String(100), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class TestResult(db.Model):
    __tablename__ = 'test_results'

    id = db.Column(db.Integer, primary_key=True)
    blood_stock_id = db.Column(db.Integer, db.ForeignKey('blood_stock.id'), nullable=False)
    test_date = db.Column(db.DateTime, default=datetime.utcnow)
    result_status = db.Column(db.String(50))
    reason = db.Column(db.String(100))

    def __repr__(self):
        return f'<TestResult ID={self.id} Status={self.result_status}>'
