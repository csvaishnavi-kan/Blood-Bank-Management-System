# routes/user_routes.py
from flask import Blueprint

# Create a Blueprint for user-related routes
user_routes = Blueprint('user_routes', __name__)

# Define the /login route for logging in users
@user_routes.route('/login',
methods=['GET'])
def login():
    return 'User Login Page'

# Define the /register route for registering users
@user_routes.route('/register',
methods=['GET','POST'])
def register():
    return 'User Registration Page'
from flask import Blueprint

user_routes = Blueprint('user_routes', __name__)

@user_routes.route('/')
def user_home():
    return "User routes working!"
