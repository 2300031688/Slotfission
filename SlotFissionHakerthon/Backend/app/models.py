from . import db
from . import utils  # import your utility functions
import json
from werkzeug.security import generate_password_hash, check_password_hash


# ======================
# 1. Student
# ======================
class Student(db.Model):
    __tablename__ = "students"

    id = db.Column(db.Integer, primary_key=True)
    studentid = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    branch = db.Column(db.String(50), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    entry_batch = db.Column(db.String(10), nullable=False)
    password = db.Column(db.String(100), nullable=False)

    clusterid = db.Column(db.Integer)  # Removed ForeignKey

    def set_password(self, password):
        """Hashes and sets the password."""
        self.password = generate_password_hash(password)

    def check_password(self, password):
        """Checks if the provided password matches the hashed password."""
        return check_password_hash(self.password, password)

# ======================
# 2. StudentSubject
# ======================
class StudentSubject(db.Model):
    __tablename__ = "student_subjects"

    id = db.Column(db.Integer, primary_key=True)
    studentid = db.Column(db.Integer)  # Removed ForeignKey
    subjectid = db.Column(db.Integer)  # Removed ForeignKey
    sectionid = db.Column(db.Integer)  # Removed ForeignKey

    enrolled_on = db.Column(db.DateTime, default=utils.get_current_time)


# ======================
# 3. Faculty
# ======================
class Faculty(db.Model):
    __tablename__ = "faculties"

    id = db.Column(db.Integer, primary_key=True)
    facultyid = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    designation = db.Column(db.String(120))
    email = db.Column(db.String(120), unique=True)

    deptid = db.Column(db.Integer)  # Removed ForeignKey
    max_weekly_load = db.Column(db.Integer)


# ======================
# 4. Department
# ======================
class Department(db.Model):
    __tablename__ = "departments"

    id = db.Column(db.Integer, primary_key=True)
    deptid = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)


# ======================
# 5. Cluster
# ======================
class Cluster(db.Model):
    __tablename__ = "clusters"

    id = db.Column(db.Integer, primary_key=True)
    codenumber = db.Column(db.Integer, unique=True)
    code = db.Column(db.String(20), unique=True, nullable=False)
    name = db.Column(db.String(120))
    year = db.Column(db.Integer, nullable=False)
    branch = db.Column(db.String(50), nullable=False)

    deptid = db.Column(db.Integer)  # Removed ForeignKey


# ======================
# 6. CourseGroup
# ======================
class CourseGroup(db.Model):
    __tablename__ = "course_groups"

    id = db.Column(db.Integer, primary_key=True)
    clusterid = db.Column(db.Integer)  # Removed ForeignKey
    coursegroupid = db.Column(db.Integer)  # Removed ForeignKey
    coursegroupname = db.Column(db.String(120))


# ======================
# 7. Course
# ======================
class Course(db.Model):
    __tablename__ = "courses"

    id = db.Column(db.Integer, primary_key=True)
    courseid = db.Column(db.String(50), unique=True, nullable=False)
    coursecode = db.Column(db.String(50), nullable=False)
    coursename = db.Column(db.String(120), nullable=False)
    components = db.Column(db.String(20))  # L/T/P/S
    credits = db.Column(db.Integer)

    deptid = db.Column(db.Integer)  # Removed ForeignKey
    semester = db.Column(db.Integer)
    year_offered = db.Column(db.Integer)


# ======================
# 8. CourseSection
# ======================
class CourseSection(db.Model):
    __tablename__ = "course_sections"

    id = db.Column(db.Integer, primary_key=True)
    clusterid = db.Column(db.Integer)  # Removed ForeignKey
    groupid = db.Column(db.Integer)  # Removed ForeignKey
    courseid = db.Column(db.Integer)  # Removed ForeignKey
    sectionno = db.Column(db.String(10), nullable=False)
    capacity = db.Column(db.Integer)

    roomid = db.Column(db.Integer)  # Removed ForeignKey


# ======================
# 9. SubjectAllocation
# ======================
class SubjectAllocation(db.Model):
    __tablename__ = "subject_allocations"

    id = db.Column(db.Integer, primary_key=True)
    subjectid = db.Column(db.Integer)  # Removed ForeignKey
    subjectname = db.Column(db.String(120))
    sectionid = db.Column(db.Integer)  # Removed ForeignKey
    componenttype = db.Column(db.String(5))
    facultyid = db.Column(db.Integer)  # Removed ForeignKey
    visibility = db.Column(db.Boolean, default=True)


