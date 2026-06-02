# app/Admin/routes.py
from flask import Blueprint, request, jsonify
from werkzeug.security import check_password_hash
from app import db
from app.models import Admin, Course, CourseGroup, Department, Cluster, Student, Room
from app.decorators import admin_jwt_required  # Assuming you have a decorator to protect routes
from app.utils import create_jwt_token, decode_jwt_token  # Assuming you have a utility to create JWT tokens
from app.utils import generate_string, generate_otp

admin = Blueprint("admin", __name__)
# 

@admin.route("/login", methods=["POST"])
def login():
    data = request.get_json() or {}

    username = data.get("username")
    password = data.get("password")

    # Check if username and password are provided
    if not username or not password:
        return jsonify({
            "success": False,
            "message": "Username and password are required"
        }), 400

    # Check if admin exists in the database
    admin = Admin.query.filter_by(adminid=username).first()
    if not admin:
        return jsonify({
            "success": False,
            "message": "Invalid username or password"
        }), 401

    # Check if the password is correct
    if not check_password_hash(admin.password_hash, password):
        return jsonify({
            "success": False,
            "message": "Invalid username or password"
        }), 401

    # Generate JWT token for the admin user
    token = create_jwt_token(admin.id)

    return jsonify({
        "success": True,
        "message": f"Login successful for {username}",
        "token": token
    })


@admin.route("/protected", methods=["GET"])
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

    # Validate token and extract user info (you should implement token validation)
    try:
        payload = decode_jwt_token(token)  # Assuming decode_jwt_token decodes and verifies the token
        admin_id = payload.get("admin_id")
        if not admin_id:
            raise ValueError("Invalid token")

        admin = Admin.query.get(admin_id)
        if not admin:
            raise ValueError("Admin not found")

        return jsonify({
            "success": True,
            "message": f"Token valid, access granted for {admin.name}"
        })

    except Exception as e:
        print("Error token:", str(e))
        return jsonify({
            "success": False,
            "message": f"Invalid token: {str(e)}"
        }), 401

@admin.route("/get-departments", methods=["GET"])
@admin_jwt_required
def get_departments():
    # Query all departments from the database
    departments = Department.query.all()

    # Convert the departments into a list of dictionaries
    departments_list = [{"deptid": dept.deptid, "name": dept.name, "id": dept.id} for dept in departments]

    return jsonify({
        "success": True,
        "departments": departments_list
    }), 200


@admin.route("/add-department", methods=["POST"])
@admin_jwt_required
def add_department():
    # Get the data from the request
    data = request.get_json() or {}

    name = data.get("name")

    # Check if required fields are provided
    if not name:
        return jsonify({
            "success": False,
            "message": "Missing required fields"
        }), 400

    # Generate the deptid using the utility function
    deptid = generate_string()

    # Check if the department already exists
    existing_department = Department.query.filter_by(deptid=deptid).first()
    if existing_department:
        return jsonify({
            "success": False,
            "message": "Department with this deptid already exists"
        }), 400

    # Create a new department record
    new_department = Department(
        deptid=deptid,
        name=name
    )

    # Add the department to the database
    db.session.add(new_department)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Department '{name}' added successfully",
        "department_id": new_department.id
    }), 201


@admin.route("/add-cluster", methods=["POST"])
@admin_jwt_required
def add_cluster():
    # Get the data from the request
    data = request.get_json() or {}

    name = data.get("name")
    year = data.get("year")
    branch = data.get("branch")
    deptid = data.get("deptid")

    # Check if required fields are provided
    if not all([name, year, branch, deptid]):
        return jsonify({
            "success": False,
            "message": "Missing required fields"
        }), 400

    # Generate codenumber and code using utility functions
    codenumber = generate_otp(6)  # OTP as codenumber (6 digits)
    code = generate_string()  # UUID-based string as code

    # Check if the cluster already exists with the generated code
    existing_cluster = Cluster.query.filter_by(code=code).first()
    if existing_cluster:
        code = generate_string()  # UUID-based string as code
        existing_cluster = Cluster.query.filter_by(code=code).first()

    # Create a new cluster record
    new_cluster = Cluster(
        codenumber=codenumber,
        code=code,
        name=name,
        year=year,
        branch=branch,
        deptid=deptid
    )

    # Add the cluster to the database
    db.session.add(new_cluster)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Cluster '{name}' added successfully",
        "cluster_id": new_cluster.id,
        "cluster_code": new_cluster.code,
        "cluster_codenumber": new_cluster.codenumber
    }), 201

