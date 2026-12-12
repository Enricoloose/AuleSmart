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

from backend.database.models import Lesson, Role, Room, User
from backend.exceptions.booking_exceptions import UnauthorizedRoleError
from backend.exceptions.lesson_exceptions import (
    LessonNotFoundError,
    MaxDurationLessonError,
    MinDurationLessonError,
    OverLappingRoomLesson,
    OverLappingTimeLesson,
    TimeDeleteError,
    UnauthorizedDeleteError,
)
from backend.services.lesson import LessonArchive, LessonService
from backend.services.lesson import MIN_LESSON_DURATION, MAX_LESSON_DURATION


def test_success_to_create_lesson(standard_teacher,room_with_standard_capacity,not_started_lesson) -> None:

    service = LessonService()

    created_lesson = service.create(teacher=standard_teacher, lesson=not_started_lesson, room_id=room_with_standard_capacity.id)

    assert created_lesson.id == not_started_lesson.id
    assert created_lesson.start_time == not_started_lesson.start_time
    assert created_lesson.end_time == not_started_lesson.end_time
    assert created_lesson.teacher_id == not_started_lesson.teacher_id
    assert created_lesson.room_id == not_started_lesson.room_id
    assert created_lesson.name == not_started_lesson.name
    assert len(service.existing_lesson) == 1

def test_only_teacher_create_lesson(room_with_standard_capacity,standard_student, not_started_lesson) -> None:

    service = LessonService()

    with pytest.raises(UnauthorizedRoleError):
        service.create(teacher=standard_student,lesson=not_started_lesson, room_id=room_with_standard_capacity.id)

    assert len(service.existing_lesson) == 0

@given(
        duration_in_minutes = st.integers(min_value=-360, max_value=420)
)
def test_invalid_lesson_duration(duration_in_minutes) -> None:

    room = Room(id=1, name="Aula5", capacity=30)
    teacher = User(id=1, email="pino.vedi@edu.it", hashed_password="psw", name="Pino", surname="Verdi", role=Role.TEACHER)
    
    lesson_start_time = datetime.now()
    lesson_end_time = lesson_start_time + timedelta(minutes=duration_in_minutes)

    lesson = Lesson(1,"Deep Learning", start_time=lesson_start_time, end_time=lesson_end_time, teacher_id=teacher.id, room_id=room.id)

    service = LessonService()

    integer_min_lesson_duration = int(((MIN_LESSON_DURATION.total_seconds())/60))
    integer_max_lesson_duration = int(((MAX_LESSON_DURATION.total_seconds())/60))


    if (duration_in_minutes < integer_min_lesson_duration):
        with pytest.raises(MinDurationLessonError):
            service.create(teacher=teacher, lesson=lesson, room_id=lesson.room_id)
        assert len(service.existing_lesson) == 0
    elif (duration_in_minutes > integer_max_lesson_duration):
        with pytest.raises(MaxDurationLessonError):
            service.create(teacher=teacher, lesson=lesson, room_id=lesson.room_id)
        assert len(service.existing_lesson) == 0
    else:
        service.create(teacher=teacher, lesson=lesson, room_id=lesson.room_id)
        assert len(service.existing_lesson) == 1

    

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

def test_create_time_overlap_lesson(room_with_standard_capacity,standard_teacher,not_started_lesson, overlap_start_time, overlap_end_time) -> None:

    #not_started_lesson inizia fra un'ora e finisce fra 2 ore
    existing_lesson = not_started_lesson

    service = LessonService()

    existing_lesson = service.create(teacher=standard_teacher, lesson=not_started_lesson, room_id=not_started_lesson.id)

    base_start_time = not_started_lesson.start_time

    overlap_lesson_start_time = base_start_time + timedelta(minutes=overlap_start_time)
    overlap_lesson_end_time = overlap_lesson_start_time + timedelta(minutes=overlap_end_time)


    overlap_lesson = Lesson(id=2,name="Fondamenti di Informatica", start_time=overlap_lesson_start_time, end_time=overlap_lesson_end_time, teacher_id=standard_teacher.id, room_id=room_with_standard_capacity.id)
    teacher_2 = User(id=2,email="prova2@gmail.com",hashed_password="str",name="Marco",surname="Rossi",role=Role.TEACHER)


    with pytest.raises(OverLappingTimeLesson):
        service.create(teacher=teacher_2,lesson=overlap_lesson,room_id=room_with_standard_capacity.id)

    assert existing_lesson.id == not_started_lesson.id
    assert existing_lesson.name == not_started_lesson.name
    assert existing_lesson.start_time == not_started_lesson.start_time
    assert existing_lesson.end_time == not_started_lesson.end_time
    assert existing_lesson.teacher_id == not_started_lesson.teacher_id
    assert existing_lesson.room_id == not_started_lesson.room_id
    assert len(service.existing_lesson) == 1

