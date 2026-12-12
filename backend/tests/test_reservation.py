from datetime import datetime, timedelta

import pytest
from common_fixture import (
    not_started_lesson,
    room_with_standard_capacity,
    standard_student,
    standard_teacher,
)
from hypothesis import given
from hypothesis import strategies as st

from backend.database.models import Lesson, Reservation, Role, Room, User
from backend.exceptions.booking_exceptions import (
    DeleteReservationError,
    DoubleBookingError,
    ExpiredLessonError,
    OverbookingError,
    ReservationNotFoundError,
    UnauthorizedRoleError,
)
from backend.exceptions.lesson_exceptions import OverLappingTimeLesson
from backend.services.lesson import LessonArchive
from backend.services.reservation import BookingService


def test_success_booking_to_lesson(not_started_lesson) -> None:

    room = Room(id=1,name="Aula5",capacity=50)

    #la capacità dell'aula è un valore statico, dopo per calcolare la capacità rimanente controllo le iscrizioni con la capacità dell'aula
    student_1 = User(id=1,email="mario.rossi@edu.unife.it",hashed_password="psw",name="Mario",surname="Rossi",role=Role.STUDENT)
    student_2 = User(id=2,email="pino.vedi@edu.unife.it",hashed_password="psw",name="Pino",surname="Verdi",role=Role.STUDENT)

    service = BookingService()

    reservation_1 = service.book(student=student_1, lesson=not_started_lesson, room=room)
    reservation_2 = service.book(student=student_2, lesson=not_started_lesson, room=room)


    assert reservation_1.id == 1
    assert reservation_1.student_id == student_1.id
    assert reservation_1.lesson_id == not_started_lesson.id
    assert isinstance(reservation_1.created_at,datetime)
    assert reservation_2.id == 2
    assert reservation_2.student_id == student_2.id
    assert reservation_2.lesson_id == not_started_lesson.id
    assert isinstance(reservation_2.created_at,datetime)
    assert len(service.reservation) == 2


def test_booking_to_full_lesson(not_started_lesson) -> None:

    room_without_capacity = Room(id=1,name="Aula3",capacity=2)

    student_1 = User(id=1,email="gianni.gialli@edu.unife.it",hashed_password="psw",name="Gianni",surname="Gialli",role=Role.STUDENT)
    student_2 = User(id=2,email="pino.vedi@edu.unife.it",hashed_password="psw",name="Pino",surname="Verdi",role=Role.STUDENT)
    student_3 = User(id=3,email="mario.rossi@edu.unife.it",hashed_password="psw",name="Mario",surname="Rossi",role=Role.STUDENT)

    service = BookingService()

    res_1 = service.book(student=student_1, lesson=not_started_lesson, room=room_without_capacity)
    res_2 = service.book(student=student_2, lesson=not_started_lesson, room=room_without_capacity)


    with pytest.raises(OverbookingError):
        service.book(student=student_3, lesson=not_started_lesson, room=room_without_capacity)

    assert len(service.reservation) == 2
    assert student_1.id == res_1.student_id
    assert student_2.id == res_2.student_id
    assert student_3.id not in service.reservation


def test_double_booking_to_lesson(not_started_lesson, room_with_standard_capacity,standard_student) -> None:

    reservation = Reservation(id=1,student_id=standard_student.id,lesson_id=not_started_lesson.id,created_at=datetime.now())
    service = BookingService([reservation])

    with pytest.raises(DoubleBookingError):
       service.book(student=standard_student, lesson=not_started_lesson, room=room_with_standard_capacity)

    assert len(service.reservation) == 1


def test_booking_to_overlapping_lesson(standard_student,standard_teacher) -> None:
    #voglio impedire che uno studente si possa iscrivere a due lezioni diverse ma che combaciano con gli orari (stessi orari ma aule diverse)

    room_1 = Room(id=1, name="Aula5", capacity=25)
    room_2 = Room(id=2, name="Aula3", capacity=50)

    teacher_2 = User(id=standard_teacher.id+1, email="pino.vedi@edu.it", hashed_password="psw", name="Pino", surname="Verdi", role=Role.TEACHER)

    overlap_start_time = datetime.now() + timedelta(hours=1)
    overlap_end_time = overlap_start_time + timedelta(hours=2)

    lesson_1 = Lesson(id=1,name="Deep Learning", start_time=overlap_start_time, end_time=overlap_end_time, teacher_id=standard_teacher.id, room_id=room_1.id)
    lesson_2 = Lesson(id=2, name="Fondamenti di informatica", start_time=overlap_start_time, end_time=overlap_end_time, teacher_id=teacher_2.id, room_id=room_2.id)


    service = BookingService()

    #prima prenotazione
    service.book(student=standard_student,lesson=lesson_1,room=room_1)

    #seconda prenotazione
    with pytest.raises(OverLappingTimeLesson):
        service.book(student=standard_student,lesson=lesson_2,room=room_2)

    first_reservation = service.reservation[0] if service.reservation else None
    
    assert first_reservation.id == standard_student.id
    assert first_reservation.lesson_id == lesson_1.id
    assert len(service.reservation) == 1



