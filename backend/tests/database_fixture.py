from collections.abc import Generator
from datetime import datetime, timedelta

import pytest
from database_setup import TestSessionLocal

from backend.database.database_model import LessonDB, ReservationDB, RoomDB, UserDB
from backend.database.models import Role


@pytest.fixture
def standard_student() -> Generator[UserDB,None,None]:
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


@pytest.fixture()
def standard_student2() -> Generator[UserDB,None,None]:
    db = TestSessionLocal()

    standard_student2 = UserDB(
        email="test2.student@edu.unife.it",
        hashed_password="secret",
        name="Test",
        surname="Student",
        role=Role.STUDENT,
    )
    db.add(standard_student2)
    db.commit()
    db.refresh(standard_student2)
    try:
        yield standard_student2
    finally:
        db.delete(standard_student2)
        db.commit()
        db.close()


@pytest.fixture
def standard_teacher() -> Generator[UserDB,None,None]:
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
def standard_teacher2() -> Generator[UserDB,None,None]:
    db = TestSessionLocal()

    standard_teacher2 = UserDB(
        email="test.teacher2@edu.unife.it",
        hashed_password="secret",
        name="Test",
        surname="Teacher2",
        role=Role.TEACHER,
    )
    db.add(standard_teacher2)
    db.commit()
    db.refresh(standard_teacher2)
    try:
        yield standard_teacher2
    finally:
        db.delete(standard_teacher2)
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


@pytest.fixture()
def no_capacity_room():
    db = TestSessionLocal()

    no_capacity_room = RoomDB(
        name="Testroom2",
        capacity=1
    )

    db.add(no_capacity_room)
    db.commit()
    db.refresh(no_capacity_room)
    try:
        yield no_capacity_room
    finally:
        db.delete(no_capacity_room)
        db.commit()
        db.close()


@pytest.fixture
def standard_room_2():
    db = TestSessionLocal()

    room = RoomDB(
        name="Testroom2",
        capacity=30,
    )
    db.add(room)
    db.commit()
    db.refresh(room)
    try:
        yield room
    finally:
        db.delete(room)
        db.commit()
        db.close()


@pytest.fixture
def standard_lesson(standard_teacher, standard_room) -> Generator[LessonDB,None,None]:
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
    lesson_id = lesson.id
    try:
        yield lesson
    finally:
        db.expunge_all()
        db.rollback()
        db.expunge_all()
        existing = db.get(LessonDB, lesson_id)
        if existing is not None:
            db.delete(existing)
            db.commit()
        db.close()

@pytest.fixture
def standard_lesson2(standard_teacher2, no_capacity_room) -> Generator[LessonDB,None,None]:
    db = TestSessionLocal()

    start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    end_time = start_time + timedelta(hours=2)

    lesson = LessonDB(
        name="TestLesson",
        start_time=start_time,
        end_time=end_time,
        teacher_id=standard_teacher2.id,
        room_id=no_capacity_room.id,
    )
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    lesson_id = lesson.id
    try:
        yield lesson
    finally:
        db.expunge_all()
        db.rollback()
        db.expunge_all()
        existing = db.get(LessonDB, lesson_id)
        if existing is not None:
            db.delete(existing)
            db.commit()
        db.close()

@pytest.fixture
def expired_lesson(standard_teacher, standard_room) -> Generator[LessonDB,None,None]:
    db = TestSessionLocal()

    expired_start_time = (datetime.now() - timedelta(days=1)).replace(microsecond=0)
    expired_end_time = expired_start_time + timedelta(hours=2)

    lesson = LessonDB(
        name="TestLesson",
        start_time=expired_start_time,
        end_time=expired_end_time,
        teacher_id=standard_teacher.id,
        room_id=standard_room.id,
    )
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    lesson_id = lesson.id
    try:
        yield lesson
    finally:
        db.expunge_all()
        db.rollback()
        db.expunge_all()
        existing = db.get(LessonDB, lesson_id)
        if existing is not None:
            db.delete(existing)
            db.commit()
        db.close()


@pytest.fixture
def standard_reservation(standard_student, standard_lesson) -> Generator[ReservationDB,None,None]:
    db = TestSessionLocal()
    reservation = ReservationDB(
        student_id=standard_student.id,
        lesson_id=standard_lesson.id,
    )
    db.add(reservation)
    db.commit()
    db.refresh(reservation)
    reservation_id = reservation.id
    try:
        yield reservation
    finally:
        db.expunge_all()
        db.rollback()
        db.expunge_all()
        existing = db.get(ReservationDB, reservation_id)
        if existing is not None:
            db.delete(existing)
            db.commit()
        db.close()
