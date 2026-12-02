from fastapi.testclient import TestClient
from collections.abc import Generator
from backend.main import app
from backend.database import get_database
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy import create_engine
from dotenv import load_dotenv
import os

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


def test_get_list_users():

    response = client.get("/users")

    assert response.status_code == 200

def test_get_list_teachers():

    response = client.get("/users/teachers")

    assert response.status_code == 200

def test_get_list_students():

    response = client.get("/users/students")

    assert response.status_code == 200

