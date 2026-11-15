from flask import (
    Blueprint, render_template, redirect, url_for, flash, request, send_from_directory, current_app,
)
import os
from extensions import db
from models import FoodDonation, FoodRequest, User, ContactMessage, NGOProfile

public_bp = Blueprint('public', __name__)


# ── Favicon ───────────────────────────────────────────────────────────────────

@public_bp.route('/favicon.ico')
def favicon():
    static_dir = os.path.join(current_app.root_path, 'static')
    return send_from_directory(static_dir, 'favicon.ico', mimetype='image/vnd.microsoft.icon')


# ── Direct Navigation Aliases ─────────────────────────────────────────────────

@public_bp.route('/login')
def login_alias():
    return redirect(url_for('auth.login'))

@public_bp.route('/register')
def register_alias():
    return redirect(url_for('auth.register'))

@public_bp.route('/logout')
def logout_alias():
    return redirect(url_for('auth.logout'))

@public_bp.route('/forgot-password')
def forgot_password_alias():
    return redirect(url_for('auth.forgot_password'))

@public_bp.route('/donor')
def donor_alias():
    return redirect(url_for('donor.dashboard'))

@public_bp.route('/ngo')
def ngo_alias():
    return redirect(url_for('ngo.dashboard'))

@public_bp.route('/admin')
def admin_alias():
    return redirect(url_for('admin.dashboard'))


# ── Home ───────────────────────────────────────────────────────────────────────

@public_bp.route('/')
def home():
    total_donations = FoodDonation.query.count()
    meals_served = FoodRequest.query.filter_by(status='collected').count()
    active_ngos = User.query.filter_by(role='ngo', is_active=True).count()
    from sqlalchemy import func
    cities = db.session.query(func.count(func.distinct(FoodDonation.city))).scalar() or 0

    recent_food = (
        FoodDonation.query
        .filter_by(status='available')
        .order_by(FoodDonation.created_at.desc())
        .limit(6)
        .all()
    )

    stats = {
        'total_donations': total_donations,
        'meals_served': meals_served,
        'active_ngos': active_ngos,
        'cities': cities,
    }
    return render_template('public/home.html', stats=stats, recent_food=recent_food)


# ── About ──────────────────────────────────────────────────────────────────────

@public_bp.route('/about')
def about():
    return render_template('public/about.html')


# ── How It Works ──────────────────────────────────────────────────────────────

@public_bp.route('/how-it-works')
def how_it_works():
    return render_template('public/how_it_works.html')


# ── Available Donations (public) ───────────────────────────────────────────────

@public_bp.route('/available-donations')
@public_bp.route('/donations')
def available_donations():
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    city = request.args.get('city', '').strip()

    query = FoodDonation.query.filter_by(status='available')

    if q:
        query = query.filter(FoodDonation.food_name.ilike(f'%{q}%'))
    if category:
        query = query.filter_by(category=category)
    if city:
        query = query.filter(FoodDonation.city.ilike(f'%{city}%'))

    donations = query.order_by(FoodDonation.created_at.desc()).paginate(
        page=page, per_page=12, error_out=False
    )
    return render_template(
        'public/available_donations.html',
        donations=donations,
        q=q,
        category=category,
        city=city,
    )


# ── Contact ────────────────────────────────────────────────────────────────────

@public_bp.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()

        if not all([name, email, subject, message]):
            flash('All fields are required.', 'danger')
            return render_template('public/contact.html')

        contact_msg = ContactMessage(
            name=name,
            email=email,
            subject=subject,
            message=message,
            is_replied=False,
        )
        db.session.add(contact_msg)
        db.session.commit()
        flash('Thank you for your message! We will get back to you soon.', 'success')
        return redirect(url_for('public.contact'))

    return render_template('public/contact.html')


# ── Privacy Policy ─────────────────────────────────────────────────────────────

@public_bp.route('/privacy')
def privacy():
    return render_template('public/privacy.html')
