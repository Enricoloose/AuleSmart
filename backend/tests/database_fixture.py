import pytest
from backend.database_model import UserDB, RoomDB, ReservationDB, LessonDB
from backend.models import Role
from datetime import datetime, timedelta
from database_setup import TestSessionLocal


@pytest.fixture
def standard_student():
    db = TestSessionLocal()

    standard_user = UserDB(
        email="test.student@edu.unife.it",
        hashed_password="secret",
        name="Test",
        surname="Student",
        role=Role.STUDENT,
    )
    db.add(standard_user)
    db.commit()
    db.refresh(standard_user)
    try:
        yield standard_user
    finally:
        db.delete(standard_user)
        db.commit()
        db.close()

@pytest.fixture
def standard_teacher():
    db = TestSessionLocal()

    standard_teacher = UserDB(
        email="test.teacher@edu.unife.it",
        hashed_password="secret",
        name="Test",
        surname="Teacher",
        role=Role.TEACHER,
    )
    db.add(standard_teacher)
    db.commit()
    db.refresh(standard_teacher)
    try:
        yield standard_teacher
    finally:
        db.delete(standard_teacher)
        db.commit()
        db.close()


@pytest.fixture
def standard_room():
    db = TestSessionLocal()

    standard_room = RoomDB(
        name="Testroom",
        capacity=50
    )

    db.add(standard_room)
    db.commit()
    db.refresh(standard_room)
    try:
        yield standard_room
    finally:
        db.delete(standard_room)
        db.commit()
        db.close()

@pytest.fixture
def standard_lesson(standard_teacher, standard_room):
    
    db = TestSessionLocal()

    start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    end_time = start_time + timedelta(hours=2)

    lesson = LessonDB(
        name="TestLesson",
        start_time=start_time,
        end_time=end_time,
        teacher_id=standard_teacher.id,
        room_id=standard_room.id,
    )
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    try:
        yield lesson
    finally:
        existing = db.get(LessonDB, lesson.id)
        if existing is not None:
            db.delete(existing)
            db.commit()
        db.close()

@pytest.fixture
def standard_reservation(standard_student, standard_lesson):
    db = TestSessionLocal()
    reservation = ReservationDB(
        student_id=standard_student.id,
        lesson_id=standard_lesson.id,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    try:
        yield reservation
    finally:
        existing = db.get(ReservationDB, reservation.id)
        if existing is not None:
            db.delete(existing)
            db.commit()
        db.close()
