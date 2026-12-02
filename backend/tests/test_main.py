from fastapi.testclient import TestClient
from collections.abc import Generator
from backend.main import app
from backend.database import get_database
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import create_engine
from dotenv import load_dotenv
from backend.database_model import UserDB, RoomDB, ReservationDB, LessonDB
from backend.models import Role
import os
import pytest
from datetime import datetime, timedelta

load_dotenv()

DATABASE_URL = os.getenv("TEST_DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("La variabile d'ambiente DATABASE_URL non è impostata.")

engine = create_engine(DATABASE_URL)

TestSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

client = TestClient(app)

def override_get_database():
    db = TestSessionLocal()

    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_database] = override_get_database

def test_healt_check():

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == "Server is running"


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


def test_get_empty_list_users():

    response = client.get("/users")

    assert response.status_code == 200
    assert response.json() == []

def test_get_list_users(standard_student):

    response = client.get("/users")

    data_response = response.json()

    assert response.status_code == 200
    assert len(data_response) == 1
    assert data_response[0]["id"] == standard_student.id
    assert data_response[0]["email"] == standard_student.email
    assert data_response[0]["role"] == "STUDENT"
    assert "hashed_password" not in data_response[0]

def test_get_list_teachers(standard_teacher):

    response = client.get("/users/teachers")

    data_response = response.json()
    
    assert response.status_code == 200
    assert len(data_response) == 1
    assert data_response[0]["id"] == standard_teacher.id
    assert data_response[0]["email"] == standard_teacher.email
    assert data_response[0]["role"] == "TEACHER"
    assert "hashed_password" not in data_response[0]

def test_get_list_students(standard_student):

    response = client.get("/users/students")

    data_response = response.json()
    
    assert response.status_code == 200
    assert len(data_response) == 1
    assert data_response[0]["id"] == standard_student.id
    assert data_response[0]["email"] == standard_student.email
    assert data_response[0]["role"] == "STUDENT"
    assert "hashed_password" not in data_response[0]

def test_get_user_by_id(standard_student):

    response = client.get(f"/users/{standard_student.id}")

    data_response = response.json()
    
    assert response.status_code == 200
    assert data_response["id"] == standard_student.id
    assert data_response["email"] == standard_student.email
    assert data_response["role"] == "STUDENT"
    assert "hashed_password" not in data_response


def test_get_room():

    response = client.get("/rooms")

    assert response.status_code == 200

def test_get_room_by_id(standard_room):

    response = client.get(f"/rooms/{standard_room.id}")

    data_response = response.json()

    assert response.status_code == 200
    assert data_response["id"] == standard_room.id
    assert data_response["capacity"] == standard_room.capacity

def test_get_lesson():

    response = client.get("/lessons")

    assert response.status_code == 200

