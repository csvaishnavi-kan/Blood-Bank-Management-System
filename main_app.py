from flask import Flask, render_template
from flask_migrate import Migrate
from app.extensions import db  # ✅ now importing mail
from app.routes.admin_routes import admin_bp
from app.routes.auth_routes import auth_bp
from app.routes.donor_routes import donor_bp

migrate = Migrate()

def create_app():
    app = Flask(__name__, template_folder='templates')

    app.secret_key = 'your_secret_key'

    # Database configuration
    app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+pymysql://root:root@localhost/flask_project'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False



    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)

    # Register Blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(admin_bp, url_prefix='/admin')
    app.register_blueprint(donor_bp, url_prefix='/donor')

    @app.route('/')
    def root_redirect():
        return render_template('welcome.html')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)
