
import os
from datetime import date, time, datetime
from pwdlib import PasswordHash
from sqlalchemy.exc import IntegrityError
password_hasher = PasswordHash.recommended()
from fastapi import Request
from dotenv import load_dotenv
from pathlib import Path
import secrets
import hashlib
from sqlalchemy import (
    String,
    Integer,
    Boolean,
    Date,
    Time,
    DateTime,
    ForeignKey,
    select
)

from sqlalchemy.sql import func

from sqlalchemy.orm import (
    DeclarativeBase,
    Mapped,
    mapped_column,
    relationship
)

from sqlalchemy.ext.asyncio import (
    create_async_engine,
    async_sessionmaker,
    AsyncSession
)



env_path = Path(__file__).resolve().parent / ".env"

load_dotenv(
    dotenv_path=env_path,
    override=True,
    encoding="utf-8-sig"
)

from urllib.parse import quote_plus

DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT", "4000")
DB_USERNAME = os.getenv("DB_USERNAME")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_DATABASE = os.getenv("DB_DATABASE", "barangay_appointment")

DATABASE_URL = (
    f"mysql+asyncmy://{quote_plus(DB_USERNAME)}:"
    f"{quote_plus(DB_PASSWORD)}@{DB_HOST}:{DB_PORT}/{DB_DATABASE}"
    if all([DB_HOST, DB_USERNAME, DB_PASSWORD])
    else os.getenv("DATABASE_URL")
)

admin_name = os.getenv("ADMIN_FULL_NAME")
admin_email = os.getenv("ADMIN_EMAIL")
admin_password = os.getenv("ADMIN_PASSWORD")

if not DATABASE_URL:
    raise ValueError("Database configuration is missing from environment variables")

engine = create_async_engine(
    DATABASE_URL,
    echo=False,
    connect_args={"ssl": True},
    pool_pre_ping=True
)




class Base(DeclarativeBase):
    pass



SessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)


class User(Base):
    __tablename__ = "users"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    full_name: Mapped[str] = mapped_column( String(100), nullable=False )
    email: Mapped[str] = mapped_column( String(100), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column( String(255), nullable=False )
    role: Mapped[str] = mapped_column( String(20), default="resident", nullable=False )
    is_active: Mapped[bool] = mapped_column( Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column( DateTime,server_default=func.now() )
    
    schedules: Mapped[list["Schedule"]] = relationship(back_populates="official")
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="resident")
    notifications: Mapped[list["Notification"]] = relationship(back_populates="user")
    api_keys: Mapped[list["APIKey"]] = relationship(back_populates="user")
    sessions: Mapped[list["UserSession"]] = relationship(back_populates="user") 

class Service(Base):
    __tablename__ = "services"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True  )
    name: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(String(500), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column( DateTime, server_default=func.now())

    appointments: Mapped[list["Appointment"]] = relationship(back_populates="service")

class Schedule(Base):
    __tablename__ = "schedules"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True )
    official_id: Mapped[int] = mapped_column( ForeignKey("users.id"), nullable=False )
    schedule_date: Mapped[date] = mapped_column( Date, nullable=False )
    start_time: Mapped[time] = mapped_column(Time, nullable=False)
    end_time: Mapped[time] = mapped_column(Time, nullable=False)
    max_appointments: Mapped[int] = mapped_column( Integer, default=10, nullable=False)
    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False )

    official: Mapped["User"] = relationship(back_populates="schedules")
    appointments: Mapped[list["Appointment"]] = relationship(back_populates="schedule")



class Appointment(Base):
    __tablename__ = "appointments"

    id: Mapped[int] = mapped_column( Integer, primary_key=True, autoincrement=True)
    resident_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    service_id: Mapped[int] = mapped_column( ForeignKey("services.id"), nullable=False)
    schedule_id: Mapped[int] = mapped_column(  ForeignKey("schedules.id"), nullable=False )
    status: Mapped[str] = mapped_column(String(20), default="pending", nullable=False)
    remarks: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(  DateTime, server_default=func.now() )
    updated_at: Mapped[datetime] = mapped_column( DateTime, server_default=func.now(), onupdate=func.now() )
        # APPOINTMENT RELATIONSHIPS
    resident: Mapped["User"] = relationship(back_populates="appointments")
    service: Mapped["Service"] = relationship(back_populates="appointments")
    schedule: Mapped["Schedule"] = relationship(back_populates="appointments")
    notifications: Mapped[list["Notification"]] = relationship(back_populates="appointment")

