from functools import wraps
from flask import (
    Blueprint, render_template, redirect, url_for, flash,
    request, abort, jsonify,
)
from flask_login import login_required, current_user
from extensions import db
from models import (
    User, DonorProfile, NGOProfile, FoodDonation, FoodRequest,
    Feedback, ContactMessage, Notification,
)
from sqlalchemy import func

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return decorated


# ── Dashboard ──────────────────────────────────────────────────────────────────

@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    total_donors = User.query.filter_by(role='donor').count()
    total_ngos = User.query.filter_by(role='ngo').count()
    active_donations = FoodDonation.query.filter_by(status='available').count()
    total_requests = FoodRequest.query.count()
    meals_served = FoodRequest.query.filter_by(status='collected').count()
    pending_verifications = NGOProfile.query.filter_by(verification_status='pending').count()
    unread_messages = ContactMessage.query.filter_by(is_replied=False).count()
    recent_activity = (
        FoodRequest.query
        .order_by(FoodRequest.created_at.desc())
        .limit(10)
        .all()
    )
    return render_template(
        'admin/dashboard.html',
        total_donors=total_donors,
        total_ngos=total_ngos,
        active_donations=active_donations,
        total_requests=total_requests,
        meals_served=meals_served,
        pending_verifications=pending_verifications,
        unread_messages=unread_messages,
        recent_activity=recent_activity,
    )


# ── Donors ─────────────────────────────────────────────────────────────────────

