from datetime import datetime

from backend.database.database_model import LessonDB, ReservationDB, RoomDB, UserDB
from backend.database.models import Lesson, Reservation, Room, User


def to_naive_local(dt: datetime) -> datetime:
    if dt.tzinfo is not None:
        return dt.astimezone().replace(tzinfo=None)
    return dt


def user_to_domain(user_db: UserDB) -> User:
    return User(
        id=user_db.id,
        email=user_db.email,
        hashed_password=user_db.hashed_password,
        name=user_db.name,
        surname=user_db.surname,
        role=user_db.role,
    )


def room_to_domain(room_db: RoomDB) -> Room:
    return Room(
        id=room_db.id,
        name=room_db.name,
        capacity=room_db.capacity,
    )


def lesson_to_domain(lesson_db: LessonDB) -> Lesson:
    return Lesson(
        id=lesson_db.id,
        name=lesson_db.name,
        start_time=lesson_db.start_time,
        end_time=lesson_db.end_time,
        teacher_id=lesson_db.teacher_id,
        room_id=lesson_db.room_id,
    )


def reservation_to_domain(res_db: ReservationDB) -> Reservation:
    return Reservation(
        id=res_db.id,
        student_id=res_db.student_id,
        lesson_id=res_db.lesson_id,
        created_at=res_db.created_at,
    )
