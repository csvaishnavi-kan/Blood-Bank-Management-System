from app import create_app
from app.models import db, Admin

# Create the app
app = create_app()

# Work inside the app context
with app.app_context():
    # Perform DB queries here
    admin = Admin.query.filter_by(username='Anu').first()

    if not admin:
        new_admin = Admin(
            username='Anu',
            password='admin123',
            email='anu@example.com',
            role='admin'
        )
        db.session.add(new_admin)
        db.session.commit()
        print("✅ Admin 'Anu' created.")
    else:
        print("ℹ️ Admin 'Anu' already exists.")
