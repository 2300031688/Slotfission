from flask import current_app as app
from datetime import datetime, timedelta
import pytz
import uuid
import random
import jwt
from app import db
from werkzeug.security import generate_password_hash

# Utility Functions

def get_current_time():
    india_timezone = pytz.timezone("Asia/Kolkata")
    dt = datetime.now(india_timezone)
    return dt.replace(tzinfo=None)  # Removes timezone info to return naive datetime

def get_add_delta_to_current_time(days=3):
    return get_current_time() + timedelta(days=days)

def get_add_delta_to_current_time_for_session(minutes=3):
    return get_current_time() + timedelta(minutes=minutes)

def compare_with_current_time(dt_to_compare):
    current_time = get_current_time()

    if current_time.tzinfo is None or current_time.tzinfo.utcoffset(current_time) is None:
        india_timezone = pytz.timezone("Asia/Kolkata")
        current_time = india_timezone.localize(current_time)
    else:
        current_time = current_time.astimezone(pytz.timezone("Asia/Kolkata"))

    if dt_to_compare.tzinfo is None or dt_to_compare.tzinfo.utcoffset(dt_to_compare) is None:
        india_timezone = pytz.timezone("Asia/Kolkata")
        dt_to_compare = india_timezone.localize(dt_to_compare)
    else:
        dt_to_compare = dt_to_compare.astimezone(pytz.timezone("Asia/Kolkata"))

    if dt_to_compare < current_time:
        return "Past"
    elif dt_to_compare > current_time:
        return "Future"
    else:
        return "Present"

def is_over_due(dt_to_compare):
    res = compare_with_current_time(dt_to_compare)
    return res != "Future"

def still_has_time(dt_to_compare):
    return not is_over_due(dt_to_compare)

def generate_string():
    return str(uuid.uuid4())[:8]

def generate_otp(length=6):
    return ''.join(str(random.randint(0, 9)) for _ in range(length))

# JWT Functions

def create_jwt_token(admin_id):
    # Set the expiration time using get_add_delta_to_current_time_for_session
    expiration_time = get_add_delta_to_current_time_for_session(minutes=30)  # 30 minutes expiration

    payload = {
        "admin_id": admin_id,
        "exp": expiration_time
    }

    # Encode the token using HS256 algorithm and app's secret key
    token = jwt.encode(payload, app.config["SECRET_KEY"], algorithm="HS256")
    return token


def decode_jwt_token(token):
    try:
        # Decode the token and verify with app's secret key
        payload = jwt.decode(token, app.config["SECRET_KEY"], algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        raise ValueError("Token has expired")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid token")


# Database Initialization (Admin Setup)

def initialDatabaseContent():
    from app.models import Admin  # Import inside the function to avoid circular import
    try:
        # Check if the admin already exists in the database
        admin = Admin.query.filter_by(adminid="admin").first()
        if not admin:
            print("Adding default admin...")
            # Create a new default admin user
            new_admin = Admin(
                adminid="admin",
                name="System Admin",
                email="sunkush.koppolu@gmail.com",
                role="superadmin"
            )
            new_admin.set_password("admin-slotfission")  # Hash the password

            # Add to the database
            db.session.add(new_admin)
            db.session.commit()
            return {"success": True, "message": "Default admin created."}
        else:
            return {"success": True, "message": "Admin already exists."}
    except Exception as e:
        print("Error during initial database content setup:", str(e))
        db.session.rollback()
        return {"success": False, "message": str(e)}
