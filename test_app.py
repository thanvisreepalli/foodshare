"""
Automated Test Suite for FoodShare Web Application
Validates public routes, role-based authentication, and dashboard views.
"""
from app import create_app
from extensions import db
from models import User

def run_tests():
    app = create_app()
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False

    client = app.test_client()

    print("=" * 60)
    print(" Running FoodShare End-to-End Route Tests")
    print("=" * 60)

    # 1. Test Public Routes
    public_urls = [
        ('/', 'Home Page'),
        ('/about', 'About Us'),
        ('/how-it-works', 'How It Works'),
        ('/available-donations', 'Public Donations Catalog'),
        ('/contact', 'Contact Us'),
        ('/auth/login', 'Login Page'),
        ('/auth/register', 'Registration Page'),
        ('/auth/forgot-password', 'Forgot Password Page'),
    ]

    for url, label in public_urls:
        resp = client.get(url)
        assert resp.status_code == 200, f"Failed on {label} ({url}): status {resp.status_code}"
        print(f" [PASS] 200 OK - {label} ({url})")

    with app.app_context():
        # 2. Test Donor Authentication & Routes
        print("\nTesting Donor Session...")
        login_resp = client.post('/auth/login', data={
            'email': 'donor@foodshare.org',
            'password': 'Donor@123'
        }, follow_redirects=True)
        assert login_resp.status_code == 200, "Donor login failed"

        donor_urls = [
            ('/donor/dashboard', 'Donor Dashboard'),
            ('/donor/add-donation', 'Add Donation Page'),
            ('/donor/my-donations', 'My Donations Page'),
            ('/donor/requests', 'Incoming Requests Page'),
            ('/donor/history', 'Donation History Page'),
            ('/donor/profile', 'Donor Profile Page'),
        ]
        for url, label in donor_urls:
            resp = client.get(url)
            assert resp.status_code == 200, f"Failed on {label} ({url}): status {resp.status_code}"
            print(f" [PASS] 200 OK - {label} ({url})")

        client.get('/auth/logout')

        # 3. Test NGO Authentication & Routes
        print("\nTesting NGO Session...")
        login_resp = client.post('/auth/login', data={
            'email': 'ngo@foodshare.org',
            'password': 'Ngo@123'
        }, follow_redirects=True)
        assert login_resp.status_code == 200, "NGO login failed"

        ngo_urls = [
            ('/ngo/dashboard', 'NGO Dashboard'),
            ('/ngo/available-food', 'NGO Available Food Catalog'),
            ('/ngo/my-requests', 'My Requests Page'),
            ('/ngo/history', 'Collection History Page'),
            ('/ngo/profile', 'NGO Profile Page'),
        ]
        for url, label in ngo_urls:
            resp = client.get(url)
            assert resp.status_code == 200, f"Failed on {label} ({url}): status {resp.status_code}"
            print(f" [PASS] 200 OK - {label} ({url})")

        client.get('/auth/logout')

        # 4. Test Admin Authentication & Routes
        print("\nTesting Admin Session...")
        login_resp = client.post('/auth/login', data={
            'email': 'admin@foodshare.org',
            'password': 'Admin@123'
        }, follow_redirects=True)
        assert login_resp.status_code == 200, "Admin login failed"

        admin_urls = [
            ('/admin/dashboard', 'Admin Dashboard'),
            ('/admin/donors', 'Manage Donors Page'),
            ('/admin/ngos', 'Manage NGOs Page'),
            ('/admin/ngo-verification', 'NGO Verification Queue'),
            ('/admin/donations', 'Manage Donations Page'),
            ('/admin/requests', 'Manage Requests Page'),
            ('/admin/reports', 'Reports & Analytics Page'),
            ('/admin/feedback', 'Feedback & Ratings Page'),
            ('/admin/contact-messages', 'Contact Inquiries Inbox'),
        ]
        for url, label in admin_urls:
            resp = client.get(url)
            assert resp.status_code == 200, f"Failed on {label} ({url}): status {resp.status_code}"
            print(f" [PASS] 200 OK - {label} ({url})")

    print("\n" + "=" * 60)
    print(" ALL 28 ENDPOINTS TESTED AND VERIFIED SUCCESSFULLY (100% PASS)!")
    print("=" * 60)

if __name__ == '__main__':
    run_tests()