@admin.route("/get-clusters", methods=["GET"])
@admin_jwt_required
def get_clusters():
    # Query all clusters from the database
    clusters = Cluster.query.all()

    # Convert the clusters into a list of dictionaries
    clusters_list = [{
        "codenumber": cluster.codenumber,
        "code": cluster.code,
        "name": cluster.name,
        "year": cluster.year,
        "branch": cluster.branch,
        "deptid": cluster.deptid,
        "id": cluster.id
    } for cluster in clusters]

    return jsonify({
        "success": True,
        "clusters": clusters_list
    }), 200


@admin.route("/add-course-group", methods=["POST"])
@admin_jwt_required
def add_course_group():
    # Get the data from the request
    data = request.get_json() or {}

    coursegroupname = data.get("coursegroupname")

    # Check if required fields are provided
    if not coursegroupname:
        return jsonify({
            "success": False,
            "message": "Missing required fields"
        }), 400

    # Generate a random clusterid using OTP (6 digits)
    coursegroupid = clusterid = generate_otp(6)

    # Check if the course group already exists with the same clusterid and course group name
    existing_course_group = CourseGroup.query.filter_by(clusterid=clusterid, coursegroupname=coursegroupname).first()
    if existing_course_group:
        return jsonify({
            "success": False,
            "message": "Course group with this name already exists in the cluster"
        }), 400

    # Create a new course group record
    new_course_group = CourseGroup(
        clusterid=clusterid,
        coursegroupid=coursegroupid,
        coursegroupname=coursegroupname
    )

    # Add the course group to the database
    db.session.add(new_course_group)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Course group '{coursegroupname}' added successfully",
        "course_group_id": new_course_group.id
    }), 201


@admin.route("/get-course-groups", methods=["GET"])
@admin_jwt_required
def get_course_groups():
    # Query all course groups from the database
    course_groups = CourseGroup.query.all()

    # Convert the course groups into a list of dictionaries
    course_groups_list = [{
        "clusterid": group.clusterid,
        "coursegroupname": group.coursegroupname,
        "coursegroupid": group.coursegroupid,
        "id": group.id
    } for group in course_groups]

    return jsonify({
        "success": True,
        "course_groups": course_groups_list
    }), 200


@admin.route("/add-course", methods=["POST"])
@admin_jwt_required
def add_course():
    # Get the data from the request
    data = request.get_json() or {}

    coursecode = data.get("coursecode")
    coursename = data.get("coursename")
    components = data.get("components")
    credits = data.get("credits")
    deptid = data.get("deptid")
    semester = data.get("semester")
    year_offered = data.get("year_offered")

    # Check if required fields are provided
    if not all([coursecode, coursename, components, credits, deptid, semester, year_offered]):
        return jsonify({
            "success": False,
            "message": "Missing required fields"
        }), 400

    # Generate a random courseid using OTP (6 digits)
    courseid = generate_otp(6)

    # Check if the course already exists with the same courseid
    existing_course = Course.query.filter_by(courseid=courseid).first()
    if existing_course:
        return jsonify({
            "success": False,
            "message": "Course with this courseid already exists"
        }), 400

    # Create a new course record
    new_course = Course(
        courseid=courseid,
        coursecode=coursecode,
        coursename=coursename,
        components=components,
        credits=credits,
        deptid=deptid,
        semester=semester,
        year_offered=year_offered
    )

    # Add the course to the database
    db.session.add(new_course)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Course '{coursename}' added successfully",
        "course_id": new_course.id
    }), 201

@admin.route("/get-courses", methods=["GET"])
@admin_jwt_required
def get_courses():
    # Query all courses from the database
    courses = Course.query.all()

    # Convert the courses into a list of dictionaries
    courses_list = [{
        "courseid": course.courseid,
        "coursecode": course.coursecode,
        "coursename": course.coursename,
        "components": course.components,
        "credits": course.credits,
        "deptid": course.deptid,
        "semester": course.semester,
        "year_offered": course.year_offered,
        "id": course.id
    } for course in courses]

    return jsonify({
        "success": True,
        "courses": courses_list
    }), 200

