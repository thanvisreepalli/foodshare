# FoodShare – Share Food, Spread Happiness

> A full-stack, responsive web application connecting food donors (restaurants, hotels, event caterers, and individuals) with verified NGOs and shelters to rescue surplus food and feed communities in need.

---

## 🌟 Key Features & User Roles

### 1. 🍽️ Donor Portal
- **Role Registration & Profiles:** Register as Restaurant, Hotel, Caterer, Event Organizer, or Individual.
- **Add Food Donations:** List surplus meals with photo upload, quantity, category (Cooked, Raw Produce, Packaged, Beverages), preparation timestamp, storage conditions (Hot, Refrigerated, Room Temp), pickup deadlines, and address.
- **Listing Management:** View live food statuses (`available`, `requested`, `approved`, `collected`, `cancelled`).
- **Incoming NGO Requests:** Review request details (vehicle type, distribution plan, quantity needed) and Approve/Reject with reasons.
- **Handover Confirmation:** One-click handover confirmation with automated recipient notification.
- **Donation History:** Fulfilled donation log with recipient NGO details.

### 2. 🏢 NGO / Receiver Portal
- **Organization Profile:** Registration number, government DARPAN ID, mission statement, and operational capacity.
- **Verification Uploads:** Upload legal 80G / 12A / registration certificates (`.pdf`, `.png`, `.jpg`).
- **Live Food Catalog:** Real-time search by food name, category filter (Cooked, Raw, Packaged, Dairy), and city filter.
- **Food Requesting:** Specify requested quantity, pickup vehicle type, and scheduled pickup ETA.
- **Status Tracking:** Live tracking through `pending` -> `approved` -> `collected`.
- **Collection Confirmation & 5-Star Reviews:** Post-handover star rating (1–5 stars) and comments on packaging and hygiene.

### 3. 🛡️ Admin Control Panel
- **Statistics Dashboard:** Total donors, verified NGOs, active listings, meals distributed, and pending verifications.
- **NGO Verification Queue:** Inspect uploaded registration documents, verify legal authenticity, and Approve/Reject with feedback.
- **Manage Donors & NGOs:** Search, view listings, and toggle account activation status.
- **Master Operations:** Audit all food listings and requests across the platform.
- **Analytics & Reports:** Food category breakdown, monthly trajectories, top donors, and most active NGOs with printable reports.
- **Inquiries Inbox:** Review and reply to public contact messages.

---

## 💻 Technology Stack

- **Backend:** Python 3.14 / Flask 3.1
- **Database ORM:** SQLAlchemy ORM / Flask-SQLAlchemy (with PyMySQL driver)
- **Database Engine:** MySQL 8.0 (with automatic development SQLite fallback)
- **Authentication:** Flask-Login with Werkzeug PBKDF2 password hashing
- **Security & Forms:** Flask-WTF with CSRF Protection
- **Frontend:** HTML5, CSS3, Bootstrap 5.3, Bootstrap Icons, Responsive Flexbox/Grid
- **Interactivity:** Vanilla JavaScript (client-side card filtering, star rating widget, file preview, counter animations)

---

## 🚀 Quick Start Guide

### 1. Prerequisites
Ensure Python is installed on your machine.

### 2. Installation
Install project dependencies:
```bash
pip install -r requirements.txt
```

### 3. Database Configuration
FoodShare comes pre-configured with intelligent dual-mode database support in `.env`:
- **Real MySQL Database (Production / Standard):**
  Configure your MySQL credentials in `.env`:
  ```ini
  DB_HOST=localhost
  DB_PORT=3306
  DB_USER=root
  DB_PASSWORD=YOUR_MYSQL_PASSWORD
  DB_NAME=foodshare
  ```
  Run the MySQL setup script:
  ```bash
  python setup_mysql.py
  ```
  *(Or import `schema.sql` directly into MySQL Workbench)*

- **Zero-Setup SQLite Fallback (Instant Evaluation):**
  If `DB_PASSWORD` remains as `YOUR_MYSQL_PASSWORD` or MySQL is unavailable, FoodShare automatically boots using SQLite (`instance/foodshare.db`), allowing you to test every feature instantly without any configuration.

### 4. Run the Application
```bash
python run.py
```
Open your browser and navigate to:
👉 **`http://localhost:5000`**

---

## 🔑 Pre-Seeded Demo Accounts

You can log in instantly using the demo buttons on the login page or enter:

| Role | Email | Password | Details |
|---|---|---|---|
| **Admin** | `admin@foodshare.org` | `Admin@123` | Full access to verification queue and analytics |
| **Donor** | `donor@foodshare.org` | `Donor@123` | Green Leaf Bistro & Cafe (Bangalore) |
| **Donor** | `hotel@foodshare.org` | `Donor@123` | The Royal Orchid Hotel (Mumbai) |
| **NGO** | `ngo@foodshare.org` | `Ngo@123` | Hope Life Welfare Trust (Verified NGO) |
| **NGO** | `feed@foodshare.org` | `Ngo@123` | FeedTheNeed Community Aid (Verified NGO) |
| **NGO** | `care@foodshare.org` | `Ngo@123` | Care For All Society (Pending Verification) |

---

## 🧪 Testing

Run the automated test suites:
```bash
# 1. Test all 28 public and role-protected HTTP endpoints:
python test_app.py

# 2. Test the full donor -> NGO -> handover -> review lifecycle:
python test_actions.py
```
Both test suites run with **100% pass rate**.

---

## 📁 Project Structure

```
foodshare/
├── app.py                      # Flask application factory
├── config.py                   # Environment-driven database configuration
├── extensions.py               # Flask extensions (db, login_manager, csrf)
├── models.py                   # SQLAlchemy data models
├── run.py                      # Application runner
├── seed_data.py                # Database seeder with realistic test data
├── setup_mysql.py              # Automated MySQL database initializer
├── schema.sql                  # Raw MySQL schema for direct import
├── requirements.txt            # Python dependencies
├── .env                        # Active environment configuration
├── .env.example                # Configuration template
├── test_app.py                 # Route test suite (28 endpoints)
├── test_actions.py             # Lifecycle end-to-end test suite
├── blueprints/
│   ├── auth.py                 # Login, Registration, Logout
│   ├── public.py               # Home, About, How It Works, Donations, Contact
│   ├── donor.py                # Donor dashboard, listings, requests, handover
│   ├── ngo.py                  # NGO catalog, requests, history, feedback
│   └── admin.py                # Admin management, verifications, reports
├── static/
│   ├── css/style.css           # Custom theme, gradients, responsive cards
│   ├── js/main.js              # Interactivity, live search, star rating, preview
│   └── uploads/                # Donations, profile pics, verification docs
└── templates/
    ├── base.html               # Main base template
    ├── public/                 # Public landing, about, contact, catalog
    ├── auth/                   # Login, register with role tabs, forgot password
    ├── donor/                  # Donor dashboard, forms, requests, history
    ├── ngo/                    # NGO dashboard, catalog, food detail, feedback
    ├── admin/                  # Admin dashboard, verifications, reports
    └── errors/                 # 403, 404, 500 error pages
```
