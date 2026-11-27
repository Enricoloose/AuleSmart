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