# ======================
# 10. Room
# ======================
class Room(db.Model):
    __tablename__ = "rooms"

    id = db.Column(db.Integer, primary_key=True)
    roomid = db.Column(db.String(50), unique=True, nullable=False)
    roomname = db.Column(db.String(120), nullable=False)
    building = db.Column(db.String(120))
    capacity = db.Column(db.Integer)
    roomtype = db.Column(db.String(50))


# ======================
# 11. RoomSpecification
# ======================
class RoomSpecification(db.Model):
    __tablename__ = "room_specifications"

    id = db.Column(db.Integer, primary_key=True)
    roomtype = db.Column(db.String(50), nullable=False)
    requirements_raw = db.Column("requirements", db.Text)  # store JSON as text
    display = db.Column(db.String(250))

    @property
    def requirements(self):
        return json.loads(self.requirements_raw or "{}")

    @requirements.setter
    def requirements(self, value):
        self.requirements_raw = json.dumps(value)


# ======================
# 12. Day
# ======================
class Day(db.Model):
    __tablename__ = "days"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), unique=True, nullable=False)


# ======================
# 13. Period
# ======================
class Period(db.Model):
    __tablename__ = "periods"

    id = db.Column(db.Integer, primary_key=True)
    period_index = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(50))


# ======================
# 14. Allocation
# ======================
class Allocation(db.Model):
    __tablename__ = "allocations"

    id = db.Column(db.Integer, primary_key=True)
    sectionid = db.Column(db.Integer)  # Removed ForeignKey
    courseid = db.Column(db.Integer)  # Removed ForeignKey
    subjectid = db.Column(db.Integer)  # Removed ForeignKey
    componenttype = db.Column(db.String(5))
    facultyid = db.Column(db.Integer)  # Removed ForeignKey
    roomid = db.Column(db.Integer)  # Removed ForeignKey
    dayid = db.Column(db.Integer)  # Removed ForeignKey
    periodid = db.Column(db.Integer)  # Removed ForeignKey
    semester = db.Column(db.Integer)
    academic_year = db.Column(db.String(20))
    visibility = db.Column(db.Boolean, default=True)


# ======================
# 15. Admin
# ======================
class Admin(db.Model):
    __tablename__ = "admins"

    id = db.Column(db.Integer, primary_key=True)
    adminid = db.Column(db.String(50), unique=True, nullable=False)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(50), nullable=False)

    created_on = db.Column(db.DateTime, default=utils.get_current_time)
    last_login = db.Column(db.DateTime)

    # password helpers
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


# --- EOF --- #

# --- EOF --- #

# --- EOF --- #

# --- EOF --- #