class Notification(Base):
    __tablename__ = "notifications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    appointment_id: Mapped[int | None] = mapped_column(ForeignKey("appointments.id"), nullable=True)
    message: Mapped[str] = mapped_column(String(500), nullable=False)
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    user: Mapped["User"] = relationship(back_populates="notifications")
    appointment: Mapped["Appointment | None"] = relationship(back_populates="notifications")


class APIKey(Base):
    __tablename__ = "api_keys"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    key_name: Mapped[str] = mapped_column(String(100), nullable=False)
    key_hash: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    # API KEY RELATIONSHIP
    user: Mapped["User"] = relationship(back_populates="api_keys")

class UserSession(Base):
    __tablename__ = "user_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    session_token_hash: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    # USER SESSION RELATIONSHIP
    user: Mapped["User"] = relationship(back_populates="sessions")

async def create_tables():
    async with engine.begin() as connection:
        await connection.run_sync(
            Base.metadata.create_all
        )

    


async def create_admin():
    async with SessionLocal() as session:

        statement = select(User).where(User.role == "admin")
        existing_admin = await session.scalar(statement)

        if existing_admin:
            return

        admin_name = os.getenv("ADMIN_FULL_NAME")
        admin_email = os.getenv("ADMIN_EMAIL")
        admin_password = os.getenv("ADMIN_PASSWORD")


        if not admin_name or not admin_email or not admin_password:
            raise ValueError("Admin credentials are missing from .env")

        statement = select(User).where(User.email == admin_email)
        existing_user = await session.scalar(statement)

        if existing_user:
            raise ValueError("Admin email is already used by another account")

        admin = User(
            full_name=admin_name,
            email=admin_email,
            password_hash=password_hasher.hash(admin_password),
            role="admin",
            is_active=True
        )

        session.add(admin)
        await session.commit()

        print("ADMIN ACCOUNT CREATED SUCCESSFULLY!")

async def get_db():

    async with SessionLocal() as session:

        yield session

async def get_users():
    async with SessionLocal() as session:
        statement = select(User)
        users = await session.scalars(statement)
        return users.all()


async def get_user(user_id):
    async with SessionLocal() as session:
        statement = select(User).where(
            User.id == user_id
        )

        user = await session.scalar(statement)

        if user is None:
            return None

        return user

async def insert_user(full_name, email, password):
    async with SessionLocal() as session:
        try:
            user = User(
                full_name=full_name,
                email=email,
                password_hash=password_hasher.hash(password),
                role="resident",
                is_active=True
            )

            session.add(user)

            await session.commit()
            await session.refresh(user)
            return user

        except IntegrityError:
            await session.rollback()
            raise

async def update_user(
    user_id,
    full_name=None,
    email=None,
    password=None,
    is_active=None
):
    async with SessionLocal() as session:
        user = await session.get(User, user_id)

        if user is None:
            return None

        if full_name is not None:
            user.full_name = full_name

        if email is not None:
            user.email = email

        if password is not None:
            user.password_hash = password_hasher.hash(password)

        if is_active is not None:
            user.is_active = is_active

        try:
            await session.commit()
            await session.refresh(user)
            return user

        except IntegrityError:
            await session.rollback()
            raise

async def delete_user(user_id):
    async with SessionLocal() as session:
        user = await session.get(User, user_id)
        if user is None:
            return False
        await session.delete(user)
        await session.commit()
        return True


async def insert_service(name, description=None):
    async with SessionLocal() as session:
        try:
            service = Service(
                name=name,
                description=description,
                is_active=True
            )

            session.add(service)
            await session.commit()
            await session.refresh(service)
            return service

        except IntegrityError:
            await session.rollback()
            raise


async def get_services():
    async with SessionLocal() as session:
        statement = select(Service)
        services = await session.scalars(statement)

        return services.all()


async def get_service(service_id):
    async with SessionLocal() as session:
        statement = select(Service).where(
            Service.id == service_id
        )
        service = await session.scalar(statement)
        if service is None:
            return None

        return service


