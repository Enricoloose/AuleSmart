from datetime import datetime
from typing import Literal

from fastapi import Depends, FastAPI, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field, field_serializer
from sqlalchemy import or_, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from backend.database import get_database
from backend.database_model import LessonDB, ReservationDB, RoomDB, UserDB
from backend.exceptions.booking_exceptions import (
    DeleteReservationError,
    DoubleBookingError,
    ExpiredLessonError,
    OverbookingError,
    ReservationNotFoundError,
    UnauthorizedRoleError,
)
from backend.exceptions.lesson_exceptions import (
    LessonNotFoundError,
    MaxDurationLessonError,
    MinDurationLessonError,
    OverLappingRoomLesson,
    OverLappingTimeLesson,
    TimeDeleteError,
    UnauthorizedDeleteError,
)
from backend.lesson import LessonArchive, LessonService
from backend.models import Lesson, Reservation, Role, Room, User
from backend.reservation import BookingService

app = FastAPI(title="AuleSmart API")


#schemi per fastapi


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    name: str
    surname: str
    role: Role

    @field_serializer("role")
    def serialize_role(self, role: Role) -> str:
        return role.name


class RoomCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    capacity: int = Field(..., gt=0)


class RoomResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    capacity: int


class LessonCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    start_time: datetime
    end_time: datetime
    teacher_id: int
    room_id: int


class LessonResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    start_time: datetime
    end_time: datetime
    teacher_id: int
    room_id: int


class ReservationCreate(BaseModel):
    student_id: int
    lesson_id: int


class ReservationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    student_id: int
    lesson_id: int
    created_at: datetime


def _to_naive_local(dt: datetime) -> datetime:
    if dt.tzinfo is not None:
        return dt.astimezone().replace(tzinfo=None)
    return dt


def _user_to_domain(user_db: UserDB) -> User:
    return User(
        id=user_db.id,
        email=user_db.email,
        hashed_password=user_db.hashed_password,
        name=user_db.name,
        surname=user_db.surname,
        role=user_db.role,
    )


def _room_to_domain(room_db: RoomDB) -> Room:
    return Room(
        id=room_db.id,
        name=room_db.name,
        capacity=room_db.capacity,
    )


def _lesson_to_domain(lesson_db: LessonDB) -> Lesson:
    return Lesson(
        id=lesson_db.id,
        name=lesson_db.name,
        start_time=lesson_db.start_time,
        end_time=lesson_db.end_time,
        teacher_id=lesson_db.teacher_id,
        room_id=lesson_db.room_id,
    )


def _reservation_to_domain(res_db: ReservationDB) -> Reservation:
    return Reservation(
        id=res_db.id,
        student_id=res_db.student_id,
        lesson_id=res_db.lesson_id,
        created_at=res_db.created_at,
    )

@app.get("/health", tags=["Health"])
def health_check(db: Session = Depends(get_database)):
    try:
        db.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Errore connessione DB: {e}")


@app.get("/users", response_model=list[UserResponse], tags=["Users"])
def list_users(db: Session = Depends(get_database)):
    stmt = select(UserDB)
    return list(db.scalars(stmt).all())

@app.get("/users/students", response_model=list[UserResponse], tags=["Users"])
def list_students(db: Session = Depends(get_database)):
    stmt = select(UserDB).where(UserDB.role == Role.STUDENT)
    return list(db.scalars(stmt).all())


@app.get("/users/teachers", response_model=list[UserResponse], tags=["Users"])
def list_teachers(db: Session = Depends(get_database)):
    stmt = select(UserDB).where(UserDB.role == Role.TEACHER)
    return list(db.scalars(stmt).all())


@app.get("/users/{user_id}", response_model=UserResponse, tags=["Users"])
def get_user(user_id: int, db: Session = Depends(get_database)):
    user = db.get(UserDB, user_id)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Utente non trovato")
    return user


@app.get("/rooms", response_model=list[RoomResponse], tags=["Rooms"])
def list_rooms(db: Session = Depends(get_database)):
    return list(db.scalars(select(RoomDB)).all())


@app.get("/rooms/{room_id}", response_model=RoomResponse, tags=["Rooms"])
def get_room(room_id: int, db: Session = Depends(get_database)):
    room = db.get(RoomDB, room_id)
    if room is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aula non trovata")
    return room

@app.get("/lessons", response_model=list[LessonResponse], tags=["Lessons"])
def list_lessons(
    teacher_id: int | None = None,
    room_id: int | None = None,
    db: Session = Depends(get_database),
):
    stmt = select(LessonDB).order_by(LessonDB.start_time)
    if teacher_id is not None:
        stmt = stmt.where(LessonDB.teacher_id == teacher_id)
    if room_id is not None:
        stmt = stmt.where(LessonDB.room_id == room_id)
    return list(db.scalars(stmt).all())


@app.get("/lessons/{lesson_id}", response_model=LessonResponse, tags=["Lessons"])
def get_lesson(lesson_id: int, db: Session = Depends(get_database)):
    lesson = db.get(LessonDB, lesson_id)
    if lesson is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lezione non trovata")
    return lesson