"""
Perfect — you’re asking for a **full documentation-style explanation** of each table and column in your schema ✅.
I’ll go table by table, describe what the table represents, and the purpose of each column.

---

# 📑 SlotFission Database Schema Documentation

---

### **1. Student**

Represents every student in the system, linked to clusters and their entry batch.

* **id** → Primary key (internal identifier).
* **studentid** → Unique roll number or ERP ID used for login/official purposes.
* **name** → Full name of the student.
* **branch** → Branch/program of study (e.g., CSE, ECE).
* **year** → Current academic year of the student (1, 2, 3, 4).
* **entry\_batch** → Batch identifier (e.g., Y23 = batch admitted in 2023).
* **clusterid** → FK → Cluster.id, which maps the student to their cluster.

---

### **2. StudentSubject**

Tracks which student has enrolled in which subject and section.

* **id** → Primary key.
* **studentid** → FK → Student.id.
* **subjectid** → FK → Course.id (the course they enrolled in).
* **sectionid** → FK → CourseSection.id (specific section they belong to).
* **enrolled\_on** → Timestamp of enrollment, useful for tracking registration history.

---

### **3. Faculty**

Represents teaching staff and their departmental affiliations.

* **id** → Primary key.
* **facultyid** → Unique faculty/staff code.
* **name** → Full name of the faculty member.
* **deptid** → FK → Department.id (department they belong to).
* **designation** → Position (Professor, Assistant Professor, etc.).
* **email** → Contact email.
* **max\_weekly\_load** → Maximum number of sessions/week they can handle (to prevent overload).

---

### **4. Department**

Academic departments offering courses.

* **id** → Primary key.
* **deptid** → Unique department code (e.g., CSE, MATH).
* **name** → Full name of the department.

---

### **5. Cluster**

Represents a logical grouping of students (e.g., year × branch × section).

* **id** → Primary key.
* **codenumber** → Internal numeric code for the cluster.
* **code** → Short code/identifier (e.g., CSE2A).
* **name** → Descriptive name (e.g., CSE 2nd Year Cluster A).
* **year** → Academic year for the cluster (1, 2, 3, 4).
* **branch** → Branch/program of the cluster (e.g., CSE).
* **deptid** → FK → Department.id (department managing this cluster).

---

### **6. CourseGroup**

Groups courses under clusters for NEP rules (e.g., only 1 course per group).

* **id** → Primary key.
* **clusterid** → FK → Cluster.id (group belongs to a specific cluster).
* **courseid** → FK → Course.id.
* **coursename** → Name of the course (redundant but stored for quick reference).

---

### **7. Course**

Defines courses offered in the institution.

* **id** → Primary key.
* **courseid** → Unique identifier for the course.
* **coursecode** → Official course code (e.g., MTH101).
* **coursename** → Name of the course (e.g., Calculus).
* **components** → Components included (Lecture, Tutorial, Practical, Seminar → L/T/P/S).
* **credits** → Credit value of the course.
* **deptid** → FK → Department.id (offering department).
* **semester** → Semester in which the course is offered (1–8).
* **year\_offered** → Year of the course in curriculum (1–4).

---

### **8. CourseSection**

Represents course instances split into sections for clusters.

* **id** → Primary key.
* **clusterid** → FK → Cluster.id (cluster receiving this section).
* **groupid** → FK → CourseGroup.id.
* **courseid** → FK → Course.id.
* **sectionno** → Section number (A, B, C, or numeric).
* **capacity** → Maximum number of students allowed in the section.
* **roomid** → FK → Room.id (room assigned for the section if fixed).

---

### **9. SubjectAllocation**

Links subjects (courses) with faculty assignments and components.

* **id** → Primary key.
* **subjectid** → FK → Course.id.
* **subjectname** → Redundant for display (fast lookup).
* **sectionid** → FK → CourseSection.id.
* **componenttype** → Type of component (L/T/P/S).
* **facultyid** → FK → Faculty.id (faculty teaching this subject).
* **visibility** → On/off flag to show/hide allocations (useful for draft timetables).

---

### **10. Room**

Represents physical classrooms/labs.

* **id** → Primary key.
* **roomid** → Unique identifier for the room.
* **roomname** → Descriptive name (e.g., Lab-101).
* **building** → Building name/number.
* **capacity** → Seating capacity.
* **roomtype** → Type of room (Lecture Hall, Lab, Seminar Hall).

---

### **11. RoomSpecification**

Defines requirements and features for room types.

* **id** → Primary key.
* **roomtype** → Type of room (Lecture, Lab, etc.).
* **requirements** → JSON field with requirements (e.g., `{ "computers": true, "projector": true }`).
* **display** → Display-friendly text of requirements.

---

### **12. Day**

Represents days in the timetable.

* **id** → Primary key.
* **name** → Day name (enum: Monday–Sunday).

---

### **13. Period**

Represents time slots in the timetable.

* **id** → Primary key.
* **period\_index** → Index of the period in the day (1, 2, 3, …).
* **description** → Human-readable time range (e.g., “9:00–10:00 AM”).

---

### **14. Allocation**

The actual timetable — links course sections, faculty, rooms, and time slots.

* **id** → Primary key.
* **sectionid** → FK → CourseSection.id.
* **courseid** → FK → Course.id.
* **subjectid** → FK → Course.id (or SubjectAllocation).
* **componenttype** → L/T/P/S.
* **facultyid** → FK → Faculty.id.
* **roomid** → FK → Room.id.
* **dayid** → FK → Day.id.
* **periodid** → FK → Period.id.
* **semester** → Semester of the allocation (so historical data can be stored).
* **academic\_year** → Academic year of the timetable.
* **visibility** → On/off flag to mark if this entry is currently active.

---

✅ With this, you now have **documentation-level clarity**:

* **Purpose of each table**
* **Role of each column**
* **How everything connects**

Would you like me to also **draw an ER diagram (Entity Relationship)** for this schema so you can include it in your documentation?

"""