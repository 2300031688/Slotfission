from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash  # For password checking
from app import db
from app.models import Student
from app.utils import create_jwt_token  # Utility to create JWT token
from app.decorators import student_jwt_required  # Decorator for student authorization
from app.utils import create_jwt_token, decode_jwt_token  # Assuming you have a utility to create JWT tokens
from app.utils import generate_string, generate_otp

student = Blueprint("student", __name__)

@student.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    studentid = data.get("studentid")
    password = data.get("password")

    # Check if student ID and password are provided
    if not studentid or not password:
        return jsonify({
            "success": False,
            "message": "Student ID and password are required"
        }), 400

    # Check if the student exists in the database
    student = Student.query.filter_by(studentid=studentid).first()
    if not student:
        print("Not Student")
        return jsonify({
            "success": False,
            "message": "Invalid student ID or password"
        }), 401

    # Check if the password is correct
    if not check_password_hash(student.password, password):
        return jsonify({
            "success": False,
            "message": "Invalid student ID or password"
        }), 401

    # Generate JWT token for the student
    token = create_jwt_token(student.id)

    return jsonify({
        "success": True,
        "message": f"Login successful for {studentid}",
        "token": token
    })

@student.route("/protected", methods=["GET"])
def protected():
    # Get Authorization header from the request
    auth_header = request.headers.get("Authorization", "")
    
    if not auth_header.startswith("Bearer "):
        return jsonify({
            "success": False,
            "message": "Missing or invalid token"
        }), 401

    # Extract token from the header
    token = auth_header.split(" ")[1]

    # Validate token and extract student info (you should implement token validation)
    try:
        payload = decode_jwt_token(token)  # Assuming decode_jwt_token decodes and verifies the token
        student_id = payload.get("student_id")  # Assumed field name for student ID in token
        if not student_id:
            raise ValueError("Invalid token")

        student = Student.query.get(student_id)
        if not student:
            raise ValueError("Student not found")

        return jsonify({
            "success": True,
            "message": f"Token valid, access granted for {student.name}"
        })

    except Exception as e:
        print("Error token:", str(e))
        return jsonify({
            "success": False,
            "message": f"Invalid token: {str(e)}"
        }), 401

@student.route("/get-my-timetable", methods=["POST"])
def get_my_timetable():
    from app.models import (
        Allocation,
        Course,
        Room,
        Faculty,
        Day,
        Period,
        CourseSection,
    )
    from flask import jsonify
    from sqlalchemy.orm import joinedload

    allocations = (
        Allocation.query
        .filter_by(visibility=True)
        .order_by(Allocation.sectionid, Allocation.dayid, Allocation.periodid)
        .all()
    )

    timetable = []

    for alloc in allocations:
        course = Course.query.get(alloc.courseid)
        room = Room.query.get(alloc.roomid)
        faculty = Faculty.query.get(alloc.facultyid)
        day = Day.query.get(alloc.dayid)
        period = Period.query.get(alloc.periodid)
        section = CourseSection.query.get(alloc.sectionid)

        timetable.append({
            "section": alloc.sectionid, #section.coursegroupname if section else None,
            "course_code": course.coursecode if course else None,
            "course_name": course.coursename if course else None,
            "faculty": faculty.name if faculty else "Not Assigned",
            "room": room.roomname, # if room else None,
            "day": alloc.dayid,
            "period": alloc.periodid,
            "component_type": alloc.componenttype,
            "semester": alloc.semester,
            "academic_year": alloc.academic_year,
        })
        
    print(timetable)

    return jsonify({
        "timetable": timetable
    })