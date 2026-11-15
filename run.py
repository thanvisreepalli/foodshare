import os
from app import create_app
from extensions import db

# Create Flask application
app = create_app(os.environ.get('FLASK_ENV', 'default'))


# Initialize database and seed data
with app.app_context():

    db.create_all()

    from seed_data import seed_database

    seed_database()

    print("[run.py] Database ready.")


# Run application locally
if __name__ == '__main__':

    app.run(
        host=os.environ.get('FLASK_HOST', '0.0.0.0'),
        port=int(os.environ.get('PORT', os.environ.get('FLASK_PORT', 5000))),
        debug=app.config.get('DEBUG', False)
    )