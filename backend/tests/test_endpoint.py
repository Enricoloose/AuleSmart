from datetime import datetime, timedelta, timezone

import pytest
from database_fixture import *
from database_setup import TestSessionLocal, client
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

ROLE_STUDENT_STRING = "STUDENT"
ROLE_TEACHER_STRING = "TEACHER"


def test_healt_check():

    healt_check_response = client.get("/health")

    assert healt_check_response.status_code == 200
    assert healt_check_response.json() == "Server is running"

def test_fail_health_check(monkeypatch):
    def broken_execute(self, *args, **kwargs):
        raise SQLAlchemyError("Connessione rifiutata")

    monkeypatch.setattr(Session, "execute", broken_execute)

    health_check_response = client.get("/health")

    assert health_check_response.status_code == 500
    assert health_check_response.json()["detail"] == 'Errore connessione DB: Connessione rifiutata'


def test_get_empty_list_users():

    get_empty_list_response = client.get("/users")

    assert get_empty_list_response.status_code == 200
    assert get_empty_list_response.json() == []

def test_get_list_users(standard_student):

    get_list_user_response = client.get("/users")
    data_get_list_user_response = get_list_user_response.json()

    assert get_list_user_response.status_code == 200
    assert len(data_get_list_user_response) == 1
    assert data_get_list_user_response[0]["id"] == standard_student.id
    assert data_get_list_user_response[0]["email"] == standard_student.email
    assert data_get_list_user_response[0]["role"] == ROLE_STUDENT_STRING
    assert "hashed_password" not in data_get_list_user_response[0]

def test_get_list_teachers(standard_teacher):

    get_list_teacher_response = client.get("/users/teachers")

    data_get_list_teacher_response = get_list_teacher_response.json()
    
    assert get_list_teacher_response.status_code == 200
    assert len(data_get_list_teacher_response) == 1
    assert data_get_list_teacher_response[0]["id"] == standard_teacher.id
    assert data_get_list_teacher_response[0]["email"] == standard_teacher.email
    assert data_get_list_teacher_response[0]["role"] == ROLE_TEACHER_STRING
    assert "hashed_password" not in data_get_list_teacher_response[0]

def test_get_list_students(standard_student):

    get_list_students_response = client.get("/users/students")

    data_get_list_students_response = get_list_students_response.json()
    
    assert get_list_students_response.status_code == 200
    assert len(data_get_list_students_response) == 1
    assert data_get_list_students_response[0]["id"] == standard_student.id
    assert data_get_list_students_response[0]["email"] == standard_student.email
    assert data_get_list_students_response[0]["role"] == ROLE_STUDENT_STRING
    assert "hashed_password" not in data_get_list_students_response[0]

def test_get_user_by_id(standard_student):

    get_user_by_id_response = client.get(f"/users/{standard_student.id}")

    data_get_user_by_id_response = get_user_by_id_response.json()
    
    assert get_user_by_id_response.status_code == 200
    assert data_get_user_by_id_response["id"] == standard_student.id
    assert data_get_user_by_id_response["email"] == standard_student.email
    assert data_get_user_by_id_response["role"] == ROLE_STUDENT_STRING
    assert "hashed_password" not in data_get_user_by_id_response


def test_get_non_existing_user_by_id():

    not_existing_user_id = -999

    get_user_by_id_response = client.get(f"/users/{not_existing_user_id}")

    assert get_user_by_id_response.status_code == 404
    assert get_user_by_id_response.json()["detail"] == 'Utente non trovato'


def test_get_room():

    get_room_response = client.get("/rooms")

    assert get_room_response.status_code == 200


def test_get_room_by_id(standard_room):

    get_room_by_id_response = client.get(f"/rooms/{standard_room.id}")

    data_get_room_by_id_response = get_room_by_id_response.json()

    assert get_room_by_id_response.status_code == 200
    assert data_get_room_by_id_response["id"] == standard_room.id
    assert data_get_room_by_id_response["capacity"] == standard_room.capacity

def test_get_non_existing_room_by_id():

    not_existing_room_id = -999
    
    get_room_by_id_response = client.get(f"/rooms/{not_existing_room_id}")
    
    assert get_room_by_id_response.status_code == 404
    assert get_room_by_id_response.json()["detail"] == "Aula non trovata"


