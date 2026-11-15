import os
from flask import Flask, render_template
from config import config
from extensions import db, login_manager, csrf


# -----------------------------------------
# Create Flask Application
# -----------------------------------------

def create_app(config_name=None):

    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'default')

    app = Flask(__name__, instance_relative_config=True)

    # Ensure instance folder exists
    os.makedirs(app.instance_path, exist_ok=True)

    # Load configuration
    app.config.from_object(config[config_name])

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    # Register blueprints
    _register_blueprints(app)

    # Register error handlers
    _register_error_handlers(app)

    # Shell context
    @app.shell_context_processor
    def make_shell_context():

        from models import (
            User,
            DonorProfile,
            NGOProfile,
            FoodDonation,
            FoodRequest,
            Feedback,
            Notification,
            ContactMessage
        )

        return {
            'db': db,
            'User': User,
            'DonorProfile': DonorProfile,
            'NGOProfile': NGOProfile,
            'FoodDonation': FoodDonation,
            'FoodRequest': FoodRequest,
            'Feedback': Feedback,
            'Notification': Notification,
            'ContactMessage': ContactMessage,
        }

    return app


# -----------------------------------------
# Blueprint registration
# -----------------------------------------

def _register_blueprints(app):

    from blueprints.public import public_bp
    from blueprints.auth import auth_bp
    from blueprints.donor import donor_bp
    from blueprints.ngo import ngo_bp
    from blueprints.admin import admin_bp

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(donor_bp)
    app.register_blueprint(ngo_bp)
    app.register_blueprint(admin_bp)


# -----------------------------------------
# Error handlers
# -----------------------------------------

def _register_error_handlers(app):

    @app.errorhandler(403)
    def forbidden(e):
        return render_template('errors/403.html'), 403

    @app.errorhandler(404)
    def not_found(e):
        return render_template('errors/404.html'), 404

    @app.errorhandler(500)
    def internal_error(e):
        db.session.rollback()
        return render_template('errors/500.html'), 500


# -----------------------------------------
# Create Flask application
# -----------------------------------------

app = create_app()

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        from seed_data import seed_database
        seed_database()
        print(f"[FoodShare] Running on http://127.0.0.1:5000 (Database: {app.config['SQLALCHEMY_DATABASE_URI']})")
    app.run(
        host=os.environ.get('FLASK_HOST', '0.0.0.0'),
        port=int(os.environ.get('PORT', os.environ.get('FLASK_PORT', 5000))),
        debug=app.config.get('DEBUG', True),
    )


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        from seed_data import seed_database
        seed_database()
        print(f"[FoodShare] Running on http://127.0.0.1:5000 (Database: {app.config['SQLALCHEMY_DATABASE_URI']})")
    app.run(
        host=os.environ.get('FLASK_HOST', '0.0.0.0'),
        port=int(os.environ.get('PORT', os.environ.get('FLASK_PORT', 5000))),
        debug=app.config.get('DEBUG', True),
    )