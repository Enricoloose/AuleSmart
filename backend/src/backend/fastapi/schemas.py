from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_serializer

from backend.database.models import Role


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