@pytest.mark.parametrize(
        "duration_in_minutes",
        [
            (60),
            (150),
        ]
        
)
def test_edge_case_lesson_duration(room_with_standard_capacity,standard_teacher, duration_in_minutes) -> None:

    edge_start_time = datetime.now() + timedelta(days=1)
    edge_end_time = edge_start_time + timedelta(minutes=duration_in_minutes)
    edge_lesson = Lesson(id=1,name="Deep Learning", start_time=edge_start_time, end_time=edge_end_time, teacher_id=standard_teacher.id, room_id=room_with_standard_capacity.id)

    service = LessonService()

    created_lesson = service.create(teacher=standard_teacher,lesson=edge_lesson, room_id=edge_lesson.room_id)

    assert created_lesson.id == edge_lesson.id
    assert created_lesson.start_time == edge_lesson.start_time
    assert created_lesson.end_time == edge_lesson.end_time
    assert created_lesson.teacher_id == edge_lesson.teacher_id


def test_create_room_overlap_lesson(standard_teacher) -> None:

    #stesso prof che crea due lezioni in due stanze diverse 

    room_1 = Room(id=1,name="Aula5",capacity=50)
    room_2 = Room(id=2,name="Aula3",capacity=30)

    common_start_time = datetime.now() + timedelta(days=1)
    common_end_time = common_start_time + timedelta(hours=2)

    lesson_1 = Lesson(id=1,name="Deep Learning", start_time=common_start_time, end_time=common_end_time, teacher_id=standard_teacher.id, room_id=room_1.id)
    lesson_2 = Lesson(id=2,name="Fondamenti di Informatica", start_time=common_start_time,end_time=common_end_time,teacher_id=standard_teacher.id,room_id=room_2.id)

    service = LessonService()

    existing_lesson = service.create(teacher=standard_teacher, lesson=lesson_1, room_id=lesson_1.id)

    with pytest.raises(OverLappingRoomLesson):
        service.create(teacher=standard_teacher, lesson=lesson_2,room_id=room_2.id)

    assert existing_lesson.id == lesson_1.id
    assert existing_lesson.name == lesson_1.name
    assert existing_lesson.start_time == lesson_1.start_time
    assert existing_lesson.end_time == lesson_1.end_time
    assert existing_lesson.teacher_id == lesson_1.teacher_id
    assert existing_lesson.room_id == lesson_1.room_id
    assert len(service.existing_lesson) == 1

def test_success_to_delete_lesson(standard_teacher, room_with_standard_capacity) -> None:

    #un professore ha due lezioni e ne cancella una
    lesson_1_start_time = datetime.now() + timedelta(days=1)
    lesson_2_end_time = lesson_1_start_time + timedelta(hours=2)

    lesson_1 = Lesson(id=1,name="Deep Learning", start_time=lesson_1_start_time, end_time=lesson_2_end_time, teacher_id=standard_teacher.id, room_id=room_with_standard_capacity.id)

    no_overlapping_start_time = lesson_1.end_time + timedelta(hours=1)
    no_overlapping_end_time = no_overlapping_start_time + timedelta(hours=2)

    lesson_2 = Lesson(id=2,name="Fondamenti di Informatica", start_time=no_overlapping_start_time,end_time=no_overlapping_end_time,teacher_id=standard_teacher.id,room_id=room_with_standard_capacity.id)

    service = LessonService()

    service.create(teacher=standard_teacher,lesson=lesson_1,room_id=lesson_1.room_id)
    service.create(teacher=standard_teacher, lesson=lesson_2,room_id=lesson_2.room_id)

    service.delete(lesson=lesson_2, teacher=standard_teacher)

    existing_lesson = service.existing_lesson[0] if service.existing_lesson else None

    assert existing_lesson.id == lesson_1.id
    assert existing_lesson.name == lesson_1.name
    assert existing_lesson.start_time == lesson_1.start_time
    assert existing_lesson.end_time == lesson_1.end_time
    assert existing_lesson.teacher_id == lesson_1.teacher_id
    assert existing_lesson.room_id == lesson_1.room_id
    assert len(service.existing_lesson) == 1
    #facevo solo l'assert sulla le lezioni esistenti, ma non controllo se su lesson archive la lezione non ce
    assert service.lesson_archive.get_by_id(lesson_id=lesson_2.id) is None