@admin.route("/add-student", methods=["POST"])
@admin_jwt_required
def add_student():
    # Get the data from the request
    data = request.get_json() or {}

    studentid = data.get("studentid")
    name = data.get("name")
    branch = data.get("branch")
    year = data.get("year")
    entry_batch = data.get("entry_batch")
    password = studentid  # This is because, student will change it later as this is added by the admin

    # Check if required fields are provided
    if not all([studentid, name, branch, year, entry_batch, password]):
        return jsonify({
            "success": False,
            "message": "Missing required fields"
        }), 400

    # Check if the student already exists
    existing_student = Student.query.filter_by(studentid=studentid).first()
    if existing_student:
        return jsonify({
            "success": False,
            "message": "Student with this studentid already exists"
        }), 400

    # Create a new student record
    new_student = Student(
        studentid=studentid,
        name=name,
        branch=branch,
        year=year,
        entry_batch=entry_batch,
    )

    new_student.set_password(password)

    # Add the student to the database
    db.session.add(new_student)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Student '{name}' added successfully",
        "student_id": new_student.id
    }), 201

@admin.route("/get-students", methods=["GET"])
@admin_jwt_required
def get_students():
    # Query all students from the database
    students = Student.query.all()

    # Convert the students into a list of dictionaries
    students_list = [{
        "studentid": student.studentid,
        "name": student.name,
        "branch": student.branch,
        "year": student.year,
        "entry_batch": student.entry_batch,
        "id": student.id
    } for student in students]

    return jsonify({
        "success": True,
        "students": students_list
    }), 200


# ============================
# Add Room
# ============================
@admin.route("/add-room", methods=["POST"])
@admin_jwt_required
def add_room():
    data = request.get_json() or {}

    roomname = data.get("roomname")
    building = data.get("building")
    capacity = data.get("capacity")
    roomtype = data.get("roomtype")

    # Check required fields
    if not roomname:
        return jsonify({
            "success": False,
            "message": "Room name is required"
        }), 400

    # Generate unique roomid
    roomid = generate_string()

    # Check uniqueness
    existing_room = Room.query.filter_by(roomid=roomid).first()
    if existing_room:
        return jsonify({
            "success": False,
            "message": "Room with this roomid already exists"
        }), 400

    # Create Room object
    new_room = Room(
        roomid=roomid,
        roomname=roomname,
        building=building,
        capacity=capacity,
        roomtype=roomtype
    )

    db.session.add(new_room)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Room '{roomname}' added successfully",
        "room_id": new_room.id
    }), 201


# ============================
# Get All Rooms
# ============================
@admin.route("/get-rooms", methods=["GET"])
@admin_jwt_required
def get_rooms():
    rooms = Room.query.all()

    rooms_list = [{
        "id": room.id,
        "roomid": room.roomid,
        "roomname": room.roomname,
        "building": room.building,
        "capacity": room.capacity,
        "roomtype": room.roomtype
    } for room in rooms]

    return jsonify({
        "success": True,
        "rooms": rooms_list
    }), 200

@admin.route("/generate-timetable", methods=["POST"])
@admin_jwt_required
def admin_generate_timetable():
    from .generate_time_table import generate_timetable
    res = generate_timetable()
    status_code = 200 if res.get("success") else 500
    return jsonify(res), status_code

@admin.route("/view-timetable", methods=["GET"])
# @admin_jwt_required
def admin_view_timetable():
    from app.models import Allocation, Course, Room

    try:
        # fetch allocations with course + room info
        allocations = (
            db.session.query(Allocation, Course, Room)
            .join(Course, Allocation.courseid == Course.id)
            .join(Room, Allocation.roomid == Room.id)
            .filter(Allocation.visibility == True)
            .all()
        )

        timetable = []
        for alloc, course, room in allocations:
            timetable.append({
                "id": alloc.id,
                "sectionid": alloc.sectionid,
                "courseid": alloc.courseid,
                "coursename": course.coursename,
                "coursecode": course.coursecode,
                "roomid": alloc.roomid,
                "roomname": room.roomname,
                "dayid": alloc.dayid,
                "periodid": alloc.periodid,
                "semester": alloc.semester,
                "academic_year": alloc.academic_year
            })

        return jsonify({"success": True, "timetable": timetable}), 200

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500
