from .auth_routes import auth_bp
from .blood_routes import blood_routes
from .user_routes import user_routes
from app.routes.donor_routes import donor_bp
from app.routes.recipient_routes import recipient_bp
from app.routes.admin_routes import admin_bp  # Only import once!

def register_routes(app):
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(blood_routes, url_prefix='/blood')
    app.register_blueprint(user_routes, url_prefix='/user')
    app.register_blueprint(donor_bp, url_prefix='/donor')  # ✅ Important
    app.register_blueprint(recipient_bp, url_prefix='/recipient')
