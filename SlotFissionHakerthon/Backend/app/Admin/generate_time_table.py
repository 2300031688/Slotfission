from collections import defaultdict
import random
from app import db
from app.models import Course, Room, Allocation

def generate_timetable():
    """
    Improved timetable generator with fair distribution:
    - Spreads sessions across days
    - Balances room usage
    - Ensures all courses get scheduled if enough slots exist
    """

    courses = Course.query.all()
    rooms = Room.query.all()

    if not courses:
        return {"success": False, "message": "No courses found in DB."}
    if not rooms or len(rooms) < 3:
        return {"success": False, "message": "At least 3 rooms required."}

    PERIODS = [1, 2, 3, 5, 6, 7, 8]  # skip lunch = 4
    DAYS = list(range(1, 7))         # Mon–Sat (skip Sunday)
    total_slots = len(DAYS) * len(PERIODS)

    occupancy = defaultdict(set)  # (day,period) → set(room.id)
    room_ids = [r.id for r in rooms]
    room_cursor = 0  # round-robin through rooms

    # Clear old allocations for this semester (optional)
    db.session.query(Allocation).filter_by(semester=1, visibility=True).delete()
    db.session.commit()

    created = 0
    failed_courses = []

    def make_section_id(course_pk, sec_index):
        return course_pk * 10 + sec_index

    try:
        for course in courses:
            # sessions per week = credits (default 3)
            try:
                sessions_per_week = int(course.credits) if course.credits and int(course.credits) > 0 else 3
            except Exception:
                sessions_per_week = 3

            section_ids = [make_section_id(course.id, i) for i in (1, 2, 3)]
            sessions_scheduled = 0

            # Shuffle days to spread sessions more evenly across week
            day_order = DAYS[:]
            random.shuffle(day_order)

            attempts = 0
            while sessions_scheduled < sessions_per_week and attempts < total_slots * 2:
                attempts += 1
                # Pick a day with least allocations so far
                day = min(day_order, key=lambda d: sum(len(occupancy[(d, p)]) for p in PERIODS))

                # Pick a period with least occupancy in that day
                period = min(PERIODS, key=lambda p: len(occupancy[(day, p)]))

                # Find 3 free rooms
                free_rooms = [rid for rid in room_ids if rid not in occupancy[(day, period)]]
                if len(free_rooms) >= 3:
                    chosen_rooms = []
                    for _ in range(3):
                        chosen_rooms.append(free_rooms[room_cursor % len(free_rooms)])
                        room_cursor = (room_cursor + 1) % len(room_ids)

                    # Create allocations for 3 sections
                    for sec_i, sec_id in enumerate(section_ids):
                        alloc = Allocation(
                            sectionid=sec_id,
                            courseid=course.id,
                            subjectid=0,
                            componenttype="0",
                            facultyid=0,
                            roomid=chosen_rooms[sec_i],
                            dayid=day,
                            periodid=period,
                            semester=1,
                            academic_year=str(course.year_offered or ""),
                            visibility=True,
                        )
                        db.session.add(alloc)
                        created += 1

                    for rid in chosen_rooms:
                        occupancy[(day, period)].add(rid)

                    sessions_scheduled += 1
                else:
                    # retry with another random day/period
                    random.shuffle(day_order)

            if sessions_scheduled < sessions_per_week:
                failed_courses.append({
                    "course_id": course.id,
                    "coursecode": course.coursecode,
                    "coursename": course.coursename,
                    "scheduled": sessions_scheduled,
                    "required": sessions_per_week,
                })

        db.session.commit()

    except Exception as e:
        db.session.rollback()
        return {"success": False, "message": str(e)}

    return {
        "success": True,
        "message": "Efficient timetable generated",
        "allocations_created": created,
        "failed_courses": failed_courses,
    }
