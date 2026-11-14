"""
Lifecycle Action Test for FoodShare
Tests: Donation creation -> NGO request -> Donor approval -> Handover -> Feedback -> Admin actions.
"""
import uuid
from datetime import datetime, timedelta, date, time
from app import create_app
from extensions import db
from models import User, FoodDonation, FoodRequest, Feedback, ContactMessage

def run_action_tests():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    client = app.test_client()

    print("=" * 60)
    print(" Testing FoodShare Full Lifecycle & User Flows")
    print("=" * 60)

    test_uid = uuid.uuid4().hex[:6]
    test_food_name = f'Automated Test Biryani {test_uid}'

    with app.app_context():
        # 1. Public Contact Form
        res = client.post('/contact', data={
            'name': 'Test User',
            'email': f'tester_{test_uid}@example.com',
            'subject': 'Inquiry Test',
            'message': 'Testing public contact submission'
        }, follow_redirects=True)
        assert res.status_code == 200
        msg = ContactMessage.query.filter_by(email=f'tester_{test_uid}@example.com').first()
        assert msg is not None, "Contact message not saved"
        print(" [PASS] Public Contact Form submission")

        # 2. Donor creates a new food listing
        client.post('/auth/login', data={'email': 'donor@foodshare.org', 'password': 'Donor@123'})
        res = client.post('/donor/add-donation', data={
            'food_name': test_food_name,
            'category': 'cooked',
            'quantity': '25',
            'quantity_unit': 'servings',
            'pickup_location': 'Kitchen 1',
            'city': 'Bangalore',
            'state': 'Karnataka',
            'storage_conditions': 'Room Temp',
            'description': 'End-to-end test food donation item'
        }, follow_redirects=True)
        assert res.status_code == 200
        new_donation = FoodDonation.query.filter_by(food_name=test_food_name).first()
        assert new_donation is not None, "Donation was not created"
        print(f" [PASS] Donor created donation: ID #{new_donation.id}")
        client.get('/auth/logout')

        # 3. NGO views detail and places a request
        client.post('/auth/login', data={'email': 'ngo@foodshare.org', 'password': 'Ngo@123'})
        res = client.get(f'/ngo/food/{new_donation.id}')
        assert res.status_code == 200
        assert test_food_name.encode() in res.data
        print(f" [PASS] NGO viewed donation details for ID #{new_donation.id}")

        res = client.post(f'/ngo/food/{new_donation.id}/request', data={
            'quantity_requested': '20',
            'pickup_date': '2026-11-15',
            'pickup_time': '18:00',
            'notes': 'Distribution van ETA 6 PM'
        }, follow_redirects=True)
        assert res.status_code == 200
        req = FoodRequest.query.filter_by(food_id=new_donation.id).order_by(FoodRequest.id.desc()).first()
        assert req is not None, "Request was not created"
        assert req.status == 'pending'
        print(f" [PASS] NGO requested food: Request ID #{req.id}")
        client.get('/auth/logout')

        # 4. Donor approves request
        client.post('/auth/login', data={'email': 'donor@foodshare.org', 'password': 'Donor@123'})
        res = client.post(f'/donor/requests/{req.id}/approve', follow_redirects=True)
        assert res.status_code == 200
        req = db.session.get(FoodRequest, req.id)
        assert req.status == 'approved'
        print(f" [PASS] Donor approved request #{req.id}")

        # 5. Donor confirms handover
        res = client.post(f'/donor/requests/{req.id}/confirm-handover', follow_redirects=True)
        assert res.status_code == 200
        req = db.session.get(FoodRequest, req.id)
        assert req.status == 'collected'
        print(f" [PASS] Donor confirmed handover for request #{req.id}")
        client.get('/auth/logout')

        # 6. NGO submits feedback
        client.post('/auth/login', data={'email': 'ngo@foodshare.org', 'password': 'Ngo@123'})
        res = client.post(f'/ngo/feedback/{req.id}', data={
            'rating': '5',
            'comment': 'Exceptional quality and timely handover! Fed 20 people.'
        }, follow_redirects=True)
        assert res.status_code == 200
        fb = Feedback.query.filter_by(request_id=req.id).first()
        assert fb is not None and fb.rating == 5
        print(f" [PASS] NGO left 5-star review for request #{req.id}")
        client.get('/auth/logout')

        # 7. Admin verifies an NGO
        client.post('/auth/login', data={'email': 'admin@foodshare.org', 'password': 'Admin@123'})
        pending_ngo = User.query.filter_by(email='care@foodshare.org').first()
        assert pending_ngo is not None
        res = client.post(f'/admin/ngo/{pending_ngo.id}/verify', follow_redirects=True)
        assert res.status_code == 200
        pending_ngo = db.session.get(User, pending_ngo.id)
        assert pending_ngo.is_verified is True
        print(f" [PASS] Admin verified NGO: {pending_ngo.name}")

    print("\n" + "=" * 60)
    print(" ALL LIFECYCLE ACTIONS COMPLETED AND VALIDATED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == '__main__':
    run_action_tests()
