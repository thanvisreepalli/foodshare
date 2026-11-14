"""
Database Seeding Script for FoodShare
Creates demo accounts, profiles, food donations, requests, feedbacks, and messages.
"""
from datetime import datetime, timedelta, date, time
from werkzeug.security import generate_password_hash
from extensions import db
from models import (
    User, DonorProfile, NGOProfile, FoodDonation,
    FoodRequest, Feedback, Notification, ContactMessage
)

def seed_database():
    print("Seeding database...")

    # Check if admin already exists
    admin = User.query.filter_by(email='admin@foodshare.org').first()
    if not admin:
        admin = User(
            email='admin@foodshare.org',
            password_hash=generate_password_hash('Admin@123'),
            role='admin',
            name='FoodShare Administrator',
            phone='+91 98765 43210',
            address='FoodShare HQ, Innovation Hub',
            city='Bangalore',
            state='Karnataka',
            is_active=True,
            is_verified=True,
            created_at=datetime.utcnow() - timedelta(days=60)
        )
        db.session.add(admin)

    # 1. Donors
    donors_data = [
        {
            'email': 'donor@foodshare.org',
            'name': 'Green Leaf Bistro',
            'phone': '+91 98450 11223',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'address': '124, 100 Feet Rd, Indiranagar',
            'org_name': 'Green Leaf Bistro & Cafe',
            'donor_type': 'restaurant'
        },
        {
            'email': 'hotel@foodshare.org',
            'name': 'The Royal Orchid Hotel',
            'phone': '+91 99200 44556',
            'city': 'Mumbai',
            'state': 'Maharashtra',
            'address': 'Plot 45, Bandra Kurla Complex',
            'org_name': 'Royal Orchid Grand Banquet',
            'donor_type': 'hotel'
        },
        {
            'email': 'caterer@foodshare.org',
            'name': 'Sunshine Caterers',
            'phone': '+91 97110 77889',
            'city': 'Delhi',
            'state': 'Delhi NCR',
            'address': '18, Industrial Area, Okhla Phase 3',
            'org_name': 'Sunshine Catering Services',
            'donor_type': 'event'
        },
        {
            'email': 'rahul@gmail.com',
            'name': 'Rahul Sharma',
            'phone': '+91 91234 56789',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'address': 'Flat 302, Palm Meadows, Whitefield',
            'org_name': None,
            'donor_type': 'individual'
        }
    ]

    donors_objs = {}
    for d in donors_data:
        user = User.query.filter_by(email=d['email']).first()
        if not user:
            user = User(
                email=d['email'],
                password_hash=generate_password_hash('Donor@123'),
                role='donor',
                name=d['name'],
                phone=d['phone'],
                city=d['city'],
                state=d['state'],
                address=d['address'],
                is_active=True,
                is_verified=True,
                created_at=datetime.utcnow() - timedelta(days=40)
            )
            db.session.add(user)
            db.session.flush()

            profile = DonorProfile(
                user_id=user.id,
                org_name=d['org_name'],
                donor_type=d['donor_type']
            )
            db.session.add(profile)
        donors_objs[d['email']] = user

    # 2. NGOs
    ngos_data = [
        {
            'email': 'ngo@foodshare.org',
            'name': 'Hope Life Foundation',
            'phone': '+91 98800 22334',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'address': '34, Koramangala 4th Block',
            'org_name': 'Hope Life Welfare Trust',
            'reg_number': 'REG-KA-2018-88412',
            'org_type': 'Child Welfare & Hunger Relief',
            'verification_status': 'verified',
            'website': 'https://hopelife.org',
            'description': 'Serving 1,200+ underprivileged children and elderly across Bangalore daily.'
        },
        {
            'email': 'feed@foodshare.org',
            'name': 'FeedTheNeed NGO',
            'phone': '+91 98201 33445',
            'city': 'Mumbai',
            'state': 'Maharashtra',
            'address': '12/B, Dadar West',
            'org_name': 'FeedTheNeed Community Aid',
            'reg_number': 'REG-MH-2020-10928',
            'org_type': 'Disaster Relief & Daily Food Drive',
            'verification_status': 'verified',
            'website': 'https://feedtheneed.org',
            'description': 'Mobile food kitchens providing warm nutritious meals across slums and shelters.'
        },
        {
            'email': 'care@foodshare.org',
            'name': 'Care For All Society',
            'phone': '+91 98112 55667',
            'city': 'Delhi',
            'state': 'Delhi NCR',
            'address': '89, Sector 14, Rohini',
            'org_name': 'Care For All Charitable Society',
            'reg_number': 'REG-DL-2022-77123',
            'org_type': 'Poverty Alleviation',
            'verification_status': 'pending',
            'website': 'https://careforall.org',
            'description': 'Dedicated to rescuing excess edible food and feeding night shelter residents.'
        }
    ]

    ngos_objs = {}
    for n in ngos_data:
        user = User.query.filter_by(email=n['email']).first()
        if not user:
            is_verified = (n['verification_status'] == 'verified')
            user = User(
                email=n['email'],
                password_hash=generate_password_hash('Ngo@123'),
                role='ngo',
                name=n['name'],
                phone=n['phone'],
                city=n['city'],
                state=n['state'],
                address=n['address'],
                is_active=True,
                is_verified=is_verified,
                created_at=datetime.utcnow() - timedelta(days=35)
            )
            db.session.add(user)
            db.session.flush()

            profile = NGOProfile(
                user_id=user.id,
                org_name=n['org_name'],
                reg_number=n['reg_number'],
                org_type=n['org_type'],
                verification_status=n['verification_status'],
                website=n['website'],
                description=n['description'],
                verified_at=datetime.utcnow() - timedelta(days=20) if is_verified else None
            )
            db.session.add(profile)
        ngos_objs[n['email']] = user

    db.session.commit()

    # 3. Food Donations
    now = datetime.utcnow()
    donations_data = [
        {
            'donor': 'donor@foodshare.org',
            'name': 'Royal Vegetable Dum Biryani & Raitha',
            'category': 'cooked',
            'description': 'Freshly prepared vegetarian dum biryani from a dinner corporate event. Kept in food-grade thermoware containers.',
            'quantity': 60,
            'quantity_unit': 'servings',
            'storage_conditions': 'Keep Hot / Insulated',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560038',
            'location': 'Indiranagar 100ft Road, Bistro Kitchen Gate 2',
            'status': 'available',
            'expiry': now + timedelta(hours=8),
            'prep_date': date.today()
        },
        {
            'donor': 'hotel@foodshare.org',
            'name': 'Assorted Fresh Bakery Loaves & Croissants',
            'category': 'packaged',
            'description': 'Fresh whole-wheat loaves, multigrain buns, and breakfast croissants freshly baked this morning from our luxury banquet pastry kitchen.',
            'quantity': 45,
            'quantity_unit': 'packs',
            'storage_conditions': 'Dry Storage / Room Temp',
            'city': 'Mumbai',
            'state': 'Maharashtra',
            'pincode': '400051',
            'location': 'BKC Hotel Service Dock A',
            'status': 'available',
            'expiry': now + timedelta(days=1, hours=4),
            'prep_date': date.today()
        },
        {
            'donor': 'caterer@foodshare.org',
            'name': 'Farm Fresh Crates: Carrots, Apples & Tomatoes',
            'category': 'raw',
            'description': 'Surplus fresh produce sourced for wedding event. Clean, sorted, unblemished apples and vegetables ready for distribution.',
            'quantity': 75,
            'quantity_unit': 'kg',
            'storage_conditions': 'Cool Dry Place',
            'city': 'Delhi',
            'state': 'Delhi NCR',
            'pincode': '110020',
            'location': 'Okhla Phase 3, Warehouse Bay 4',
            'status': 'available',
            'expiry': now + timedelta(days=3),
            'prep_date': date.today() - timedelta(days=1)
        },
        {
            'donor': 'donor@foodshare.org',
            'name': 'Paneer Butter Masala & Roti Combos',
            'category': 'cooked',
            'description': 'Packed lunch combos each with 3 rotis, paneer curry, and salad. Packed in sealed biodegradable meal trays.',
            'quantity': 40,
            'quantity_unit': 'servings',
            'storage_conditions': 'Room Temp / Heated',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'pincode': '560038',
            'location': 'Indiranagar Main Kitchen',
            'status': 'requested',
            'expiry': now + timedelta(hours=6),
            'prep_date': date.today()
        },
        {
            'donor': 'hotel@foodshare.org',
            'name': 'Pasteurized Whole Milk & Fruit Yogurt Boxes',
            'category': 'beverages',
            'description': 'Sealed 1-litre tetra packs of milk and refrigerated mango yogurt cups before inventory turnaround date.',
            'quantity': 80,
            'quantity_unit': 'liters',
            'storage_conditions': 'Refrigerated 4°C',
            'city': 'Mumbai',
            'state': 'Maharashtra',
            'pincode': '400051',
            'location': 'Hotel Refrigeration Cold Storage 2',
            'status': 'collected',
            'expiry': now - timedelta(hours=12),
            'prep_date': date.today() - timedelta(days=2)
        }
    ]

    donations_objs = []
    for d in donations_data:
        donor_user = donors_objs.get(d['donor'])
        if not donor_user:
            continue
        donation = FoodDonation.query.filter_by(food_name=d['name'], donor_id=donor_user.id).first()
        if not donation:
            donation = FoodDonation(
                donor_id=donor_user.id,
                food_name=d['name'],
                category=d['category'],
                description=d['description'],
                quantity=d['quantity'],
                quantity_unit=d['quantity_unit'],
                storage_conditions=d['storage_conditions'],
                city=d['city'],
                state=d['state'],
                pincode=d['pincode'],
                pickup_location=d['location'],
                pickup_deadline=d['expiry'],
                expiry_datetime=d['expiry'],
                preparation_date=d['prep_date'],
                status=d['status'],
                created_at=now - timedelta(hours=14)
            )
            db.session.add(donation)
            db.session.flush()
        donations_objs.append(donation)

    db.session.commit()

    # 4. Food Requests & Handover
    ngo_hope = ngos_objs.get('ngo@foodshare.org')
    ngo_feed = ngos_objs.get('feed@foodshare.org')

    # Request 1: Pending request on Paneer Butter Masala
    req_donation = FoodDonation.query.filter_by(food_name='Paneer Butter Masala & Roti Combos').first()
    if req_donation and ngo_hope:
        existing_req = FoodRequest.query.filter_by(food_id=req_donation.id, ngo_id=ngo_hope.id).first()
        if not existing_req:
            req1 = FoodRequest(
                food_id=req_donation.id,
                ngo_id=ngo_hope.id,
                quantity_requested=40,
                pickup_date=date.today(),
                pickup_time=time(20, 30),
                notes='We have an insulated van ready to distribute to our night shelter in Koramangala.',
                status='pending',
                created_at=now - timedelta(hours=2)
            )
            db.session.add(req1)

    # Request 2: Completed collection on Milk & Yogurt
    col_donation = FoodDonation.query.filter_by(food_name='Pasteurized Whole Milk & Fruit Yogurt Boxes').first()
    if col_donation and ngo_feed:
        existing_req2 = FoodRequest.query.filter_by(food_id=col_donation.id, ngo_id=ngo_feed.id).first()
        if not existing_req2:
            req2 = FoodRequest(
                food_id=col_donation.id,
                ngo_id=ngo_feed.id,
                quantity_requested=80,
                pickup_date=date.today() - timedelta(days=1),
                pickup_time=time(16, 0),
                notes='Distributed across 3 orphanages in Bandra within 2 hours of collection.',
                status='collected',
                donor_response='Approved immediately. Handover completed smoothly.',
                created_at=now - timedelta(days=2),
                updated_at=now - timedelta(days=1)
            )
            db.session.add(req2)
            db.session.flush()

            # Feedback on collection
            fb = Feedback.query.filter_by(request_id=req2.id).first()
            if not fb:
                fb = Feedback(
                    request_id=req2.id,
                    ngo_id=ngo_feed.id,
                    donor_id=col_donation.donor_id,
                    rating=5,
                    comment='Outstanding packaging and coordination by Royal Orchid! All dairy was perfectly chilled and fed 160 children.',
                    created_at=now - timedelta(days=1, hours=3)
                )
                db.session.add(fb)

    # 5. Contact Messages
    msg = ContactMessage.query.filter_by(email='volunteer@cityaid.org').first()
    if not msg:
        msg = ContactMessage(
            name='Anita Deshmukh',
            email='volunteer@cityaid.org',
            subject='Partnership inquiry for weekend community food drives',
            message='Hello FoodShare team, our volunteers operate weekly community kitchens in Pune. We would love to onboard as an NGO partner and learn more about safety compliance guidelines.',
            is_replied=False,
            created_at=now - timedelta(days=3)
        )
        db.session.add(msg)

    # 6. Sample Notifications
    if admin:
        notif = Notification.query.filter_by(user_id=admin.id).first()
        if notif is None:
            db.session.add(Notification(
                user_id=admin.id,
                message='Care For All Society registered and submitted documents for verification.',
                link='/admin/ngo-verification',
                is_read=False
            ))

    db.session.commit()
    print("Database seeding completed successfully!")

if __name__ == '__main__':
    from app import create_app
    app = create_app()
    with app.app_context():
        db.create_all()
        seed_database()
