import uuid
import os
from datetime import datetime, date, time
from functools import wraps
from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, current_app, abort,
)
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from extensions import db
from models import FoodDonation, FoodRequest, NGOProfile, Feedback, Notification, User

ngo_bp = Blueprint('ngo', __name__, url_prefix='/ngo')

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'pdf'}


def ngo_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'ngo':
            abort(403)
        return f(*args, **kwargs)
    return decorated


def allowed_file(filename, extensions=None):
    exts = extensions or ALLOWED_EXTENSIONS
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in exts


def save_upload(file, subfolder, extensions=None):
    if not file or file.filename == '':
        return None
    if not allowed_file(file.filename, extensions):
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

@ngo_bp.route('/dashboard')
@login_required
@ngo_required
def dashboard():
    ngo_profile = NGOProfile.query.filter_by(user_id=current_user.id).first()
    available_food_count = FoodDonation.query.filter_by(status='available').count()
    my_requests_count = FoodRequest.query.filter_by(ngo_id=current_user.id).count()
    approved_count = FoodRequest.query.filter_by(ngo_id=current_user.id, status='approved').count()
    collected_count = FoodRequest.query.filter_by(ngo_id=current_user.id, status='collected').count()
    recent_food = (
        FoodDonation.query
        .filter_by(status='available')
        .order_by(FoodDonation.created_at.desc())
        .limit(6)
        .all()
    )
    return render_template(
        'ngo/dashboard.html',
        ngo_profile=ngo_profile,
        available_food_count=available_food_count,
        my_requests_count=my_requests_count,
        approved_count=approved_count,
        collected_count=collected_count,
        recent_food=recent_food,
    )


# ── Available Food ─────────────────────────────────────────────────────────────

@ngo_bp.route('/available-food')
@login_required
@ngo_required
def available_food():
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    category = request.args.get('category', '').strip()
    city = request.args.get('city', '').strip()
    sort = request.args.get('sort', 'newest')

    query = FoodDonation.query.filter_by(status='available')

    if q:
        query = query.filter(FoodDonation.food_name.ilike(f'%{q}%'))
    if category:
        query = query.filter_by(category=category)
    if city:
        query = query.filter(FoodDonation.city.ilike(f'%{city}%'))

    if sort == 'expiry':
        query = query.order_by(FoodDonation.expiry_datetime.asc())
    else:
        query = query.order_by(FoodDonation.created_at.desc())

    donations = query.paginate(page=page, per_page=12, error_out=False)
    return render_template(
        'ngo/available_food.html',
        donations=donations,
        q=q,
        category=category,
        city=city,
        sort=sort,
    )


# ── Food Detail ────────────────────────────────────────────────────────────────

@ngo_bp.route('/food/<int:id>')
@login_required
@ngo_required
def food_detail(id):
    donation = FoodDonation.query.get_or_404(id)
    donor = User.query.get(donation.donor_id)
    already_requested = FoodRequest.query.filter_by(
        food_id=id, ngo_id=current_user.id
    ).filter(FoodRequest.status.notin_(['rejected', 'cancelled'])).first()
    return render_template(
        'ngo/food_detail.html',
        donation=donation,
        donor=donor,
        already_requested=already_requested,
    )


# ── Request Food ───────────────────────────────────────────────────────────────

@ngo_bp.route('/food/<int:id>/request', methods=['POST'])
@login_required
@ngo_required
def request_food(id):
    donation = FoodDonation.query.get_or_404(id)

    if donation.status != 'available':
        flash('This food is no longer available.', 'warning')
        return redirect(url_for('ngo.available_food'))

    # Check if NGO already has an active request for this donation
    existing = FoodRequest.query.filter_by(food_id=id, ngo_id=current_user.id).filter(
        FoodRequest.status.notin_(['rejected', 'cancelled'])
    ).first()
    if existing:
        flash('You have already requested this food.', 'warning')
        return redirect(url_for('ngo.food_detail', id=id))

    quantity_requested = request.form.get('quantity_requested', '').strip()
    raw_date = request.form.get('pickup_date') or ''
    raw_time = request.form.get('pickup_time') or ''
    notes = request.form.get('notes', '').strip() or None

    parsed_date = None
    if raw_date:
        try:
            parsed_date = datetime.strptime(raw_date.strip(), '%Y-%m-%d').date()
        except Exception:
            parsed_date = None

    parsed_time = None
    if raw_time:
        try:
            parsed_time = datetime.strptime(raw_time.strip()[:5], '%H:%M').time()
        except Exception:
            parsed_time = None

    if not quantity_requested:
        flash('Please specify the quantity you need.', 'danger')
        return redirect(url_for('ngo.food_detail', id=id))

    food_request = FoodRequest(
        food_id=id,
        ngo_id=current_user.id,
        quantity_requested=float(quantity_requested),
        pickup_date=parsed_date,
        pickup_time=parsed_time,
        notes=notes,
        status='pending',
    )
    db.session.add(food_request)

    # Notify the donor
    notif = Notification(
        user_id=donation.donor_id,
        message=f'New food request received for "{donation.food_name}" from {current_user.name}.',
        link=url_for('donor.requests_list'),
    )
    db.session.add(notif)
    db.session.commit()

    flash('Food request submitted! Waiting for donor approval.', 'success')
    return redirect(url_for('ngo.my_requests'))