def test_teacher_booking_to_lesson(not_started_lesson, room_with_standard_capacity, standard_student) -> None:

    teacher = User(id=standard_student.id+1, email="pino.vedi@edu.it", hashed_password="psw", name="Pino", surname="Verdi", role=Role.TEACHER)

    service = BookingService()

    with pytest.raises(UnauthorizedRoleError):
        service.book(student=teacher, lesson=not_started_lesson, room=room_with_standard_capacity)


def test_booking_to_started_lesson(monkeypatch, standard_teacher, standard_student) -> None:

    room = Room(id=1,name="Aula5",capacity=50)

    fixed_datetime = datetime(2026,11,14,16,0,0)

    class MockDatetime(datetime):
        @classmethod
        def now(cls):
            return fixed_datetime

    monkeypatch.setattr("backend.services.reservation.datetime", MockDatetime)

    #Mi serve creare una lezione nel passato 
    past_start_time = fixed_datetime
    past_end_time = past_start_time + timedelta(hours=2)
    
    past_lesson = Lesson(id=1,name="Deep Learning",start_time=past_start_time,end_time=past_end_time,teacher_id=standard_teacher.id,room_id=room.id)

    service = BookingService()

    with pytest.raises(ExpiredLessonError):
        service.book(student=standard_student, lesson=past_lesson, room=room)

@given(
        minutes_to_start_time = st.integers(min_value=0,max_value=29)
)

def test_delete_already_started_lesson(minutes_to_start_time) -> None:

    future_start_time = datetime.now() + timedelta(minutes=minutes_to_start_time)
    future_end_time = future_start_time + timedelta(hours=2)
    future_lesson = Lesson(id=2,name="Fondamenti di Informatica", start_time=future_start_time, end_time=future_end_time, teacher_id=2, room_id=1)

    student = User(id=1,email="pino.vedi@edu.unife.it",hashed_password="psw",name="Pino",surname="Verdi",role=Role.STUDENT)

    service = BookingService()

    with pytest.raises(DeleteReservationError):
        service.delete(student_id=student.id,lesson=future_lesson)


def test_success_to_delete_reservation(standard_teacher, standard_student, room_with_standard_capacity, monkeypatch) -> None:

    fixed_datetime = datetime(2026,11,14,10,0,0)
        
    class MockDatetime(datetime):
        @classmethod
        def now(cls):
            return fixed_datetime

    monkeypatch.setattr("backend.services.reservation.datetime", MockDatetime)

    lesson_start_time = fixed_datetime + timedelta(minutes=30)
    lesson_end_time = lesson_start_time + timedelta(hours=1)
    lesson = Lesson(id=1,name="Deep Learning", start_time=lesson_start_time, end_time=lesson_end_time, teacher_id=standard_teacher.id, room_id=room_with_standard_capacity.id)

    service = BookingService()

    service.book(student=standard_student,lesson=lesson,room=room_with_standard_capacity)

    service.delete(standard_student.id, lesson=lesson)

    assert len(service.reservation) == 0

def test_delete_non_existing_reservation(not_started_lesson,standard_student, room_with_standard_capacity) -> None:
    
    service = BookingService()

    service.book(student=standard_student, lesson=not_started_lesson, room=room_with_standard_capacity)

    with pytest.raises(ReservationNotFoundError):
        service.delete(student_id=999, lesson=not_started_lesson)

    assert len(service.reservation) == 1

#definisco la strategia prima cosi posso mettere l'id univoco negli student generati
student_strategy = st.builds(
    User,
    id=st.integers(min_value=1,max_value=500),
    email = st.emails(),
    hashed_password = st.text(min_size=8),
    name = st.text(min_size=4, max_size=20),
    surname = st.text(min_size=4, max_size=20),
    role = st.just(Role.STUDENT)
)

