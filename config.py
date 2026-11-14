import os
from dotenv import load_dotenv

load_dotenv()


def _test_and_prepare_mysql(user, password, host, port, db_name):
    """Test MySQL connection and create database if it does not exist."""
    if not password or password == 'YOUR_MYSQL_PASSWORD':
        return False
    try:
        import pymysql
        # Connect to MySQL server (without selecting db first)
        conn = pymysql.connect(
            host=host,
            port=int(port),
            user=user,
            password=password,
            connect_timeout=3,
        )
        with conn.cursor() as cursor:
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_name}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;")
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"[config.py] MySQL connection attempt note: {e}")
        return False


class Config:
    # Security
    SECRET_KEY = os.environ.get('SECRET_KEY', 'foodshare-super-secret-key-2026-secure-session-salt')
    WTF_CSRF_ENABLED = True

    # Database parameters from .env (supports DB_* and MYSQL_*)
    DB_USER = os.environ.get('DB_USER') or os.environ.get('MYSQL_USER') or 'root'
    DB_PASSWORD = os.environ.get('DB_PASSWORD') or os.environ.get('MYSQL_PASSWORD') or ''
    DB_HOST = os.environ.get('DB_HOST') or os.environ.get('MYSQL_HOST') or 'localhost'
    DB_PORT = os.environ.get('DB_PORT') or os.environ.get('MYSQL_PORT') or '3306'
    DB_NAME = os.environ.get('DB_NAME') or os.environ.get('MYSQL_DB') or 'foodshare'

    _mysql_uri = f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"

    # Auto-detect MySQL or fallback to SQLite
    if os.environ.get('USE_SQLITE_FORCE', '').lower() in ('1', 'true', 'yes') or not _test_and_prepare_mysql(DB_USER, DB_PASSWORD, DB_HOST, DB_PORT, DB_NAME):
        SQLALCHEMY_DATABASE_URI = 'sqlite:///foodshare.db'
        DATABASE_ENGINE = 'SQLite (Development Fallback)'
    else:
        SQLALCHEMY_DATABASE_URI = _mysql_uri
        DATABASE_ENGINE = f'MySQL ({DB_HOST}:{DB_PORT}/{DB_NAME})'

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_pre_ping': True,
        'pool_recycle': 300,
    }

    # Upload settings
    UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static', 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB

    # Mail (optional – populate in .env to enable)
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() == 'true'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    WTF_CSRF_ENABLED = False


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig,
}
