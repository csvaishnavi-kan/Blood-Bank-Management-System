# routes/blood_routes.py
from flask import Blueprint

blood_routes = Blueprint('blood_routes', __name__)

@blood_routes.route('/donor')
def get_donors():
    return 'List of blood donors'

@blood_routes.route('/donor', methods=['POST'])
def add_donor():
    return 'Add new donor'

@blood_routes.route('/')
def blood_home():
    return "Blood routes working!"




