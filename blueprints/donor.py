import os
import uuid
from functools import wraps
from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, current_app, abort,
)
from flask_login import login_required, current_user
from datetime import datetime, date
from werkzeug.utils import secure_filename
from extensions import db
from models import FoodDonation, FoodRequest, DonorProfile, Notification

donor_bp = Blueprint('donor', __name__, url_prefix='/donor')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}


def parse_date(val):
    if not val or not isinstance(val, str):
        return val
    try:
        val = val.strip()
        if 'T' in val:
            return datetime.fromisoformat(val).date()
        return datetime.strptime(val[:10], '%Y-%m-%d').date()
    except Exception:
        return None


def parse_datetime(val):
    if not val or not isinstance(val, str):
        return val
    try:
        val = val.strip()
        if 'T' in val:
            return datetime.fromisoformat(val)
        return datetime.strptime(val[:19], '%Y-%m-%d %H:%M:%S')
    except Exception:
        try:
            return datetime.strptime(val[:16], '%Y-%m-%d %H:%M')
        except Exception:
            return None


def donor_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'donor':
            abort(403)
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


def save_upload(file, subfolder):
    """Save an uploaded image; returns unique filename or None."""
    if not file or file.filename == '':
        return None
    if not allowed_file(file.filename):
        return None
    filename = secure_filename(file.filename)
    unique_name = f"{uuid.uuid4().hex}_{filename}"
    upload_dir = os.path.join(current_app.root_path, 'static', 'uploads', subfolder)
    try:
        os.makedirs(upload_dir, exist_ok=True)
        file.save(os.path.join(upload_dir, unique_name))
    except OSError:
        tmp_dir = os.path.join('/tmp', 'uploads', subfolder)
        os.makedirs(tmp_dir, exist_ok=True)
        file.save(os.path.join(tmp_dir, unique_name))
    return unique_name


# ── Dashboard ──────────────────────────────────────────────────────────────────

@donor_bp.route('/dashboard')
@login_required
@donor_required
def dashboard():
    total = FoodDonation.query.filter_by(donor_id=current_user.id).count()
    available = FoodDonation.query.filter_by(donor_id=current_user.id, status='available').count()
    pending_count = (
        FoodRequest.query
        .join(FoodDonation)
        .filter(FoodDonation.donor_id == current_user.id, FoodRequest.status == 'pending')
        .count()
    )
    completed = (
        FoodRequest.query
        .join(FoodDonation)
        .filter(FoodDonation.donor_id == current_user.id, FoodRequest.status == 'collected')
        .count()
    )
    recent_donations = (
        FoodDonation.query
        .filter_by(donor_id=current_user.id)
        .order_by(FoodDonation.created_at.desc())
        .limit(5)
        .all()
    )
    pending_requests = (
        FoodRequest.query
        .join(FoodDonation)
        .filter(FoodDonation.donor_id == current_user.id, FoodRequest.status == 'pending')
        .order_by(FoodRequest.created_at.desc())
        .limit(5)
        .all()
    )
    stats = {
        'total': total,
        'available': available,
        'requested': pending_count,
        'completed': completed,
    }
    return render_template(
        'donor/dashboard.html',
        stats=stats,
        total_donations=total,
        pending_requests_count=pending_count,
        pending_requests=pending_requests,
        completed_donations=completed,
        recent_donations=recent_donations,
    )


# ── Add Donation ───────────────────────────────────────────────────────────────