# ── My Requests ────────────────────────────────────────────────────────────────

@ngo_bp.route('/my-requests')
@login_required
@ngo_required
def my_requests():
    page = request.args.get('page', 1, type=int)
    reqs = (
        FoodRequest.query
        .filter_by(ngo_id=current_user.id)
        .order_by(FoodRequest.created_at.desc())
        .paginate(page=page, per_page=15, error_out=False)
    )
    return render_template('ngo/my_requests.html', requests=reqs)


# ── Cancel Request ─────────────────────────────────────────────────────────────

@ngo_bp.route('/requests/<int:id>/cancel', methods=['POST'])
@login_required
@ngo_required
def cancel_request(id):
    req = FoodRequest.query.filter_by(id=id, ngo_id=current_user.id).first_or_404()
    if req.status not in ('pending',):
        flash('Only pending requests can be cancelled.', 'warning')
    else:
        req.status = 'cancelled'
        req.food_donation.status = 'available'
        db.session.commit()
        flash('Request cancelled.', 'info')
    return redirect(url_for('ngo.my_requests'))


# ── Confirm Collection ─────────────────────────────────────────────────────────

@ngo_bp.route('/requests/<int:id>/confirm-collection', methods=['POST'])
@login_required
@ngo_required
def confirm_collection(id):
    req = FoodRequest.query.filter_by(id=id, ngo_id=current_user.id).first_or_404()
    if req.status != 'collected':
        flash('The donor has not yet confirmed handover.', 'warning')
    else:
        # Already marked collected by donor; NGO just confirms receipt
        flash('Collection confirmed! Please leave feedback.', 'success')
        return redirect(url_for('ngo.feedback', request_id=id))
    return redirect(url_for('ngo.my_requests'))


# ── Feedback ───────────────────────────────────────────────────────────────────

@ngo_bp.route('/feedback/<int:request_id>', methods=['GET', 'POST'])
@login_required
@ngo_required
def feedback(request_id):
    req = FoodRequest.query.filter_by(id=request_id, ngo_id=current_user.id).first_or_404()

    if req.status != 'collected':
        flash('Feedback can only be submitted after food has been collected.', 'warning')
        return redirect(url_for('ngo.my_requests'))

    existing_feedback = Feedback.query.filter_by(request_id=request_id).first()
    if existing_feedback:
        flash('You have already submitted feedback for this request.', 'info')
        return redirect(url_for('ngo.history'))

    if request.method == 'POST':
        rating = request.form.get('rating', type=int)
        comment = request.form.get('comment', '').strip() or None

        if not rating or not (1 <= rating <= 5):
            flash('Please provide a rating between 1 and 5.', 'danger')
            return render_template('ngo/feedback.html', req=req)

        fb = Feedback(
            request_id=request_id,
            ngo_id=current_user.id,
            donor_id=req.food_donation.donor_id,
            rating=rating,
            comment=comment,
        )
        db.session.add(fb)
        db.session.commit()
        flash('Thank you for your feedback!', 'success')
        return redirect(url_for('ngo.history'))

    return render_template('ngo/feedback.html', req=req)


# ── History ────────────────────────────────────────────────────────────────────

@ngo_bp.route('/history')
@login_required
@ngo_required
def history():
    page = request.args.get('page', 1, type=int)
    collected = (
        FoodRequest.query
        .filter(
            FoodRequest.ngo_id == current_user.id,
            FoodRequest.status.in_(['collected', 'cancelled', 'rejected']),
        )
        .order_by(FoodRequest.updated_at.desc())
        .paginate(page=page, per_page=15, error_out=False)
    )
    return render_template('ngo/history.html', requests=collected)


# ── Profile ────────────────────────────────────────────────────────────────────

@ngo_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@ngo_required
def profile():
    ngo_profile = NGOProfile.query.filter_by(user_id=current_user.id).first()

    if request.method == 'POST':
        current_user.name = request.form.get('name', current_user.name).strip()
        current_user.phone = request.form.get('phone', '').strip() or current_user.phone
        current_user.address = request.form.get('address', '').strip() or None
        current_user.city = request.form.get('city', '').strip() or current_user.city
        current_user.state = request.form.get('state', '').strip() or current_user.state

        if ngo_profile:
            ngo_profile.org_name = request.form.get('org_name', ngo_profile.org_name).strip()
            ngo_profile.reg_number = request.form.get('reg_number', ngo_profile.reg_number).strip()
            ngo_profile.org_type = request.form.get('org_type', ngo_profile.org_type).strip()
            ngo_profile.website = request.form.get('website', '').strip() or None
            ngo_profile.description = request.form.get('description', '').strip() or None

            # Verification document upload
            doc = save_upload(
                request.files.get('verification_doc'),
                'verification_docs',
                extensions={'pdf', 'png', 'jpg', 'jpeg'},
            )
            if doc:
                ngo_profile.verification_doc = doc

        # Profile picture
        pic = save_upload(request.files.get('profile_pic'), 'profiles', extensions={'png', 'jpg', 'jpeg', 'webp'})
        if pic:
            current_user.profile_pic = pic

        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('ngo.profile'))

    return render_template('ngo/profile.html', ngo_profile=ngo_profile)
