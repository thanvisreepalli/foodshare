from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from extensions import db
from models import User, DonorProfile, NGOProfile

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')


def redirect_by_role(user):
    if user.role == 'donor':
        return redirect(url_for('donor.dashboard'))
    elif user.role == 'ngo':
        return redirect(url_for('ngo.dashboard'))
    elif user.role == 'admin':
        return redirect(url_for('admin.dashboard'))
    return redirect(url_for('public.home'))


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect_by_role(current_user)

    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '')
        remember = request.form.get('remember') == 'on'

        if not email or not password:
            flash('Email and password are required.', 'danger')
            return render_template('auth/login.html')

        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password):
            flash('Invalid email or password.', 'danger')
            return render_template('auth/login.html')

        if not user.is_active:
            flash('Your account has been deactivated. Contact support.', 'danger')
            return render_template('auth/login.html')

        login_user(user, remember=remember)
        flash(f'Welcome back, {user.name}!', 'success')

        next_page = request.args.get('next')
        if next_page:
            return redirect(next_page)
        return redirect_by_role(user)

    return render_template('auth/login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect_by_role(current_user)

    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        phone = request.form.get('phone', '').strip()
        password = request.form.get('password', '')
        confirm_password = request.form.get('confirm_password', '')
        role = request.form.get('role', '').strip()
        city = request.form.get('city', '').strip()
        state = request.form.get('state', '').strip()
        address = request.form.get('address', '').strip()

        # Validation
        if not all([name, email, password, confirm_password, role]):
            flash('All required fields must be filled.', 'danger')
            return render_template('auth/register.html')

        if role not in ('donor', 'ngo'):
            flash('Invalid role selected.', 'danger')
            return render_template('auth/register.html')

        if password != confirm_password:
            flash('Passwords do not match.', 'danger')
            return render_template('auth/register.html')

        if len(password) < 8:
            flash('Password must be at least 8 characters.', 'danger')
            return render_template('auth/register.html')

        if User.query.filter_by(email=email).first():
            flash('An account with that email already exists.', 'danger')
            return render_template('auth/register.html')

        # Create user
        user = User(
            name=name,
            email=email,
            phone=phone,
            password_hash=generate_password_hash(password),
            role=role,
            city=city,
            state=state,
            address=address,
            is_active=True,
            is_verified=(role == 'donor'),  # NGOs need admin verification
        )
        db.session.add(user)
        db.session.flush()  # get user.id before commit

        # Create role profile
        if role == 'donor':
            donor_type = request.form.get('donor_type', 'individual')
            org_name = request.form.get('org_name', '').strip()
            profile = DonorProfile(user_id=user.id, donor_type=donor_type, org_name=org_name or None)
            db.session.add(profile)
        elif role == 'ngo':
            org_name = request.form.get('org_name', '').strip()
            reg_number = request.form.get('reg_number', '').strip()
            org_type = request.form.get('org_type', '').strip()
            website = request.form.get('website', '').strip()
            description = request.form.get('description', '').strip()
            profile = NGOProfile(
                user_id=user.id,
                org_name=org_name,
                reg_number=reg_number,
                org_type=org_type,
                website=website or None,
                description=description or None,
                verification_status='pending',
            )
            db.session.add(profile)

        db.session.commit()

        if role == 'ngo':
            flash('Registration successful! Your NGO account is pending admin verification.', 'info')
        else:
            flash('Registration successful! You can now log in.', 'success')
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        user = User.query.filter_by(email=email).first()
        # Always show success to prevent email enumeration
        flash(
            'If that email is registered, a password reset link has been sent.',
            'info',
        )
        # TODO: implement actual email sending with token
        return redirect(url_for('auth.login'))

    return render_template('auth/forgot_password.html')
