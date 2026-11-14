import os
from app import create_app
from extensions import db

app = create_app(os.environ.get('FLASK_ENV', 'development'))

with app.app_context():
    db.create_all()
    from seed_data import seed_database
    seed_database()
    print(f"[run.py] Database ready. URI: {app.config['SQLALCHEMY_DATABASE_URI']}")

if __name__ == '__main__':
    app.run(
        host=os.environ.get('FLASK_HOST', '0.0.0.0'),
        port=int(os.environ.get('FLASK_PORT', 5000)),
        debug=app.config.get('DEBUG', True),
    )