@app.post(
    "/lessons",
    response_model=LessonResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Lessons"],
)
def create_lesson(payload: LessonCreate, db: Session = Depends(get_database)):
    teacher_db = db.get(UserDB, payload.teacher_id)
    if teacher_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Docente non trovato")

    room_db = db.get(RoomDB, payload.room_id)
    if room_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aula non trovata")

    existing_lessons_db = db.scalars(
        select(LessonDB).where(
            or_(
                LessonDB.room_id == payload.room_id,
                LessonDB.teacher_id == payload.teacher_id,
            )
        )
    ).all()

    service = LessonService(existing_lesson=[_lesson_to_domain(l) for l in existing_lessons_db])
    candidate = Lesson(
        id=0,
        name=payload.name,
        start_time=_to_naive_local(payload.start_time),
        end_time=_to_naive_local(payload.end_time),
        teacher_id=teacher_db.id,
        room_id=room_db.id,
    )

    try:
        created = service.create(
            teacher=_user_to_domain(teacher_db),
            lesson=candidate,
            room_id=room_db.id,
        )
    except UnauthorizedRoleError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except (MinDurationLessonError, MaxDurationLessonError) as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except (OverLappingTimeLesson, OverLappingRoomLesson) as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    lesson_db = LessonDB(
        name=created.name,
        start_time=created.start_time,
        end_time=created.end_time,
        teacher_id=created.teacher_id,
        room_id=created.room_id,
    )
    db.add(lesson_db)
    db.commit()
    db.refresh(lesson_db)
    return lesson_db


@app.delete("/lessons/{lesson_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Lessons"])
def delete_lesson(lesson_id: int, teacher_id: int, db: Session = Depends(get_database)):
    teacher_db = db.get(UserDB, teacher_id)
    if teacher_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Docente non trovato")

    lesson_db = db.get(LessonDB, lesson_id)
    if lesson_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lezione non trovata")

    domain_lesson = _lesson_to_domain(lesson_db)
    service = LessonService(existing_lesson=[domain_lesson])

    try:
        service.delete(lesson=domain_lesson, teacher=_user_to_domain(teacher_db))
    except UnauthorizedDeleteError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except TimeDeleteError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except LessonNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    db.delete(lesson_db)
    db.commit()


@app.get("/reservations", response_model=list[ReservationResponse], tags=["Reservations"])
def list_reservations(
    student_id: int | None = None,
    lesson_id: int | None = None,
    db: Session = Depends(get_database),
):
    stmt = select(ReservationDB)
    if student_id is not None:
        stmt = stmt.where(ReservationDB.student_id == student_id)
    if lesson_id is not None:
        stmt = stmt.where(ReservationDB.lesson_id == lesson_id)
    return list(db.scalars(stmt).all())


@app.get(
    "/reservations/{reservation_id}",
    response_model=ReservationResponse,
    tags=["Reservations"],
)
def get_reservation(reservation_id: int, db: Session = Depends(get_database)):
    reservation = db.get(ReservationDB, reservation_id)
    if reservation is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prenotazione non trovata",
        )
    return reservation

@app.post(
    "/reservations",
    response_model=ReservationResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["Reservations"],
)
def create_reservation(payload: ReservationCreate, db: Session = Depends(get_database)):
    student_db = db.get(UserDB, payload.student_id)
    if student_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Studente non trovato")

    lesson_db = db.get(LessonDB, payload.lesson_id)
    if lesson_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lezione non trovata")

    room_db = db.get(RoomDB, lesson_db.room_id)
    if room_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Aula non trovata")

    relevant_reservations_db = db.scalars(
        select(ReservationDB).where(
            or_(
                ReservationDB.lesson_id == payload.lesson_id,
                ReservationDB.student_id == payload.student_id,
            )
        )
    ).all()

    student_lesson_ids = {
        r.lesson_id for r in relevant_reservations_db if r.student_id == payload.student_id
    }
    archived_lessons_db = (
        db.scalars(select(LessonDB).where(LessonDB.id.in_(student_lesson_ids))).all()
        if student_lesson_ids
        else []
    )
    archive = LessonArchive([_lesson_to_domain(l) for l in archived_lessons_db])

    service = BookingService(
        reservation=[_reservation_to_domain(r) for r in relevant_reservations_db],
        lesson_archive=archive,
    )

    try:
        created = service.book(
            student=_user_to_domain(student_db),
            lesson=_lesson_to_domain(lesson_db),
            room=_room_to_domain(room_db),
        )
    except UnauthorizedRoleError as e:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(e))
    except ExpiredLessonError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except (OverbookingError, DoubleBookingError, OverLappingTimeLesson) as e:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(e))

    reservation_db = ReservationDB(
        student_id=created.student_id,
        lesson_id=created.lesson_id,
        created_at=created.created_at,
    )
    db.add(reservation_db)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Utente già iscritto per questa lezione",
        )
    db.refresh(reservation_db)
    return reservation_db


@app.delete(
    "/reservations/{reservation_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Reservations"],
)
def delete_reservation(
    reservation_id: int,
    student_id: int | None = None,
    db: Session = Depends(get_database),
):
    reservation_db = db.get(ReservationDB, reservation_id)
    if reservation_db is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Prenotazione non trovata",
        )

    if student_id is not None and reservation_db.student_id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Non sei autorizzato a cancellare questa prenotazione",
        )

    lesson_db = db.get(LessonDB, reservation_db.lesson_id)
    if lesson_db is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lezione non trovata")

    service = BookingService(reservation=[_reservation_to_domain(reservation_db)])

    try:
        service.delete(
            student_id=reservation_db.student_id,
            lesson=_lesson_to_domain(lesson_db),
        )
    except DeleteReservationError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))
    except ReservationNotFoundError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))

    db.delete(reservation_db)
    db.commit()



