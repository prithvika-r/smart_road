import os
from datetime import timedelta

# Base directory
basedir = os.path.abspath(os.path.dirname(__file__))

# Database configuration
# If DATABASE_URL is provided (e.g., postgresql://user:pass@host:5432/dbname), use it; otherwise fallback to SQLite
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    # SQLAlchemy on Windows sometimes needs psycopg2 driver prefix for Postgres
    if DATABASE_URL.startswith('postgres://'):
        DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql+psycopg2://', 1)
    SQLALCHEMY_DATABASE_URI = DATABASE_URL
else:
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'smartroad.db')
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Secret key for session management
SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-change-in-production'

# File upload configuration
UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size

# Flask-Login settings
REMEMBER_COOKIE_DURATION = timedelta(days=30)
SESSION_PROTECTION = 'strong'

# Email configuration
MAIL_SERVER = os.environ.get('MAIL_SERVER', 'smtp.gmail.com')
MAIL_PORT = int(os.environ.get('MAIL_PORT', 587))
MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'true').lower() in ['true', 'on', '1']
MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@smartroadreporter.com')

# Twilio configuration (for WhatsApp/email notifications)
TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.environ.get('TWILIO_PHONE_NUMBER')

# Application settings
APP_NAME = 'Smart Road Reporter'
ITEMS_PER_PAGE = 10

# Map settings
MAPBOX_ACCESS_TOKEN = os.environ.get('MAPBOX_ACCESS_TOKEN', '')
DEFAULT_MAP_CENTER = [12.9716, 77.5946]  # Default to Bangalore
DEFAULT_MAP_ZOOM = 12

# Environment
FLASK_ENV = os.environ.get('FLASK_ENV', 'development')
DEBUG = FLASK_ENV == 'development'
TESTING = False

# Logging
LOG_LEVEL = os.environ.get('LOG_LEVEL', 'INFO')
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = os.path.join(basedir, 'smartroad.log')

# Security settings
SECURITY_PASSWORD_SALT = os.environ.get('SECURITY_PASSWORD_SALT', 'dev-salt-change-in-production')
SECURITY_PASSWORD_HASH = 'bcrypt'
SECURITY_CONFIRMABLE = False
SECURITY_RECOVERABLE = True
SECURITY_TRACKABLE = True
SECURITY_CHANGEABLE = True

# Caching
CACHE_TYPE = 'simple'  # Can be 'redis', 'memcached', etc. in production
CACHE_DEFAULT_TIMEOUT = 300  # 5 minutes

# Babel configuration
LANGUAGES = {
    'en': 'English',
    'kn': 'ಕನ್ನಡ'  # Kannada
}
BABEL_DEFAULT_LOCALE = 'en'

# Rate limiting
RATELIMIT_DEFAULT = "200 per day;50 per hour"
RATELIMIT_STORAGE_URL = 'memory://'  # Use Redis in production

# File storage
STORAGE_PROVIDER = 'local'  # Can be 's3', 'gcs' in production
STORAGE_BUCKET = 'smartroad-uploads'  # For cloud storage

# API settings
API_PREFIX = '/api/v1'
API_TITLE = 'Smart Road Reporter API'
API_VERSION = '1.0'
OPENAPI_VERSION = '3.0.3'
OPENAPI_URL_PREFIX = '/api/docs'
OPENAPI_SWAGGER_UI_PATH = '/swagger-ui'
OPENAPI_SWAGGER_UI_URL = 'https://cdn.jsdelivr.net/npm/swagger-ui-dist/'