@donor_bp.route('/add-donation', methods=['GET', 'POST'])
@login_required
@donor_required
def add_donation():
    if request.method == 'POST':
        food_name = request.form.get('food_name', '').strip()
        category = request.form.get('category', '').strip()
        description = request.form.get('description', '').strip()
        quantity = request.form.get('quantity', '').strip()
        quantity_unit = request.form.get('quantity_unit', '').strip()
        preparation_date = parse_date(request.form.get('preparation_date'))
        expiry_datetime = parse_datetime(request.form.get('expiry_datetime'))
        storage_conditions = request.form.get('storage_conditions', '').strip() or None
        pickup_deadline = parse_datetime(request.form.get('pickup_deadline')) or expiry_datetime
        pickup_location = request.form.get('pickup_location', '').strip()
        city = request.form.get('city', '').strip()
        state = request.form.get('state', '').strip()
        pincode = request.form.get('pincode', '').strip() or None

        if not all([food_name, category, quantity, quantity_unit, pickup_location, city]):
            flash('Please fill in all required fields.', 'danger')
            return render_template('donor/add_donation.html')

        image_filename = save_upload(request.files.get('image'), 'donations')

        donation = FoodDonation(
            donor_id=current_user.id,
            food_name=food_name,
            category=category,
            description=description or None,
            quantity=float(quantity),
            quantity_unit=quantity_unit,
            preparation_date=preparation_date,
            expiry_datetime=expiry_datetime,
            storage_conditions=storage_conditions,
            pickup_deadline=pickup_deadline,
            pickup_location=pickup_location,
            city=city,
            state=state,
            pincode=pincode,
            image_filename=image_filename,
            status='available',
        )
        db.session.add(donation)
        db.session.commit()
        flash('Donation listed successfully!', 'success')
        return redirect(url_for('donor.my_donations'))

    return render_template('donor/add_donation.html')


# ── My Donations ───────────────────────────────────────────────────────────────

@donor_bp.route('/my-donations')
@login_required
@donor_required
def my_donations():
    page = request.args.get('page', 1, type=int)
    donations = (
        FoodDonation.query
        .filter_by(donor_id=current_user.id)
        .order_by(FoodDonation.created_at.desc())
        .paginate(page=page, per_page=10, error_out=False)
    )
    return render_template('donor/my_donations.html', donations=donations)


# ── Edit Donation ──────────────────────────────────────────────────────────────

@donor_bp.route('/edit-donation/<int:id>', methods=['GET', 'POST'])
@login_required
@donor_required
def edit_donation(id):
    donation = FoodDonation.query.filter_by(id=id, donor_id=current_user.id).first_or_404()

    if donation.status not in ('available',):
        flash('Only available donations can be edited.', 'warning')
        return redirect(url_for('donor.my_donations'))

    if request.method == 'POST':
        donation.food_name = request.form.get('food_name', donation.food_name).strip()
        donation.category = request.form.get('category', donation.category).strip()
        donation.description = request.form.get('description', '').strip() or None
        donation.quantity = float(request.form.get('quantity', donation.quantity))
        donation.quantity_unit = request.form.get('quantity_unit', donation.quantity_unit).strip()
        donation.preparation_date = parse_date(request.form.get('preparation_date')) or donation.preparation_date
        donation.expiry_datetime = parse_datetime(request.form.get('expiry_datetime')) or donation.expiry_datetime
        donation.storage_conditions = request.form.get('storage_conditions', '').strip() or None
        donation.pickup_deadline = parse_datetime(request.form.get('pickup_deadline')) or donation.expiry_datetime or donation.pickup_deadline
        donation.pickup_location = request.form.get('pickup_location', donation.pickup_location).strip()
        donation.city = request.form.get('city', donation.city).strip()
        donation.state = request.form.get('state', donation.state).strip()
        donation.pincode = request.form.get('pincode', '').strip() or donation.pincode

        new_img = save_upload(request.files.get('image'), 'donations')
        if new_img:
            donation.image_filename = new_img

        db.session.commit()
        flash('Donation updated successfully!', 'success')
        return redirect(url_for('donor.my_donations'))

    return render_template('donor/edit_donation.html', donation=donation)


# ── Cancel Donation ────────────────────────────────────────────────────────────

@donor_bp.route('/cancel-donation/<int:id>', methods=['POST'])
@login_required
@donor_required
def cancel_donation(id):
    donation = FoodDonation.query.filter_by(id=id, donor_id=current_user.id).first_or_404()
    if donation.status == 'collected':
        flash('Cannot cancel a donation that has already been collected.', 'warning')
    else:
        donation.status = 'cancelled'
        db.session.commit()
        flash('Donation cancelled.', 'info')
    return redirect(url_for('donor.my_donations'))


# ── Incoming Requests ──────────────────────────────────────────────────────────

