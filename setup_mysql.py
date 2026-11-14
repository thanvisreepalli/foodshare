"""
FoodShare - MySQL Database Initializer Script
This script connects to your local or remote MySQL server, creates the 'foodshare' database,
and initializes all tables.
Usage:
    python setup_mysql.py
"""
import os
import sys
import getpass
from dotenv import load_dotenv

load_dotenv()

def main():
    print("=" * 60)
    print(" FoodShare - MySQL Database Setup")
    print("=" * 60)

    host = os.environ.get('DB_HOST') or 'localhost'
    port = int(os.environ.get('DB_PORT') or 3306)
    user = os.environ.get('DB_USER') or 'root'
    db_name = os.environ.get('DB_NAME') or 'foodshare'
    env_pwd = os.environ.get('DB_PASSWORD', '')

    if not env_pwd or env_pwd == 'YOUR_MYSQL_PASSWORD':
        print(f"Connecting to MySQL server at {host}:{port} as '{user}'...")
        pwd = getpass.getpass("Enter MySQL root password: ")
    else:
        pwd = env_pwd

    try:
        import pymysql
        conn = pymysql.connect(
            host=host,
            port=port,
            user=user,
            password=pwd,
            charset='utf8mb4'
        )
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
            print(f"[+] Database '{db_name}' ensured on MySQL server.")
        conn.commit()
        conn.close()

        # Update .env if password was entered manually
        if pwd != env_pwd:
            env_path = os.path.join(os.path.dirname(__file__), '.env')
            if os.path.exists(env_path):
                with open(env_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                content = content.replace('DB_PASSWORD=YOUR_MYSQL_PASSWORD', f'DB_PASSWORD={pwd}')
                with open(env_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print("[+] Updated .env with your MySQL credentials.")

        # Now run SQLAlchemy create_all and seed
        os.environ['DB_PASSWORD'] = pwd
        os.environ['DB_USER'] = user
        os.environ['DB_HOST'] = host
        os.environ['DB_PORT'] = str(port)
        os.environ['DB_NAME'] = db_name

        from app import create_app
        from extensions import db
        app = create_app()
        with app.app_context():
            db.create_all()
            print("[+] All tables created successfully!")
            
            # Run seeder
            from seed_data import seed_database
            seed_database()
            print("[+] Database seeded with realistic sample data!")

        print("\nSetup Complete! Run: python run.py to start FoodShare.")

    except Exception as e:
        print(f"\n[-] Error connecting to MySQL: {e}")
        sys.exit(1)

if __name__ == '__main__':
    main()
