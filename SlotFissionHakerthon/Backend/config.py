import os

# admin-slotfission
SUPABASE_SQLALCHEMY_DATABASE_URI = 'postgresql://postgres.jsymvvcsmxcxhsepicfp:admin-slotfission@aws-1-ap-southeast-1.pooler.supabase.com:5432/postgres'


BASE_DIR = os.path.abspath(os.path.dirname(__file__))
INSTANCE_DIR = os.path.join(BASE_DIR, 'instance')
DB_PATH = os.path.join(INSTANCE_DIR, 'slotfission.db')

os.environ.setdefault('DATABASE_URL', SUPABASE_SQLALCHEMY_DATABASE_URI)

if not os.environ.get('FLASK_ENV'):
    os.environ['FLASK_ENV'] = 'development'

if not os.path.exists(INSTANCE_DIR):
    os.makedirs(INSTANCE_DIR)

class GeneralConfigurations:
    SECRET_KEY = "SLOTFISSION-SECRET-KEY"

class Config(GeneralConfigurations):
    SITE_URL = ""
    SECRET_KEY = os.environ.get('SECRET_KEY', GeneralConfigurations.SECRET_KEY)

    if os.environ.get('FLASK_ENV') == 'development':
        # Use SQLite for development
        print("Local Database Accessing...")
        SQLALCHEMY_DATABASE_URI = 'sqlite:///' + DB_PATH
    elif os.environ.get('FLASK_ENV') == 'DEVELOPERS-DEPLOYMENT':
        print("Using Supabase Database")
        # Use the RENDER_DB_URL for production or deployment
        SQLALCHEMY_DATABASE_URI = os.environ.get(
            'DATABASE_URL',
            SUPABASE_SQLALCHEMY_DATABASE_URI
        )
    else:
        print("Using Supabase Database")
        # Use the RENDER_DB_URL for production or deployment
        SQLALCHEMY_DATABASE_URI = os.environ.get(
            'DATABASE_URL',
            SUPABASE_SQLALCHEMY_DATABASE_URI
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False




