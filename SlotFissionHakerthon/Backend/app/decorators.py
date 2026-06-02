from functools import wraps
from flask import request, jsonify
from app.utils import decode_jwt_token  # Assuming you have this function to decode the JWT
from app.models import Admin, Student

def admin_jwt_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get the Authorization header from the request
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({
                "success": False,
                "message": "Missing or invalid token"
            }), 401

        token = auth_header.split(" ")[1]

        # Validate the token and extract user info
        try:
            payload = decode_jwt_token(token)  # Assuming this function decodes and verifies the token
            admin_id = payload.get("admin_id")
            if not admin_id:
                raise ValueError("Invalid token")

            admin = Admin.query.get(admin_id)
            if not admin:
                raise ValueError("Admin not found")

            # Attach the admin to the request context
            request.admin = admin

        except Exception as e:
            print("Error token:", str(e))
            return jsonify({
                "success": False,
                "message": f"Invalid token: {str(e)}"
            }), 401

        return f(*args, **kwargs)
    
    return decorated_function


def student_jwt_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Get the Authorization header from the request
        auth_header = request.headers.get("Authorization", "")
        if not auth_header.startswith("Bearer "):
            return jsonify({
                "success": False,
                "message": "Missing or invalid token"
            }), 401

        token = auth_header.split(" ")[1]

        # Validate the token and extract student info
        try:
            payload = decode_jwt_token(token)  # This function decodes and verifies the token
            student_id = payload.get("student_id")
            if not student_id:
                raise ValueError("Invalid token")

            student = Student.query.get(student_id)
            if not student:
                raise ValueError("Student not found")

            # Attach the student to the request context
            request.student = student

        except Exception as e:
            print("Error token:", str(e))
            return jsonify({
                "success": False,
                "message": f"Invalid token: {str(e)}"
            }), 401

        return f(*args, **kwargs)

    return decorated_function