@donor_bp.route('/requests', endpoint='requests')
@donor_bp.route('/requests-list', endpoint='requests_list')
@login_required
@donor_required
def requests_list():
    page = request.args.get('page', 1, type=int)
    reqs = (
        FoodRequest.query
        .join(FoodDonation)
        .filter(FoodDonation.donor_id == current_user.id)
        .order_by(FoodRequest.created_at.desc())
        .paginate(page=page, per_page=15, error_out=False)
    )
    return render_template('donor/requests.html', requests=reqs)


@donor_bp.route('/requests/<int:id>/approve', methods=['POST'])
@login_required
@donor_required
def approve_request(id):
    req = FoodRequest.query.get_or_404(id)
    if req.food_donation.donor_id != current_user.id:
        abort(403)
    if req.status != 'pending':
        flash('Request is no longer pending.', 'warning')
    else:
        req.status = 'approved'
        req.food_donation.status = 'approved'
        notif = Notification(
            user_id=req.ngo_id,
            message=f'Your food request for "{req.food_donation.food_name}" has been approved!',
            link=url_for('ngo.my_requests'),
        )
        db.session.add(notif)
        db.session.commit()
        flash('Request approved.', 'success')
    return redirect(url_for('donor.requests_list'))


@donor_bp.route('/requests/<int:id>/reject', methods=['POST'])
@login_required
@donor_required
def reject_request(id):
    req = FoodRequest.query.get_or_404(id)
    if req.food_donation.donor_id != current_user.id:
        abort(403)
    if req.status != 'pending':
        flash('Request is no longer pending.', 'warning')
    else:
        req.status = 'rejected'
        req.donor_response = request.form.get('reason', '').strip() or None
        req.food_donation.status = 'available'
        notif = Notification(
            user_id=req.ngo_id,
            message=f'Your food request for "{req.food_donation.food_name}" was rejected.',
            link=url_for('ngo.my_requests'),
        )
        db.session.add(notif)
        db.session.commit()
        flash('Request rejected.', 'info')
    return redirect(url_for('donor.requests_list'))


@donor_bp.route('/requests/<int:id>/confirm-handover', methods=['POST'])
@login_required
@donor_required
def confirm_handover(id):
    req = FoodRequest.query.get_or_404(id)
    if req.food_donation.donor_id != current_user.id:
        abort(403)
    if req.status != 'approved':
        flash('Request must be approved before confirming handover.', 'warning')
    else:
        req.status = 'collected'
        req.food_donation.status = 'collected'
        notif = Notification(
            user_id=req.ngo_id,
            message=f'Handover confirmed for "{req.food_donation.food_name}". Please confirm collection.',
            link=url_for('ngo.my_requests'),
        )
        db.session.add(notif)
        db.session.commit()
        flash('Handover confirmed!', 'success')
    return redirect(url_for('donor.requests_list'))


# ── History ────────────────────────────────────────────────────────────────────

@donor_bp.route('/history')
@login_required
@donor_required
def history():
    page = request.args.get('page', 1, type=int)
    completed = (
        FoodRequest.query
        .join(FoodDonation)
        .filter(
            FoodDonation.donor_id == current_user.id,
            FoodRequest.status.in_(['collected', 'cancelled', 'rejected']),
        )
        .order_by(FoodRequest.updated_at.desc())
        .paginate(page=page, per_page=15, error_out=False)
    )
    return render_template('donor/history.html', requests=completed)


# ── Profile ────────────────────────────────────────────────────────────────────

@donor_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@donor_required
def profile():
    donor_profile = DonorProfile.query.filter_by(user_id=current_user.id).first()

    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name).strip()
        current_user.phone = request.form.get('phone', '').strip() or current_user.phone
        current_user.address = request.form.get('address', '').strip() or None
        current_user.city = request.form.get('city', '').strip() or current_user.city
        current_user.state = request.form.get('state', '').strip() or current_user.state

        if donor_profile:
            donor_profile.donor_type = request.form.get('donor_type', donor_profile.donor_type)
            donor_profile.org_name = request.form.get('org_name', '').strip() or None

        pic = save_upload(request.files.get('profile_pic'), 'profiles')
        if pic:
            current_user.profile_pic = pic

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('donor.profile'))

    return render_template('donor/profile.html', donor_profile=donor_profile)