def test_success_create_lesson(standard_teacher, standard_room):

    #microseconds 0 perche MySQl toglie i microsecondi
    test_lesson_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    test_lesson_end_time = test_lesson_start_time + timedelta(hours=2)

    payload = {
        "name" : "TestLesson",
        "start_time": test_lesson_start_time.isoformat(),
        "end_time": test_lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    response = client.post("/lessons",json=payload)

    data_response = response.json()

    assert response.status_code == 201
    assert data_response["id"] is not None
    assert data_response["start_time"] == test_lesson_start_time.isoformat()
    assert data_response["end_time"] == test_lesson_end_time.isoformat()
    assert data_response["teacher_id"] == standard_teacher.id
    assert data_response["room_id"] == standard_room.id


def test_not_existing_teacher_create_lesson(standard_room):

    not_existing_teacher_id = -999

    #microseconds 0 perche MySQl toglie i microsecondi
    test_lesson_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    test_lesson_end_time = test_lesson_start_time + timedelta(hours=2)

    payload = {
        "name" : "TestLesson",
        "start_time": test_lesson_start_time.isoformat(),
        "end_time": test_lesson_end_time.isoformat(),
        "teacher_id": not_existing_teacher_id,
        "room_id": standard_room.id,
    }

    response = client.post("/lessons",json=payload)

    data_response = response.json()

    assert response.status_code == 404
    assert data_response["detail"] == 'Docente non trovato'


def test_student_create_lesson(standard_room, standard_student):

    #microseconds 0 perche MySQl toglie i microsecondi
    test_lesson_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    test_lesson_end_time = test_lesson_start_time + timedelta(hours=2)

    payload = {
        "name" : "TestLesson",
        "start_time": test_lesson_start_time.isoformat(),
        "end_time": test_lesson_end_time.isoformat(),
        "teacher_id": standard_student.id,
        "room_id": standard_room.id,
    }

    response = client.post("/lessons",json=payload)

    data_response = response.json()

    assert response.status_code == 403
    assert data_response["detail"] == 'Non è possibile creare una lezione con questo tipo di account'


def test_create_lesson_not_existing_room(standard_teacher):

    not_existing_room_id = -999

    #microseconds 0 perche MySQl toglie i microsecondi
    test_lesson_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    test_lesson_end_time = test_lesson_start_time + timedelta(hours=2)

    payload = {
        "name" : "TestLesson",
        "start_time": test_lesson_start_time.isoformat(),
        "end_time": test_lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": not_existing_room_id,
    }

    response = client.post("/lessons",json=payload)

    data_response = response.json()

    assert response.status_code == 404
    assert data_response["detail"] == 'Aula non trovata'

@pytest.mark.parametrize(
        "overlap_start_time, overlap_end_time",
        [
            #la seconda lezione inizia prima ma finisce durante
            (-30,60),
            #la seconda inizia durante ma finisce dopo
            (30,120),
            #inzia e finisce durante la lezione
            (0,60),
            #stessi orari
            (0,120)
        ]
)
def test_create_time_overlap_lesson(standard_teacher, standard_room, overlap_start_time, overlap_end_time):

    lesson_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    lesson_end_time = lesson_start_time + timedelta(hours=2)

    payload_1 = {
            "name" : "TestLesson",
            "start_time": lesson_start_time.isoformat(),
            "end_time": lesson_end_time.isoformat(),
            "teacher_id": standard_teacher.id,
            "room_id": standard_room.id,
        }

    response_1 = client.post("/lessons",json=payload_1)
    data_response_1 = response_1.json()

    overlap_lesson_start_time = (lesson_start_time + timedelta(minutes=overlap_start_time)).replace(microsecond=0)
    overlap_lesson_end_time = overlap_lesson_start_time + timedelta(minutes=overlap_end_time)

    payload_2 = {
        "name" : "TestLesson2",
        "start_time": overlap_lesson_start_time.isoformat(),
        "end_time": overlap_lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    response_2 = client.post("/lessons",json=payload_2)
    data_response_2 = response_2.json()

    assert response_1.status_code == 201
    assert response_2.status_code == 409
    assert data_response_1["id"] is not None
    assert data_response_1["start_time"] == lesson_start_time.isoformat()
    assert data_response_1["end_time"] == lesson_end_time.isoformat()
    assert data_response_1["teacher_id"] == standard_teacher.id
    assert data_response_1["room_id"] == standard_room.id
    assert data_response_2["detail"] == "Sovrapposizione temporale della lezione"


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


def test_room_overlap_lesson(standard_teacher, standard_room, standard_room_2):

    lesson_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    lesson_end_time = lesson_start_time + timedelta(hours=2)

    payload_1 = {
        "name": "TestLesson",
        "start_time": lesson_start_time.isoformat(),
        "end_time": lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    response_1 = client.post("/lessons", json=payload_1)
    data_response_1 = response_1.json()

    payload_2 = {
        "name": "TestLesson2",
        "start_time": lesson_start_time.isoformat(),
        "end_time": lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room_2.id,
    }

    response_2 = client.post("/lessons", json=payload_2)
    data_response_2 = response_2.json()

    assert response_1.status_code == 201
    assert response_2.status_code == 409
    assert data_response_1["id"] is not None
    assert data_response_1["start_time"] == lesson_start_time.isoformat()
    assert data_response_1["end_time"] == lesson_end_time.isoformat()
    assert data_response_1["teacher_id"] == standard_teacher.id
    assert data_response_1["room_id"] == standard_room.id
    assert data_response_2["detail"] == "Il docente ha già una lezione programmata"

@pytest.mark.parametrize(
        "duration_in_minutes",
        [
            (0),
            (-15),
            (151),
            (250),
        ]
)
def test_invalid_lesson_duration(standard_room, standard_teacher, duration_in_minutes):

    invalid_lesson_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    invalid_lesson_end_time = invalid_lesson_start_time + timedelta(minutes=duration_in_minutes)

    payload_1 = {
        "name": "TestLesson",
        "start_time": invalid_lesson_start_time.isoformat(),
        "end_time": invalid_lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    response_1 = client.post("/lessons", json=payload_1)

    assert response_1.status_code == 400



def test_success_delete_lesson(standard_teacher,standard_room):

    lesson_1_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    lesson_1_end_time = lesson_1_start_time + timedelta(hours=2)

    payload_1 = {
        "name": "TestLesson",
        "start_time": lesson_1_start_time.isoformat(),
        "end_time": lesson_1_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    response_1 = client.post("/lessons", json=payload_1)
    data_response_1 = response_1.json()

    lesson_2_start_time = lesson_1_end_time + timedelta(hours=1)
    lesson_2_end_time = lesson_2_start_time + timedelta(hours=2)

    payload_2 = {
        "name": "TestLesson2",
        "start_time": lesson_2_start_time.isoformat(),
        "end_time": lesson_2_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    response_2 = client.post("/lessons",json=payload_2)
    data_response_2 = response_2.json()
    lesson_2_id = data_response_2["id"]

    delete_lesson_2_response = client.delete(f"/lessons/{lesson_2_id}", params={"teacher_id":standard_teacher.id})

    assert response_1.status_code == 201
    assert response_2.status_code == 201
    assert delete_lesson_2_response.status_code == 204
    assert client.get(f"/lessons/{lesson_2_id}").status_code == 404


def test_student_delete_lesson(standard_room,standard_student,standard_teacher):

    lesson_1_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    lesson_1_end_time = lesson_1_start_time + timedelta(hours=2)

    payload = {
        "name": "TestLesson",
        "start_time": lesson_1_start_time.isoformat(),
        "end_time": lesson_1_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    response_1 = client.post("/lessons",json=payload)
    lesson_1_id = response_1.json()["id"]

    student_delete_response = client.delete(f"/lessons/{lesson_1_id}", params={"teacher_id":standard_student.id})

    assert response_1.status_code == 201
    assert student_delete_response.status_code == 403
    assert student_delete_response.json()["detail"] == 'Impossibile cancellare la lezione per il tipo account'


def test_delete_not_existing_lesson(standard_teacher):

    not_existing_lesson_id = -999

    response = client.delete(f"/lessons/{not_existing_lesson_id}", params={"teacher_id":standard_teacher.id})

    assert response.status_code == 404
    assert response.json()["detail"] == 'Lezione non trovata'

@pytest.fixture
def standard_teacher2():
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


def test_delete_not_own_lesson(standard_teacher,standard_teacher2,standard_room):

    lesson_1_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    lesson_1_end_time = lesson_1_start_time + timedelta(hours=2)

    payload = {
        "name": "TestLesson",
        "start_time": lesson_1_start_time.isoformat(),
        "end_time": lesson_1_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    response_1 = client.post("/lessons",json=payload)
    lesson_1_id = response_1.json()["id"]

    teacher2_delete_lesson_1_response = client.delete(f"/lessons/{lesson_1_id}", params={"teacher_id":standard_teacher2.id})

    assert response_1.status_code == 201
    assert teacher2_delete_lesson_1_response.status_code == 403
    assert teacher2_delete_lesson_1_response.json()["detail"] == 'Impossibile cancellare la lezione per il tipo account'


def test_delete_started_lesson(standard_room, standard_teacher, monkeypatch):

    fixed_datetime = datetime(2026,11,8,16,0,0)

    class MockDatetime(datetime):
        @classmethod
        def now(cls):
            return fixed_datetime

    monkeypatch.setattr("backend.main.datetime", MockDatetime)

    current_lesson_start_time = fixed_datetime
    current_lesson_end_time = current_lesson_start_time + timedelta(hours=2)

    payload = {
            "name": "TestLesson",
            "start_time": current_lesson_start_time.isoformat(),
            "end_time": current_lesson_end_time.isoformat(),
            "teacher_id": standard_teacher.id,
            "room_id": standard_room.id,
    }

    response = client.post("/lessons",json=payload)
    lesson_1_id = response.json()["id"]

    delete_current_lesson_response = client.delete(f"/lessons/{lesson_1_id}", params={"teacher_id":standard_teacher.id})

    assert response.status_code == 201
    assert delete_current_lesson_response.status_code == 400
    assert delete_current_lesson_response.json()["detail"] == 'Impossibile cancellare la lezione: la lezione è già avviata'


def test_get_list_reservation():

    response = client.get("/reservations")

    assert response.status_code == 200
    assert len(response.json()) == 0

@pytest.fixture
def standard_reservation(standard_student, standard_lesson):

    db = TestSessionLocal()
        
    standard_reservation = ReservationDB(
        student_id = standard_student.id,
        lesson_id = standard_lesson.id
    )
    db.add(standard_reservation)
    db.commit()
    db.refresh(standard_reservation)
    try:
        yield standard_reservation
    finally:
        db.delete(standard_reservation)
        db.commit()
        db.close()

def test_get_list_reservation_by_id(standard_reservation):

    response = client.get(f"/reservations/{standard_reservation.id}")

    data_response = response.json()

    assert response.status_code == 200
    assert data_response["id"] == standard_reservation.id
    assert data_response["student_id"] == standard_reservation.student_id
    assert data_response["lesson_id"] == standard_reservation.lesson_id
    assert data_response["created_at"] is not None


def test_create_reservation(standard_student, standard_lesson):

    payload = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id,
    }

    response = client.post("/reservations", json=payload)
    data_response = response.json()

    assert response.status_code == 201
    assert data_response["id"] is not None
    assert data_response["student_id"] == standard_student.id
    assert data_response["lesson_id"] == standard_lesson.id


def test_create_reservation_not_existing_student(standard_lesson):

    not_existing_student_id = -999

    payload = {
        "student_id": not_existing_student_id,
        "lesson_id": standard_lesson.id,
    }

    response = client.post("/reservations", json=payload)
    data_response = response.json()
    
    assert response.status_code == 404
    assert data_response["detail"] == 'Studente non trovato'


def test_create_reservation_not_existing_lesson(standard_student):

    not_existing_lesson_id = -999

    payload = {
        "student_id": standard_student.id,
        "lesson_id": not_existing_lesson_id,
    }
    
    response = client.post("/reservations", json=payload)
    data_response = response.json()
    
    assert response.status_code == 404
    assert data_response["detail"] == 'Lezione non trovata'


def test_teacher_create_reservation(standard_teacher, standard_lesson):

    payload = {
        "student_id": standard_teacher.id,
        "lesson_id": standard_lesson.id,
    }

    response = client.post("/reservations", json=payload)
    data_response = response.json()
    
    assert response.status_code == 403
    assert data_response["detail"] == 'Non è possibile registrarsi per il tipo di account'

@pytest.fixture
def expired_lesson(standard_teacher, standard_room):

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
    try:
        yield lesson
    finally:
        existing = db.get(LessonDB, lesson.id)
        if existing is not None:
            db.delete(existing)
            db.commit()
        db.close()

def test_booking_to_expired_lesson(expired_lesson, standard_student):

    payload = {
        "student_id": standard_student.id,
        "lesson_id": expired_lesson.id,
    }

    response = client.post("/reservations", json=payload)
    data_response = response.json()

    assert response.status_code == 400
    assert data_response["detail"] == 'La lezione è già iniziata' 



def test_double_booking_to_lesson(standard_student, standard_lesson):

    payload_1 = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id
    }
    
    response_1 = client.post("/reservations", json=payload_1)
    data_response_1 = response_1.json()

    payload_2 = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id
    }

    response_2 = client.post("/reservations", json=payload_2)
    data_response_2 = response_2.json()

    assert response_1.status_code == 201
    assert data_response_1["id"] is not None
    assert data_response_1["student_id"] == standard_student.id
    assert data_response_1["lesson_id"] == standard_lesson.id
    assert response_2.status_code == 409
    assert data_response_2["detail"] == 'Utente già iscritto per questa lezione'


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

@pytest.fixture()
def standard_student2():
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

def test_overbooking_to_lesson(no_capacity_room, standard_teacher, standard_student, standard_student2):

    lesson_start_time = (datetime.now() + timedelta(hours=1)).replace(microsecond=0)
    lesson_end_time = lesson_start_time + timedelta(hours=2)

    payload_1 = {
        "name" : "TestLesson",
        "start_time": lesson_start_time.isoformat(),
        "end_time": lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": no_capacity_room.id,
    }

    create_lesson_response = client.post("/lessons",json=payload_1)
    data_response_create_lesson = create_lesson_response.json()
    overbooking_lesson_id = data_response_create_lesson["id"]

    payload_2 = {
        "student_id": standard_student.id,
        "lesson_id": overbooking_lesson_id
    }

    response_2 = client.post("/reservations", json=payload_2)

    payload_3 = {
        "student_id": standard_student2.id,
        "lesson_id": overbooking_lesson_id
    }
    
    response_3 = client.post("/reservations", json=payload_2)

    assert create_lesson_response.status_code == 201
    assert response_2.status_code == 201
    assert response_3.status_code == 409
    assert response_3.json()["detail"] == 'Posti esauriti per questa lezione'

@pytest.fixture
def standard_lesson2(standard_teacher2, no_capacity_room):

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
    try:
        yield lesson
    finally:
        existing = db.get(LessonDB, lesson.id)
        if existing is not None:
            db.delete(existing)
            db.commit()
        db.close()

def test_booking_to_overlapping_time_lesson(standard_lesson2, standard_lesson, standard_student):

    payload_1 = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id
    }

    response_1 = client.post("/reservations", json=payload_1)

    payload_2 = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson2.id
    }

    response_2 = client.post("/reservations", json=payload_2)

    assert response_1.status_code == 201
    assert response_2.status_code == 409
    assert response_2.json()["detail"] == 'Hai gia una lezione in questo orario'


def test_delete_reservation(standard_reservation):

    response = client.delete(f"/reservations/{standard_reservation.id}")

    assert response.status_code == 204


def test_delete_not_existing_reservation():

    not_existing_reservation_id = -999

    response = client.delete(f"/reservations/{not_existing_reservation_id}")

    assert response.status_code == 404
    assert response.json()["detail"] == 'Prenotazione non trovata'


def test_student_delete_not_existing_lesson(standard_student, standard_student2, standard_lesson):

    payload = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id
    }

    create_reservation = client.post("/reservations",json=payload)
    reservation_id = create_reservation.json()["id"]

    delete_reservation = client.delete(f"/reservations/{reservation_id}", params={"student_id":standard_student2.id})


    assert create_reservation.status_code == 201
    assert delete_reservation.status_code == 403
    assert delete_reservation.json()["detail"] == 'Non sei autorizzato a cancellare questa prenotazione'



def test_delete_booking_to_already_started_lesson(standard_reservation, standard_lesson, monkeypatch):

    fixed_datetime = standard_lesson.start_time

    class MockDatetime(datetime):
        @classmethod
        def now(cls):
            return fixed_datetime

    monkeypatch.setattr("backend.reservation.datetime", MockDatetime)

    response = client.delete(f"/reservations/{standard_reservation.id}")

    assert response.status_code == 400
    assert response.json()["detail"] == "Non puoi cancellare la prenotazione"

    