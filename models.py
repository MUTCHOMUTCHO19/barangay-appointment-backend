
from pydantic import BaseModel, Field, EmailStr, ConfigDict
from typing import Optional
from datetime import date, time, datetime

class User(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)
class UpdateUser(BaseModel):
    full_name: Optional[str] = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    email: Optional[EmailStr] = None

    password: Optional[str] = Field(
        default=None,
        min_length=8,
        max_length=100
    )

    is_active: Optional[bool] = None
class Service(BaseModel):
    name: str = Field(min_length=3, max_length=100)
    description: Optional[str] = None


class UpdateService(BaseModel):
    name: Optional[str] = Field(default=None, min_length=3, max_length=100)
    description: Optional[str] = None
    is_active: Optional[bool] = None

class Schedule(BaseModel):
    official_id: int
    schedule_date: date
    start_time: time
    end_time: time
    max_appointments: int = Field(default=10, ge=1)

class UpdateSchedule(BaseModel):
    schedule_date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    max_appointments: Optional[int] = Field(default=None, ge=1)
    is_available: Optional[bool] = None

class Appointment(BaseModel):
    resident_id: int
    service_id: int
    schedule_id: int
    remarks: Optional[str] = None

class UpdateAppointment(BaseModel):
    status: Optional[str] = Field(
        default=None,
        pattern="^(pending|approved|rejected|completed)$"
    )
    remarks: Optional[str] = None

class Notification(BaseModel):
    user_id: int
    appointment_id: Optional[int] = None
    message: str = Field(min_length=1, max_length=255)


class UpdateNotification(BaseModel):
    is_read: Optional[bool] = None

class APIKey(BaseModel):
    user_id: int
    key_name: str = Field(min_length=3, max_length=100)


class UpdateAPIKey(BaseModel):
    key_name: Optional[str] = Field(
        default=None,
        min_length=3,
        max_length=100
    )
    is_active: Optional[bool] = None


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    full_name: str
    email: EmailStr
    role: str
    is_active: bool


# LOGIN SCHEMA

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=100)

    # SERVICE RESPONSE SCHEMA
class ServiceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: Optional[str] = None
    is_active: bool
    created_at: datetime

    # SCHEDULE RESPONSE SCHEMA
class ScheduleResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    official_id: int
    schedule_date: date
    start_time: time
    end_time: time
    max_appointments: int
    is_available: bool

    # APPOINTMENT RESPONSE SCHEMA
class AppointmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    resident_id: int
    service_id: int
    schedule_id: int
    status: str
    remarks: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    # NOTIFICATION RESPONSE SCHEMA
class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    appointment_id: Optional[int] = None
    message: str
    is_read: bool
    created_at: datetime

    # API KEY RESPONSE SCHEMA
class APIKeyResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    key_name: str
    is_active: bool
    created_at: datetime

    # USER SESSION RESPONSE SCHEMA
class UserSessionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    expires_at: datetime
    is_active: bool
    created_at: datetime

class ServiceListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    services: list[ServiceResponse]

class ScheduleListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    schedules: list[ScheduleResponse]

class AppointmentListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    appointments: list[AppointmentResponse]

class NotificationListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    notifications: list[NotificationResponse]

class APIKeyListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    api_keys: list[APIKeyResponse]

class UserListResponse(BaseModel):
    total: int
    skip: int
    limit: int
    users: list[UserResponse]