@admin_bp.route('/donors')
@login_required
@admin_required
def donors():
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    query = User.query.filter_by(role='donor')
    if q:
        query = query.filter(
            (User.name.ilike(f'%{q}%')) | (User.email.ilike(f'%{q}%'))
        )
    donors = query.order_by(User.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/donors.html', donors=donors, q=q)


@admin_bp.route('/donors/<int:id>/deactivate', methods=['POST'])
@login_required
@admin_required
def deactivate_donor(id):
    user = User.query.filter_by(id=id, role='donor').first_or_404()
    user.is_active = not user.is_active
    db.session.commit()
    status = 'activated' if user.is_active else 'deactivated'
    flash(f'Donor account {status}.', 'success')
    return redirect(url_for('admin.donors'))


# ── NGOs ───────────────────────────────────────────────────────────────────────

@admin_bp.route('/ngos')
@login_required
@admin_required
def ngos():
    page = request.args.get('page', 1, type=int)
    q = request.args.get('q', '').strip()
    query = User.query.filter_by(role='ngo')
    if q:
        query = query.filter(
            (User.name.ilike(f'%{q}%')) | (User.email.ilike(f'%{q}%'))
        )
    ngos = query.order_by(User.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/ngos.html', ngos=ngos, q=q)


# ── NGO Verification ───────────────────────────────────────────────────────────

@admin_bp.route('/ngo-verification')
@login_required
@admin_required
def ngo_verification():
    page = request.args.get('page', 1, type=int)
    pending = (
        NGOProfile.query
        .filter_by(verification_status='pending')
        .order_by(NGOProfile.user_id.asc())
        .paginate(page=page, per_page=15, error_out=False)
    )
    return render_template('admin/ngo_verification.html', pending=pending)


@admin_bp.route('/ngo/<int:id>/verify', methods=['POST'])
@login_required
@admin_required
def verify_ngo(id):
    profile = NGOProfile.query.filter_by(user_id=id).first_or_404()
    profile.verification_status = 'verified'
    profile.rejection_reason = None
    profile.user.is_verified = True
    from datetime import datetime
    profile.verified_at = datetime.utcnow()
    notif = Notification(
        user_id=id,
        message='Congratulations! Your NGO account has been verified.',
        link=url_for('ngo.dashboard'),
    )
    db.session.add(notif)
    db.session.commit()
    flash('NGO verified successfully.', 'success')
    return redirect(url_for('admin.ngo_verification'))


@admin_bp.route('/ngo/<int:id>/reject', methods=['POST'])
@login_required
@admin_required
def reject_ngo(id):
    profile = NGOProfile.query.filter_by(user_id=id).first_or_404()
    reason = request.form.get('reason', '').strip()
    profile.verification_status = 'rejected'
    profile.rejection_reason = reason or None
    profile.user.is_verified = False
    notif = Notification(
        user_id=id,
        message=f'Your NGO verification was rejected. Reason: {reason or "Not specified"}',
        link=url_for('ngo.profile'),
    )
    db.session.add(notif)
    db.session.commit()
    flash('NGO verification rejected.', 'info')
    return redirect(url_for('admin.ngo_verification'))


# ── Donations ──────────────────────────────────────────────────────────────────

@admin_bp.route('/donations')
@login_required
@admin_required
def donations():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '').strip()
    category_filter = request.args.get('category', '').strip()
    city_filter = request.args.get('city', '').strip()

    query = FoodDonation.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    if category_filter:
        query = query.filter_by(category=category_filter)
    if city_filter:
        query = query.filter(FoodDonation.city.ilike(f'%{city_filter}%'))

    donations = query.order_by(FoodDonation.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template(
        'admin/donations.html',
        donations=donations,
        status_filter=status_filter,
        category_filter=category_filter,
        city_filter=city_filter,
    )


# ── Requests ───────────────────────────────────────────────────────────────────

@admin_bp.route('/requests')
@login_required
@admin_required
def requests_list():
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '').strip()
    query = FoodRequest.query
    if status_filter:
        query = query.filter_by(status=status_filter)
    reqs = query.order_by(FoodRequest.created_at.desc()).paginate(page=page, per_page=20, error_out=False)
    return render_template('admin/requests.html', requests=reqs, status_filter=status_filter)


# ── Feedback ───────────────────────────────────────────────────────────────────

@admin_bp.route('/feedback')
@login_required
@admin_required
def feedback():
    page = request.args.get('page', 1, type=int)
    feedback_list = (
        Feedback.query
        .order_by(Feedback.created_at.desc())
        .paginate(page=page, per_page=20, error_out=False)
    )
    avg_rating = db.session.query(func.avg(Feedback.rating)).scalar() or 0
    return render_template('admin/feedback.html', feedback_list=feedback_list, avg_rating=round(avg_rating, 1))


# ── Reports ────────────────────────────────────────────────────────────────────

@admin_bp.route('/reports')
@login_required
@admin_required
def reports():
    # Donations by category
    by_category = (
        db.session.query(FoodDonation.category, func.count(FoodDonation.id))
        .group_by(FoodDonation.category)
        .all()
    )
    # Monthly donations (last 6 months)
    monthly = (
        db.session.query(
            func.strftime('%Y-%m', FoodDonation.created_at).label('month'),
            func.count(FoodDonation.id),
        )
        .group_by('month')
        .order_by('month')
        .limit(6)
        .all()
    )
    # Top donors by donations count
    top_donors = (
        db.session.query(User, func.count(FoodDonation.id).label('count'))
        .join(FoodDonation, FoodDonation.donor_id == User.id)
        .group_by(User.id)
        .order_by(func.count(FoodDonation.id).desc())
        .limit(10)
        .all()
    )
    # Top NGOs by collections
    top_ngos = (
        db.session.query(User, func.count(FoodRequest.id).label('count'))
        .join(FoodRequest, FoodRequest.ngo_id == User.id)
        .filter(FoodRequest.status == 'collected')
        .group_by(User.id)
        .order_by(func.count(FoodRequest.id).desc())
        .limit(10)
        .all()
    )
    return render_template(
        'admin/reports.html',
        by_category=by_category,
        monthly=monthly,
        top_donors=top_donors,
        top_ngos=top_ngos,
    )


# ── Contact Messages ───────────────────────────────────────────────────────────

@admin_bp.route('/contact-messages')
@login_required
@admin_required
def contact_messages():
    page = request.args.get('page', 1, type=int)
    messages = (
        ContactMessage.query
        .order_by(ContactMessage.created_at.desc())
        .paginate(page=page, per_page=20, error_out=False)
    )
    return render_template('admin/contact_messages.html', messages=messages)
