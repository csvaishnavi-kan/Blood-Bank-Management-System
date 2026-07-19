from app import create_app,db
from app.extensions import db

app = create_app()

for rule in app.url_map.iter_rules():
    print(rule)

with app.app_context():
    db.create_all()

if __name__ == "__main__":
    app.run(debug=True)
