from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db, login_manager


# ---------------------------------------------------------------------------
# User loader for Flask-Login
# ---------------------------------------------------------------------------
@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


# ---------------------------------------------------------------------------
# User
# ---------------------------------------------------------------------------
class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.Enum('donor', 'ngo', 'admin', name='user_role'), nullable=False, default='donor')
    name = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    is_active = db.Column(db.Boolean, default=True, nullable=False)
    is_verified = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
    profile_pic = db.Column(db.String(255))

    # Relationships
    donor_profile = db.relationship('DonorProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    ngo_profile = db.relationship('NGOProfile', backref='user', uselist=False, cascade='all, delete-orphan')
    donations = db.relationship('FoodDonation', backref='donor', lazy='dynamic', cascade='all, delete-orphan',
                                foreign_keys='FoodDonation.donor_id')
    requests = db.relationship('FoodRequest', backref='ngo', lazy='dynamic', cascade='all, delete-orphan',
                               foreign_keys='FoodRequest.ngo_id')
    notifications = db.relationship('Notification', backref='user', lazy='dynamic', cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.email} [{self.role}]>'


# ---------------------------------------------------------------------------
# DonorProfile
# ---------------------------------------------------------------------------
class DonorProfile(db.Model):
    __tablename__ = 'donor_profiles'

    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    org_name = db.Column(db.String(200))          # optional – for restaurants/hotels/events
    donor_type = db.Column(
        db.Enum('individual', 'restaurant', 'hotel', 'event', 'other', name='donor_type_enum'),
        nullable=False, default='individual'
    )

    def __repr__(self):
        return f'<DonorProfile user_id={self.user_id} type={self.donor_type}>'


# ---------------------------------------------------------------------------
# NGOProfile
# ---------------------------------------------------------------------------
class NGOProfile(db.Model):
    __tablename__ = 'ngo_profiles'

    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), primary_key=True)
    org_name = db.Column(db.String(200), nullable=False)
    reg_number = db.Column(db.String(100), unique=True)
    org_type = db.Column(db.String(100))
    verification_doc = db.Column(db.String(255))   # filename of uploaded document
    verification_status = db.Column(
        db.Enum('pending', 'verified', 'rejected', name='ngo_verification_status'),
        nullable=False, default='pending'
    )
    rejection_reason = db.Column(db.Text)
    website = db.Column(db.String(255))
    description = db.Column(db.Text)
    verified_at = db.Column(db.DateTime)

    def __repr__(self):
        return f'<NGOProfile user_id={self.user_id} org={self.org_name}>'


# ---------------------------------------------------------------------------
# FoodDonation
# ---------------------------------------------------------------------------
class FoodDonation(db.Model):
    __tablename__ = 'food_donations'

    id = db.Column(db.Integer, primary_key=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    food_name = db.Column(db.String(200), nullable=False)
    category = db.Column(
        db.Enum('cooked', 'raw', 'packaged', 'beverages', 'other', name='food_category'),
        nullable=False, default='other'
    )
    description = db.Column(db.Text)
    quantity = db.Column(db.Float, nullable=False)
    quantity_unit = db.Column(db.String(50), nullable=False, default='kg')
    preparation_date = db.Column(db.Date)
    expiry_datetime = db.Column(db.DateTime)
    storage_conditions = db.Column(db.String(255))
    pickup_deadline = db.Column(db.DateTime)
    pickup_location = db.Column(db.Text)
    city = db.Column(db.String(100))
    state = db.Column(db.String(100))
    pincode = db.Column(db.String(10))
    image_filename = db.Column(db.String(255))
    status = db.Column(
        db.Enum('available', 'requested', 'approved', 'collected', 'cancelled', 'expired',
                name='donation_status'),
        nullable=False, default='available'
    )
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    requests = db.relationship('FoodRequest', backref='donation', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<FoodDonation id={self.id} name={self.food_name} status={self.status}>'


# ---------------------------------------------------------------------------
# FoodRequest
# ---------------------------------------------------------------------------
class FoodRequest(db.Model):
    __tablename__ = 'food_requests'

    id = db.Column(db.Integer, primary_key=True)
    food_id = db.Column(db.Integer, db.ForeignKey('food_donations.id', ondelete='CASCADE'), nullable=False, index=True)
    ngo_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    quantity_requested = db.Column(db.Float, nullable=False)
    pickup_date = db.Column(db.Date)
    pickup_time = db.Column(db.Time)
    notes = db.Column(db.Text)
    status = db.Column(
        db.Enum('pending', 'approved', 'rejected', 'collected', 'cancelled', name='request_status'),
        nullable=False, default='pending'
    )
    donor_response = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    # Relationships
    feedback = db.relationship('Feedback', backref='request', uselist=False, cascade='all, delete-orphan')

    @property
    def food_donation(self):
        return self.donation

    def __repr__(self):
        return f'<FoodRequest id={self.id} ngo_id={self.ngo_id} status={self.status}>'


# ---------------------------------------------------------------------------
# Feedback
# ---------------------------------------------------------------------------
class Feedback(db.Model):
    __tablename__ = 'feedbacks'

    id = db.Column(db.Integer, primary_key=True)
    request_id = db.Column(db.Integer, db.ForeignKey('food_requests.id', ondelete='CASCADE'),
                           nullable=False, unique=True, index=True)
    ngo_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    donor_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='SET NULL'), nullable=True)
    rating = db.Column(db.Integer, nullable=False)   # 1-5
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<Feedback id={self.id} rating={self.rating}>'


# ---------------------------------------------------------------------------
# Notification
# ---------------------------------------------------------------------------
class Notification(db.Model):
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True)
    message = db.Column(db.Text, nullable=False)
    link = db.Column(db.String(255))
    is_read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)

    def __repr__(self):
        return f'<Notification id={self.id} user_id={self.user_id} read={self.is_read}>'


# ---------------------------------------------------------------------------
# ContactMessage
# ---------------------------------------------------------------------------
class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    subject = db.Column(db.String(255))
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    is_replied = db.Column(db.Boolean, default=False, nullable=False)

    def __repr__(self):
        return f'<ContactMessage id={self.id} from={self.email}>'
