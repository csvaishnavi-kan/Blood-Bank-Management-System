from main_app import create_app, db  # import create_app function and db object

app = create_app()  # Create the app

# Create an application context
with app.app_context():
    db.create_all()  # Create all tables again
    print("Database has been reset.")
