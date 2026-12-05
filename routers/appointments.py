
from fastapi import APIRouter, HTTPException, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from models import Appointment, UpdateAppointment,AppointmentResponse, AppointmentListResponse
from dbEngine import (
    get_db,
    Appointment as AppointmentModel,
    insert_appointment,
    get_appointment,
    update_appointment,
    delete_appointment
)
from dependencies import (
    get_current_user,
    get_current_admin,
    UserModel
)

router = APIRouter(
    prefix="/appointments",
    tags=["Appointments"]
)


# CREATE APPOINTMENT - RESIDENT ONLY

@router.post("", status_code=201)
async def create_appointment(
    appointment: Appointment,
    current_user: UserModel = Depends(get_current_user)
):
    if current_user.role != "resident":
        raise HTTPException(
            status_code=403,
            detail="Only residents can create appointments"
        )

    result = await insert_appointment(
        resident_id=current_user.id,
        service_id=appointment.service_id,
        schedule_id=appointment.schedule_id,
        remarks=appointment.remarks
    )

    if result == "RESIDENT_NOT_FOUND":
        raise HTTPException(status_code=404, detail="Resident not found")
    if result == "RESIDENT_INACTIVE":
        raise HTTPException(status_code=400, detail="Resident account is inactive")
    if result == "SERVICE_NOT_FOUND":
        raise HTTPException(status_code=404, detail="Service not found or inactive")
    if result == "SCHEDULE_NOT_FOUND":
        raise HTTPException(status_code=404, detail="Schedule not found")
    if result == "SCHEDULE_NOT_AVAILABLE":
        raise HTTPException(status_code=400, detail="Schedule is not available")
    if result == "SCHEDULE_FULL":
        raise HTTPException(status_code=400, detail="Schedule has reached its maximum appointments")

    return {
        "message": "Appointment created successfully!",
        "appointment_id": result.id
    }


# GET ALL APPOINTMENTS - SEARCH, FILTER, PAGINATION
@router.get("", response_model=AppointmentListResponse)
async def get_all_appointments(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    resident_id: int | None = None,
    service_id: int | None = None,
    schedule_id: int | None = None,
    status: str | None = None,
    current_user: UserModel = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    statement = select(AppointmentModel)
    count_statement = select(func.count()).select_from(AppointmentModel)

    # RESIDENT CAN ONLY VIEW OWN APPOINTMENTS
    if current_user.role != "admin":
        statement = statement.where(
            AppointmentModel.resident_id == current_user.id
        )
        count_statement = count_statement.where(
            AppointmentModel.resident_id == current_user.id
        )

    # FILTER BY RESIDENT - ADMIN ONLY
    elif resident_id is not None:
        statement = statement.where(
            AppointmentModel.resident_id == resident_id
        )
        count_statement = count_statement.where(
            AppointmentModel.resident_id == resident_id
        )

    # FILTER BY SERVICE
    if service_id is not None:
        statement = statement.where(
            AppointmentModel.service_id == service_id
        )
        count_statement = count_statement.where(
            AppointmentModel.service_id == service_id
        )

    # FILTER BY SCHEDULE
    if schedule_id is not None:
        statement = statement.where(
            AppointmentModel.schedule_id == schedule_id
        )
        count_statement = count_statement.where(
            AppointmentModel.schedule_id == schedule_id
        )

    # FILTER BY STATUS
    if status:
        statement = statement.where(
            AppointmentModel.status == status
        )
        count_statement = count_statement.where(
            AppointmentModel.status == status
        )

    total = await db.scalar(count_statement)

    result = await db.scalars(
        statement.order_by(AppointmentModel.id).offset(skip).limit(limit)
    )

    appointments = result.all()

    return {
        "total": total,
        "skip": skip,
        "limit": limit,
        "appointments": appointments
    }


# GET APPOINTMENT BY ID - OWNER OR ADMIN
@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment_by_id(
    appointment_id: int,
    current_user: UserModel = Depends(get_current_user)
):
    appointment = await get_appointment(appointment_id)

    if appointment is None:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    if (
        current_user.role != "admin"
        and appointment.resident_id != current_user.id
    ):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to view this appointment"
        )

    return appointment


# UPDATE APPOINTMENT - ADMIN ONLY

@router.put("/{appointment_id}")
async def edit_appointment(
    appointment_id: int,
    appointment: UpdateAppointment,
    current_user: UserModel = Depends(get_current_admin)
):
    updated_appointment = await update_appointment(
        appointment_id=appointment_id,
        status=appointment.status,
        remarks=appointment.remarks
    )

    if updated_appointment is None:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    return {
        "message": "Appointment updated successfully!",
        "appointment_id": updated_appointment.id,
        "status": updated_appointment.status
    }


# DELETE APPOINTMENT - ADMIN ONLY

@router.delete("/{appointment_id}")
async def remove_appointment(
    appointment_id: int,
    current_user: UserModel = Depends(get_current_admin)
):
    deleted = await delete_appointment(appointment_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Appointment not found"
        )

    return {
        "message": "Appointment deleted successfully!"
    }