def test_get_lesson():

    get_lesson_response = client.get("/lessons")

    assert get_lesson_response.status_code == 200

def test_get_lesson_by_with_parameters(standard_lesson):

    get_lesson_response = client.get("/lessons",params={"teacher_id": standard_lesson.teacher_id,"room_id": standard_lesson.room_id,},)
    data_get_lesson_response = get_lesson_response.json()

    assert get_lesson_response.status_code == 200
    assert len(data_get_lesson_response) == 1
    assert data_get_lesson_response[0]["id"] == standard_lesson.id
    assert data_get_lesson_response[0]["teacher_id"] == standard_lesson.teacher_id
    assert data_get_lesson_response[0]["room_id"] == standard_lesson.room_id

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

    create_lesson_response = client.post("/lessons",json=payload)

    data_create_lesson_response = create_lesson_response.json()

    assert create_lesson_response.status_code == 201
    assert data_create_lesson_response["id"] is not None
    assert data_create_lesson_response["start_time"] == test_lesson_start_time.isoformat()
    assert data_create_lesson_response["end_time"] == test_lesson_end_time.isoformat()
    assert data_create_lesson_response["teacher_id"] == standard_teacher.id
    assert data_create_lesson_response["room_id"] == standard_room.id

def test_create_lesson_with_timezone(standard_teacher, standard_room):
    
    test_lesson_start_time = (datetime.now(timezone.utc) + timedelta(hours=1)).replace(microsecond=0)
    test_lesson_end_time = test_lesson_start_time + timedelta(hours=2)

    payload = {
        "name": "TestLessonTimezone",
        "start_time": test_lesson_start_time.isoformat(),
        "end_time": test_lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    create_lesson_response = client.post("/lessons", json=payload)
    data_create_lesson_response = create_lesson_response.json()

    timezone_test_lesson_start_time = test_lesson_start_time.astimezone().replace(tzinfo=None)
    timezone_test_lesson_end_time = test_lesson_end_time.astimezone().replace(tzinfo=None)

    assert create_lesson_response.status_code == 201
    assert data_create_lesson_response["id"] is not None
    assert data_create_lesson_response["start_time"] == timezone_test_lesson_start_time.isoformat()
    assert data_create_lesson_response["end_time"] == timezone_test_lesson_end_time.isoformat()
    assert data_create_lesson_response["teacher_id"] == standard_teacher.id
    assert data_create_lesson_response["room_id"] == standard_room.id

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

    create_lesson_response = client.post("/lessons",json=payload)

    assert create_lesson_response.status_code == 404
    assert create_lesson_response.json()["detail"] == 'Docente non trovato'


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

    create_lesson_response = client.post("/lessons",json=payload)


    assert create_lesson_response.status_code == 403
    assert create_lesson_response.json()["detail"] == 'Non è possibile creare una lezione con questo tipo di account'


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

    create_lesson_response = client.post("/lessons",json=payload)

    assert create_lesson_response.status_code == 404
    assert create_lesson_response.json()["detail"] == 'Aula non trovata'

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

    create_lesson_1_response = client.post("/lessons",json=payload_1)
    data_create_lesson_1_response = create_lesson_1_response.json()

    overlap_lesson_start_time = (lesson_start_time + timedelta(minutes=overlap_start_time)).replace(microsecond=0)
    overlap_lesson_end_time = overlap_lesson_start_time + timedelta(minutes=overlap_end_time)

    payload_2 = {
        "name" : "TestLesson2",
        "start_time": overlap_lesson_start_time.isoformat(),
        "end_time": overlap_lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    create_lesson_2_response = client.post("/lessons",json=payload_2)
    data_create_lesson_2_response = create_lesson_2_response.json()

    assert create_lesson_1_response.status_code == 201
    assert create_lesson_2_response.status_code == 409
    assert data_create_lesson_1_response["id"] is not None
    assert data_create_lesson_1_response["start_time"] == lesson_start_time.isoformat()
    assert data_create_lesson_1_response["end_time"] == lesson_end_time.isoformat()
    assert data_create_lesson_1_response["teacher_id"] == standard_teacher.id
    assert data_create_lesson_1_response["room_id"] == standard_room.id
    assert data_create_lesson_2_response["detail"] == "Sovrapposizione temporale della lezione"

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

    create_lesson_1_response = client.post("/lessons", json=payload_1)
    data_create_lesson_1_response = create_lesson_1_response.json()

    payload_2 = {
        "name": "TestLesson2",
        "start_time": lesson_start_time.isoformat(),
        "end_time": lesson_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room_2.id,
    }

    create_lesson_2_response = client.post("/lessons", json=payload_2)
    data_create_lesson_2_response = create_lesson_2_response.json()

    assert create_lesson_1_response.status_code == 201
    assert create_lesson_2_response.status_code == 409
    assert data_create_lesson_1_response["id"] is not None
    assert data_create_lesson_1_response["start_time"] == lesson_start_time.isoformat()
    assert data_create_lesson_1_response["end_time"] == lesson_end_time.isoformat()
    assert data_create_lesson_1_response["teacher_id"] == standard_teacher.id
    assert data_create_lesson_1_response["room_id"] == standard_room.id
    assert data_create_lesson_2_response["detail"] == "Il docente ha già una lezione programmata"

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

    create_lesson_response = client.post("/lessons", json=payload_1)

    assert create_lesson_response.status_code == 400
    assert create_lesson_response.json()["detail"] != []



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

    create_lesson_1_response = client.post("/lessons", json=payload_1)
    lesson_1_id = create_lesson_1_response.json()["id"]

    lesson_2_start_time = lesson_1_end_time + timedelta(hours=1)
    lesson_2_end_time = lesson_2_start_time + timedelta(hours=2)

    payload_2 = {
        "name": "TestLesson2",
        "start_time": lesson_2_start_time.isoformat(),
        "end_time": lesson_2_end_time.isoformat(),
        "teacher_id": standard_teacher.id,
        "room_id": standard_room.id,
    }

    create_lesson_2_response = client.post("/lessons",json=payload_2)
    data_create_lesson_2_response = create_lesson_2_response.json()
    lesson_2_id = data_create_lesson_2_response["id"]

    delete_lesson_2_response = client.delete(f"/lessons/{lesson_2_id}", params={"teacher_id":standard_teacher.id})

    assert create_lesson_1_response.status_code == 201
    assert create_lesson_2_response.status_code == 201
    assert delete_lesson_2_response.status_code == 204
    assert client.get(f"/lessons/{lesson_2_id}").status_code == 404
    assert client.get(f"/lessons/{lesson_1_id}").status_code == 200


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

    create_lesson_response = client.post("/lessons",json=payload)
    lesson_1_id = create_lesson_response.json()["id"]

    student_delete_response = client.delete(f"/lessons/{lesson_1_id}", params={"teacher_id":standard_student.id})

    assert create_lesson_response.status_code == 201
    assert student_delete_response.status_code == 403
    assert student_delete_response.json()["detail"] == 'Impossibile cancellare la lezione per il tipo account'


def test_delete_not_existing_lesson(standard_teacher):

    not_existing_lesson_id = -999

    delete_lesson_response = client.delete(f"/lessons/{not_existing_lesson_id}", params={"teacher_id":standard_teacher.id})

    assert delete_lesson_response.status_code == 404
    assert delete_lesson_response.json()["detail"] == 'Lezione non trovata'

def test_not_existing_teacher_delete_lesson(standard_lesson):

    not_existing_teacher_id = -999

    delete_lesson_response = client.delete(f"/lessons/{standard_lesson.id}", params={"teacher_id":not_existing_teacher_id})
    
    assert delete_lesson_response.status_code == 404
    assert delete_lesson_response.json()["detail"] == 'Docente non trovato'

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

    create_lesson_1_response = client.post("/lessons",json=payload)
    lesson_1_id = create_lesson_1_response.json()["id"]

    teacher2_delete_lesson_1_response = client.delete(f"/lessons/{lesson_1_id}", params={"teacher_id":standard_teacher2.id})

    assert create_lesson_1_response.status_code == 201
    assert teacher2_delete_lesson_1_response.status_code == 403
    assert teacher2_delete_lesson_1_response.json()["detail"] == 'Impossibile cancellare la lezione per il tipo account'


def test_delete_started_lesson(standard_room, standard_teacher, monkeypatch):

    fixed_datetime = datetime(2026,11,8,16,0,0)

    class MockDatetime(datetime):
        @classmethod
        def now(cls):
            return fixed_datetime

    monkeypatch.setattr("backend.services.lesson.datetime", MockDatetime)

    current_lesson_start_time = fixed_datetime
    current_lesson_end_time = current_lesson_start_time + timedelta(hours=2)

    payload = {
            "name": "TestLesson",
            "start_time": current_lesson_start_time.isoformat(),
            "end_time": current_lesson_end_time.isoformat(),
            "teacher_id": standard_teacher.id,
            "room_id": standard_room.id,
    }

    create_current_lesson_response = client.post("/lessons",json=payload)
    lesson_1_id = create_current_lesson_response.json()["id"]

    delete_current_lesson_response = client.delete(f"/lessons/{lesson_1_id}", params={"teacher_id":standard_teacher.id})

    assert create_current_lesson_response.status_code == 201
    assert delete_current_lesson_response.status_code == 400
    assert delete_current_lesson_response.json()["detail"] == 'Impossibile cancellare la lezione: la lezione è già avviata'


def test_get_list_reservation():

    get_list_reservation_response = client.get("/reservations")

    assert get_list_reservation_response.status_code == 200


def test_get_list_reservation_by_id(standard_reservation):

    get_list_reservation_by_id_response = client.get(f"/reservations/{standard_reservation.id}")

    data_get_list_reservation_by_id_response = get_list_reservation_by_id_response.json()

    assert get_list_reservation_by_id_response.status_code == 200
    assert data_get_list_reservation_by_id_response["id"] == standard_reservation.id
    assert data_get_list_reservation_by_id_response["student_id"] == standard_reservation.student_id
    assert data_get_list_reservation_by_id_response["lesson_id"] == standard_reservation.lesson_id
    assert data_get_list_reservation_by_id_response["created_at"] is not None

def test_get_non_existing_reservation_by_id():

    not_existing_reservation_id = -999

    get_list_reservation_by_id_response = client.get(f"/reservations/{not_existing_reservation_id}")

    assert get_list_reservation_by_id_response.status_code == 404
    assert get_list_reservation_by_id_response.json()["detail"] == 'Prenotazione non trovata'


def test_get_reservation_with_parameters(standard_reservation):

    get_reservation_response = client.get("/reservations",params={"student_id": standard_reservation.student_id,"lesson_id": standard_reservation.lesson_id,},)
    data_get_reservation_response = get_reservation_response.json()

    assert get_reservation_response.status_code == 200
    assert data_get_reservation_response[0]["id"] == standard_reservation.id
    assert data_get_reservation_response[0]["student_id"] == standard_reservation.student_id
    assert data_get_reservation_response[0]["lesson_id"] == standard_reservation.lesson_id



def test_create_reservation(standard_student, standard_lesson):

    payload = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id,
    }

    create_reservation_response = client.post("/reservations", json=payload)
    data_create_reservation_response = create_reservation_response.json()

    assert create_reservation_response.status_code == 201
    assert data_create_reservation_response["id"] is not None
    assert data_create_reservation_response["student_id"] == standard_student.id
    assert data_create_reservation_response["lesson_id"] == standard_lesson.id


def test_create_reservation_not_existing_student(standard_lesson):

    not_existing_student_id = -999

    payload = {
        "student_id": not_existing_student_id,
        "lesson_id": standard_lesson.id,
    }

    create_reservation_response = client.post("/reservations", json=payload)
    
    assert create_reservation_response.status_code == 404
    assert create_reservation_response.json()["detail"] == 'Studente non trovato'


def test_create_reservation_not_existing_lesson(standard_student):

    not_existing_lesson_id = -999

    payload = {
        "student_id": standard_student.id,
        "lesson_id": not_existing_lesson_id,
    }
    
    create_reservation_response = client.post("/reservations", json=payload)

    assert create_reservation_response.status_code == 404
    assert create_reservation_response.json()["detail"] == 'Lezione non trovata'


def test_teacher_create_reservation(standard_teacher, standard_lesson):

    payload = {
        "student_id": standard_teacher.id,
        "lesson_id": standard_lesson.id,
    }

    create_reservation_response = client.post("/reservations", json=payload)
    
    assert create_reservation_response.status_code == 403
    assert create_reservation_response.json()["detail"] == 'Non è possibile registrarsi per il tipo di account'



def test_booking_to_expired_lesson(expired_lesson, standard_student):

    payload = {
        "student_id": standard_student.id,
        "lesson_id": expired_lesson.id,
    }

    create_reservation_to_full_room_response = client.post("/reservations", json=payload)

    assert create_reservation_to_full_room_response.status_code == 400
    assert create_reservation_to_full_room_response.json()["detail"] == 'La lezione è già iniziata' 



def test_double_booking_to_lesson(standard_student, standard_lesson):

    payload_1 = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id
    }
    
    create_reservation_1_response = client.post("/reservations", json=payload_1)
    data_create_reservation_1_response = create_reservation_1_response.json()

    payload_2 = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id
    }

    create_reservation_2_response = client.post("/reservations", json=payload_2)

    assert create_reservation_1_response.status_code == 201
    assert data_create_reservation_1_response["id"] is not None
    assert data_create_reservation_1_response["student_id"] == standard_student.id
    assert data_create_reservation_1_response["lesson_id"] == standard_lesson.id
    assert create_reservation_2_response.status_code == 409
    assert create_reservation_2_response.json()["detail"] == 'Utente già iscritto per questa lezione'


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
    overbooking_lesson_id = create_lesson_response.json()["id"]

    payload_2 = {
        "student_id": standard_student.id,
        "lesson_id": overbooking_lesson_id
    }

    create_reservation_1_response = client.post("/reservations", json=payload_2)

    payload_3 = {
        "student_id": standard_student2.id,
        "lesson_id": overbooking_lesson_id
    }
    
    create_overbooking_reservation_response = client.post("/reservations", json=payload_3)

    assert create_lesson_response.status_code == 201
    assert create_reservation_1_response.status_code == 201
    assert create_overbooking_reservation_response.status_code == 409
    assert create_overbooking_reservation_response.json()["detail"] == 'Posti esauriti per questa lezione'