async def update_service(
    service_id,
    name=None,
    description=None,
    is_active=None
):

    async with SessionLocal() as session:
        service = await session.get(Service, service_id)
        if service is None:
            return None
        if name is not None:
            service.name = name
        if description is not None:
            service.description = description
        if is_active is not None:
            service.is_active = is_active

        try:
            await session.commit()
            await session.refresh(service)

            return service

        except IntegrityError:
            await session.rollback()
            raise

async def delete_service(service_id):
    async with SessionLocal() as session:
        service = await session.get(Service, service_id)
        if service is None:
            return False
        await session.delete(service)

        try:
            await session.commit()
            return True

        except IntegrityError:
            await session.rollback()
            raise

async def insert_schedule(
    official_id,
    schedule_date,
    start_time,
    end_time,
    max_appointments=10
):

    async with SessionLocal() as session:
        schedule = Schedule(
            official_id=official_id,
            schedule_date=schedule_date,
            start_time=start_time,
            end_time=end_time,
            max_appointments=max_appointments,
            is_available=True
        )

        session.add(schedule)

        await session.commit()
        await session.refresh(schedule)
        return schedule

async def get_schedules():
    async with SessionLocal() as session:
        statement = select(Schedule)
        schedules = await session.scalars(statement)

        return schedules.all()

async def get_schedule(schedule_id):
    async with SessionLocal() as session:
        statement = select(Schedule).where(
            Schedule.id == schedule_id
        )
        schedule = await session.scalar(statement)
        if schedule is None:
            return None

        return schedule

async def update_schedule(
    schedule_id,
    schedule_date=None,
    start_time=None,
    end_time=None,
    max_appointments=None,
    is_available=None
):

    async with SessionLocal() as session:
        schedule = await session.get(Schedule, schedule_id)
        if schedule is None:
            return None
        if schedule_date is not None:
            schedule.schedule_date = schedule_date
        if start_time is not None:
            schedule.start_time = start_time
        if end_time is not None:
            schedule.end_time = end_time
        if max_appointments is not None:
            schedule.max_appointments = max_appointments
        if is_available is not None:
            schedule.is_available = is_available
        await session.commit()
        await session.refresh(schedule)

        return schedule


async def delete_schedule(schedule_id):
    async with SessionLocal() as session:
        schedule = await session.get(Schedule, schedule_id)
        if schedule is None:
            return False
        await session.delete(schedule)
        try:
            await session.commit()
            return True

        except IntegrityError:
            await session.rollback()
            raise

async def insert_appointment(
    resident_id,
    service_id,
    schedule_id,
    remarks=None
):
    async with SessionLocal() as session:

        resident = await session.get(User, resident_id)

        if resident is None or resident.role != "resident":
            return "RESIDENT_NOT_FOUND"

        if not resident.is_active:
            return "RESIDENT_INACTIVE"

        service = await session.get(Service, service_id)

        if service is None or not service.is_active:
            return "SERVICE_NOT_FOUND"

        schedule = await session.get(Schedule, schedule_id)

        if schedule is None:
            return "SCHEDULE_NOT_FOUND"

        if not schedule.is_available:
            return "SCHEDULE_NOT_AVAILABLE"

        # CHECK DUPLICATE BOOKING
        duplicate_statement = select(Appointment).where(
            Appointment.resident_id == resident_id,
            Appointment.service_id == service_id,
            Appointment.schedule_id == schedule_id,
            Appointment.status.notin_(["cancelled", "rejected"])
        )

        duplicate = await session.scalar(duplicate_statement)

        if duplicate:
            return "DUPLICATE_BOOKING"

        # CHECK SCHEDULE CAPACITY
        statement = select(func.count()).select_from(
            Appointment
        ).where(
            Appointment.schedule_id == schedule_id,
            Appointment.status.notin_(["cancelled", "rejected"])
        )

        appointment_count = await session.scalar(statement)

        if appointment_count >= schedule.max_appointments:
            return "SCHEDULE_FULL"

        # CREATE APPOINTMENT
        appointment = Appointment(
            resident_id=resident_id,
            service_id=service_id,
            schedule_id=schedule_id,
            status="pending",
            remarks=remarks
        )

        session.add(appointment)

        await session.commit()
        await session.refresh(appointment)

        return appointment