def test_delete_not_own_lesson(room_with_standard_capacity) -> None:

    #docente 1 non può cancellare una lezione di docente 2, indipendetemente da sovrapposizioni temporali o di aula

    teacher_1 = User(id=1,email="prova1@gmail.com",hashed_password="psw1",name="Enrico",surname="Danieli",role=Role.TEACHER)
    teacher_2 = User(id=2,email="prova2@gmail.com",hashed_password="psw2",name="Mario",surname="Rossi",role=Role.TEACHER)

    lesson_1_start_time = datetime.now() + timedelta(days=1)
    lesson_2_end_time = lesson_1_start_time + timedelta(hours=2)
    lesson_1 = Lesson(id=1,name="Deep Learning",start_time=lesson_1_start_time,end_time=lesson_2_end_time,teacher_id=teacher_1.id,room_id=room_with_standard_capacity.id)

    service = LessonService(existing_lesson=[lesson_1])

    with pytest.raises(UnauthorizedDeleteError):
        service.delete(lesson=lesson_1, teacher=teacher_2)

def test_fail_to_delete_started_lesson(standard_teacher, room_with_standard_capacity, monkeypatch) -> None:

    fixed_datetime = datetime(2026,11,8,16,0,0)

    class MockDatetime(datetime):
        @classmethod
        def now(cls):
            return fixed_datetime

    monkeypatch.setattr("backend.services.lesson.datetime", MockDatetime)

    current_lesson_start_time = fixed_datetime
    current_lesson_end_time = current_lesson_start_time + timedelta(hours=2)

    current_lesson = Lesson(id=1,name='Deep Learning',start_time=current_lesson_start_time,end_time=current_lesson_end_time,teacher_id=standard_teacher.id,room_id=room_with_standard_capacity)

    service = LessonService()

    service.create(teacher=standard_teacher,lesson=current_lesson,room_id=room_with_standard_capacity.id)

    with pytest.raises(TimeDeleteError):
        service.delete(lesson=current_lesson,teacher=standard_teacher)

def test_fail_delete_not_existing_lesson(standard_teacher,room_with_standard_capacity,not_started_lesson) -> None:

    service = LessonService([not_started_lesson])

    not_existing_lesson = Lesson(id=2,name="Fondamenti di Informatica",start_time=datetime.now()+timedelta(minutes=30),end_time=datetime.now() + timedelta(hours=2),teacher_id=standard_teacher.id,room_id=room_with_standard_capacity.id)

    with pytest.raises(LessonNotFoundError):
        service.delete(lesson=not_existing_lesson,teacher=standard_teacher)

    assert len(service.existing_lesson) == 1


@given(
    random_lesson_id = st.integers(min_value=1,max_value=3)
)
def test_remove_from_empy_lesson_archive(random_lesson_id) -> None:

    empty_lesson_archive = LessonArchive()

    empty_lesson_archive.remove(random_lesson_id)


def test_init_lesson_archive_with_existing_lesson(not_started_lesson) -> None:

    service = LessonService(existing_lesson=[not_started_lesson])

    assert service.lesson_archive.get_by_id(not_started_lesson.id) == not_started_lesson


def test_init_explicit_lesson_archive(not_started_lesson):

    lesson_archive = LessonArchive(lessons=[not_started_lesson])
    service = LessonService(lesson_archive=lesson_archive)

    assert service.lesson_archive is lesson_archive


@pytest.mark.parametrize(
        "next_in_hours, previuos_in_hours, duration_in_hours",
        [
            (2,4,2),
            (-2,0,2)
        ]
)

def test_create_adjacent_lesson(room_with_standard_capacity, standard_teacher, next_in_hours, previuos_in_hours, duration_in_hours) -> None:

    lesson_1_start_time = datetime.now()
    lesson_1_end_time = lesson_1_start_time + timedelta(hours=duration_in_hours)

    lesson_1 = Lesson(id=1,name="Deep Learning",start_time=lesson_1_start_time, end_time=lesson_1_end_time, teacher_id=standard_teacher.id, room_id=room_with_standard_capacity.id)

    #con next_in_hours -> lez1 finisce quando inizia lez2
    #con previuso_in_hours -> lez1 inzia quando finisce lez2
    lesson_2_start_time = lesson_1_start_time + timedelta(hours=next_in_hours)
    lesson_2_end_time = lesson_1_start_time + timedelta(hours=previuos_in_hours)
    
    lesson_2 = Lesson(id=2,name="Informatica",start_time=lesson_2_start_time, end_time=lesson_2_end_time, teacher_id=standard_teacher.id, room_id=room_with_standard_capacity.id)

    service = LessonService()

    service.create(teacher=standard_teacher, lesson=lesson_1, room_id=lesson_1.room_id)
    service.create(teacher=standard_teacher, lesson=lesson_2, room_id=lesson_2.room_id)

    assert lesson_1 in service.existing_lesson
    assert lesson_2 in service.existing_lesson
    assert service.lesson_archive.get_by_id(lesson_1.id) == lesson_1
    assert service.lesson_archive.get_by_id(lesson_2.id) == lesson_2
    assert len(service.existing_lesson) == 2