@given(
    random_students_list = st.lists(student_strategy,min_size=1,max_size=30,unique_by=lambda x: x.id)
)
def test_random_bookings_and_cancellations(random_students_list) -> None:

    room = Room(id=1,name="Aula4", capacity=50)

    service = BookingService()
    expected_booking = 0

    lesson_start_time = datetime.now() + timedelta(hours=1)
    lesson_end_time = lesson_start_time + timedelta(hours=2)
    lesson = Lesson(id=1,name="Deep Learning", start_time=lesson_start_time, end_time=lesson_end_time,teacher_id=1,room_id=room.id)

    for student in random_students_list:
        service.book(student=student, lesson=lesson, room=room)
        expected_booking += 1

    assert len(service.reservation) == expected_booking

    for student in random_students_list:
        service.delete(student_id=student.id, lesson=lesson)

    assert len(service.reservation) == 0

@given(
        number_of_attemps = st.integers(min_value=2, max_value=50)
)
def test_multiple_double_booking(number_of_attemps) -> None:

    room = Room(id=1,name="Aula4", capacity=50)

    service = BookingService()

    lesson_start_time = datetime.now() + timedelta(hours=1)
    lesson_end_time = lesson_start_time + timedelta(hours=2)
    lesson = Lesson(id=1,name="Deep Learning", start_time=lesson_start_time, end_time=lesson_end_time,teacher_id=1,room_id=room.id)

    student = User(id=1,email="pino.vedi@edu.unife.it",hashed_password="psw",name="Pino",surname="Verdi",role=Role.STUDENT)

    service.book(student=student, lesson=lesson, room=room)

    for _ in range(number_of_attemps):
        with pytest.raises(DoubleBookingError):
            service.book(student=student, lesson=lesson, room=room)

    assert len(service.reservation) == 1


def test_init_lesson_archive(not_started_lesson) -> None:

    lesson_archive = LessonArchive(lessons=[not_started_lesson])

    service = BookingService(lesson_archive=lesson_archive)

    assert service.lesson_archive is lesson_archive


@pytest.mark.parametrize(
    "next_in_hours, previuos_in_hours",
        [
            (-2,0),
            (2,4)
        ]
)

def test_booking_to_adjacent_lesson(standard_student, room_with_standard_capacity, monkeypatch, standard_teacher, next_in_hours, previuos_in_hours) -> None:

    fixed_datetime = datetime(2026,11,14,10,0,0)
    
    class MockDatetime(datetime):
        @classmethod
        def now(cls):
            return fixed_datetime

    monkeypatch.setattr("backend.services.reservation.datetime", MockDatetime)

    lesson_1_start_time = fixed_datetime + timedelta(hours=4)
    lesson_1_end_time = lesson_1_start_time + timedelta(hours=2)
    lesson_1 = Lesson(id=1,name="Deep Learning", start_time=lesson_1_start_time, end_time=lesson_1_end_time,teacher_id=standard_teacher.id,room_id=room_with_standard_capacity.id)

    lesson_2_start_time = lesson_1_start_time + timedelta(hours=next_in_hours)
    lesson_2_end_time = lesson_1_start_time + timedelta(hours=previuos_in_hours)
    lesson_2 = Lesson(id=2,name="Informatica", start_time=lesson_2_start_time, end_time=lesson_2_end_time,teacher_id=standard_teacher.id,room_id=room_with_standard_capacity.id)

    service = BookingService()

    res_1 = service.book(student=standard_student, lesson=lesson_1, room=room_with_standard_capacity)
    res_2 = service.book(student=standard_student, lesson=lesson_2, room=room_with_standard_capacity)

    assert res_1 in service.reservation
    assert res_2 in service.reservation
    assert len(service.reservation) == 2
    

@given(
    random_students_list = st.lists(student_strategy,min_size=1,max_size=100,unique_by=lambda x: x.id),
    room_capacity = st.integers(min_value=1, max_value=50)
)
def test_avoid_overbooking(random_students_list, room_capacity) -> None:

    room = Room(id=1,name="Aula5",capacity=room_capacity)

    teacher = User(id=1, email="pino.vedi@edu.it", hashed_password="psw", name="Pino", surname="Verdi", role=Role.TEACHER)

    lesson_start_time = datetime.now() + timedelta(hours=1)
    lesson_end_time = lesson_start_time + timedelta(hours=2)
    lesson = Lesson(id=1,name="Deep Learning", start_time=lesson_start_time, end_time=lesson_end_time,teacher_id=teacher.id,room_id=room.id)

    service = BookingService()

    booking_counter = 0

    for student in random_students_list:
        if (booking_counter < room_capacity):
            booking_counter += 1
            service.book(student=student, lesson=lesson, room=room)
        else:
            with pytest.raises(OverbookingError):
                service.book(student=student, lesson=lesson, room=room)

    assert len(service.reservation) <= room_capacity
    assert booking_counter <= room_capacity



    