async def get_appointments():
    async with SessionLocal() as session:
        statement = select(Appointment)
        appointments = await session.scalars(statement)

        return appointments.all()

async def get_appointment(appointment_id):
    async with SessionLocal() as session:
        statement = select(Appointment).where(
            Appointment.id == appointment_id
        )
        appointment = await session.scalar(statement)
        if appointment is None:
            return None
        
        return appointment

async def update_appointment(appointment_id, status=None, remarks=None):
    async with SessionLocal() as session:
        appointment = await session.get(Appointment, appointment_id)

        if appointment is None:
            return None

        if status is not None:
            appointment.status = status

        if remarks is not None:
            appointment.remarks = remarks

        await session.commit()
        await session.refresh(appointment)

        return appointment
async def delete_appointment(appointment_id):
    async with SessionLocal() as session:
        appointment = await session.get(Appointment, appointment_id)

        if appointment is None:
            return False

        await session.delete(appointment)
        await session.commit()

        return True
    
async def insert_notification(
    user_id,
    message,
    appointment_id=None
):
    async with SessionLocal() as session:
        user = await session.get(User, user_id)
        if user is None:
            return "USER_NOT_FOUND"
        
        if appointment_id is not None:
            appointment = await session.get(
                Appointment, appointment_id
            )
            if appointment is None:
                return "APPOINTMENT_NOT_FOUND"
        # CREATE NOTIFICATION
        notification = Notification(
            user_id=user_id,
            appointment_id=appointment_id,
            message=message,
            is_read=False
        )
        session.add(notification)
        await session.commit()
        await session.refresh(notification)

        return notification

   
async def get_notifications():
    async with SessionLocal() as session:
        statement = select(Notification)
        notifications = await session.scalars(statement)

        return notifications.all()

async def get_notification(notification_id):
    async with SessionLocal() as session:
        statement = select(Notification).where(
            Notification.id == notification_id
        )
        notification = await session.scalar(statement)
        if notification is None:
            return None

        return notification

async def update_notification(
    notification_id,
    message=None,
    is_read=None
):
    async with SessionLocal() as session:
        notification = await session.get(
            Notification, notification_id
        )
        if notification is None:
            return None
        if message is not None:
            notification.message = message
        if is_read is not None:
            notification.is_read = is_read
        await session.commit()
        await session.refresh(notification)

        return notification

  
async def delete_notification(notification_id):
    async with SessionLocal() as session:
        notification = await session.get(
            Notification, notification_id
        )
        if notification is None:
            return False
        await session.delete(notification)
        await session.commit()

        return True


 
async def insert_api_key(user_id, key_name):
    async with SessionLocal() as session:

       
        user = await session.get(User, user_id)
        if user is None:
            return "USER_NOT_FOUND"
        api_key = secrets.token_urlsafe(32)
        key_hash = hashlib.sha256(
            api_key.encode()
        ).hexdigest()
        new_key = APIKey(
            user_id=user_id,
            key_name=key_name,
            key_hash=key_hash,
            is_active=True
        )
        session.add(new_key)
        await session.commit()
        await session.refresh(new_key)
     
        return {
            "id": new_key.id,
            "key_name": new_key.key_name,
            "api_key": api_key
        }

async def get_api_keys():
    async with SessionLocal() as session:
        statement = select(APIKey)
        api_keys = await session.scalars(statement)
        return api_keys.all()

async def get_api_key(api_key_id):
    async with SessionLocal() as session:
        statement = select(APIKey).where(
            APIKey.id == api_key_id
        )
        api_key = await session.scalar(statement)
        if api_key is None:
            return None
        return api_key

    # UPDATE API KEY

async def update_api_key(
    api_key_id,
    key_name=None,
    is_active=None
):
    async with SessionLocal() as session:
        api_key = await session.get(APIKey, api_key_id)
        if api_key is None:
            return None
        if key_name is not None:
            api_key.key_name = key_name
        if is_active is not None:
            api_key.is_active = is_active
        await session.commit()
        await session.refresh(api_key)

        return api_key


async def delete_api_key(api_key_id):
    async with SessionLocal() as session:
        api_key = await session.get(APIKey, api_key_id)
        if api_key is None:
            return False

        await session.delete(api_key)
        await session.commit()
        return True


if __name__ == "__main__":

    import asyncio

    asyncio.run(create_tables())
