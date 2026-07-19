from flask import Flask, render_template
from flask_migrate import Migrate
from flask_login import LoginManager
from flask_mail import Mail

from app.extensions import db
from app.routes import auth_bp, admin_bp

migrate = Migrate()
login_manager = LoginManager()
mail = Mail()

def create_app():
    app = Flask(__name__)
    app.secret_key = 'your_secret_key'
    app.config.from_object('config.Config')

    # DB Configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@localhost/flask_project'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Init extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    mail.init_app(app)

    from app.models import Admin, BloodStockTransaction

    @login_manager.user_loader
    def load_user(user_id):
        return Admin.query.get(int(user_id))

    # ✅ REGISTER ALL BLUEPRINTS HERE
    from app.routes import auth_bp, admin_bp
    from app.routes.blood_routes import blood_routes
    from app.routes.user_routes import user_routes
    from app.routes.donor_routes import donor_bp
    from app.routes.recipient_routes import recipient_bp

    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(blood_routes, url_prefix='/blood')
    app.register_blueprint(user_routes, url_prefix='/user')
    app.register_blueprint(donor_bp, url_prefix='/donor')
    app.register_blueprint(recipient_bp, url_prefix='/recipient')

    @app.route('/')
    def home():
        return render_template('welcome.html')

    return app