def test_booking_to_overlapping_time_lesson(standard_lesson2, standard_lesson, standard_student):

    payload_1 = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id
    }

    create_reservation_1_response = client.post("/reservations", json=payload_1)

    payload_2 = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson2.id
    }

    create_time_overlapping_reservation_response = client.post("/reservations", json=payload_2)

    assert create_reservation_1_response.status_code == 201
    assert create_time_overlapping_reservation_response.status_code == 409
    assert create_time_overlapping_reservation_response.json()["detail"] == 'Hai gia una lezione in questo orario'


def test_delete_reservation(standard_reservation):

    delete_reservation_response = client.delete(f"/reservations/{standard_reservation.id}")

    assert delete_reservation_response.status_code == 204


def test_delete_not_existing_reservation():

    not_existing_reservation_id = -999

    delete_reservation_response = client.delete(f"/reservations/{not_existing_reservation_id}")

    assert delete_reservation_response.status_code == 404
    assert delete_reservation_response.json()["detail"] == 'Prenotazione non trovata'


def test_student_delete_not_existing_lesson(standard_student, standard_student2, standard_lesson):

    payload = {
        "student_id": standard_student.id,
        "lesson_id": standard_lesson.id
    }

    create_reservation_response = client.post("/reservations",json=payload)
    reservation_id = create_reservation_response.json()["id"]

    delete__student2_reservation_student1_response = client.delete(f"/reservations/{reservation_id}", params={"student_id":standard_student2.id})


    assert create_reservation_response.status_code == 201
    assert delete__student2_reservation_student1_response.status_code == 403
    assert delete__student2_reservation_student1_response.json()["detail"] == 'Non sei autorizzato a cancellare questa prenotazione'



def test_delete_booking_to_already_started_lesson(standard_reservation, standard_lesson, monkeypatch):

    fixed_datetime = standard_lesson.start_time

    class MockDatetime(datetime):
        @classmethod
        def now(cls):
            return fixed_datetime

    monkeypatch.setattr("backend.services.reservation.datetime", MockDatetime)

    delete_reservation_response = client.delete(f"/reservations/{standard_reservation.id}")

    assert delete_reservation_response.status_code == 400
    assert delete_reservation_response.json()["detail"] == "Non puoi cancellare la prenotazione"

    