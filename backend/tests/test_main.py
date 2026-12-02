from fastapi.testclient import TestClient
from collections.abc import Generator
from backend.main import app
from backend.database import get_database
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import create_engine
from dotenv import load_dotenv
from backend.database_model import UserDB, RoomDB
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





